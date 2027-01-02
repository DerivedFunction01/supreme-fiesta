"""Fixture controls for the producer completion: the local build
and publish forms, resume, the DAG declarations, and the
publication discipline. Fictional throughout."""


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


from corpus.tests.producer_fixture_support import (
    BODY, FakeHub, ROWS, _bucket_provider, _catalog_name,
    _CountingFetcher, _double_clean, _fixture_tree,
    requires_package,
)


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


def test_local_build_and_publish_produce_the_identical_manifest(
    tmp_path, monkeypatch
):
    src = _fixture_tree(tmp_path)
    local_dir = tmp_path / "local"
    local_manifest = cache_mod.build_local(
        ROWS, build_mod.LocalFetcher(src), local_dir, cleaner=_double_clean,
    )
    hub = FakeHub()
    hub.install(monkeypatch)
    published = publish_mod.publish_dir(
        local_dir, bucket="fictional/working",
        provider=_bucket_provider(),
    )
    assert published == local_manifest
    for part in local_manifest["parts"]:
        assert hub.store[part["path"]] == (local_dir / part["path"]).read_bytes()
    assert hub.store["raw/" + ROWS[0]["accession"] + "/filing.htm"] == BODY.encode()
    assert (local_dir / "raw" / ROWS[0]["accession"] / "filing.htm").read_bytes() == BODY.encode()
    assert hub.batches[-1] == ["catalog.json"]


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
        "parts/part-0000.parquet", "parts/part-0001.parquet",
        "parts/part-0002.parquet",
    ]
    for path, data in standing.items():
        assert (out / path).read_bytes() == data
    records = list(read_mod.Corpus(out).records())
    assert [r["accession"] for r in records] == [r["accession"] for r in ROWS]
    assert build_mod.corpus_identity(resumed) != build_mod.corpus_identity(first)


def test_resumed_publish_uploads_only_uncovered_parts(
    tmp_path, monkeypatch
):
    src = _fixture_tree(tmp_path)
    hub = FakeHub()
    hub.install(monkeypatch)
    cache_dir = tmp_path / "cached"
    first = cache_mod.build_local(
        ROWS[:1], build_mod.LocalFetcher(src), cache_dir,
        cleaner=_double_clean,
    )
    publish_mod.publish_dir(
        cache_dir, bucket="fictional/working",
        provider=_bucket_provider(),
    )
    hub.batches.clear()
    manifest = cache_mod.build_local(
        ROWS[:2], build_mod.LocalFetcher(src), cache_dir,
        cleaner=_double_clean,
    )
    publish_mod.publish_dir(
        cache_dir, bucket="fictional/working",
        provider=_bucket_provider(), previous_manifest=first,
    )
    uploaded = [dest for batch in hub.batches for dest in batch]
    assert "parts/part-0000.parquet" not in uploaded
    assert "parts/part-0001.parquet" in uploaded
    assert uploaded[-1] == "catalog.json"
    assert manifest["total_rows"] == 2


def test_interrupted_corpus_publish_leaves_the_previous_identity(
    tmp_path, monkeypatch
):
    from edgar_sec.infra.storage.remote.provider import (
        RemoteUploadError,
    )

    src = _fixture_tree(tmp_path)
    hub = FakeHub()
    hub.install(monkeypatch)
    cache_dir = tmp_path / "cached"
    first = cache_mod.build_local(
        ROWS[:1], build_mod.LocalFetcher(src), cache_dir,
        cleaner=_double_clean,
    )
    publish_mod.publish_dir(
        cache_dir, bucket="fictional/working",
        provider=_bucket_provider(),
    )
    hub.fail_on_dest = "catalog.json"
    cache_mod.build_local(
        ROWS[:2], build_mod.LocalFetcher(src), cache_dir,
        cleaner=_double_clean,
    )
    with pytest.raises(RemoteUploadError, match="interrupted"):
        publish_mod.publish_dir(
            cache_dir, bucket="fictional/working",
            provider=_bucket_provider(), previous_manifest=first,
        )
    mirror = tmp_path / "mirror"
    corpus = read_mod.open_bucket(
        bucket="fictional/working", local_dir=mirror,
        provider=_bucket_provider(),
    )
    assert corpus.manifest == first
    records = list(corpus.records())
    assert [r["accession"] for r in records] == [ROWS[0]["accession"]]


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
    corpus = {
        p["prefix"] for p in paths
        if p["bucket"] == population_mod.CORPUS_BUCKET
    }
    assert corpus == {"raw/", "corpus/", "hitcache/"}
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


def test_interrupted_dag_upload_leaves_readers_on_the_previous_tip(
    tmp_path, monkeypatch
):
    from edgar_sec.infra.storage.dag.working.publication import (
        read_pointer,
    )
    from edgar_sec.infra.storage.remote.provider import (
        RemoteUploadError,
    )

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
    hub = FakeHub()
    hub.install(monkeypatch)
    publish_mod.upload_dag_root(
        root_v1, "fictional/working", provider=_bucket_provider()
    )
    assert hub.batches[-1] == [_catalog_name()]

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
    hub.fail_on_dest = _catalog_name()
    with pytest.raises(RemoteUploadError, match="interrupted"):
        publish_mod.upload_dag_root(
            root_v2, "fictional/working", provider=_bucket_provider()
        )

    mirror = tmp_path / "reader-mirror"
    for dest, data in hub.store.items():
        target = mirror / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    assert read_pointer(mirror)["snapshot_id"] == "snap-one"
