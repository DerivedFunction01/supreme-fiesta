"""Fixture controls for the Step 7 mining re-point. Fictional
throughout: consumer-form hit rows over fictional filings, and a
fixture list set. No live connections, no real sleeps."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from classifier.querytree import __main__ as main_mod
from classifier.querytree import dbread
from classifier.querytree import mine as mine_mod


def _write_lists(root):
    files = {
        "instruments.json": {
            "category": "instruments",
            "entries": [{"entry": "swap", "form": "plain",
                         "sources": ["fixture"]}],
        },
        "currencies.json": {
            "category": "currencies",
            "entries": [{"entry": "euro", "form": "plain",
                         "sources": ["fixture"]}],
        },
        "lifecycle.json": {
            "category": "lifecycle",
            "entries": [{"entry": "maturity", "form": "plain",
                         "sources": ["fixture"]}],
        },
        "slots.json": {"category": "slots", "slots": []},
        "windows.json": {
            "category": "windows",
            "between_widths": [3, 5],
            "near_widths_ranked_strictest_first": [6],
            "governing_widths": [3, 5, 6],
            "pairings": {
                "currencies + instruments": {
                    "between_spans": [3, 5],
                    "governing_spans": [3, 5],
                    "near_spans": [6]},
                "instruments + lifecycle": {
                    "between_spans": [3, 5],
                    "governing_spans": [3, 5],
                    "near_spans": [6]},
            },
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


def _row(doc, sentence, entry_id, positions, slots=()):
    return {"filing_key": doc, "sentence_index": sentence,
            "entry_id": entry_id, "token_positions": positions,
            "slot_assignments": list(slots)}


def _rows():
    return [
        # doc-a: swap and euro at distance 2, inside span 3.
        _row("fictional-a_2020", 0, "instruments:0000", [5]),
        _row("fictional-a_2020", 0, "currencies:0000", [7],
             ["underlier.currencies"]),
        # doc-b: swap and euro at distance 7, outside every span.
        _row("fictional-b_2020", 0, "instruments:0000", [5]),
        _row("fictional-b_2020", 0, "currencies:0000", [12],
             ["underlier.currencies"]),
        # doc-c: swap and euro at distance 4, inside span 5 only;
        # swap and maturity at distance 2 in a second sentence.
        _row("fictional-c_2020", 0, "instruments:0000", [0]),
        _row("fictional-c_2020", 0, "currencies:0000", [4],
             ["underlier.currencies"]),
        _row("fictional-c_2020", 1, "instruments:0000", [1]),
        _row("fictional-c_2020", 1, "lifecycle:0000", [3]),
        # doc-d: euro and maturity co-occur, but their pairing
        # declares no window form, so no candidate forms.
        _row("fictional-d_2020", 0, "currencies:0000", [2],
             ["underlier.currencies"]),
        _row("fictional-d_2020", 0, "lifecycle:0000", [3]),
    ]


def test_candidates_form_inside_the_declared_window_forms_only():
    with tempfile.TemporaryDirectory() as td:
        lists_dir, _ = _write_lists(pathlib.Path(td))
        windows = mine_mod.window_forms(lists_dir)
        candidates, evaluated, stopped = mine_mod.form_candidates(
            _rows(), windows)
        assert not stopped
        assert evaluated == 3
        by_key = {(tuple(c["entries"]), c["width"]): c
                  for c in candidates}
        pair = by_key[(("currencies:0000", "instruments:0000"), 3)]
        assert pair["documents"] == ["fictional-a_2020"]
        assert pair["support"] == 1
        wide = by_key[(("currencies:0000", "instruments:0000"), 5)]
        assert wide["documents"] == ["fictional-c_2020"]
        life = by_key[(("instruments:0000", "lifecycle:0000"), 3)]
        assert life["documents"] == ["fictional-c_2020"]
        assert all(tuple(c["entries"]) !=
                   ("currencies:0000", "lifecycle:0000")
                   for c in candidates)


def test_nomination_features_are_the_rederived_surface():
    with tempfile.TemporaryDirectory() as td:
        lists_dir, _ = _write_lists(pathlib.Path(td))
        windows = mine_mod.window_forms(lists_dir)
        candidates, _, _ = mine_mod.form_candidates(_rows(), windows)
        nominations = mine_mod.nominate(candidates)
        assert nominations[0]["score"] == 1
        pair = next(n for n in nominations
                    if set(n["features"]["per_list"]) ==
                    {"currencies:0000", "instruments:0000"})
        features = pair["features"]
        assert features["per_list"] == {"currencies:0000": 4,
                                        "instruments:0000": 3}
        assert features["per_category"] == {"currencies": 4,
                                            "instruments": 3}
        assert features["per_proxy_class"] == {
            "underlier.currencies": 4, "unslotted": 4}
        for nomination in nominations:
            assert "label" not in nomination
            assert "gold" not in nomination


def test_parallel_fold_reproduces_the_serial_scan_exactly():
    with tempfile.TemporaryDirectory() as td:
        lists_dir, _ = _write_lists(pathlib.Path(td))
        windows = mine_mod.window_forms(lists_dir)
        candidates, _, _ = mine_mod.form_candidates(_rows(), windows)
        serial = mine_mod.evaluate_serial(candidates, _rows())
        parallel = mine_mod.evaluate_parallel(candidates, _rows(),
                                              workers=3)
        assert parallel == serial
        assert list(parallel) == list(serial)
        tied = [c for c in candidates if c["support"] == 1]
        nominations = mine_mod.nominate(candidates)
        ids = [n["candidate_id"] for n in nominations]
        assert ids == [n["candidate_id"] for n in sorted(
            nominations,
            key=lambda n: (-n["score"], -n["occurrences"],
                           n["candidate_id"]),
        )] and tied
        kept, pruned = mine_mod.prune_candidates(candidates, serial)
        assert kept
        order = mine_mod.allocate(
            [n["candidate_id"] for n in nominations
             if n["candidate_id"] in {c["candidate_id"] for c in kept}],
            kept)
        assert sorted(order) == sorted(c["candidate_id"] for c in kept)


def test_pairs_budget_bounds_compositions_evaluated():
    with tempfile.TemporaryDirectory() as td:
        lists_dir, _ = _write_lists(pathlib.Path(td))
        windows = mine_mod.window_forms(lists_dir)
        candidates, evaluated, stopped = mine_mod.form_candidates(
            _rows(), windows, pairs_budget=1)
        assert stopped and evaluated == 1
        assert candidates


def test_run_record_states_identities_budgets_and_stop():
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        lists_dir, set_hash = _write_lists(root)
        store = root / "store"
        main_mod.init(store, hit_rows=_rows(), lists_dir=lists_dir,
                      corpus_identity="fixture-corpus-identity")
        record = mine_mod.run_mining(store, _rows(), lists_dir=lists_dir)
        assert record["state"] == "mined"
        assert record["corpus_identity"] == "fixture-corpus-identity"
        assert record["list_set_identity"] == set_hash
        assert record["stop"] == "plateau"
        assert record["budgets"]["pairs_budget"]["object"] == \
            "candidate compositions evaluated per mining run"
        assert record["budgets"]["pairs_budget"]["evaluated"] == 3
        assert "filler" not in json.dumps(record)
        assert record["patterns"]
        assert record["per_document_hits"]["fictional-a_2020"]
        landed = [e["node"] for e in dbread.stream_entries(
            store, "dispatch") if e["node"].get("kind") == "mining-run"]
        assert landed == [record]
        bounded = mine_mod.run_mining(
            store, _rows(), lists_dir=lists_dir, pairs_budget=1)
        assert bounded["stop"] == "bound reached"
        assert bounded["stopped_by"] == "pairs_budget"
