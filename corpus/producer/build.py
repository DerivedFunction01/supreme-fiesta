"""The corpus build: catalog rows to corpus parts and a manifest.

For each catalog row, in catalog order: fetch the row's documents,
clean and tokenize each, and emit one document record (the schema's
fields) whose sentences run in document order, primary first and
Exhibit 13 second. Records write to JSON-lines parts under the output
directory; the manifest (the schema's catalog form) names every part
with its rows, bytes, and sha256. The build is deterministic over its
inputs: the same rows and documents produce the same parts and the
same manifest, hashes apart from nothing.

The build resumes from a standing manifest in its output directory:
the manifest is the corpus identity, and a row whose accession a
standing part already covers is not fetched, not rebuilt, and not
re-emitted. Only the uncovered rows produce new parts, appended after
the standing parts in the manifest. The bucket-cached form and the
local form share this build entire; they differ only in where the
standing manifest and parts come from (corpus/producer/cache.py).

The fetch forms stand here beside the build they serve: the local
fetcher (a directory laid out by accession; the fixture and staging
form), the raw sinks (the local and bucket landings for fetched
documents), and the production fetcher. The production form is the
primary-resolution plan's fallback form, landed on its deciding
check's evidence: the package's pipeline mode cannot pin the
corpus's per-class dispositions (planning pins a missing primary
to a bundle scan only before filing year 2000, to a bundle
sequence only for exact-form lazy-index families, and otherwise
to no retrieval at all, and it constructs a direct URL for a
catalog-only placeholder where the corpus's ruling lands the
class placeholder-unresolved), so the fetch leg runs
broker-mediated transport in this tree: a managed broker with
SecBrokerClient as its only transport, and the package's bundle
library forms consumed for sub-document selection.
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

USER_AGENT = "derivative-corpus-build/1.0 (research)"

# The build record's fetch-failure classes (Step 5 carries them
# onto the manifest): a per-row HTTP failure is data; the bundle
# dispositions are distinct; a catalog-only placeholder is never
# fetched on a constructed locator. A transport-level failure (no
# HTTP response, broker unreachable) is none of these: it raises
# as itself and aborts the build.
FAILURE_HTTP = "http"
FAILURE_AMBIGUOUS = "ambiguous"
FAILURE_REQUIRED_MISSING = "required-missing"
FAILURE_NOT_FILED = "not-filed"
FAILURE_PLACEHOLDER = "placeholder-unresolved"

# Broker error codes under which an HTTP response stood: the
# failure is the row's data. Every other broker failure (timeout,
# transport error, an exchange that never completed) is a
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
    per accession, named by the dashed accession, holding the
    documents under the names the catalog row carries. The fixture
    and staging fetcher."""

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
    the name the catalog row carries. A later publish uploads these
    files unchanged to the working bucket's raw/ prefix."""

    def __init__(self, root):
        self.root = pathlib.Path(root)

    def put(self, row, role, name, raw):
        path = self.root / row["accession"] / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not (path.is_file() and path.read_bytes() == raw):
            path.write_bytes(raw)
        return str(path)


class BucketRawSink:
    """The bucket-cached form's raw landing: each fetched document
    uploads to the working bucket's raw/ prefix, one object per
    document under its accession, before any cleaning runs, through
    the published package's bucket provider (its put form). The
    provider is injectable for fixture runs; the staged bytes land
    under the build's cache directory first, and an upload failure
    raises the provider's RemoteUploadError naming the provider and
    the destination. Staging is path-keyed, so a resumed build
    re-stages each destination idempotently."""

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


class BrokerFetcher:
    """The production fetcher: broker-mediated transport over the
    package's managed SEC broker, SecBrokerClient as the fetch
    leg's only transport. Venue work, never run from the authoring
    machine.

    Each row fetches on its resolved locator (the catalog row's
    archive_url, verbatim). A bundle row (document_path_source
    submission_bundle) fetches the bundle and selects the filing's
    own document inside it by form type, through the package's
    bundle library form: exactly one match is acquired, multiple
    matches fail ambiguous, none fails required-missing. A stub
    row whose locator this side's derivation constructed (the
    catalog row carries archive_url_constructed) is not fetched:
    locator construction is not retrieval authorization, and the
    row fails placeholder-unresolved. Per-row HTTP failures raise
    FetchFailure with their class; transport failures propagate.

    The broker stands for the fetcher's lifetime: enter the
    fetcher (or call start) before fetching, and close it after.
    A broker client may be injected (the fixture form); an
    injected client is not closed here.
    """

    def __init__(self, user_agent=USER_AGENT, broker_client=None):
        self.user_agent = user_agent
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

    def _select_bundle_member(self, row, raw):
        """The filing's own document inside a fetched bundle, by
        form type, through the package's bundle library form:
        (name, bytes) for the one match, a FetchFailure in its own
        class otherwise."""
        from edgar_sec.engine.document.unpacking.streaming import (
            BundleExtractionFailure,
            extract_bundle_document_by_type,
        )

        with tempfile.TemporaryDirectory(
            prefix="corpus-bundle-"
        ) as staging:
            source = pathlib.Path(staging) / "bundle.txt"
            source.write_bytes(raw)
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
            name, selected = self._select_bundle_member(row, raw)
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
    """Split a schema bucket field into (bucket id, prefix).

    The field names the corpus placement as bucket plus prefix
    (org, bucket, then the prefix segments); a field with no
    prefix segment names a bare bucket. Every hub call in this
    package resolves the field through here, so the bucket id a
    hub client receives never carries the prefix.
    """
    field = field if field is not None else schema()["bucket"]
    segments = field.split("/")
    if len(segments) >= 3:
        return "/".join(segments[:2]), "/".join(segments[2:])
    return field, ""


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def corpus_identity(manifest):
    """The corpus identity of a manifest: a hash over the schema name
    and version and every part's path, rows, and sha256, in manifest
    order. Two manifests with the same identity name the same corpus;
    any part change mints a new identity."""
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

    Where a raw sink stands, each fetched document lands in it (the
    raw/ population path) before it is cleaned. The primary entry
    carries the row's resolution state: name as fetched,
    catalogued_name as the row's primary_document (empty for a
    bundle row), and path_source as the row's document_path_source.
    An exhibit entry's catalogued name is its own name, the name
    its locator is built from.
    """
    documents = []
    sentences = []
    for role, name, raw in fetcher.fetch(row):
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
        sentences.extend(tokenize_mod.tokenize_text(cleaner(raw)))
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
    standing where no manifest stands. A standing part whose bytes
    do not verify against the manifest is refused by name: a
    resumed build never builds over a corrupt cache."""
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
    covered = set()
    for part in manifest["parts"]:
        data = (out_dir / part["path"]).read_bytes()
        if _sha256(data) != part["sha256"]:
            raise ValueError(
                "standing corpus part sha256 mismatch: " + part["path"]
            )
        for line in data.decode().splitlines():
            if line.strip():
                covered.add(json.loads(line)["accession"])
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
    sink, built from the spec's plain data (the fetcher kind and
    source, the sink kind and root, the bucket and token). The
    production fetcher starts its own managed broker in the
    worker; the broker's pacing is the package's own, and the
    worker's fetcher closes at the worker's exit."""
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
        fetcher=fetcher, raw_sink=raw_sink, cleaner=cleaner
    )


def _pool_work(row):
    """One row's pooled outcome: its record, or its fetch failure
    as data (class and reason). Any other failure propagates: a
    transport failure in a worker aborts the build, as in the
    serial form."""
    try:
        record = record_for(
            row, _POOL_STATE["fetcher"], _POOL_STATE["cleaner"],
            _POOL_STATE["raw_sink"],
        )
    except FetchFailure as failure:
        return ("failure", failure.failure_class, failure.reason)
    return ("record", record)


def build_corpus(rows, fetcher, out_dir, part_rows=PART_ROWS,
                 cleaner=clean_mod.clean_to_text, raw_sink=None,
                 skipped=(), retry_failed=False, workers=1,
                 pool_spec=None):
    """Build the corpus under out_dir and return its manifest.

    Resumes from the standing manifest in out_dir where one stands:
    rows it already covers are skipped entire, and the returned
    manifest names the standing parts first, unchanged, then the new
    parts this build produced.

    The manifest carries the build's skip record under
    "skipped_rows": the count and the accessions of the catalog rows
    the intake collected as unfetchable (no derivable locator),
    merged over the standing manifest's record and this build's
    skipped accessions, each accession once, in first-seen order.

    The manifest carries the fetch record under "fetch_failures":
    one entry (accession, class, reason) per row whose fetch failed
    as data, the classes kept distinct, merged over the standing
    manifest's entries. A failed accession counts as covered under
    this record alone: a resumed build never re-fetches it, unless
    retry_failed stands (the build command's --retry-failed), in
    which case the row fetches again and its outcome replaces or
    clears its entry. A transport-level fetch failure is not data:
    it propagates and aborts the build, and no manifest is written
    for the aborted build.

    The three records are the build's completeness face, an
    equation: built rows (total_rows) + fetch-failed rows
    (fetch_failures) + intake-skipped rows (skipped_rows) = the
    intake rows the build accounts for, each term read from its own
    record. Neither record is part of the corpus identity, which
    names the built content.

    The manifest also carries this build's covered record under
    "covered_rows": the count and the accessions, one entry per
    row in first-seen order, of the rows this build was given
    whose accession already stood covered when the row was
    reached (by a standing part, by the standing fetch-failure
    record, or by a row built or failed earlier in this same
    build). Such a row is neither built nor failed by this build,
    and without the record it closes no account. The record is
    the writing build's own, never merged: a resumed build
    replaces it with its own covered rows. Per build, the account
    closes in three classes: rows given = rows newly built +
    rows newly failed + covered rows.

    The pooled form (workers above one, with pool_spec naming the
    worker fetcher and sink as plain data) computes each uncovered
    row's outcome (its record, or its fetch failure as data) in a
    worker process, fetch and parse entire, and folds the outcomes
    back in catalog order through the same accounting as the
    serial form: the parts, the failure entries, and the covered
    record are the serial build's, byte for byte. A row is
    submitted once: a row covered by the standing state, and any
    later copy of an accession already submitted in this build,
    are covered at plan time and never fetched. A transport
    failure in any worker propagates and aborts the build before
    any manifest is written, as in the serial form.
    """
    out_dir = pathlib.Path(out_dir)
    (out_dir / "parts").mkdir(parents=True, exist_ok=True)
    spec = schema()
    parts, covered, total, skip_accessions, standing_failures = (
        _standing(out_dir, spec)
    )
    seen_skips = set(skip_accessions)
    for accession in skipped:
        if accession not in seen_skips:
            seen_skips.add(accession)
            skip_accessions.append(accession)
    failures = {}
    for entry in standing_failures:
        failures[entry["accession"]] = entry
    if not retry_failed:
        covered |= set(failures)
    buffer = []

    def flush():
        if not buffer:
            return
        name = spec["part_path_form"].format(index=len(parts))
        data = "".join(
            json.dumps(record, sort_keys=True) + "\n" for record in buffer
        ).encode()
        (out_dir / name).write_bytes(data)
        parts.append(
            {"path": name, "rows": len(buffer), "bytes": len(data),
             "sha256": _sha256(data)}
        )
        buffer.clear()

    covered_rows = []
    work_rows = []
    submitted = set()
    for row in rows:
        accession = row["accession"]
        if accession in covered or accession in submitted:
            covered_rows.append(accession)
            continue
        submitted.add(accession)
        work_rows.append(row)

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
            workers, initializer=_pool_init, initargs=(pool_spec, cleaner)
        ) as pool:
            outcomes = pool.map(_pool_work, work_rows)
        for row, outcome in zip(work_rows, outcomes):
            fold(row["accession"], outcome)
    else:
        for row in work_rows:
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
