"""Fictional-fixture tests for classifier/rounds_ledger.py: the
§11 entry form (validate, append, refuse by name) and price_round
against hand-computed values under the standing split."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.rounds_ledger import (
    UNCLASSIFIED_FN_BUCKET,
    append_entry,
    dev_oos_split,
    fn_census,
    price_round,
    validate_entry,
    validate_ledger_file,
)

GOLD = {
    ("1000001_1998", "ir"): "ACTIVE_YE",
    ("1000001_1998", "fx"): "INACTIVE",
    ("1000002_2005", "ir"): "EXITED_YE",
    ("1000002_2005", "fx"): "ACTIVE_YE",
    ("1000003_2015", "cp"): "NON_MENTION",
    ("1000004_2021", "eq"): "ACTIVE_YE",
    ("1000005_1998", "ir"): "INACTIVE",
}

DECISIONS = [
    {"key": "1000001_1998", "class": "ir", "state": "ACTIVE_YE"},
    {"key": "1000001_1998", "class": "fx", "state": "ACTIVE_YE"},
    {"key": "1000002_2005", "class": "fx", "state": "NON_MENTION"},
    {"key": "1000003_2015", "class": "cp", "state": "ACTIVE_YE"},
    {"key": "1000004_2021", "class": "eq", "state": "EXITED_YE"},
    {"key": "1000005_1998", "class": "ir", "state": "NON_MENTION"},
    {"key": "1000003_2015", "class": "cr", "state": "ACTIVE_YE"},
    {"key": "1000001_1998", "class": "gen", "state": "EXPLICIT_NONE"},
]


def _entry(priced):
    return {
        "round_id": "fixture-round",
        "frame": {
            "run_id": "fixture-round",
            "source": "the fictional fixture roster standing in this test",
            "selection": "every fixture filing",
            "counts": {"filings": {"value": 5, "read": "the fixture roster"}},
            "form_set": "fixture-form-set",
        },
        "prices": priced["prices"],
        "controls": priced["controls"],
        "errors": {
            "fp_buckets": {
                "fx": {"pre133": {"false_friend_prose": 1}},
                "cp": {"offsetting": {"carriage_error": 1}},
                "cr": {"offsetting": {"scope_error": 1}},
            },
            "fn_buckets": {
                "ir": {"fas133": {"vocabulary_gap": 1}},
                "fx": {"fas133": {"scope_miss": 1}},
            },
        },
        "fold_ins": [],
        "dispositions": [],
    }


def test_standing_split():
    assert dev_oos_split("1000001_1998") == "oos"
    assert dev_oos_split("1000002_2005") == "dev"


def test_price_round_hand_computed():
    priced = price_round(DECISIONS, GOLD)
    assert priced["prices"]["ir"]["pre133"]["oos"] == {
        "precision": 1.0, "recall": 1.0, "tp": 1, "fp": 0, "fn": 0,
    }
    # gold EXITED_YE with no decision at all is a false negative
    assert priced["prices"]["ir"]["fas133"]["dev"]["fn"] == 1
    # a claim absent from gold is a false positive
    assert priced["prices"]["cr"]["offsetting"]["dev"]["fp"] == 1
    assert priced["counts"] == {"decided_cells": 7, "gen_records": 1}


def test_fn_census_populates_every_miss():
    skeleton = fn_census(DECISIONS, GOLD)
    assert skeleton == {
        "fx": {"fas133": {UNCLASSIFIED_FN_BUCKET: 1}},
        "ir": {"fas133": {UNCLASSIFIED_FN_BUCKET: 1}},
    }
    # price_round emits the same skeleton with its prices
    assert price_round(DECISIONS, GOLD)["fn_census"] == skeleton
    classified = fn_census(DECISIONS, GOLD, {("1000002_2005", "ir"): "vocabulary_gap"})
    assert classified["ir"]["fas133"] == {"vocabulary_gap": 1}
    assert classified["fx"]["fas133"] == {UNCLASSIFIED_FN_BUCKET: 1}
    try:
        fn_census(DECISIONS, GOLD, {("1000002_2005", "ir"): "not_a_bucket"})
    except ValueError:
        pass
    else:
        raise AssertionError("an unnamed miss bucket classified silently")


def test_unreconciled_fn_buckets_refused(tmp_path=None):
    import tempfile

    priced = price_round(DECISIONS, GOLD)
    entry = _entry(priced)
    empty = dict(
        entry,
        errors={"fp_buckets": entry["errors"]["fp_buckets"], "fn_buckets": {}},
    )
    assert any("fn_buckets" in p for p in validate_entry(empty))
    mismatched = dict(
        entry,
        errors={
            "fp_buckets": entry["errors"]["fp_buckets"],
            "fn_buckets": {"ir": {"fas133": {"vocabulary_gap": 5}}},
        },
    )
    assert any("fn_buckets" in p for p in validate_entry(mismatched))
    with tempfile.TemporaryDirectory() as tmp:
        try:
            append_entry(empty, Path(tmp) / "ledger.jsonl")
        except ValueError:
            pass
        else:
            raise AssertionError("an unpopulated-FN entry appended without refusal")


def test_entry_validates_appends_and_refuses(tmp_path=None):
    import tempfile

    priced = price_round(DECISIONS, GOLD)
    entry = _entry(priced)
    assert validate_entry(entry) == []
    malformed = {k: v for k, v in entry.items() if k != "prices"}
    assert "missing required key: prices" in validate_entry(malformed)
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Path(tmp) / "ledger.jsonl"
        append_entry(entry, ledger)
        assert validate_ledger_file(ledger) == []
        try:
            append_entry(malformed, ledger)
        except ValueError:
            pass
        else:
            raise AssertionError("a malformed entry appended without refusal")
        try:
            append_entry(entry, ledger)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "an entry whose round_id already stands appended without refusal"
            )
        import json

        dup = Path(tmp) / "dup.jsonl"
        dup.write_text(
            json.dumps(entry) + "\n" + json.dumps(entry) + "\n",
            encoding="utf-8",
        )
        assert any(
            "duplicate round_id" in p for p in validate_ledger_file(dup)
        )


def test_append_writes_canonical_line(tmp_path=None):
    import json
    import shutil
    import tempfile

    from classifier.rounds_ledger import DEFAULT_LEDGER_PATH
    from classifier.state_store import verify_ledger_export

    priced = price_round(DECISIONS, GOLD)
    entry = dict(_entry(priced), round_id="fixture-round-canonical")
    entry["frame"] = dict(entry["frame"], run_id="fixture-round-canonical")
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "ledger.jsonl"
        shutil.copyfile(DEFAULT_LEDGER_PATH, scratch)
        before = scratch.read_bytes()
        append_entry(entry, scratch)
        # the standing rows are untouched; exactly one line is added
        lines = scratch.read_text(encoding="utf-8").splitlines()
        standing = before.decode("utf-8").splitlines()
        assert lines[: len(standing)] == standing
        assert len(lines) == len(standing) + 1
        # the appended line is byte-identical to the canonical form
        canonical = json.dumps(entry, sort_keys=True, separators=(",", ":"))
        assert lines[-1] == canonical
        assert validate_ledger_file(scratch) == []
        assert verify_ledger_export(scratch) == []


if __name__ == "__main__":
    test_standing_split()
    test_price_round_hand_computed()
    test_fn_census_populates_every_miss()
    test_unreconciled_fn_buckets_refused()
    test_entry_validates_appends_and_refuses()
    test_append_writes_canonical_line()
    print("test_rounds_ledger: all passed")
