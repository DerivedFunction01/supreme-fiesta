"""The corpus build: catalog rows to corpus parts and a manifest.
For each catalog row, in catalog order: fetch, clean, and tokenize
its documents and emit one document record per row. The build is
deterministic over its inputs and resumes from a standing manifest.
"""

from __future__ import annotations

import atexit
import hashlib
import json
import multiprocessing
import pathlib
import tempfile

from . import catalog as catalog_mod
from . import clean as clean_mod
from . import tokenize as tokenize_mod

from ..paths import SCHEMA_PATH
PART_ROWS = 500

# The build record's fetch-failure classes: a per-row HTTP failure
# is data; a transport-level failure (no HTTP response) is none of
# these: it raises as itself and aborts the build.
FAILURE_HTTP = "http"
FAILURE_AMBIGUOUS = "ambiguous"
FAILURE_REQUIRED_MISSING = "required-missing"
FAILURE_NOT_FILED = "not-filed"
FAILURE_PLACEHOLDER = "placeholder-unresolved"

# Broker error codes under which an HTTP response stood: the
# failure is the row's data. Every other broker failure is a
# transport-level fact.
_HTTP_FAILURE_CODES = (
    "http_not_found", "http_error", "empty_body",
    "response_too_large", "unsafe_redirect",
)


class FetchFailure(Exception):
    """One row's fetch failure, as data: the failure class the
    build record carries and the reason. Transport-level failures
    never raise this; they propagate and abort the build."""

    def __init__(self, failure_class, reason):
        super().__init__(reason)
        self.failure_class = failure_class
        self.reason = reason


def _documents_of(row):
    docs = [("primary", row["primary_document"])]
    if row.get("exhibit13_document"):
        docs.append(("exhibit13", row["exhibit13_document"]))
    return docs


class LocalFetcher:
    """Reads filing documents from a local directory: one directory
    per accession, named by the dashed accession. The fixture and
    staging fetcher."""

    def __init__(self, root):
        self.root = pathlib.Path(root)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetch(self, row):
        out = []
        for role, name in _documents_of(row):
            path = self.root / row["accession"] / name
            out.append((role, name, path.read_bytes()))
        return out


class DirectoryRawSink:
    """The local form's raw landing: each fetched document lands
    under a local raw directory, one directory per accession, under
    the name the catalog row carries."""

    def __init__(self, root):
        self.root = pathlib.Path(root)

    def put(self, row, role, name, raw):
        path = self.root / row["accession"] / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not (path.is_file() and path.read_bytes() == raw):
            path.write_bytes(raw)
        return str(path)


class BucketRawSink:
    """The bucket form's raw landing: each fetched document uploads to the
    working bucket's raw/ prefix through the package's bucket provider,
    before any cleaning runs; an upload failure raises RemoteUploadError."""

    def __init__(self, bucket, staging_dir, provider=None, token=None):
        self.bucket = bucket
        self.staging_dir = pathlib.Path(staging_dir)
        self.provider = provider
        self.token = token

    def _provider(self):
        if self.provider is None:
            from edgar_sec.infra.storage.remote.factory import (
                build_provider,
            )

            self.provider = build_provider(
                "huggingface-bucket", self.bucket, token=self.token
            )
        return self.provider

    def put(self, row, role, name, raw):
        local = DirectoryRawSink(self.staging_dir).put(row, role, name, raw)
        dest = f"raw/{row['accession']}/{name}"
        self._provider().put_many([(dest, pathlib.Path(local))])
        return dest


def _reclaim_interval():
    """The package's standing worker-recycling and reclaim cadence."""
    from edgar_sec.pipelines.document_inventory.worker import (
        RECLAIM_INTERVAL,
    )

    return RECLAIM_INTERVAL


def _reclaim():
    """Release freed heap pages through the package's standing form."""
    from edgar_sec.foundation.runtime.memory import reclaim

    reclaim()


def _placeholder_names():
    from edgar_sec.domain.document.path_facts import (
        PLACEHOLDER_PRIMARY_FILENAMES,
    )

    return PLACEHOLDER_PRIMARY_FILENAMES


def _archives_url(cik, accession, name):
    """One archive document URL, built by the published package's
    URL builder, the address's owning home: this module restates
    no URL shape."""
    from edgar_sec.engine.submissions.helpers import archives_url

    return archives_url(cik, accession, name)


def _package_user_agent():
    from edgar_sec.foundation.runtime.settings import resolve_settings

    return str(resolve_settings(include=["sec.user_agent"])["sec.user_agent"])


class BrokerFetcher:
    """The production fetcher: broker-mediated transport over the package's
    managed SEC broker, SecBrokerClient as its only transport; per-row HTTP
    failures raise FetchFailure, transport failures propagate."""

    def __init__(self, user_agent=None, broker_client=None):
        self.user_agent = (
            _package_user_agent() if user_agent is None else user_agent
        )
        self._client = broker_client
        self._injected = broker_client is not None
        self._broker_context = None
        self._socket_dir = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def start(self):
        if self._client is not None:
            return self._client
        from edgar_sec.infra.broker.daemon import managed_broker
        from edgar_sec.infra.sec_http.client import SecHttpClient

        self._socket_dir = tempfile.TemporaryDirectory(
            prefix="corpus-broker-"
        )
        socket_path = pathlib.Path(self._socket_dir.name) / "broker.sock"
        self._broker_context = managed_broker(
            socket_path,
            http_client=SecHttpClient(user_agent=self.user_agent),
        )
        self._client = self._broker_context.__enter__()
        return self._client

    def close(self):
        if self._broker_context is not None:
            self._broker_context.__exit__(None, None, None)
            self._broker_context = None
            self._client = None
        if self._socket_dir is not None:
            self._socket_dir.cleanup()
            self._socket_dir = None

    def _fetch_bytes(self, url):
        client = self._client or self.start()
        result = client.fetch(url)
        if result.get("status") == "ok":
            return result["payload"]
        code = result.get("error_code")
        if code in _HTTP_FAILURE_CODES:
            raise FetchFailure(
                FAILURE_HTTP,
                f"{url}: broker {code}, status "
                f"{result.get('status_code')}: {result.get('error')}",
            )
        raise RuntimeError(
            "archive transport failure for " + url + ": "
            + str(result.get("error"))
        )

    def _select_bundle_member_from_file(self, row, source, staging):
        """Extract the filing's own document from a staged bundle file
        by form type, through the package's bundle library form."""
        from edgar_sec.engine.document.unpacking.streaming import (
            BundleExtractionFailure,
            extract_bundle_document_by_type,
        )

        destination = pathlib.Path(staging) / "selected"
        result = extract_bundle_document_by_type(
            source, row["form"], destination
        )
        if isinstance(result, BundleExtractionFailure):
            if result.code == "duplicate_document_type":
                raise FetchFailure(
                    FAILURE_AMBIGUOUS,
                    f"{row['accession']}: bundle carries "
                    f"{result.matching_sequences} documents of "
                    f"type {row['form']}",
                )
            raise FetchFailure(
                FAILURE_REQUIRED_MISSING,
                f"{row['accession']}: bundle carries no document "
                f"of type {row['form']} ({result.code})",
            )
        name = result.selected.filename or row["document_path"]
        return name, destination.read_bytes()

    def _select_bundle_member(self, row, raw):
        """The filing's own document inside a fetched bundle, by form
        type, through the package's bundle library form: (name, bytes)
        for the one match, a FetchFailure otherwise."""
        with tempfile.TemporaryDirectory(
            prefix="corpus-bundle-"
        ) as staging:
            source = pathlib.Path(staging) / "bundle.txt"
            source.write_bytes(raw)
            raw = None
            return self._select_bundle_member_from_file(row, source, staging)

    def _primary(self, row):
        primary = str(row.get("primary_document") or "").strip()
        if (
            primary in _placeholder_names()
            and row.get("archive_url_constructed")
        ):
            raise FetchFailure(
                FAILURE_PLACEHOLDER,
                f"{row['accession']}: catalog-only placeholder "
                f"{primary}; its locator is this side's construction, "
                "not retrieval authorization",
            )
        if row.get("document_path_source") == "submission_bundle":
            raw = self._fetch_bytes(row["archive_url"])
            with tempfile.TemporaryDirectory(
                prefix="corpus-bundle-"
            ) as staging:
                source = pathlib.Path(staging) / "bundle.txt"
                source.write_bytes(raw)
                raw = None
                name, selected = self._select_bundle_member_from_file(
                    row, source, staging
                )
            return ("primary", name, selected)
        url = row["archive_url"]
        name = url.rsplit("/", 1)[-1] if url else row["document_path"]
        return ("primary", name, self._fetch_bytes(url))

    def fetch(self, row):
        out = [self._primary(row)]
        if row.get("exhibit13_document"):
            name = row["exhibit13_document"]
            url = _archives_url(row["cik"], row["accession"], name)
            out.append(("exhibit13", name, self._fetch_bytes(url)))
        return out


def schema():
    return json.loads(SCHEMA_PATH.read_text())


def bucket_parts(field=None):
    """Split a schema bucket field into (bucket id, prefix); every
    hub call in this package resolves the field through here, so the
    bucket id a hub client receives never carries the prefix."""
    field = field if field is not None else schema()["bucket"]
    segments = field.split("/")
    if len(segments) >= 3:
        return "/".join(segments[:2]), "/".join(segments[2:])
    return field, ""


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path, chunk_size=1024 * 1024):
    """Streaming SHA-256 digest of a file without reading it whole."""
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def corpus_part_schema():
    """The Arrow schema for one parquet corpus part, named by
    the corpus schema's document_record_fields and
    document_entry_fields."""
    import pyarrow as pa

    doc_struct = pa.struct([
        ("role", pa.string()),
        ("name", pa.string()),
        ("sha256", pa.string()),
        ("path_source", pa.string()),
        ("catalogued_name", pa.string()),
    ])
    return pa.schema([
        ("filing_key", pa.string()),
        ("cik", pa.string()),
        ("accession", pa.string()),
        ("form", pa.string()),
        ("file_date", pa.string()),
        ("period_of_report", pa.string()),
        ("fiscal_year", pa.int64()),
        ("documents", pa.list_(doc_struct)),
        ("sentences", pa.list_(pa.list_(pa.string()))),
        ("token_count", pa.int64()),
    ])


def corpus_identity(manifest):
    """The corpus identity of a manifest: a hash over the schema
    name and version and every part's path, rows, and sha256, in
    manifest order; any part change mints a new identity."""
    payload = {
        "schema": manifest["schema"],
        "version": manifest["version"],
        "parts": [
            {"path": part["path"], "rows": part["rows"],
             "sha256": part["sha256"]}
            for part in manifest["parts"]
        ],
        "total_rows": manifest["total_rows"],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return _sha256(canonical.encode())


def record_for(row, fetcher, cleaner=clean_mod.clean_to_text, raw_sink=None):
    """One catalog row's document record, per the schema's fields.
    Where a raw sink stands, each fetched document lands in it
    before it is cleaned."""
    documents = []
    sentences = []
    fetched = list(fetcher.fetch(row))
    while fetched:
        role, name, raw = fetched.pop(0)
        if raw_sink is not None:
            raw_sink.put(row, role, name, raw)
        entry = {"role": role, "name": name, "sha256": _sha256(raw)}
        if role == "primary":
            entry["path_source"] = row.get("document_path_source")
            entry["catalogued_name"] = row.get("primary_document") or ""
        else:
            entry["path_source"] = "primary_document"
            entry["catalogued_name"] = name
        documents.append(entry)
        cleaned = cleaner(raw)
        raw = None
        tokens = tokenize_mod.tokenize_text(cleaned)
        cleaned = None
        sentences.extend(tokens)
        tokens = None
    fetched = None
    return {
        "filing_key": catalog_mod.filing_key_of(row),
        "cik": row["cik"],
        "accession": row["accession"],
        "form": row["form"],
        "file_date": row["file_date"],
        "period_of_report": row.get("period_of_report"),
        "fiscal_year": catalog_mod.fiscal_year_of(row),
        "documents": documents,
        "sentences": sentences,
        "token_count": sum(len(sentence) for sentence in sentences),
    }


def _standing(out_dir, spec):
    """The standing manifest's parts, covered accessions, row count,
    skipped accessions, and fetch-failure entries, or an empty
    standing where no manifest stands."""
    manifest_path = out_dir / spec["manifest_path"]
    if not manifest_path.is_file():
        return [], set(), 0, [], []
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("schema") != spec["schema"] or (
        manifest.get("version") != spec["version"]
    ):
        raise ValueError(
            "standing corpus manifest schema mismatch: "
            + str(manifest.get("schema")) + " " + str(manifest.get("version"))
        )
    import pyarrow.parquet as pq

    covered = set()
    for part in manifest["parts"]:
        part_path = out_dir / part["path"]
        if _sha256_file(part_path) != part["sha256"]:
            raise ValueError(
                "standing corpus part sha256 mismatch: " + part["path"]
            )
        pq_file = pq.ParquetFile(part_path)
        for batch in pq_file.iter_batches(columns=["accession"]):
            for value in batch.column(0).to_pylist():
                covered.add(value)
    skipped = list(
        manifest.get("skipped_rows", {}).get("accessions", [])
    )
    failures = list(
        manifest.get("fetch_failures", {}).get("entries", [])
    )
    return (
        list(manifest["parts"]), covered, int(manifest["total_rows"]),
        skipped, failures,
    )


_POOL_STATE = {}


def _pool_init(spec, cleaner):
    """One pool worker's standing state: its own fetcher and raw
    sink, built from the spec's plain data; the production fetcher
    starts its own managed broker in the worker."""
    atexit.register(_reclaim)
    if spec["fetcher"] == "archives":
        fetcher = BrokerFetcher()
        atexit.register(fetcher.close)
    else:
        fetcher = LocalFetcher(spec["src"])
    raw_sink = None
    if spec["sink"] == "directory":
        raw_sink = DirectoryRawSink(spec["sink_root"])
    elif spec["sink"] == "bucket":
        raw_sink = BucketRawSink(
            spec["bucket"], spec["sink_root"], token=spec["token"]
        )
    _POOL_STATE.update(
        fetcher=fetcher, raw_sink=raw_sink, cleaner=cleaner,
        processed=0, reclaim_interval=_reclaim_interval(),
    )


def _pool_work(row):
    """One row's pooled outcome: its record, or its fetch failure as
    data. Any other failure propagates and aborts the build, as in
    the serial form."""
    try:
        record = record_for(
            row, _POOL_STATE["fetcher"], _POOL_STATE["cleaner"],
            _POOL_STATE["raw_sink"],
        )
    except FetchFailure as failure:
        return ("failure", failure.failure_class, failure.reason)
    finally:
        processed = _POOL_STATE.get("processed", 0) + 1
        _POOL_STATE["processed"] = processed
        interval = _POOL_STATE.get("reclaim_interval")
        if interval is None:
            interval = _reclaim_interval()
            _POOL_STATE["reclaim_interval"] = interval
        if processed % interval == 0:
            _reclaim()
    return ("record", record)


def _pool_work_keyed(row):
    """Pooled outcome paired with its accession, for streaming
    fold-back in catalog order without retaining the input list."""
    return (row["accession"], _pool_work(row))


def build_corpus(rows, fetcher, out_dir, part_rows=PART_ROWS,
                 cleaner=clean_mod.clean_to_text, raw_sink=None,
                 skipped=(), retry_failed=False, workers=1,
                 pool_spec=None):
    """Build the corpus under out_dir and return its manifest, resuming from
    the standing manifest where one stands. The account closes in three
    classes: built + fetch-failed + intake-skipped rows = the rows given."""
    out_dir = pathlib.Path(out_dir)
    (out_dir / "parts").mkdir(parents=True, exist_ok=True)
    spec = schema()
    parts, covered, total, skip_accessions, standing_failures = (
        _standing(out_dir, spec)
    )
    failures = {}
    for entry in standing_failures:
        failures[entry["accession"]] = entry
    if not retry_failed:
        covered |= set(failures)
    buffer = []

    def flush():
        if not buffer:
            return
        import pyarrow as pa
        import pyarrow.parquet as pq

        name = spec["part_path_form"].format(index=len(parts))
        part_path = out_dir / name
        part_schema = corpus_part_schema()
        table = pa.Table.from_pylist(buffer, schema=part_schema)
        pq.write_table(table, part_path)
        row_count = len(buffer)
        byte_size = part_path.stat().st_size
        parts.append(
            {"path": name, "rows": row_count, "bytes": byte_size,
             "sha256": _sha256_file(part_path)}
        )
        buffer.clear()

    covered_rows = []
    submitted = set()

    def iter_work_rows():
        for row in rows:
            accession = row["accession"]
            if accession in covered or accession in submitted:
                covered_rows.append(accession)
                continue
            submitted.add(accession)
            yield row

    def fold(accession, outcome):
        nonlocal total
        if outcome[0] == "failure":
            failures[accession] = {
                "accession": accession,
                "class": outcome[1],
                "reason": outcome[2],
            }
            covered.add(accession)
            return
        failures.pop(accession, None)
        buffer.append(outcome[1])
        covered.add(accession)
        total += 1
        if len(buffer) >= part_rows:
            flush()

    if workers > 1:
        if pool_spec is None:
            raise ValueError("the pooled form requires pool_spec")
        context = multiprocessing.get_context("fork")
        with context.Pool(
            workers,
            initializer=_pool_init,
            initargs=(pool_spec, cleaner),
            maxtasksperchild=_reclaim_interval(),
        ) as pool:
            for accession, outcome in pool.imap(
                _pool_work_keyed, iter_work_rows(), chunksize=1
            ):
                fold(accession, outcome)
    else:
        for row in iter_work_rows():
            try:
                outcome = (
                    "record", record_for(row, fetcher, cleaner, raw_sink)
                )
            except FetchFailure as failure:
                outcome = (
                    "failure", failure.failure_class, failure.reason
                )
            fold(row["accession"], outcome)
    flush()
    resolved_skipped = skipped() if callable(skipped) else skipped
    seen_skips = set(skip_accessions)
    for accession in resolved_skipped:
        if accession not in seen_skips:
            seen_skips.add(accession)
            skip_accessions.append(accession)
    failure_entries = list(failures.values())
    manifest = {
        "schema": spec["schema"],
        "version": spec["version"],
        "bucket": spec["bucket"],
        "parts": parts,
        "total_rows": total,
        "skipped_rows": {
            "count": len(skip_accessions),
            "accessions": skip_accessions,
        },
        "fetch_failures": {
            "count": len(failure_entries),
            "entries": failure_entries,
        },
        "covered_rows": {
            "count": len(covered_rows),
            "accessions": covered_rows,
        },
    }
    (out_dir / spec["manifest_path"]).write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    )
    return manifest
