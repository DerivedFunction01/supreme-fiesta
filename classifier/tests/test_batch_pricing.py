"""Fictional-fixture tests for classifier/jobs/batch_pricing.py:
the batch pricing mode of the §12 contract — one combined
evaluation of baseline plus candidates, per-leaf marginal
TP/FP/FN equal to the leaves' standalone prices, an overlapping
pair in the conflict set with non-additive marginals, the
lexicon channel moving a claim-free cell while the batch
certifies nothing, and the candidate_batch_id binding the
frozen manifest."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.core import classify_filing
from classifier.formset import compile_form_set
from classifier.index_builder import build_filing_index
from classifier.jobs.batch_pricing import (
    candidate_batch_id,
    freeze_manifest,
    run_batch,
)
from classifier.rounds_ledger import price_round

ERAS = ["pre133", "fas133", "fas161", "offsetting", "asu2017"]
RUN_ID = "fixture-batch-test"


def _form(fid, cls, claim, phrase, instrument):
    return {
        "id": fid,
        "class": cls,
        "era_branches": list(ERAS),
        "state_claim": claim,
        "pattern": {
            "form": "leaf",
            "leaf": {"legs": [{"phrase": phrase}], "or_series": []},
        },
        "tags": [
            {"kind": "instrument", "value": instrument},
            {"kind": "state", "value": claim},
        ],
        "dictionary": None,
        "slots": None,
        "specimens": [],
        "source": "the batch test's fixture forms",
        "price": {},
        "status": "loose",
    }


BASELINE = [
    _form(
        "batch-base-ir-swaps", "ir", "ACTIVE_YE",
        "interest rate swap", "interest rate swap",
    )
]
CANDIDATES = [
    _form(
        "batch-cand-fx-forwards", "fx", "ACTIVE_YE",
        "foreign currency forwards", "foreign currency forwards",
    ),
    _form(
        "batch-cand-ir-notional", "ir", "ACTIVE_YE",
        "notional amount", "notional amount",
    ),
    _form(
        "batch-cand-ir-options", "ir", "ACTIVE_YE",
        "currency option", "currency option",
    ),
    _form(
        "batch-cand-gen-portfolio", "gen", "EXPLICIT_NONE",
        "intergalactic treasury notes", "swaps portfolio",
    ),
]
TEXTS = {
    "1000020_2021": (
        "The company enters into interest rate swap agreements "
        "to hedge variable rate debt."
    ),
    "1000021_2019": (
        "The company enters into foreign currency forwards to "
        "manage transaction exposure."
    ),
    "1000022_1998": (
        "The company holds currency option contracts and reports "
        "a notional amount of 40 million."
    ),
    "1000023_2020": "The company reviews its swaps portfolio quarterly.",
}
RECORDS = [
    build_filing_index(
        key,
        "000" + key.replace("_", "") + "000001",
        [{"role": "primary", "name": "p.txt", "text": text}],
    )
    for key, text in TEXTS.items()
]
GOLD = {
    ("1000020_2021", "ir"): "ACTIVE_YE",
    ("1000021_2019", "fx"): "ACTIVE_YE",
    ("1000022_1998", "ir"): "ACTIVE_YE",
    ("1000023_2020", "ir"): "NON_MENTION",
}
REPORT = run_batch(RECORDS, BASELINE, CANDIDATES, GOLD, RUN_ID)
LEAVES = {leaf["form_id"]: leaf for leaf in REPORT["leaves"]}


def _total(leaf, field):
    return sum(
        cell[field]
        for eras in leaf["marginal"].values()
        for splits in eras.values()
        for cell in splits.values()
    )


def test_marginals_equal_standalone_prices():
    base_set = compile_form_set(BASELINE)
    base_decisions = [
        d for rec in RECORDS for d in classify_filing(rec, base_set, RUN_ID)
    ]
    base_prices = price_round(base_decisions, GOLD)["prices"]
    assert REPORT["baseline"]["prices"] == base_prices
    for fid in ("batch-cand-fx-forwards", "batch-cand-ir-options"):
        record = next(c for c in CANDIDATES if c["id"] == fid)
        side_set = compile_form_set([*BASELINE, record])
        side_decisions = [
            d for rec in RECORDS for d in classify_filing(rec, side_set, RUN_ID)
        ]
        side_prices = price_round(side_decisions, GOLD)["prices"]
        for cls in set(base_prices) | set(side_prices):
            for era in set(base_prices.get(cls, {})) | set(side_prices.get(cls, {})):
                for split in ("dev", "oos"):
                    base_cell = base_prices.get(cls, {}).get(era, {}).get(split, {})
                    side_cell = side_prices.get(cls, {}).get(era, {}).get(split, {})
                    batch_cell = (
                        LEAVES[fid]["marginal"].get(cls, {}).get(era, {}).get(split, {})
                    )
                    for field in ("tp", "fp", "fn"):
                        assert batch_cell.get(field, 0) == side_cell.get(
                            field, 0
                        ) - base_cell.get(field, 0), (fid, cls, era, split, field)


def test_conflict_set_names_the_shared_flip():
    fx = LEAVES["batch-cand-fx-forwards"]
    assert (_total(fx, "tp"), _total(fx, "fp"), _total(fx, "fn")) == (1, 0, -1)
    assert [(c["key"], c["class"]) for c in fx["flipped_cells"]] == [
        ("1000021_2019", "fx")
    ]
    for fid in ("batch-cand-ir-options", "batch-cand-ir-notional"):
        leaf = LEAVES[fid]
        assert (_total(leaf, "tp"), _total(leaf, "fn")) == (1, -1)
        assert [(c["key"], c["class"]) for c in leaf["flipped_cells"]] == [
            ("1000022_1998", "ir")
        ]
    assert len(REPORT["conflict_set"]) == 1
    conflict = REPORT["conflict_set"][0]
    assert set(conflict["leaves"]) == {
        "batch-cand-ir-options",
        "batch-cand-ir-notional",
    }
    assert conflict["cells"] == [{"key": "1000022_1998", "class": "ir"}]
    # Non-additivity: the pair's marginals sum to 2 TP; the joint
    # price of the promoted pair is 1 TP.
    joint_set = compile_form_set(
        [
            *BASELINE,
            next(c for c in CANDIDATES if c["id"] == "batch-cand-ir-options"),
            next(c for c in CANDIDATES if c["id"] == "batch-cand-ir-notional"),
        ]
    )
    base_set = compile_form_set(BASELINE)
    base_tp = sum(
        cell["tp"]
        for eras in price_round(
            [d for rec in RECORDS for d in classify_filing(rec, base_set, RUN_ID)],
            GOLD,
        )["prices"].values()
        for splits in eras.values()
        for cell in splits.values()
    )
    joint_tp = sum(
        cell["tp"]
        for eras in price_round(
            [d for rec in RECORDS for d in classify_filing(rec, joint_set, RUN_ID)],
            GOLD,
        )["prices"].values()
        for splits in eras.values()
        for cell in splits.values()
    )
    assert joint_tp - base_tp == 1


def test_lexicon_channel_certifies_nothing():
    record_d = next(r for r in RECORDS if r["key"] == "1000023_2020")
    base_set = compile_form_set(BASELINE)
    combined_set = compile_form_set([*BASELINE, *CANDIDATES])
    alone = {d["class"]: d for d in classify_filing(record_d, base_set, RUN_ID)}
    combined = {
        d["class"]: d for d in classify_filing(record_d, combined_set, RUN_ID)
    }
    assert alone["ir"]["state"] == "UNSPLIT_MENTION"
    assert combined["ir"]["state"] == "NON_MENTION"
    gen = LEAVES["batch-cand-gen-portfolio"]
    assert all(_total(gen, f) == 0 for f in ("tp", "fp", "fn"))
    assert gen["flipped_cells"] == []
    assert not any(
        c["key"] == "1000023_2020"
        for leaf in LEAVES.values()
        for c in leaf["flipped_cells"]
    )
    assert "controls" not in REPORT
    assert REPORT["certification_exclusion"]


def test_batch_id_binds_the_freeze():
    manifest = freeze_manifest(CANDIDATES)
    assert candidate_batch_id(manifest) == REPORT["candidate_batch_id"]
    edited = [dict(CANDIDATES[0], price={"screen": "moved"}), *CANDIDATES[1:]]
    assert candidate_batch_id(freeze_manifest(edited)) != candidate_batch_id(manifest)
    try:
        run_batch(
            RECORDS,
            BASELINE,
            [dict(CANDIDATES[0], id="batch-base-ir-swaps")],
            GOLD,
            RUN_ID,
        )
        raise AssertionError("a baseline collision was not refused")
    except ValueError:
        pass


if __name__ == "__main__":
    test_marginals_equal_standalone_prices()
    test_conflict_set_names_the_shared_flip()
    test_lexicon_channel_certifies_nothing()
    test_batch_id_binds_the_freeze()
    print("test_batch_pricing: all passed")
