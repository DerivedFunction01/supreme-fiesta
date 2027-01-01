"""Fixture controls for the Step 6 engine intake re-form.

Fictional throughout: two catalog rows, small filing documents,
a fixture list set carrying the window and strictness forms the
engine's init loads, and a fixture hit store published by the
consumer. The controls assert: init over the fixture list set
and fixture hit store produces a working state with no seed
read (a census naming every file the run opened through the
pathlib read surface), bounds stand as operator-declared
configuration with no filler budget, era derives from the
fiscal year under the programme era rule in build.py, and a
claim keyed by slot evaluates once for two fillers of one
slot. No live connections, no real sleeps.
"""

from __future__ import annotations

import hashlib
import html as html_mod
import importlib.util
import json
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from classifier.querytree import __main__ as main_mod
from classifier.querytree import build as build_mod
from classifier.querytree import cells as cells_mod
from classifier.querytree import dbingest
from classifier.querytree import dbstate

HAS_PACKAGE = importlib.util.find_spec("edgar_sec") is not None

BODY = (
    "<html><body><p>The company entered into an interest rate swap "
    "in euro terms and in dollar terms.</p></body></html>"
)
def _accession(cik, year, sequence):
    """One fictional accession number, assembled from its three
    segments: no specimen-shaped string stands in the file."""
    return cik + "-" + year + "-" + sequence


ROWS = [
    {"accession": _accession("0000000123", "24", "000001"),
     "cik": "0000000123",
     "form": "10-K", "file_date": "2024-03-01",
     "period_of_report": "2023-12-31", "primary_document": "filing.htm"},
]


def _double_clean(raw):
    text = raw.decode("utf-8", errors="replace")
    text = html_mod.unescape(text)
    return re.sub(r"<[^>]+>", " ", text)


def _write_lists(root):
    files = {
        "instruments.json": {
            "category": "instruments",
            "entries": [
                {"entry": "interest rate swap", "form": "plain",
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
                 "fillers": ["euro", "dollar"], "exception_set": []},
            ],
        },
        "windows.json": {
            "category": "windows",
            "between_widths": [3, 5],
            "near_widths_ranked_strictest_first": [6, 8],
            "governing_widths": [3, 5, 6, 8],
        },
        "strictness.json": {
            "category": "strictness",
            "kinds_ranked_strictest_first": ["phrase", "token", "near"],
        },
    }
    lists_dir = root / "lists"
    lists_dir.mkdir(parents=True)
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


def _fixture_hit_store(root):
    from corpus.consumer import build as consumer_build
    from corpus.consumer import read as read_mod
    from corpus.producer import build as producer_build

    lists_dir, set_hash = _write_lists(root)
    src = root / "src"
    folder = src / ROWS[0]["accession"]
    folder.mkdir(parents=True)
    (folder / "filing.htm").write_text(BODY)
    corpus_dir = root / "corpus"
    producer_build.build_corpus(
        ROWS, producer_build.LocalFetcher(src), corpus_dir,
        cleaner=_double_clean)
    hit_root = root / "hitcache"
    record = consumer_build.build_hit_store(
        corpus_dir, hit_root, lists_dir,
        created_at="2026-01-01T00:00:00Z")
    corpus_identity = read_mod.Corpus(corpus_dir).identity()
    return lists_dir, set_hash, hit_root, corpus_identity, record


def test_era_derives_from_the_fiscal_year_under_the_code_rule():
    assert build_mod.era_of_year(2000) == "pre2001"
    assert build_mod.era_of_year(2001) == "fas133"
    assert build_mod.era_of_year(2008) == "fas133"
    assert build_mod.era_of_year(2009) == "fas161"
    assert build_mod.era_of_year(2012) == "fas161"
    assert build_mod.era_of_year(2013) == "offsetting_asu"
    assert build_mod.GEN4 == ["pre2001", "fas133", "fas161",
                              "offsetting_asu"]


def test_no_seed_read_or_proxy_import_on_the_intake_surfaces():
    pkg = pathlib.Path(main_mod.__file__).parent
    for name in ("__main__.py", "build.py", "cells.py", "db.py",
                 "dbingest.py", "dbstate.py", "driver.py"):
        text = (pkg / name).read_text()
        assert '"seed"' not in text, name
        assert "/ seed" not in text, name
        assert "import proxy" not in text, name
        assert "read_seed" not in text, name
        assert "load_seed" not in text, name
    assert "classifier.querytree.proxy" not in sys.modules
    for name in ("derive_nodes", "frontier_size",
                 "derive_context_sets"):
        assert not hasattr(build_mod, name), name


def test_claim_keyed_by_slot_evaluates_once_for_two_fillers():
    class FakeContext:
        def __init__(self):
            self.claim_cache = {}
            self.evaluations = 0

        def cell_view(self, cell):
            return {"bodies": {"fictional_2005":
                               "the euro swaps were entered into"},
                    "gold_docs": {"fictional_2005"}}

    context = FakeContext()
    service = cells_mod.ClaimService(context, "ir|fas133")
    euro = {"legs": [{"kind": "phrase", "phrase": "euro swaps",
                      "slot": "currency", "filler": "euro"}],
            "form_id": "filler-euro"}
    yen = {"legs": [{"kind": "phrase", "phrase": "yen swaps",
                     "slot": "currency", "filler": "yen"}],
           "form_id": "filler-yen"}
    assert service.claim_key(euro) == service.claim_key(yen)
    assert service.claim(euro, "fictional_2005") is True
    assert service.claim(yen, "fictional_2005") is True
    assert context.evaluations == 1


def test_init_over_fixture_lists_and_hit_rows_with_no_seed_read():
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        lists_dir, set_hash = _write_lists(root)
        hit_rows = [
            {"filing_key": "0000000123_2023", "accession": ROWS[0]["accession"],
             "cik": "0000000123", "fiscal_year": 2023,
             "sentence_index": 0, "entry_id": "instruments:0000",
             "token_positions": [5], "slot_assignments": []},
            {"filing_key": "0000000123_2023", "accession": ROWS[0]["accession"],
             "cik": "0000000123", "fiscal_year": 2023,
             "sentence_index": 0, "entry_id": "currencies:0000",
             "token_positions": [7],
             "slot_assignments": ["underlier.currencies"]},
        ]
        opened = []
        real_read_text = pathlib.Path.read_text
        real_read_bytes = pathlib.Path.read_bytes

        def recording_read_text(self, *a, **k):
            opened.append(str(self))
            return real_read_text(self, *a, **k)

        def recording_read_bytes(self, *a, **k):
            opened.append(str(self))
            return real_read_bytes(self, *a, **k)

        store = root / "store"
        pathlib.Path.read_text = recording_read_text
        pathlib.Path.read_bytes = recording_read_bytes
        try:
            out = main_mod.init(
                store, hit_rows=hit_rows, lists_dir=lists_dir,
                declared_bounds={"node_budget": 25})
        finally:
            pathlib.Path.read_text = real_read_text
            pathlib.Path.read_bytes = real_read_bytes
        assert opened, "the census must name the files init opened"
        assert all("seed" not in pathlib.Path(p).parts for p in opened), \
            opened
        assert {pathlib.Path(p).name for p in opened} <= {
            "manifest.json", "windows.json", "strictness.json",
            "slots.json"}
        assert out["list_set_identity"] == set_hash
        assert out["declared_bounds"] == {
            "node_budget": 25, "ceiling_budget": 10000,
            "pairs_budget": 1000}
        config = dbstate.get_config(store)
        assert config["declared_bounds"] == out["declared_bounds"]
        assert config["list_set_identity"] == set_hash
        budgets = dbstate.read_budgets(store)
        assert "filler_budget" not in budgets
        assert budgets["pairs_budget"] == 1000
        assert dbstate.era_bands(store) == build_mod.load_era_bands()
        vocab = dbstate.width_vocabularies(store)
        assert vocab["between"] == {3, 5}
        assert vocab["governing"] == {3, 5, 6, 8}
        rows = list(dbingest.stream_hits(store))
        assert [r["doc"] for r in rows] == ["0000000123_2023"] * 2
        assert [r["form_id"] for r in rows] == [
            "instruments:0000", "currencies:0000"]
        assert out["hit_store"]["rows"] == 2


def test_init_over_a_fixture_hit_store_published_by_the_consumer():
    if not HAS_PACKAGE:
        return
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        lists_dir, set_hash, hit_root, corpus_identity, record = \
            _fixture_hit_store(root)
        store = root / "store"
        out = main_mod.init(
            store, hit_root=hit_root,
            corpus_identity=corpus_identity, lists_dir=lists_dir,
            cache_root=root / "read-cache")
        assert out["list_set_identity"] == set_hash
        assert out["corpus_identity"] == corpus_identity
        assert out["hit_store"]["rows"] == record["row_count"]
        rows = list(dbingest.stream_hits(store))
        assert len(rows) == record["row_count"]
        assert {r["doc"] for r in rows} == {"0000000123_2023"}
