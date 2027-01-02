"""Fixture controls for the producer's fetch and build accounting:
the broker fetcher's classes and the build's three-class account.
Fictional throughout."""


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
    BODY, ROWS, _accession, _double_clean, _fixture_tree,
    requires_package,
)


class _FakeBrokerClient:
    """A stand-in broker client in the SecBrokerClient.fetch form."""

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


def test_broker_fetcher_user_agent_passes_the_package_validation():
    """The fetcher's standing user agent equals the published package's
    configured value and passes its client validation."""
    from edgar_sec.foundation.runtime.settings import resolve_settings
    from edgar_sec.infra.sec_http.client import SecHttpClient

    expected = str(
        resolve_settings(include=["sec.user_agent"])["sec.user_agent"]
    )
    fetcher = build_mod.BrokerFetcher()
    assert fetcher.user_agent == expected
    client = SecHttpClient(user_agent=fetcher.user_agent)
    assert client.headers["User-Agent"] == expected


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


def test_build_records_a_per_row_fetch_failure_in_its_own_class(tmp_path):
    src = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    fetcher = _ClassFailingFetcher(src, {
        ROWS[1]["accession"]: build_mod.FetchFailure(
            "http", "broker http_not_found, status 404"),
    })
    manifest = build_mod.build_corpus(
        ROWS, fetcher, out, cleaner=_double_clean,
        skipped=[_accession("0000000000", "00", "000000")],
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
    # A planted overlap: each row stands twice in the input.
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
    # The stub rows fail placeholder-unresolved before any transport.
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
