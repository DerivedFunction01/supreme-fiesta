"""Fixture controls for Gap G-4: coverage relation, engine ingest,
and the index-certified basis write on silent cells."""

from __future__ import annotations

import pathlib
import tempfile

from classifier.querytree import cells as cells_mod
from classifier.querytree import db
from classifier.querytree import dbingest
from classifier.querytree import dbread
from corpus.consumer import lists as lists_mod
from corpus.consumer import match as match_mod
from corpus.producer import dag_specs


def _fresh_store(td):
    store = pathlib.Path(td) / "store"
    db.build_fresh(store)
    return store


def _silent_face():
    return {
        "claimed": 0, "gold_positive": 0, "tp": 0,
        "precision": 0.0, "recall": 0.0,
        "fp_by_label": {}, "partitions": {},
    }


def _claiming_face():
    return {
        "claimed": 2, "gold_positive": 2, "tp": 2,
        "precision": 1.0, "recall": 1.0,
        "fp_by_label": {}, "partitions": {},
    }


def test_silent_cell_over_fully_read_doc_is_index_certified():
    with tempfile.TemporaryDirectory() as td:
        store = _fresh_store(td)
        dbingest.ingest_coverage_rows(store, [{
            "filing_key": "0000000100_2023",
            "fully_read": True,
            "sentence_count": 12,
        }])
        written = cells_mod.append_cell_records(
            store, {"ir|offsetting_asu": _silent_face()},
            tick=1, new_deltas={}, doc="0000000100_2023",
        )
        assert len(written) == 1
        assert written[0]["basis"] == "index-certified"
        latest = dbread.latest_cells(store)["ir|offsetting_asu"]
        assert latest["basis"] == "index-certified"


def test_silent_cell_incomplete_or_uncertified_has_no_basis():
    with tempfile.TemporaryDirectory() as td:
        store = _fresh_store(td)
        dbingest.ingest_coverage_rows(store, [{
            "filing_key": "0000000200_2023",
            "fully_read": False,
            "sentence_count": 4,
        }])
        incomplete = cells_mod.append_cell_records(
            store, {"fx|offsetting_asu": _silent_face()},
            tick=1, new_deltas={}, doc="0000000200_2023",
        )
        assert "basis" not in incomplete[0]
        assert dbread.is_doc_fully_read(store, "0000000200_2023") is False

        uncertified = cells_mod.append_cell_records(
            store, {"eq|offsetting_asu": _silent_face()},
            tick=2, new_deltas={}, doc="0000000999_2023",
        )
        assert "basis" not in uncertified[0]
        assert dbread.doc_coverage(store, "0000000999_2023") is None
        assert dbread.is_doc_fully_read(store, "0000000999_2023") is False


def test_claiming_cell_basis_is_unchanged():
    with tempfile.TemporaryDirectory() as td:
        store = _fresh_store(td)
        dbingest.ingest_coverage_rows(store, [{
            "filing_key": "0000000300_2023",
            "fully_read": True,
            "sentence_count": 8,
        }])
        written = cells_mod.append_cell_records(
            store, {"ir|offsetting_asu": _claiming_face()},
            tick=1, new_deltas={}, doc="0000000300_2023",
        )
        assert len(written) == 1
        assert "basis" not in written[0]
        assert written[0]["face"] == _claiming_face()


def _accession(cik, year, seq):
    return cik + "-" + year + "-" + seq


def test_zero_hit_scanned_doc_appears_in_coverage_relation():
    list_set = lists_mod.load_list_set()
    records = [{
        "filing_key": "0000000400_2023",
        "accession": _accession("0000000400", "24", "000001"),
        "cik": "0000000400",
        "fiscal_year": 2023,
        "sentences": [
            ["the", "company", "sells", "wooden", "chairs"],
            ["revenues", "rose", "slightly", "this", "period"],
        ],
    }]
    hits, coverage = match_mod.match_records_with_coverage(records, list_set)
    assert hits == []
    assert coverage == [{
        "filing_key": "0000000400_2023",
        "accession": _accession("0000000400", "24", "000001"),
        "cik": "0000000400",
        "fiscal_year": 2023,
        "fully_read": True,
        "sentence_count": 2,
    }]
    spec = dag_specs.coverage_relation_spec()
    assert spec.name == "coverage"
    assert spec.primary_key == ("filing_key",)
    assert spec.index_keys == ("filing_key",)


def test_unscanned_doc_absent_from_coverage_relation():
    list_set = lists_mod.load_list_set()
    scanned = [{
        "filing_key": "0000000500_2023",
        "accession": _accession("0000000500", "24", "000001"),
        "cik": "0000000500",
        "fiscal_year": 2023,
        "sentences": [["plain", "ordinary", "sentence"]],
    }]
    _hits, coverage = match_mod.match_records_with_coverage(scanned, list_set)
    keys = {row["filing_key"] for row in coverage}
    assert "0000000500_2023" in keys
    assert "0000000600_2023" not in keys

    with tempfile.TemporaryDirectory() as td:
        store = _fresh_store(td)
        dbingest.ingest_coverage_rows(store, coverage)
        assert dbread.is_doc_fully_read(store, "0000000500_2023") is True
        assert dbread.doc_coverage(store, "0000000600_2023") is None


def test_ingest_hit_store_and_pre_cure_root_coverage_fallback():
    from corpus.consumer import store as consumer_store

    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        pre_root = root / "pre_hitcache"
        consumer_store.publish_hit_store(
            pre_root, [], "corpus-pre", "lists-pre",
            expected_parent_id=None,
            created_at="2026-01-01T00:00:00Z",
        )
        assert consumer_store.read_local_coverage(
            pre_root, "corpus-pre", "lists-pre", root / "cache-pre"
        ) == []
        pre_store = _fresh_store(root / "pre")
        rec = dbingest.ingest_hit_store(
            pre_store, pre_root, "corpus-pre", "lists-pre",
            root / "cache-pre-2",
        )
        assert rec["coverage_rows"] == 0
        assert dbread.doc_coverage(pre_store, "0000000700_2023") is None

        cov_root = root / "cov_hitcache"
        cov_rows = [{
            "filing_key": "0000000700_2023",
            "accession": _accession("0000000700", "24", "000001"),
            "cik": "0000000700",
            "fiscal_year": 2023,
            "fully_read": True,
            "sentence_count": 5,
        }]
        consumer_store.publish_hit_store(
            cov_root, [], "corpus-cov", "lists-cov",
            expected_parent_id=None,
            created_at="2026-01-01T00:00:00Z",
            coverage_rows=cov_rows,
        )
        cov_store = _fresh_store(root / "cov")
        rec2 = dbingest.ingest_hit_store(
            cov_store, cov_root, "corpus-cov", "lists-cov",
            root / "cache-cov",
        )
        assert rec2["coverage_rows"] == 1
        assert dbread.doc_coverage(cov_store, "0000000700_2023") == {
            "filing_key": "0000000700_2023",
            "fully_read": True,
            "sentence_count": 5,
        }

