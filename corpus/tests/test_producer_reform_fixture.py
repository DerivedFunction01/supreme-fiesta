"""Fixture controls for the producer completion: both cache forms,
resume, the catalog DAG intake, the DAG declarations, and the
publication discipline.

Fictional throughout: three catalog rows, small filing documents,
a stand-in bucket, and a fixture catalog DAG built with the
published package's own machinery. The DAG controls run against
the published package's real functions and skip where the dependency
is not importable in the test environment, as the standing leakage
check does. No live connections, no real sleeps.
"""

from __future__ import annotations

import hashlib
import html as html_mod
import importlib.util
import pathlib
import re

import pytest

from corpus.consumer import read as read_mod
from corpus.producer import build as build_mod
from corpus.producer import cache as cache_mod
from corpus.producer import catalog as catalog_mod
from corpus.producer import dag_specs
from corpus.producer import population as population_mod
from corpus.producer import publication as publication_mod
from corpus.producer import publish as publish_mod

HAS_PACKAGE = importlib.util.find_spec("edgar_sec") is not None
requires_package = pytest.mark.skipif(
    not HAS_PACKAGE,
    reason="published dependency not installed here",
)

BODY = (
    "<html><body><p>The company entered into an interest rate swap "
    "and a forward contract. The notional amount was $ 5,000.</p>"
    "</body></html>"
)
EXHIBIT = (
    "<html><body><p>The warrant agreement provides for cashless "
    "exercise under certain conditions.</p></body></html>"
)
def _accession(cik, year, sequence):
    """One fictional accession number, assembled from its three
    segments: no specimen-shaped string stands in the file."""
    return cik + "-" + year + "-" + sequence


def _catalog_name():
    """The DAG catalog file name, from the published package's
    paths module, the name's owning home."""
    from edgar_sec.infra.storage.dag.paths import CATALOG_DB_NAME

    return CATALOG_DB_NAME


def _directory_provider(root):
    """The published package's local directory provider over a
    fixture snapshots root: the provider form the intake reads
    through."""
    from edgar_sec.infra.storage.remote.local import (
        LocalDirectoryProvider,
    )

    return LocalDirectoryProvider(root)


ROWS = [
    {"accession": _accession("0000000123", "24", "000001"),
     "cik": "0000000123",
     "form": "10-K", "file_date": "2024-03-01",
     "period_of_report": "2023-12-31", "primary_document": "filing.htm",
     "exhibit13_document": "ex13.htm"},
    {"accession": _accession("0000000456", "23", "000002"),
     "cik": "0000000456",
     "form": "10-K", "file_date": "2023-02-15",
     "period_of_report": "2022-12-31", "primary_document": "filing.htm"},
    {"accession": _accession("0000000789", "25", "000003"),
     "cik": "0000000789",
     "form": "10-Q", "file_date": "2025-05-01",
     "period_of_report": "2025-03-31", "primary_document": "filing.htm"},
]


def _double_clean(raw):
    text = raw.decode("utf-8", errors="replace")
    text = html_mod.unescape(text)
    return re.sub(r"<[^>]+>", " ", text)


def _fixture_tree(tmp_path):
    src = tmp_path / "src"
    for row in ROWS:
        folder = src / row["accession"]
        folder.mkdir(parents=True)
        (folder / row["primary_document"]).write_text(BODY)
        if row.get("exhibit13_document"):
            (folder / row["exhibit13_document"]).write_text(EXHIBIT)
    return src


class _CountingFetcher:
    def __init__(self, src):
        self.inner = build_mod.LocalFetcher(src)
        self.fetched = []

    def fetch(self, row):
        self.fetched.append(row["accession"])
        return self.inner.fetch(row)


class FakeBucketApi:
    """A stand-in hub client with bucket semantics: objects keyed by
    destination path, batch uploads of (local, dest) pairs, and
    downloads of (source, local) pairs. fail_on_dest names a
    destination whose batch raises, simulating a torn upload.
    missing_download names the download contract for an absent
    source: "raise" raises FileNotFoundError; "skip" is the hub's
    default form, where the file is skipped, no local file is
    created, and nothing is raised."""

    def __init__(self, fail_on_dest=None, missing_download="raise"):
        self.store = {}
        self.created = []
        self.batches = []
        self.fail_on_dest = fail_on_dest
        self.missing_download = missing_download

    def create_bucket(self, bucket, exist_ok=False):
        self.created.append((bucket, exist_ok))

    def batch_bucket_files(self, bucket, add=None):
        add = list(add or [])
        for _, dest in add:
            if dest == self.fail_on_dest:
                raise RuntimeError("interrupted before " + dest)
        for local, dest in add:
            self.store[dest] = pathlib.Path(local).read_bytes()
        self.batches.append([dest for _, dest in add])

    def download_bucket_files(self, bucket, files):
        for source, dest in files:
            if source not in self.store:
                if self.missing_download == "skip":
                    continue
                raise FileNotFoundError(source)
            dest_path = pathlib.Path(dest)
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_bytes(self.store[source])


def test_both_forms_produce_the_identical_manifest(tmp_path, monkeypatch):
    src = _fixture_tree(tmp_path)
    local_dir = tmp_path / "local"
    local_manifest = cache_mod.build_local(
        ROWS, build_mod.LocalFetcher(src), local_dir, cleaner=_double_clean,
    )
    api = FakeBucketApi()

    def _upload(bucket_id, add=None, **_kwargs):
        api.batch_bucket_files(bucket_id, add=add)

    monkeypatch.setattr("huggingface_hub.batch_bucket_files", _upload)
    bucket_manifest = cache_mod.build_bucket_cached(
        ROWS, build_mod.LocalFetcher(src), tmp_path / "cached",
        bucket="fictional/working", api=api, cleaner=_double_clean,
    )
    assert bucket_manifest == local_manifest
    assert (tmp_path / "cached" / "catalog.json").read_bytes() == (
        local_dir / "catalog.json"
    ).read_bytes()
    for part in local_manifest["parts"]:
        assert api.store[part["path"]] == (local_dir / part["path"]).read_bytes()
    assert api.store["raw/" + ROWS[0]["accession"] + "/filing.htm"] == BODY.encode()
    assert (local_dir / "raw" / ROWS[0]["accession"] / "filing.htm").read_bytes() == BODY.encode()
    assert api.batches[-1] == ["catalog.json"]


def test_resumed_build_produces_only_the_uncovered_parts(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    first_fetcher = _CountingFetcher(src)
    first = cache_mod.build_local(
        ROWS[:2], first_fetcher, out, part_rows=1, cleaner=_double_clean,
    )
    assert first_fetcher.fetched == [ROWS[0]["accession"], ROWS[1]["accession"]]
    standing = {
        part["path"]: (out / part["path"]).read_bytes()
        for part in first["parts"]
    }
    second_fetcher = _CountingFetcher(src)
    resumed = cache_mod.build_local(
        ROWS, second_fetcher, out, part_rows=1, cleaner=_double_clean,
    )
    assert second_fetcher.fetched == [ROWS[2]["accession"]]
    assert resumed["total_rows"] == 3
    assert [p["path"] for p in resumed["parts"]] == [
        "parts/part-0000.jsonl", "parts/part-0001.jsonl",
        "parts/part-0002.jsonl",
    ]
    for path, data in standing.items():
        assert (out / path).read_bytes() == data
    records = list(read_mod.Corpus(out).records())
    assert [r["accession"] for r in records] == [r["accession"] for r in ROWS]
    assert build_mod.corpus_identity(resumed) != build_mod.corpus_identity(first)


def test_resumed_bucket_form_uploads_only_uncovered_parts(
    tmp_path, monkeypatch
):
    src = _fixture_tree(tmp_path)
    api = FakeBucketApi()

    def _upload(bucket_id, add=None, **_kwargs):
        api.batch_bucket_files(bucket_id, add=add)

    monkeypatch.setattr("huggingface_hub.batch_bucket_files", _upload)
    cache_mod.build_bucket_cached(
        ROWS[:1], build_mod.LocalFetcher(src), tmp_path / "c1",
        bucket="fictional/working", api=api, cleaner=_double_clean,
    )
    api.batches.clear()
    manifest = cache_mod.build_bucket_cached(
        ROWS[:2], build_mod.LocalFetcher(src), tmp_path / "c2",
        bucket="fictional/working", api=api, cleaner=_double_clean,
    )
    uploaded = [dest for batch in api.batches for dest in batch]
    assert "parts/part-0000.jsonl" not in uploaded
    assert "parts/part-0001.jsonl" in uploaded
    assert uploaded[-1] == "catalog.json"
    assert manifest["total_rows"] == 2


def test_interrupted_corpus_publish_leaves_the_previous_identity(
    tmp_path, monkeypatch
):
    src = _fixture_tree(tmp_path)
    api = FakeBucketApi()

    def _upload(bucket_id, add=None, **_kwargs):
        api.batch_bucket_files(bucket_id, add=add)

    monkeypatch.setattr("huggingface_hub.batch_bucket_files", _upload)
    first = cache_mod.build_bucket_cached(
        ROWS[:1], build_mod.LocalFetcher(src), tmp_path / "c1",
        bucket="fictional/working", api=api, cleaner=_double_clean,
    )
    api.fail_on_dest = "catalog.json"
    with pytest.raises(RuntimeError, match="interrupted"):
        cache_mod.build_bucket_cached(
            ROWS[:2], build_mod.LocalFetcher(src), tmp_path / "c2",
            bucket="fictional/working", api=api, cleaner=_double_clean,
        )
    mirror = tmp_path / "mirror"
    cache = cache_mod.BucketCorpusCache(bucket="fictional/working", api=api)
    standing = cache.materialize(mirror)
    assert standing == first
    records = list(read_mod.Corpus(mirror).records())
    assert [r["accession"] for r in records] == [ROWS[0]["accession"]]


@pytest.mark.parametrize("missing_download", ["raise", "skip"])
def test_materialize_reads_an_absent_manifest_as_no_corpus(
    tmp_path, missing_download
):
    api = FakeBucketApi(missing_download=missing_download)
    cache = cache_mod.BucketCorpusCache(bucket="fictional/working", api=api)
    cache_dir = tmp_path / "cache"
    assert cache.materialize(cache_dir) is None
    assert not (cache_dir / "catalog.json").exists()


def test_dag_declarations_match_the_plan():
    register = {d.name: d for d in dag_specs.REGISTER_RELATIONS}
    assert set(register) == {
        "filings", "accession_bridge", "cells", "flags",
        "gen_records", "split",
    }
    assert register["filings"].merge_strategy == "upsert"
    assert register["filings"].primary_key == ("accession",)
    assert register["accession_bridge"].primary_key == ("accession",)
    for name in ("cells", "flags"):
        assert register[name].merge_strategy == "upsert"
        assert register[name].primary_key == (
            "cik", "fiscal_year", "risk_class",
        )
    assert register["gen_records"].merge_strategy == "append"
    assert register["split"].primary_key == ("accession",)
    hit = dag_specs.HIT_RELATION
    assert hit.name == "hits"
    assert hit.index_keys == ("filing_key",)
    field_names = [name for name, _ in hit.fields]
    for needed in ("entry_id", "token_positions", "slot_assignments",
                   "sentence_index"):
        assert needed in field_names
    catalog = {d.name: d for d in dag_specs.CATALOG_RELATIONS}
    assert catalog["filing_targets"].merge_strategy == "append"
    assert catalog["filing_targets"].primary_key == ("occurrence_id",)
    assert catalog["filing_targets"].index_keys == ("accession",)
    assert catalog["filing_targets"].schema_version == "1.2.0"
    assert catalog["company_profiles"].merge_strategy == "upsert"
    assert catalog["company_profiles"].primary_key == ("cik",)


@requires_package
def test_dag_declarations_build_relation_specs():
    specs = dag_specs.register_relation_specs()
    assert [s.name for s in specs] == [d.name for d in dag_specs.REGISTER_RELATIONS]
    hit = dag_specs.hit_relation_spec()
    assert hit.primary_key == ("filing_key", "sentence_index", "entry_id")
    assert hit.index_keys == ("filing_key",)
    catalog = dag_specs.catalog_relation_specs()
    assert [s.name for s in catalog] == ["filing_targets", "company_profiles"]
    assert catalog[0].index_keys == ("accession",)


def test_snapshot_ids_name_their_identities():
    hit_id = publication_mod.hit_snapshot_id("corpus-aaa", "lists-bbb")
    assert hit_id == "hits-" + publication_mod.pair_digest(
        "corpus-aaa", "lists-bbb"
    )
    assert publication_mod.hit_snapshot_id(
        "corpus-aaa", "lists-bbb"
    ) != publication_mod.hit_snapshot_id("corpus-aaa", "lists-ccc")
    register_id = publication_mod.register_snapshot_id(
        "seen", "source-manifest-123"
    )
    assert register_id.startswith("register-seen-")
    assert "source-manifest-123" in register_id


def test_population_paths_cover_every_prefix():
    paths = population_mod.POPULATION_PATHS
    working = {
        p["prefix"] for p in paths
        if p["bucket"] == population_mod.WORKING_BUCKET
    }
    assert working == {"catalog/", "raw/", "corpus/", "hitcache/"}
    register = [
        p for p in paths if p["bucket"] == population_mod.REGISTER_BUCKET
    ]
    assert len(register) == 2
    assert {p["root"] for p in register} == {
        "seen tranche snapshots root", "unseen tranche snapshots root",
    }
    assert {p["prefix"] for p in population_mod.producer_writes()} == {
        "raw/", "corpus/",
    }
    for entry in paths:
        assert entry["population"] and entry["module"]


def _write_part(root, snapshot_id, relation, rows, schema):
    import pyarrow as pa
    import pyarrow.parquet as pq

    path = root / snapshot_id / relation / "part-00000.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.table(rows, schema=schema)
    pq.write_table(table, path)
    data = path.read_bytes()
    return {
        "path": f"{snapshot_id}/{relation}/part-00000.parquet",
        "sha256": hashlib.sha256(data).hexdigest(),
        "row_count": table.num_rows,
        "byte_size": len(data),
        "key_min": rows[schema.names[0]][0] if table.num_rows else None,
        "key_max": rows[schema.names[0]][-1] if table.num_rows else None,
    }


@requires_package
def test_publication_against_a_stale_parent_leaves_the_tip(tmp_path):
    root = tmp_path / "hitcache"
    part = _write_part(
        root, "snap-one", "hits",
        {"filing_key": ["0000000123_2023"], "accession": ["a1"],
         "cik": ["0000000123"], "fiscal_year": [2023],
         "sentence_index": [0], "entry_id": ["swap"],
         "token_positions": [[3]], "slot_assignments": [["notional"]]},
        dag_specs.hit_relation_spec().schema,
    )
    first = publication_mod.build_manifest(
        "snap-one", "checkpoint", {"hits": [part]},
        schema_versions={"hits": "1.0.0"}, created_at="2026-01-01T00:00:00Z",
    )
    record = publication_mod.publish_snapshot(root, first, None)
    assert record["snapshot_id"] == "snap-one"
    assert record["manifest_sha256"]

    from edgar_sec.infra.storage.dag.working.publication import (
        StaleParentError,
        read_pointer,
    )

    second = publication_mod.build_manifest(
        "snap-two", "checkpoint", {"hits": [part]},
        schema_versions={"hits": "1.0.0"}, created_at="2026-01-01T00:00:00Z",
    )
    with pytest.raises(StaleParentError):
        publication_mod.publish_snapshot(root, second, "snap-not-the-tip")
    assert read_pointer(root)["snapshot_id"] == "snap-one"


@requires_package
def test_hit_pair_identity_checkpoint_and_delta(tmp_path):
    root = tmp_path / "hitcache"
    part = _write_part(
        root, "unused", "hits",
        {"filing_key": ["0000000123_2023"], "accession": ["a1"],
         "cik": ["0000000123"], "fiscal_year": [2023],
         "sentence_index": [0], "entry_id": ["swap"],
         "token_positions": [[3]], "slot_assignments": [["notional"]]},
        dag_specs.hit_relation_spec().schema,
    )
    checkpoint_id = publication_mod.hit_snapshot_id("corpus-x", "lists-y")
    part = dict(part, path=part["path"].replace("unused", checkpoint_id))
    record = publication_mod.publish_hit_node(
        root, {"hits": [part]}, "corpus-x", "lists-y", None,
        created_at="2026-01-01T00:00:00Z",
    )
    assert record["snapshot_id"] == checkpoint_id
    assert record["corpus_identity"] == "corpus-x"
    assert publication_mod.find_hit_snapshot(root, "corpus-x", "lists-y") == checkpoint_id
    assert publication_mod.find_hit_snapshot(root, "corpus-x", "lists-z") is None
    parent = publication_mod.manifest_record(root, checkpoint_id)
    delta = publication_mod.publish_hit_node(
        root, {"hits": [part]}, "corpus-x", "lists-y", checkpoint_id,
        parent=parent, created_at="2026-01-01T00:00:00Z",
    )
    assert delta["snapshot_id"].startswith(checkpoint_id + "-delta-") or (
        "delta" in delta["snapshot_id"]
    )


@requires_package
def test_interrupted_dag_upload_leaves_readers_on_the_previous_tip(
    tmp_path, monkeypatch
):
    from corpus.producer import catalog_intake as intake_mod

    root_v1 = tmp_path / "root-v1"
    part = _write_part(
        root_v1, "snap-one", "hits",
        {"filing_key": ["0000000123_2023"], "accession": ["a1"],
         "cik": ["0000000123"], "fiscal_year": [2023],
         "sentence_index": [0], "entry_id": ["swap"],
         "token_positions": [[3]], "slot_assignments": [["notional"]]},
        dag_specs.hit_relation_spec().schema,
    )
    manifest = publication_mod.build_manifest(
        "snap-one", "checkpoint", {"hits": [part]},
        schema_versions={"hits": "1.0.0"}, created_at="2026-01-01T00:00:00Z",
    )
    publication_mod.publish_snapshot(root_v1, manifest, None)
    api = FakeBucketApi()
    publish_mod.upload_dag_root(root_v1, "fictional/working", api=api)
    assert api.batches[-1] == [_catalog_name()]

    root_v2 = tmp_path / "root-v2"
    part2 = _write_part(
        root_v2, "snap-two", "hits",
        {"filing_key": ["0000000456_2022"], "accession": ["a2"],
         "cik": ["0000000456"], "fiscal_year": [2022],
         "sentence_index": [0], "entry_id": ["forward"],
         "token_positions": [[1]], "slot_assignments": [[]]},
        dag_specs.hit_relation_spec().schema,
    )
    publication_mod.publish_snapshot(
        root_v2,
        publication_mod.build_manifest(
            "snap-two", "checkpoint", {"hits": [part2]},
            schema_versions={"hits": "1.0.0"},
            created_at="2026-01-01T00:00:00Z",
        ),
        None,
    )
    api.fail_on_dest = _catalog_name()
    with pytest.raises(RuntimeError, match="interrupted"):
        publish_mod.upload_dag_root(root_v2, "fictional/working", api=api)

    def _download(bucket_id, files, **_kwargs):
        api.download_bucket_files(bucket_id, files)

    monkeypatch.setattr(
        "huggingface_hub.download_bucket_files", _download
    )
    cache = tmp_path / "reader-cache"
    intake = intake_mod.CatalogIntake(
        intake_mod.bucket_provider("fictional/working", prefix=""),
        cache,
    )
    assert intake.tip_snapshot_id() == "snap-one"


def _catalog_fixture_root(tmp_path, targets):
    """A fixture catalog DAG root over the given filing_targets
    rows (dicts of the target fields the intake reads), published
    as one snapshot through the package's own machinery, in the
    standing intake control's form."""
    from edgar_sec.domain.document.path_facts import (
        PLACEHOLDER_PRIMARY_FILENAMES,
    )
    from edgar_sec.domain.filing_catalog.document_names import (
        is_primary_exhibit_filename,
    )
    from edgar_sec.domain.filing_catalog.schemas import TARGET_SCHEMA
    from edgar_sec.infra.storage.dag.working.key_index import (
        build_index_parts,
    )

    from corpus.producer import catalog_intake as intake_mod

    root = tmp_path / "catalog-root"
    snapshot_id = "catalog-fixture-skips"
    count = len(targets)

    def materialized(target):
        """One target's materialized resolution columns, in the
        filing catalog pipeline's own form: a present primary
        document is its own path; a placeholder name's archive URL
        carries the accession-qualified name; a missing primary
        resolves to the bundle path with the bundle source."""
        primary = target["primary_document"]
        if primary:
            leaf = (
                target["accession"] + "-" + primary
                if primary in PLACEHOLDER_PRIMARY_FILENAMES
                else primary
            )
            return {
                "document_path": target.get(
                    "document_path", primary),
                "document_path_source": target.get(
                    "document_path_source", "primary_document"),
                "archive_url": target.get(
                    "archive_url",
                    f"https://example.invalid/"
                    f"{target['accession']}/{leaf}"),
                "primary_exhibit_like": target.get(
                    "primary_exhibit_like",
                    is_primary_exhibit_filename(primary)),
            }
        bundle = target["accession"] + ".txt"
        return {
            "document_path": target.get("document_path", bundle),
            "document_path_source": target.get(
                "document_path_source", "submission_bundle"),
            "archive_url": target.get(
                "archive_url",
                f"https://example.invalid/"
                f"{target['accession']}/{bundle}"),
            "primary_exhibit_like": target.get(
                "primary_exhibit_like", False),
        }

    resolved = [materialized(t) for t in targets]
    rows = {
        "occurrence_id": [f"occ-{i + 1}" for i in range(count)],
        "document_locator_key": [f"loc-{i + 1}" for i in range(count)],
        "source_cik": [t["source_cik"] for t in targets],
        "accession": [t["accession"] for t in targets],
        "form": [t["form"] for t in targets],
        "filing_date": [t["filing_date"] for t in targets],
        "report_date": [t["report_date"] for t in targets],
        "primary_document": [t["primary_document"] for t in targets],
        "document_path": [r["document_path"] for r in resolved],
        "archive_url": [r["archive_url"] for r in resolved],
        "document_path_source": [
            r["document_path_source"] for r in resolved
        ],
        "primary_exhibit_like": [
            r["primary_exhibit_like"] for r in resolved
        ],
        "reported_size": [100] * count,
    }
    for name in TARGET_SCHEMA.names:
        if name.startswith("is_"):
            rows[name] = (
                [False] * count if name.endswith("numeric")
                else [True] * count
            )
    assert set(rows) == set(TARGET_SCHEMA.names)
    part = _write_part(
        root, snapshot_id, "filing_targets", rows, TARGET_SCHEMA
    )
    spec = dag_specs.catalog_relation_specs()[0]
    staging = root / snapshot_id
    index_relations = build_index_parts(
        [(root / part["path"], part["path"])], spec, staging,
        path_prefix=f"{snapshot_id}/",
    )
    relations = {"filing_targets": [part], **index_relations}
    manifest = publication_mod.build_manifest(
        snapshot_id, "checkpoint", relations,
        schema_versions={"filing_targets": "1.2.0",
                         "company_profiles": "1.0.0"},
        created_at="2026-01-01T00:00:00Z",
    )
    publication_mod.publish_snapshot(root, manifest, None)
    publish_mod._checkpoint_catalog(root / _catalog_name())
    return intake_mod.CatalogIntake(
        _directory_provider(root), tmp_path / "cache"
    )


def _target(row, **overrides):
    target = {
        "source_cik": row["cik"],
        "accession": row["accession"],
        "form": row["form"],
        "filing_date": row["file_date"],
        "report_date": row["period_of_report"],
        "primary_document": row["primary_document"],
    }
    target.update(overrides)
    return target


@requires_package
def test_catalog_intake_collects_an_empty_primary_document_row_as_a_bundle_row(tmp_path):
    empty_accession = _accession("0000000999", "26", "000009")
    intake = _catalog_fixture_root(tmp_path, [
        _target(ROWS[0]),
        _target(ROWS[1], accession=empty_accession,
                primary_document=""),
        _target(ROWS[2]),
    ])
    rows = intake.all_rows()
    assert [r["accession"] for r in rows] == [
        ROWS[0]["accession"], empty_accession, ROWS[2]["accession"],
    ]
    assert intake.skipped == []
    bundle_row = rows[1]
    assert bundle_row["primary_document"] == ""
    assert bundle_row["document_path"] == empty_accession + ".txt"
    assert bundle_row["document_path_source"] == "submission_bundle"
    assert bundle_row["archive_url"].endswith(
        empty_accession + ".txt"
    )
    assert bundle_row["primary_exhibit_like"] is False


@requires_package
def test_catalog_intake_refuses_other_validation_failures(tmp_path):
    intake = _catalog_fixture_root(tmp_path, [
        _target(ROWS[0], form=""),
    ])
    with pytest.raises(ValueError, match="missing required fields"):
        intake.all_rows()
    assert intake.skipped == []

    intake = _catalog_fixture_root(tmp_path / "second", [
        _target(ROWS[0], form="", primary_document=""),
    ])
    with pytest.raises(ValueError, match="missing required fields"):
        intake.all_rows()
    assert intake.skipped == []


@requires_package
def test_catalog_intake_reads_rows_through_the_remote_root(tmp_path):
    from edgar_sec.domain.filing_catalog.schemas import TARGET_SCHEMA
    from edgar_sec.infra.storage.dag.working.key_index import (
        build_index_parts,
    )

    from corpus.producer import catalog_intake as intake_mod

    root = tmp_path / "catalog-root"
    snapshot_id = "catalog-fixture-1"
    rows = {
        "occurrence_id": ["occ-1", "occ-2"],
        "document_locator_key": ["loc-1", "loc-2"],
        "source_cik": ["0000000123", "0000000456"],
        "accession": [ROWS[0]["accession"], ROWS[1]["accession"]],
        "form": ["10-K", "10-K"],
        "filing_date": ["2024-03-01", "2023-02-15"],
        "report_date": ["2023-12-31", "2022-12-31"],
        "primary_document": ["filing.htm", "filing.htm"],
        "document_path": ["filing.htm", "filing.htm"],
        "archive_url": ["https://example.invalid/1", "https://example.invalid/2"],
        "document_path_source": ["primary_document", "primary_document"],
        "primary_exhibit_like": [False, False],
        "reported_size": [100, 200],
    }
    for name in TARGET_SCHEMA.names:
        if name.startswith("is_"):
            rows[name] = (
                [False, False] if name.endswith("numeric")
                else [True, True]
            )
    names = TARGET_SCHEMA.names
    assert set(rows) == set(names), set(names) ^ set(rows)
    part = _write_part(root, snapshot_id, "filing_targets", rows, TARGET_SCHEMA)
    spec = dag_specs.catalog_relation_specs()[0]
    staging = root / snapshot_id
    index_relations = build_index_parts(
        [(root / part["path"], part["path"])], spec, staging,
        path_prefix=f"{snapshot_id}/",
    )
    relations = {"filing_targets": [part], **index_relations}
    manifest = publication_mod.build_manifest(
        snapshot_id, "checkpoint", relations,
        schema_versions={"filing_targets": "1.2.0",
                         "company_profiles": "1.0.0"},
        created_at="2026-01-01T00:00:00Z",
    )
    publication_mod.publish_snapshot(root, manifest, None)
    publish_mod._checkpoint_catalog(root / _catalog_name())

    intake = intake_mod.CatalogIntake(
        _directory_provider(root), tmp_path / "cache"
    )
    assert intake.tip_snapshot_id() == snapshot_id
    picked = intake.rows_for_accessions([ROWS[1]["accession"]])
    assert len(picked) == 1
    assert picked[0]["cik"] == "0000000456"
    assert picked[0]["file_date"] == "2023-02-15"
    assert picked[0]["period_of_report"] == "2022-12-31"
    assert catalog_mod.validate_row(picked[0]) == picked[0]
    all_rows = intake.all_rows()
    assert [r["accession"] for r in all_rows] == [
        ROWS[0]["accession"], ROWS[1]["accession"],
    ]
    assert (tmp_path / "cache" / _catalog_name()).is_file()


class _FakeBrokerClient:
    """A stand-in broker client in the SecBrokerClient.fetch form:
    each URL maps to its fetch result dict; requested URLs record
    in order."""

    def __init__(self, results):
        self.results = results
        self.requested = []

    def fetch(self, url, force_refresh=False):
        self.requested.append(url)
        return self.results[url]


def _ok(payload):
    return {"status": "ok", "error": None, "payload": payload,
            "cache_source": "network"}


def _bundle_bytes(documents):
    """One fictional complete-submission bundle: (type, filename,
    body) documents in SGML form."""
    parts = []
    for index, (doc_type, filename, body) in enumerate(documents, 1):
        parts.append(
            f"<DOCUMENT>\n<TYPE>{doc_type}\n<SEQUENCE>{index}\n"
            f"<FILENAME>{filename}\n<TEXT>{body}</TEXT>\n</DOCUMENT>"
        )
    return ("\n".join(parts) + "\n").encode()


def _resolved_row(**fields):
    """One catalog row in its resolved shape, derived through the
    catalog module from the column-less form."""
    row = {
        "accession": ROWS[0]["accession"], "cik": ROWS[0]["cik"],
        "form": "10-K", "file_date": "2024-03-01",
        "period_of_report": "2023-12-31",
        "primary_document": "filing.htm",
    }
    row.update(fields)
    return catalog_mod.validate_row(row)


@requires_package
def test_broker_fetcher_user_agent_passes_the_package_validation():
    """The fetcher's standing user agent passes the published
    package's own client validation: BrokerFetcher.start constructs
    SecHttpClient with the module constant, the fetcher-start leg
    that died live when the constant stood in a form the package
    refuses."""
    from edgar_sec.infra.sec_http.client import SecHttpClient

    client = SecHttpClient(user_agent=build_mod.USER_AGENT)
    assert client.headers["User-Agent"] == build_mod.USER_AGENT


def test_broker_fetcher_acquires_a_direct_primary():
    row = _resolved_row()
    client = _FakeBrokerClient({row["archive_url"]: _ok(b"body")})
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    assert fetcher.fetch(row) == [("primary", "filing.htm", b"body")]
    assert client.requested == [row["archive_url"]]


def test_broker_fetcher_acquires_a_materialized_stub_under_its_qualified_name():
    qualified = ROWS[0]["accession"] + "-0001.htm"
    row = _resolved_row(primary_document="0001.htm")
    row["archive_url"] = (
        "https://example.invalid/" + ROWS[0]["accession"] + "/"
        + qualified
    )
    row.pop("archive_url_constructed")
    client = _FakeBrokerClient({row["archive_url"]: _ok(b"stub body")})
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    assert fetcher.fetch(row) == [("primary", qualified, b"stub body")]


def test_broker_fetcher_lands_a_constructed_stub_placeholder_unresolved():
    row = _resolved_row(primary_document="0001.htm")
    assert row["archive_url_constructed"] is True
    client = _FakeBrokerClient({})
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    with pytest.raises(build_mod.FetchFailure) as caught:
        fetcher.fetch(row)
    assert caught.value.failure_class == "placeholder-unresolved"
    assert client.requested == []


def test_broker_fetcher_selects_the_bundle_member_by_type():
    row = _resolved_row(primary_document="")
    bundle = _bundle_bytes([
        ("EX-101", "exhibit.htm", "exhibit body"),
        ("10-K", "main.htm", "primary body"),
    ])
    client = _FakeBrokerClient({row["archive_url"]: _ok(bundle)})
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    assert fetcher.fetch(row) == [
        ("primary", "main.htm", b"primary body")
    ]


def test_broker_fetcher_bundle_with_two_matches_is_ambiguous():
    row = _resolved_row(primary_document="")
    bundle = _bundle_bytes([
        ("10-K", "one.htm", "one"),
        ("10-K", "two.htm", "two"),
    ])
    client = _FakeBrokerClient({row["archive_url"]: _ok(bundle)})
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    with pytest.raises(build_mod.FetchFailure) as caught:
        fetcher.fetch(row)
    assert caught.value.failure_class == "ambiguous"


def test_broker_fetcher_bundle_with_no_match_is_required_missing():
    row = _resolved_row(primary_document="")
    bundle = _bundle_bytes([("EX-101", "exhibit.htm", "exhibit body")])
    client = _FakeBrokerClient({row["archive_url"]: _ok(bundle)})
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    with pytest.raises(build_mod.FetchFailure) as caught:
        fetcher.fetch(row)
    assert caught.value.failure_class == "required-missing"


def test_broker_fetcher_http_failure_is_a_per_row_class():
    row = _resolved_row()
    client = _FakeBrokerClient({
        row["archive_url"]: {
            "status": "failed", "error": "not found",
            "error_code": "http_not_found", "status_code": 404,
            "payload": None,
        },
    })
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    with pytest.raises(build_mod.FetchFailure) as caught:
        fetcher.fetch(row)
    assert caught.value.failure_class == "http"


def test_broker_fetcher_transport_failure_propagates():
    row = _resolved_row()
    client = _FakeBrokerClient({
        row["archive_url"]: {
            "status": "failed", "error": "connection reset",
            "error_code": "transport_error", "status_code": None,
            "payload": None,
        },
    })
    fetcher = build_mod.BrokerFetcher(broker_client=client)
    with pytest.raises(RuntimeError, match="transport failure"):
        fetcher.fetch(row)


class _ClassFailingFetcher:
    """A fetcher double: rows named in failures raise that
    exception; every other row reads from the fixture tree."""

    def __init__(self, src, failures=None):
        self.inner = build_mod.LocalFetcher(src)
        self.failures = failures or {}
        self.fetched = []

    def fetch(self, row):
        self.fetched.append(row["accession"])
        if row["accession"] in self.failures:
            raise self.failures[row["accession"]]
        return self.inner.fetch(row)


def _read_records(out):
    import json as json_mod

    records = []
    for part in sorted((out / "parts").glob("*.jsonl")):
        for line in part.read_text().splitlines():
            if line.strip():
                records.append(json_mod.loads(line))
    return records


def test_build_records_a_per_row_fetch_failure_in_its_own_class(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    fetcher = _ClassFailingFetcher(src, {
        ROWS[1]["accession"]: build_mod.FetchFailure(
            "http", "broker http_not_found, status 404"),
    })
    manifest = build_mod.build_corpus(
        ROWS, fetcher, out, cleaner=_double_clean,
        skipped=["0000000000-00-000000"],
    )
    assert manifest["total_rows"] == 2
    assert manifest["fetch_failures"] == {
        "count": 1,
        "entries": [{
            "accession": ROWS[1]["accession"],
            "class": "http",
            "reason": "broker http_not_found, status 404",
        }],
    }
    # The completeness equation closes over the three records.
    assert (
        manifest["total_rows"] + manifest["fetch_failures"]["count"]
        + manifest["skipped_rows"]["count"]
    ) == len(ROWS) + 1


def test_build_resume_never_refetches_a_recorded_failure(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    fetcher = _ClassFailingFetcher(src, {
        ROWS[1]["accession"]: build_mod.FetchFailure(
            "ambiguous", "two form matches"),
    })
    build_mod.build_corpus(ROWS, fetcher, out, cleaner=_double_clean)
    fetcher.fetched.clear()
    resumed = build_mod.build_corpus(
        ROWS, fetcher, out, cleaner=_double_clean)
    assert fetcher.fetched == []
    assert resumed["fetch_failures"]["count"] == 1
    assert resumed["total_rows"] == 2


def test_build_covered_rows_close_the_three_class_account(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    fetcher = _ClassFailingFetcher(src, {
        ROWS[1]["accession"]: build_mod.FetchFailure(
            "http", "broker http_not_found, status 404"),
    })
    # A planted overlap: each row stands twice in the build's
    # input, so the second copy of the built row and the second
    # copy of the failed row are covered when reached.
    rows = [ROWS[0], ROWS[1], dict(ROWS[0]), dict(ROWS[1])]
    manifest = build_mod.build_corpus(
        rows, fetcher, out, cleaner=_double_clean)
    assert manifest["total_rows"] == 1
    assert manifest["fetch_failures"]["count"] == 1
    assert manifest["covered_rows"] == {
        "count": 2,
        "accessions": [ROWS[0]["accession"], ROWS[1]["accession"]],
    }
    # The build's account closes in three classes.
    assert (
        manifest["total_rows"] + manifest["fetch_failures"]["count"]
        + manifest["covered_rows"]["count"]
    ) == len(rows)
    # A resumed build over the same input fetches nothing and
    # states every row as its own covered record.
    fetcher.fetched.clear()
    resumed = build_mod.build_corpus(
        rows, fetcher, out, cleaner=_double_clean)
    assert fetcher.fetched == []
    assert resumed["covered_rows"]["count"] == len(rows)
    assert resumed["total_rows"] == 1
    assert resumed["fetch_failures"]["count"] == 1


def test_pooled_build_matches_the_serial_build(tmp_path):
    src = _fixture_tree(tmp_path)
    rows = [ROWS[0], ROWS[1], dict(ROWS[0]), ROWS[2], dict(ROWS[1])]
    serial_dir = tmp_path / "serial"
    pooled_dir = tmp_path / "pooled"
    serial = cache_mod.build_local(
        rows, build_mod.LocalFetcher(src), serial_dir,
        cleaner=_double_clean)
    pooled = cache_mod.build_local(
        rows, build_mod.LocalFetcher(src), pooled_dir,
        cleaner=_double_clean, workers=4, fetcher_kind="local",
        fetcher_src=str(src))
    # The pooled manifest is the serial build's, entire: parts,
    # totals, failures, and the covered record.
    assert pooled == serial
    for part in serial["parts"]:
        assert (
            (pooled_dir / part["path"]).read_bytes()
            == (serial_dir / part["path"]).read_bytes()
        )
    # The account closes in three classes: the planted duplicates
    # are covered at plan time and no accession is built twice.
    assert serial["total_rows"] == 3
    assert serial["fetch_failures"]["count"] == 0
    assert serial["covered_rows"]["count"] == 2
    assert (
        serial["total_rows"] + serial["fetch_failures"]["count"]
        + serial["covered_rows"]["count"]
    ) == len(rows)


@requires_package
def test_pooled_build_folds_fetch_failures_in_catalog_order(tmp_path):
    from edgar_sec.domain.document.path_facts import (
        PLACEHOLDER_PRIMARY_FILENAMES,
    )

    placeholder = sorted(PLACEHOLDER_PRIMARY_FILENAMES)[0]
    stub = {
        "cik": "0000000123", "form": "10-K",
        "file_date": "2024-03-01", "period_of_report": "2023-12-31",
        "primary_document": placeholder, "archive_url": "",
        "archive_url_constructed": True,
        "document_path_source": "document_path",
        "document_path": placeholder,
    }
    rows = [
        dict(stub, accession=_accession("0000000123", "24", "000011")),
        dict(stub, accession=_accession("0000000456", "23", "000012")),
        dict(stub, accession=_accession("0000000123", "24", "000011")),
    ]
    spec = {
        "fetcher": "archives", "src": "", "sink": "directory",
        "bucket": None, "token": None,
    }
    serial_dir = tmp_path / "serial"
    pooled_dir = tmp_path / "pooled"
    spec["sink_root"] = str(pooled_dir / "raw")
    serial = build_mod.build_corpus(
        rows, build_mod.BrokerFetcher(), serial_dir,
        cleaner=_double_clean)
    pooled = build_mod.build_corpus(
        rows, build_mod.BrokerFetcher(), pooled_dir,
        cleaner=_double_clean, workers=3, pool_spec=spec)
    # The stub rows fail placeholder-unresolved before any
    # transport, in the workers as in the serial form: the
    # failure entries and the covered record are identical.
    assert pooled == serial
    assert serial["total_rows"] == 0
    assert serial["fetch_failures"]["count"] == 2
    assert serial["covered_rows"]["count"] == 1
    assert (
        serial["total_rows"] + serial["fetch_failures"]["count"]
        + serial["covered_rows"]["count"]
    ) == len(rows)


def test_build_retry_failed_refetches_and_clears_the_entry(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    fetcher = _ClassFailingFetcher(src, {
        ROWS[1]["accession"]: build_mod.FetchFailure(
            "http", "broker http_error, status 500"),
    })
    build_mod.build_corpus(ROWS, fetcher, out, cleaner=_double_clean)
    fetcher.failures.clear()
    fetcher.fetched.clear()
    retried = build_mod.build_corpus(
        ROWS, fetcher, out, cleaner=_double_clean, retry_failed=True)
    assert fetcher.fetched == [ROWS[1]["accession"]]
    assert retried["fetch_failures"] == {"count": 0, "entries": []}
    assert retried["total_rows"] == 3


def test_build_transport_failure_aborts_and_writes_no_manifest(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    fetcher = _ClassFailingFetcher(src, {
        ROWS[0]["accession"]: RuntimeError("transport failure"),
    })
    with pytest.raises(RuntimeError, match="transport failure"):
        build_mod.build_corpus(ROWS, fetcher, out, cleaner=_double_clean)
    assert not (out / "catalog.json").exists()


def test_record_carries_the_primary_resolution_state(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    build_mod.build_corpus(
        [catalog_mod.validate_row(ROWS[0])],
        build_mod.LocalFetcher(src), out,
        cleaner=_double_clean,
    )
    (record,) = _read_records(out)
    (entry,) = [d for d in record["documents"] if d["role"] == "primary"]
    assert entry["name"] == "filing.htm"
    assert entry["catalogued_name"] == "filing.htm"
    assert entry["path_source"] == "primary_document"

    bundle_row = _resolved_row(primary_document="")
    bundle_out = tmp_path / "bundle-corpus"

    class _BundleFetcher:
        def fetch(self, row):
            return [("primary", "main.htm", BODY.encode())]

    build_mod.build_corpus(
        [bundle_row], _BundleFetcher(), bundle_out,
        cleaner=_double_clean,
    )
    (record,) = _read_records(bundle_out)
    (entry,) = record["documents"]
    assert entry["name"] == "main.htm"
    assert entry["catalogued_name"] == ""
    assert entry["path_source"] == "submission_bundle"


def test_bundle_row_builds_with_the_selected_sub_document(tmp_path):
    row = _resolved_row(primary_document="")
    bundle = _bundle_bytes([
        ("EX-101", "exhibit.htm", "exhibit body"),
        ("10-K", "main.htm", "primary body"),
    ])
    client = _FakeBrokerClient({row["archive_url"]: _ok(bundle)})
    out = tmp_path / "corpus"
    manifest = build_mod.build_corpus(
        [row], build_mod.BrokerFetcher(broker_client=client), out,
        cleaner=_double_clean,
    )
    assert manifest["total_rows"] == 1
    (record,) = _read_records(out)
    (entry,) = record["documents"]
    assert entry["name"] == "main.htm"
    assert entry["path_source"] == "submission_bundle"
    assert entry["catalogued_name"] == ""
    text = " ".join(s for group in record["sentences"] for s in group)
    assert "primary" in text
    assert "exhibit" not in text


def test_stub_row_builds_under_its_qualified_name(tmp_path):
    qualified = ROWS[0]["accession"] + "-0001.htm"
    row = _resolved_row(primary_document="0001.htm")
    row["archive_url"] = (
        "https://example.invalid/" + ROWS[0]["accession"] + "/"
        + qualified
    )
    row.pop("archive_url_constructed")
    client = _FakeBrokerClient({row["archive_url"]: _ok(b"stub body")})
    out = tmp_path / "corpus"
    manifest = build_mod.build_corpus(
        [row], build_mod.BrokerFetcher(broker_client=client), out,
        cleaner=_double_clean,
    )
    assert manifest["total_rows"] == 1
    (record,) = _read_records(out)
    (entry,) = record["documents"]
    assert entry["name"] == qualified
    assert entry["catalogued_name"] == "0001.htm"
    assert entry["path_source"] == "primary_document"


def test_exhibit_like_classification_lands_on_the_catalog_row_and_builds(
    tmp_path,
):
    row = _resolved_row(primary_document="ex-101.htm")
    assert row["primary_exhibit_like"] is True
    src = tmp_path / "src"
    folder = src / row["accession"]
    folder.mkdir(parents=True)
    (folder / "ex-101.htm").write_text(BODY)
    out = tmp_path / "corpus"
    manifest = build_mod.build_corpus(
        [row], build_mod.LocalFetcher(src), out, cleaner=_double_clean,
    )
    assert manifest["total_rows"] == 1
    (record,) = _read_records(out)
    (entry,) = [d for d in record["documents"] if d["role"] == "primary"]
    assert entry["name"] == "ex-101.htm"


def test_bundle_ambiguous_and_required_missing_are_distinct_build_failures(
    tmp_path,
):
    row = _resolved_row(primary_document="")
    cases = [
        ([("10-K", "one.htm", "one"), ("10-K", "two.htm", "two")],
         "ambiguous"),
        ([("EX-101", "exhibit.htm", "exhibit body")],
         "required-missing"),
    ]
    for index, (documents, failure_class) in enumerate(cases):
        client = _FakeBrokerClient({
            row["archive_url"]: _ok(_bundle_bytes(documents)),
        })
        out = tmp_path / f"corpus-{index}"
        manifest = build_mod.build_corpus(
            [row], build_mod.BrokerFetcher(broker_client=client), out,
            cleaner=_double_clean,
        )
        assert manifest["total_rows"] == 0
        assert manifest["fetch_failures"]["count"] == 1
        (entry,) = manifest["fetch_failures"]["entries"]
        assert entry["class"] == failure_class
        assert entry["accession"] == row["accession"]


def test_placeholder_unresolved_row_is_recorded_not_fetched(tmp_path):
    row = _resolved_row(primary_document="0001.htm")
    assert row["archive_url_constructed"] is True
    client = _FakeBrokerClient({})
    out = tmp_path / "corpus"
    manifest = build_mod.build_corpus(
        [row], build_mod.BrokerFetcher(broker_client=client), out,
        cleaner=_double_clean,
    )
    assert manifest["total_rows"] == 0
    (entry,) = manifest["fetch_failures"]["entries"]
    assert entry["class"] == "placeholder-unresolved"
    assert client.requested == []
