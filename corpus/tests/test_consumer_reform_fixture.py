"""Fixture controls for the consumer completion: cached corpus
files to the hit store in the DAG form, under the pair identity.

Fictional throughout: two catalog rows, small filing documents, a
fixture list set, and a stand-in hub client. The corpus build rides
a plumbing double for the cleaning stage; no control here asserts
anything about cleaning behavior, which is the published package's
own test surface. The controls assert this side's behavior only:
the verified intake, the match over the corpus token stream, the
hit store's schema and publication form, the pair identity and its
miss-by-construction read, the delta form, the ordered upload, and
the slice export's standing form. No live connections, no real
sleeps.
"""

from __future__ import annotations

import hashlib
import html as html_mod
import importlib.util
import json
import pathlib
import re

import pytest

from corpus.consumer import build as consumer_build
from corpus.consumer import intake
from corpus.consumer import lists as lists_mod
from corpus.consumer import match as match_mod
from corpus.consumer import read as read_mod
from corpus.consumer import store as store_mod
from corpus.producer import build as build_mod
from corpus.producer import publication as publication_mod

HAS_PACKAGE = importlib.util.find_spec("edgar_sec") is not None
requires_package = pytest.mark.skipif(
    not HAS_PACKAGE,
    reason="published dependency not installed here",
)

BODY = (
    "<html><body><p>The company entered into an interest rate swap "
    "and a forward contract. The notional amount was $ 5,000 in "
    "euro and dollar terms.</p></body></html>"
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
EXTENSION_ROW = {
    "accession": _accession("0000000789", "25", "000003"),
    "cik": "0000000789",
    "form": "10-Q", "file_date": "2025-05-01",
    "period_of_report": "2025-03-31", "primary_document": "filing.htm",
}


def _double_clean(raw):
    text = raw.decode("utf-8", errors="replace")
    text = html_mod.unescape(text)
    return re.sub(r"<[^>]+>", " ", text)


def _fixture_corpus(tmp_path, rows, bodies, name="corpus"):
    src = tmp_path / (name + "-src")
    for row, docs in zip(rows, bodies):
        folder = src / row["accession"]
        folder.mkdir(parents=True)
        names = [row["primary_document"]]
        if row.get("exhibit13_document"):
            names.append(row["exhibit13_document"])
        for doc_name, body in zip(names, docs):
            (folder / doc_name).write_text(body)
    out = tmp_path / name
    manifest = build_mod.build_corpus(
        rows, build_mod.LocalFetcher(src), out, cleaner=_double_clean,
    )
    return out, manifest


def _write_lists(tmp_path):
    files = {
        "instruments.json": {
            "category": "instruments",
            "entries": [
                {"entry": "interest rate swap", "form": "plain",
                 "sources": ["fixture"]},
                {"entry": "forward contract", "form": "plain",
                 "sources": ["fixture"]},
                {"entry": "warrants?", "form": "regex",
                 "sources": ["fixture"]},
            ],
        },
        "currencies.json": {
            "category": "currencies",
            "entries": [
                {"entry": "euro", "form": "plain",
                 "sources": ["fixture"]},
                {"entry": "dollar", "form": "plain",
                 "sources": ["fixture"]},
            ],
        },
        "slots.json": {
            "category": "slots",
            "declared_slots": [],
            "slots": [
                {"name": "underlier.currencies",
                 "form": "generalizing", "filler_set": "currencies",
                 "fillers": ["euro", "dollar"],
                 "exception_set": []},
            ],
        },
        "templates.json": {
            "category": "templates",
            "sources": ["fixture"],
            "templates": [
                {"id": "fixture-cashless", "class": "cp",
                 "form": "fixture form",
                 "leaf": {"legs": [{"phrase": "cashless exercise"}],
                          "or_series": [], "sentence": {}},
                 "slots": [{"type": "year"}],
                 "state_claim": "FIXTURE"},
            ],
        },
        "verbs_of_use.json": {
            "category": "verbs_of_use",
            "entries": [
                {"entry": "(?:entered\\s+into|utilized)",
                 "form": "regex", "sources": ["fixture"]},
            ],
        },
    }
    lists_dir = tmp_path / "lists"
    lists_dir.mkdir()
    hashes = {}
    for name, data in files.items():
        data_bytes = json.dumps(data, indent=1, sort_keys=True).encode()
        (lists_dir / name).write_bytes(data_bytes)
        hashes[name] = hashlib.sha256(data_bytes).hexdigest()
    set_hash = hashlib.sha256(
        "".join(hashes[name] for name in sorted(hashes)).encode()
    ).hexdigest()
    manifest = {"set": "fixture word lists", "files": hashes,
                "set_hash": set_hash}
    (lists_dir / "manifest.json").write_text(json.dumps(manifest, indent=1))
    return lists_dir, set_hash


def _expected_rows(corpus_dir, lists_dir):
    corpus = read_mod.Corpus(corpus_dir)
    list_set = lists_mod.load_list_set(lists_dir)
    return match_mod.match_records(list(corpus.records()), list_set)


def test_fixture_list_set_loads_under_its_identity(tmp_path):
    lists_dir, set_hash = _write_lists(tmp_path)
    list_set = lists_mod.load_list_set(lists_dir)
    assert list_set.identity == set_hash
    counts = list_set.counts()
    assert counts == {"plain": 4, "regex": 2, "template": 1,
                      "total": 7, "skipped_empty": 0}
    by_id = list_set.by_id()
    assert by_id["instruments:0000"].tokens == (
        "interest", "rate", "swap",
    )
    assert by_id["currencies:0000"].slot_assignments == (
        "underlier.currencies",
    )
    assert by_id["fixture-cashless"].slot_assignments == ("year",)


def test_list_set_refuses_a_tampered_file(tmp_path):
    lists_dir, _set_hash = _write_lists(tmp_path)
    target = lists_dir / "currencies.json"
    target.write_bytes(target.read_bytes() + b" ")
    with pytest.raises(ValueError, match="list file sha256 mismatch"):
        lists_mod.load_list_set(lists_dir)


def test_match_over_the_token_stream(tmp_path):
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS, [(BODY, EXHIBIT), (BODY,)],
    )
    lists_dir, _set_hash = _write_lists(tmp_path)
    rows = _expected_rows(corpus_dir, lists_dir)
    by_key = {
        (row["filing_key"], row["sentence_index"], row["entry_id"]): row
        for row in rows
    }
    swap = by_key[("0000000123_2023", 0, "instruments:0000")]
    assert swap["token_positions"] == [5]
    assert swap["slot_assignments"] == []
    euro = by_key[("0000000123_2023", 1, "currencies:0000")]
    assert euro["slot_assignments"] == ["underlier.currencies"]
    verb = by_key[("0000000123_2023", 0, "verbs_of_use:0000")]
    assert verb["token_positions"] == [2]
    cashless = by_key[("0000000123_2023", 2, "fixture-cashless")]
    assert cashless["slot_assignments"] == ["year"]
    warrant = by_key[("0000000123_2023", 2, "instruments:0002")]
    assert warrant["token_positions"] == [1]
    assert [row["filing_key"] for row in rows] == sorted(
        row["filing_key"] for row in rows
    )
    for row in rows:
        assert set(row) == {
            "filing_key", "accession", "cik", "fiscal_year",
            "sentence_index", "entry_id", "token_positions",
            "slot_assignments",
        }


@requires_package
def test_hit_store_pinned_read_back_reproduces_the_match(tmp_path):
    corpus_dir, manifest = _fixture_corpus(
        tmp_path, ROWS, [(BODY, EXHIBIT), (BODY,)],
    )
    lists_dir, set_hash = _write_lists(tmp_path)
    hit_root = tmp_path / "hitcache"
    record = consumer_build.build_hit_store(
        corpus_dir, hit_root, lists_dir,
        created_at="2026-01-01T00:00:00Z",
    )
    corpus_identity = read_mod.Corpus(corpus_dir).identity()
    assert corpus_identity == build_mod.corpus_identity(manifest)
    assert record["corpus_identity"] == corpus_identity
    assert record["list_set_identity"] == set_hash
    assert record["kind"] == "checkpoint"
    assert record["snapshot_id"] == publication_mod.hit_snapshot_id(
        corpus_identity, set_hash
    )
    assert record["manifest_sha256"]
    assert publication_mod.find_hit_snapshot(
        hit_root, corpus_identity, set_hash
    ) == record["snapshot_id"]
    rows = store_mod.read_local(
        hit_root, corpus_identity, set_hash, tmp_path / "cache"
    )
    assert rows == _expected_rows(corpus_dir, lists_dir)
    assert record["row_count"] == len(rows)


@requires_package
def test_mismatched_pair_is_unresolvable(tmp_path):
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS[:1], [(BODY, EXHIBIT)],
    )
    lists_dir, set_hash = _write_lists(tmp_path)
    hit_root = tmp_path / "hitcache"
    consumer_build.build_hit_store(
        corpus_dir, hit_root, lists_dir,
        created_at="2026-01-01T00:00:00Z",
    )
    corpus_identity = read_mod.Corpus(corpus_dir).identity()
    assert publication_mod.find_hit_snapshot(
        hit_root, corpus_identity, "0" * 64
    ) is None
    assert publication_mod.find_hit_snapshot(
        hit_root, "0" * 64, set_hash
    ) is None
    with pytest.raises(LookupError, match="no hit store resolvable"):
        store_mod.read_local(
            hit_root, corpus_identity, "0" * 64, tmp_path / "cache"
        )


@requires_package
def test_delta_extension_merges_under_the_extended_pair(tmp_path):
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS[:1], [(BODY, EXHIBIT)], name="base",
    )
    lists_dir, set_hash = _write_lists(tmp_path)
    hit_root = tmp_path / "hitcache"
    first = consumer_build.build_hit_store(
        corpus_dir, hit_root, lists_dir,
        created_at="2026-01-01T00:00:00Z",
    )
    base_rows = store_mod.read_local(
        hit_root, first["corpus_identity"], set_hash, tmp_path / "c1"
    )
    ext_dir, ext_manifest = _fixture_corpus(
        tmp_path, [EXTENSION_ROW], [(BODY,)], name="ext",
    )
    extended_identity = build_mod.corpus_identity(ext_manifest)
    delta = consumer_build.publish_extension(
        ext_dir, hit_root, lists_dir, extended_identity,
        first["snapshot_id"], first["snapshot_id"],
        created_at="2026-01-01T00:00:00Z",
    )
    assert delta["kind"] == "delta"
    merged = store_mod.read_local(
        hit_root, extended_identity, set_hash, tmp_path / "c2"
    )
    expected_ext = _expected_rows(ext_dir, lists_dir)
    assert len(merged) == len(base_rows) + len(expected_ext)
    assert [r for r in merged if r["filing_key"] == "0000000789_2025"] == \
        expected_ext
    pinned = store_mod.read_local(
        hit_root, first["corpus_identity"], set_hash, tmp_path / "c3"
    )
    assert pinned == base_rows


class FakeProvider:
    """A stand-in remote-object provider with bucket semantics:
    objects keyed by destination path, put_many batches of
    (dest, source) entries, and a destination whose batch raises,
    simulating a torn upload. Downloads serve the same store at
    the hub seam the package's bucket provider calls."""

    def __init__(self, fail_on_dest=None):
        self.store = {}
        self.batches = []
        self.fail_on_dest = fail_on_dest
        self.name = "fake provider"

    def put_many(self, entries):
        entries = list(entries)
        for dest, _source in entries:
            if dest == self.fail_on_dest:
                raise RuntimeError("interrupted before " + dest)
        for dest, source in entries:
            self.store[dest] = pathlib.Path(source).read_bytes()
        self.batches.append([dest for dest, _ in entries])

    def put(self, relative_path, source):
        self.put_many([(relative_path, source)])

    def download(self, bucket, files=None,
                 raise_on_missing_files=False, token=None):
        for source, dest in files or []:
            dest_path = pathlib.Path(dest)
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_bytes(self.store[source])


@requires_package
def test_upload_orders_parts_first_and_catalog_last(
    tmp_path, monkeypatch
):
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS[:1], [(BODY, EXHIBIT)],
    )
    lists_dir, set_hash = _write_lists(tmp_path)
    hit_root = tmp_path / "hitcache"
    record = consumer_build.build_hit_store(
        corpus_dir, hit_root, lists_dir,
        created_at="2026-01-01T00:00:00Z",
    )
    provider = FakeProvider()
    dests = store_mod.upload_hit_root(
        hit_root, "fictional/working", provider=provider
    )
    assert dests[-1] == "hitcache/" + _catalog_name()
    assert provider.batches[-1] == ["hitcache/" + _catalog_name()]
    assert any(
        dest.endswith("part-00000.parquet") for dest in dests[:-1]
    )
    monkeypatch.setattr(
        "huggingface_hub.download_bucket_files", provider.download
    )
    cache = tmp_path / "reader-cache"
    reader = store_mod.HitStoreReader(
        store_mod.bucket_provider("fictional/working"),
        cache,
    )
    rows = reader.rows_for_pair(record["corpus_identity"], set_hash)
    assert rows == _expected_rows(corpus_dir, lists_dir)


def test_slice_export_matches_the_standing_slice_form(tmp_path):
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS, [(BODY, EXHIBIT), (BODY,)],
    )
    corpus = read_mod.Corpus(corpus_dir)
    expected = [
        {
            "doc": record["filing_key"],
            "year": record["fiscal_year"],
            "text": " ".join(
                " ".join(sentence) for sentence in record["sentences"]
            ),
        }
        for record in corpus.records()
    ]
    assert list(intake.slice_rows(read_mod.Corpus(corpus_dir))) == expected
    assert list(intake.documents(read_mod.Corpus(corpus_dir))) == \
        list(read_mod.Corpus(corpus_dir).records())


def test_build_refuses_a_tampered_corpus_part(tmp_path):
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS[:1], [(BODY, EXHIBIT)],
    )
    lists_dir, _set_hash = _write_lists(tmp_path)
    part = corpus_dir / "parts" / "part-0000.jsonl"
    part.write_bytes(part.read_bytes() + b" ")
    with pytest.raises(ValueError, match="sha256 mismatch"):
        consumer_build.build_hit_store(
            corpus_dir, tmp_path / "hitcache", lists_dir,
        )


def test_standing_list_set_identity_and_match(tmp_path):
    list_set = lists_mod.load_list_set()
    assert list_set.identity == (
        "c50a84091da6e067aa474322929102b491015e5dbfdf6390bacbc51aa821f293"
    )
    corpus_dir, _manifest = _fixture_corpus(
        tmp_path, ROWS[:1], [(BODY, EXHIBIT)],
    )
    records = list(read_mod.Corpus(corpus_dir).records())
    rows = match_mod.match_records(records, list_set)
    hits = {
        (row["sentence_index"], row["entry_id"]) for row in rows
    }
    assert (0, "instruments:0237") in hits
    keys = [
        (row["filing_key"], row["sentence_index"], row["entry_id"])
        for row in rows
    ]
    assert keys == sorted(keys)
