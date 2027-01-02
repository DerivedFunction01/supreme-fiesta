"""Fixture controls for the producer worker's memory-release discipline:
outcome schema contract, spike-then-small worker continuity, and the
package's reclaim/recycling cadence. Fictional throughout."""

from __future__ import annotations

import hashlib

import pytest

from corpus.producer import build as build_mod
from corpus.tests.producer_fixture_support import (
    BODY,
    ROWS,
    _accession,
    _double_clean,
    _fixture_tree,
)

_RECORD_KEYS = {
    "filing_key",
    "cik",
    "accession",
    "form",
    "file_date",
    "period_of_report",
    "fiscal_year",
    "documents",
    "sentences",
    "token_count",
}

_DOCUMENT_KEYS = {
    "role",
    "name",
    "sha256",
    "path_source",
    "catalogued_name",
}

_FORBIDDEN_PAYLOAD_KEYS = {"raw", "payload", "html", "text", "body", "bytes"}


def test_outcome_record_matches_contract_keys_without_payload(tmp_path):
    """(a) An outcome record carries the specimen's key set and five
    accounting fields per document, with no payload field anywhere."""
    src = _fixture_tree(tmp_path)
    row = dict(ROWS[0], document_path_source="primary_document")
    spec = {
        "fetcher": "local",
        "src": str(src),
        "sink": "directory",
        "sink_root": str(tmp_path / "raw"),
        "bucket": None,
        "token": None,
    }
    build_mod._pool_init(spec, _double_clean)
    outcome = build_mod._pool_work(row)
    assert isinstance(outcome, tuple) and len(outcome) == 2
    assert outcome[0] == "record"
    record = outcome[1]
    assert set(record.keys()) == _RECORD_KEYS
    assert not (set(record.keys()) & _FORBIDDEN_PAYLOAD_KEYS)
    assert len(record["documents"]) == 2
    for entry in record["documents"]:
        assert set(entry.keys()) == _DOCUMENT_KEYS
        assert not (set(entry.keys()) & _FORBIDDEN_PAYLOAD_KEYS)
    expected_primary_sha = hashlib.sha256(BODY.encode()).hexdigest()
    primary = next(d for d in record["documents"] if d["role"] == "primary")
    assert primary["sha256"] == expected_primary_sha


def test_spike_then_small_through_worker_leaves_small_record_correct(
    tmp_path,
):
    """(b) A large document row followed by a small row through one
    worker leaves the second row's record complete and correct."""
    src = tmp_path / "src"
    large_row = {
        "accession": _accession("0000000901", "24", "000001"),
        "cik": "0000000901",
        "form": "10-K",
        "file_date": "2024-03-01",
        "period_of_report": "2023-12-31",
        "primary_document": "large.htm",
        "document_path_source": "primary_document",
    }
    small_row = {
        "accession": _accession("0000000902", "24", "000002"),
        "cik": "0000000902",
        "form": "10-Q",
        "file_date": "2024-05-01",
        "period_of_report": "2024-03-31",
        "primary_document": "small.htm",
        "document_path_source": "primary_document",
    }
    large_body = (
        "<html><body><p>"
        + ("The borrower entered into a credit agreement. " * 20000)
        + "</p></body></html>"
    )
    small_body = (
        "<html><body><p>Short filing with a swap contract.</p></body></html>"
    )
    (src / large_row["accession"]).mkdir(parents=True)
    (src / large_row["accession"] / "large.htm").write_text(large_body)
    (src / small_row["accession"]).mkdir(parents=True)
    (src / small_row["accession"] / "small.htm").write_text(small_body)

    spec = {
        "fetcher": "local",
        "src": str(src),
        "sink": "directory",
        "sink_root": str(tmp_path / "raw"),
        "bucket": None,
        "token": None,
    }
    build_mod._pool_init(spec, _double_clean)
    first = build_mod._pool_work(large_row)
    second = build_mod._pool_work(small_row)

    assert first[0] == "record"
    assert second[0] == "record"
    large_rec = first[1]
    small_rec = second[1]
    assert set(large_rec.keys()) == _RECORD_KEYS
    assert set(small_rec.keys()) == _RECORD_KEYS
    assert small_rec["accession"] == small_row["accession"]
    assert small_rec["cik"] == small_row["cik"]
    assert small_rec["form"] == "10-Q"
    assert small_rec["documents"] == [{
        "role": "primary",
        "name": "small.htm",
        "sha256": hashlib.sha256(small_body.encode()).hexdigest(),
        "path_source": "primary_document",
        "catalogued_name": "small.htm",
    }]
    assert small_rec["sentences"] == [
        ["short", "filing", "with", "a", "swap", "contract"]
    ]
    assert small_rec["token_count"] == 6


def test_pool_cadence_matches_package_and_reclaims_on_interval(
    tmp_path, monkeypatch
):
    """The worker's reclaim and recycling cadence equals the package's
    RECLAIM_INTERVAL (64), and _pool_work calls reclaim at that cadence."""
    from edgar_sec.pipelines.document_inventory.worker import (
        RECLAIM_INTERVAL,
    )

    assert build_mod._reclaim_interval() == RECLAIM_INTERVAL == 64

    src = _fixture_tree(tmp_path)
    row = dict(ROWS[0], document_path_source="primary_document")
    calls = []
    monkeypatch.setattr(build_mod, "_reclaim", lambda: calls.append(1))
    spec = {
        "fetcher": "local",
        "src": str(src),
        "sink": "directory",
        "sink_root": str(tmp_path / "raw"),
        "bucket": None,
        "token": None,
    }
    build_mod._pool_init(spec, _double_clean)
    for _ in range(RECLAIM_INTERVAL - 1):
        assert build_mod._pool_work(row)[0] == "record"
    assert len(calls) == 0
    assert build_mod._pool_work(row)[0] == "record"
    assert len(calls) == 1
    assert build_mod._POOL_STATE["processed"] == RECLAIM_INTERVAL
