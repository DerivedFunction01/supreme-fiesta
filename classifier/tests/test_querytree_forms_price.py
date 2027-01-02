"""Step 5 lane two fixtures: price and screen forms. The expectations
below are literal records of the pre-cure implementation's outputs on
these fixture inputs; the cured forms reproduce them exactly."""
import inspect
import json
import pathlib
import tempfile

from classifier.tests.querytree_preload import _store
from classifier.querytree import dbingest
from classifier.querytree import price as price_mod
from classifier.querytree import screen as screen_mod
from classifier.querytree.cells import partition_of
from classifier.querytree.expand import variants
from classifier.querytree.store import node_hash

VOCAB = {"between": {10, 20}, "near": {5, 12, 20}, "governing": set()}

HITS = [
    {"form_id": "f1", "doc": "doc-a-2001", "gold": "ACTIVE_YE",
     "body": "x"},
    {"form_id": "f1", "doc": "doc-b-2002", "gold": "EXITED_YE",
     "body": "x"},
    {"form_id": "f1", "doc": "doc-b-2002", "gold": "EXITED_YE",
     "body": "x"},
    {"form_id": "f1", "doc": "doc-c-2003", "body": "x"},
    {"form_id": "f2", "doc": "doc-b-2002", "gold": "EXITED_YE",
     "body": "x"},
    {"form_id": "f2", "doc": "doc-d-2004", "gold": "NON_MENTION",
     "body": ""},
    {"form_id": "f9", "doc": "doc-e-2005", "gold": "ACTIVE_YE",
     "body": "x"},
    {"form_id": "f9", "doc": "doc-e-2005", "gold": "EXPLICIT_NONE",
     "body": "x"},
    {"form_id": "f1", "doc": "doc-f-2006", "gold": "ACTIVE_YE",
     "body": "x"},
]


def _hits(td):
    hits = pathlib.Path(td) / "hits.jsonl"
    hits.write_text("\n".join(json.dumps(r) for r in HITS) + "\n")
    return hits


EXPECTED_F1 = {
    "ACTIVE_YE": {"tp": 2, "claimed": 4, "precision": 0.5,
                  "recall": 1.0},
    "EXITED_YE": {"tp": 1, "claimed": 4, "precision": 0.25,
                  "recall": 1.0},
    "EXPLICIT_NONE": {"tp": 0, "claimed": 4, "precision": 0.0,
                      "recall": 0.0},
    "NON_MENTION": {"tp": 0, "claimed": 4, "precision": 0.0,
                    "recall": 0.0},
    "unique": {"tp": 2, "fp": 1, "claimed": 3},
    "partitions": {
        "dev": {"claimed": 1, "tp": 1, "precision": 1.0,
                "recall": 1.0},
        "oos": {"claimed": 3, "tp": 2,
                "precision": 0.6666666666666666, "recall": 1.0}},
}

EXPECTED_F2 = {
    "ACTIVE_YE": {"tp": 0, "claimed": 2, "precision": 0.0,
                  "recall": 0.0},
    "EXITED_YE": {"tp": 1, "claimed": 2, "precision": 0.5,
                  "recall": 1.0},
    "EXPLICIT_NONE": {"tp": 0, "claimed": 2, "precision": 0.0,
                      "recall": 0.0},
    "NON_MENTION": {"tp": 1, "claimed": 2, "precision": 0.5,
                    "recall": 1.0},
    "unique": {"tp": 0, "fp": 1, "claimed": 1},
    "partitions": {
        "dev": {"claimed": 1, "tp": 1, "precision": 1.0,
                "recall": 1.0},
        "oos": {"claimed": 1, "tp": 0, "precision": 0.0,
                "recall": 0.0}},
}


def test_price_faces_match_the_base_record():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        out = price_mod.price(store, _hits(td), ["f1", "f2", "f3"])
        assert out["state"] == "priced"
        assert out["node_population"] == "option --node-ids"
        assert out["faces"]["f1"] == EXPECTED_F1
        assert out["faces"]["f2"] == EXPECTED_F2
        empty = out["faces"]["f3"]
        assert empty["ACTIVE_YE"] == {
            "tp": 0, "claimed": 0, "precision": 0.0, "recall": 0.0}
        assert empty["unique"] == {"tp": 0, "fp": 0, "claimed": 0}
        assert out["basis"]["degenerate_documents"] == 1
        assert out["basis"]["frame_fingerprint"] == (
            "7b5eb55fb5d0e10333f7394de6e7fcaa566c3fff045cca62ec2"
            "aac245eaaae43")
        assert out["basis"]["bar_slice_match"] is None


def test_price_partitions_match_partition_of_per_document():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        out = price_mod.price(store, _hits(td), ["f1", "f2"])
        gold = {}
        for row in HITS:
            if row.get("gold"):
                gold[row["doc"]] = row["gold"]
        for nid in ("f1", "f2"):
            docs = {r["doc"] for r in HITS if r["form_id"] == nid}
            for part in ("dev", "oos"):
                mine = {d for d in docs if partition_of(d) == part}
                pos = {d for d, g in gold.items()
                       if partition_of(d) == part
                       and g in ("ACTIVE_YE", "EXITED_YE")}
                tp = sum(1 for d in mine
                         if gold.get(d) in ("ACTIVE_YE", "EXITED_YE"))
                face = out["faces"][nid]["partitions"][part]
                assert face["claimed"] == len(mine)
                assert face["tp"] == tp
                assert face["recall"] == (
                    tp / len(pos) if pos else 0.0)


def test_price_never_streams_the_hits_population():
    with tempfile.TemporaryDirectory() as td:
        store = _store(td)
        hits = _hits(td)
        price_mod.price(store, hits, ["f1"])

        def forbidden(store):
            raise AssertionError("price materialized the hits rows")
            yield

        original = dbingest.stream_hits
        dbingest.stream_hits = forbidden
        try:
            out = price_mod.price(store, hits, ["f1", "f2"])
        finally:
            dbingest.stream_hits = original
        assert out["faces"]["f1"] == EXPECTED_F1


SCREEN_NODE = {
    "form_id": "fixture-screen-1",
    "legs": [{"kind": "phrase", "phrase": "harbor lights"},
             {"kind": "token", "token": "harbor", "min_firings": 2},
             {"kind": "between", "between": ["a", "b"],
              "between_width": 10}],
    "negations": [{"phrase": "storm warning", "scope": "sentence"},
                  {"phrase": "fleet", "scope": "local_window",
                   "width": 2}],
    "context_set": "gen-context",
}

FIXTURES = ["Harbor lights guide the harbor fleet at dawn.",
            "Storm warning closes the harbor lights pier."]

FINGERPRINT = ("13f7a613408318d0342c71e346bfdb9087ef1b99643dc7c59b"
               "7ad827b35e738a")


def test_screen_fingerprint_computed_once_per_fixtures_load():
    screen_mod._FINGERPRINT_CACHE.clear()
    calls = []
    original = screen_mod.sha

    def counting(text):
        calls.append(text)
        return original(text)

    screen_mod.sha = counting
    try:
        first = screen_mod.screen([SCREEN_NODE], FIXTURES, VOCAB)
        second = screen_mod.screen([SCREEN_NODE], FIXTURES, VOCAB)
    finally:
        screen_mod.sha = original
    assert len(calls) == 1
    assert first == second
    assert first[0]["fixture_fingerprint"] == FINGERPRINT
    other = screen_mod.screen([SCREEN_NODE], list(FIXTURES), VOCAB)
    assert other[0]["fixture_fingerprint"] == FINGERPRINT


def test_screen_iter_streams_the_same_artifacts():
    stream = screen_mod.screen_iter([SCREEN_NODE], FIXTURES, VOCAB)
    assert inspect.isgenerator(stream)
    assert list(stream) == screen_mod.screen(
        [SCREEN_NODE], FIXTURES, VOCAB)


