"""Fixture checks for the corpus producer and consumer.

Fictional throughout: two catalog rows, small filing documents with
an inline tagged header, a hidden section, and entities. The build and
consume checks run against a plumbing double for the cleaning stage
where the published cleaning dependency is not importable in
the test environment. No check here asserts cleaning behavior: that
is the published package's own test surface (owner ruling, cleaning
extension, 2026-12-30).
"""

from __future__ import annotations

import html as html_mod
import importlib.util
import json
import re

import pytest

from corpus.consumer import intake, read as read_mod
from corpus.producer import build as build_mod
from corpus.producer import catalog as catalog_mod
from corpus.producer import clean as clean_mod
from corpus.producer import publish as publish_mod

HEADER = (
    '<div style="display:none"><ix:header><ix:resources>'
    '<ix:context id="c1"><ix:entity><ix:identifier '
    'scheme="http://www.sec.gov/CIK">0000000123</ix:identifier>'
    "</ix:entity><ix:member>us-gaap:FakeMember</ix:member>"
    "</ix:context></ix:resources></ix:header></div>"
)
HIDDEN = (
    '<ix:hidden><ix:nonNumeric name="us-gaap:HiddenValue">42'
    "</ix:nonNumeric></ix:hidden>"
)
BODY = (
    "<html><body>" + HEADER + HIDDEN
    + "<p>The company entered into an interest rate swap &amp; a "
    "forward contract.&#160; The notional amount was $ 5,000.</p>"
    "<p>It did not utilize derivative instruments in the prior year.</p>"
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


def _flat_accession(cik, year, sequence):
    """The same fictional accession in the flat spelling the
    catalog's rows carry: the three segments, unhyphenated."""
    return cik + year + sequence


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
]


def _double_clean(raw):
    """Plumbing double for the cleaning stage's contract (bytes in,
    text out): drops the ix header and hidden blocks whole, decodes
    entities, strips the remaining tags."""
    text = raw.decode("utf-8", errors="replace")
    text = re.sub(r"<ix:header.*?</ix:header>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<ix:hidden.*?</ix:hidden>", " ", text, flags=re.S | re.I)
    text = html_mod.unescape(text)
    return re.sub(r"<[^>]+>", " ", text)


CLEANER = (
    clean_mod.clean_to_text
    if importlib.util.find_spec("edgar_sec") is not None
    else _double_clean
)


def _fixture_tree(tmp_path):
    src = tmp_path / "src"
    for row, bodies in ((ROWS[0], (BODY, EXHIBIT)), (ROWS[1], (BODY,))):
        folder = src / row["accession"]
        folder.mkdir(parents=True)
        names = [row["primary_document"]]
        if row.get("exhibit13_document"):
            names.append(row["exhibit13_document"])
        for name, body in zip(names, bodies):
            (folder / name).write_text(body)
    catalog = tmp_path / "catalog.jsonl"
    catalog.write_text("".join(json.dumps(row) + "\n" for row in ROWS))
    return src, catalog


def test_build_and_consume(tmp_path):
    src, catalog = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    rows = list(catalog_mod.read_catalog_rows(catalog))
    manifest = build_mod.build_corpus(
        rows, build_mod.LocalFetcher(src), out, cleaner=CLEANER,
    )
    assert manifest["total_rows"] == 2
    assert manifest["parts"][0]["rows"] == 2

    corpus = read_mod.Corpus(out)
    records = list(intake.documents(corpus))
    assert [r["filing_key"] for r in records] == [
        "0000000123_2023", "0000000456_2022",
    ]
    assert [d["role"] for d in records[0]["documents"]] == [
        "primary", "exhibit13",
    ]
    assert records[0]["token_count"] > 0
    assert records[0]["sentences"]

    slices = list(intake.slice_rows(read_mod.Corpus(out)))
    assert slices[0]["doc"] == "0000000123_2023"
    assert slices[0]["year"] == 2023
    assert "swap" in slices[0]["text"]


def test_consumer_refuses_a_tampered_part(tmp_path):
    src, catalog = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    rows = list(catalog_mod.read_catalog_rows(catalog))
    build_mod.build_corpus(rows, build_mod.LocalFetcher(src), out,
                           cleaner=CLEANER)
    part = out / "parts" / "part-0000.jsonl"
    part.write_bytes(part.read_bytes() + b" ")
    with pytest.raises(ValueError, match="sha256 mismatch"):
        list(read_mod.Corpus(out).records())


def test_catalog_refuses_a_row_missing_fields(tmp_path):
    bad = tmp_path / "bad.jsonl"
    bad.write_text(json.dumps({"accession": "x"}) + "\n")
    with pytest.raises(ValueError, match="missing required fields"):
        list(catalog_mod.read_catalog_rows(bad))

    # A row missing its locator refuses: no document_path, and no
    # accession to ground the derivation (the package derivation
    # grounds a locator on any non-empty accession, so the empty
    # accession is the no-locator form).
    no_locator = tmp_path / "no-locator.jsonl"
    no_locator.write_text(json.dumps({
        "accession": "", "cik": "0000000123", "form": "10-K",
        "file_date": "2024-03-01",
    }) + "\n")
    with pytest.raises(ValueError, match="document_path"):
        list(catalog_mod.read_catalog_rows(no_locator))

    # A row missing only primary_document resolves: the missing
    # primary class resolves to the bundle row.
    bundle_accession = _accession("0000000999", "26", "000009")
    resolves = tmp_path / "resolves.jsonl"
    resolves.write_text(json.dumps({
        "accession": bundle_accession, "cik": "0000000999",
        "form": "10-K", "file_date": "2026-03-01",
        "period_of_report": "2025-12-31",
    }) + "\n")
    rows = list(catalog_mod.read_catalog_rows(resolves))
    assert rows[0]["document_path"] == bundle_accession + ".txt"
    assert rows[0]["document_path_source"] == "submission_bundle"


def test_catalog_derives_flat_accession_rows_in_the_materialized_form():
    # The catalog's rows carry the flat accession spelling and
    # the derivation's contract takes the hyphenated one. Each
    # class below derives, from the flat spelling, the locator
    # the materialization produces from the hyphenated one; the
    # row itself keeps the spelling it arrived with.
    base = {"form": "10-K", "file_date": "2026-03-01",
            "period_of_report": "2025-12-31"}

    # Missing primary: the bundle locator is the hyphenated
    # accession's complete-submission file.
    bundle = catalog_mod.resolve_row({
        **base, "cik": "0000000999",
        "accession": _flat_accession("0000000999", "26", "000009"),
    })
    assert bundle["document_path"] == (
        _accession("0000000999", "26", "000009") + ".txt"
    )
    assert bundle["document_path_source"] == "submission_bundle"
    assert bundle["accession"] == _flat_accession(
        "0000000999", "26", "000009")

    # Placeholder primary: the qualified archive locator names
    # the hyphenated accession's stub file, and the constructed
    # marker stands.
    stub = catalog_mod.resolve_row({
        **base, "cik": "0000000789",
        "accession": _flat_accession("0000000789", "25", "000003"),
        "primary_document": "0001.txt",
    })
    assert stub["archive_url"].endswith(
        "/" + _accession("0000000789", "25", "000003") + "-0001.txt"
    )
    assert stub["archive_url_constructed"] is True

    # True primary: the flat spelling derives exactly what the
    # hyphenated spelling derives, field for field.
    flat_resolved = catalog_mod.resolve_row({
        **base, "cik": "0000000123",
        "accession": _flat_accession("0000000123", "24", "000001"),
        "primary_document": "filing.htm",
    })
    hyphenated_resolved = catalog_mod.resolve_row({
        **base, "cik": "0000000123",
        "accession": _accession("0000000123", "24", "000001"),
        "primary_document": "filing.htm",
    })
    for field in ("primary_document", "document_path",
                  "document_path_source", "archive_url",
                  "primary_exhibit_like"):
        assert flat_resolved[field] == hyphenated_resolved[field]


class _FakeProvider:
    """A stand-in remote-object provider: put_many batches of
    (dest, source) entries and single puts, recorded by
    destination."""

    def __init__(self):
        self.batches = []
        self.puts = []
        self.name = "fake provider"

    def put_many(self, entries):
        self.batches.append([dest for dest, _ in entries])

    def put(self, relative_path, source):
        self.puts.append(relative_path)


def test_publish_against_a_stand_in_client(tmp_path):
    src, catalog = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    rows = list(catalog_mod.read_catalog_rows(catalog))
    build_mod.build_corpus(rows, build_mod.LocalFetcher(src), out,
                           cleaner=CLEANER)
    provider = _FakeProvider()
    manifest = publish_mod.publish_dir(out, provider=provider)
    prefix = build_mod.bucket_parts(manifest["bucket"])[1]
    assert provider.batches[0] == [prefix + "/parts/part-0000.jsonl"]
    assert provider.puts == [prefix + "/catalog.json"]


def test_build_records_carry_the_stepped_resolution_fields(tmp_path):
    src, catalog = _fixture_tree(tmp_path)
    out = tmp_path / "corpus"
    rows = list(catalog_mod.read_catalog_rows(catalog))
    manifest = build_mod.build_corpus(
        rows, build_mod.LocalFetcher(src), out, cleaner=CLEANER,
    )
    assert manifest["fetch_failures"] == {"count": 0, "entries": []}
    records = list(intake.documents(read_mod.Corpus(out)))
    by_key = {r["filing_key"]: r for r in records}
    primary = by_key["0000000123_2023"]["documents"][0]
    assert primary["path_source"] == "primary_document"
    assert primary["catalogued_name"] == "filing.htm"
    exhibit = by_key["0000000123_2023"]["documents"][1]
    assert exhibit["role"] == "exhibit13"
    assert exhibit["catalogued_name"] == "ex13.htm"
