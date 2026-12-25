"""Tests for anchored ENearChain proximity linking (shared middle occurrence)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.index_builder import build_filing_index
from classifier.leaves import EBetween, ENearChain, EFTSQuery, LeafEvaluator
from classifier.formset import compile_form_set


def _eval(text: str, fy: int = 2020) -> LeafEvaluator:
    idx = build_filing_index("1_2020", "acc1", [{"name": "primary", "role": "primary", "text": text}])
    return LeafEvaluator.from_record(idx, fy)


def test_shared_anchor_passes_same_y():
    # Exact same 'swap' at position 3 links 'no' (pos 0) and 'outstanding' (pos 5)
    ev = _eval("no interest rate swap was outstanding at year end.")
    q = EFTSQuery(legs=(ENearChain(("no", "swap", "outstanding"), (5, 5)),))
    assert ev.eval_query(q) is True
    assert ev.leg_anchor_positions(q.legs[0]) == [3]


def test_independent_y_rejected_separate_paragraphs():
    # First 'swap' is near 'no' (no 'outstanding' nearby);
    # Second 'swap' is far away near 'outstanding' (no 'no' nearby).
    text = (
        "no swap existed in section one. "
        + " ".join(["filler"] * 30)
        + " the swap remained outstanding in section two."
    )
    ev = _eval(text)
    q = EFTSQuery(legs=(ENearChain(("no", "swap", "outstanding"), (4, 4)),))
    assert ev.eval_query(q) is False
    assert ev.leg_anchor_positions(q.legs[0]) == []


def test_ordered_chain_enforces_sequence():
    ev_good = _eval("company did not hold interest rate swap contracts outstanding.")
    ev_bad = _eval("outstanding contracts for interest rate swap did not occur.")
    q = EFTSQuery(legs=(ENearChain(("not", "swap", "outstanding"), (8, 8), ordered=True),))
    assert ev_good.eval_query(q) is True
    assert ev_bad.eval_query(q) is False


def test_formset_compiles_near_chain_roundtrip():
    rec = {
        "id": "test-near-chain",
        "class": "ir",
        "era_branches": ["asu2017"],
        "state_claim": "EXPLICIT_NONE",
        "pattern": {
            "form": "test anchored near chain",
            "content": "test",
            "leaf": {
                "legs": [
                    {"near_chain": ["no", "interest rate swap", "outstanding"], "widths": [10, 10], "ordered": False},
                    {"token": "{fy}"},
                ],
                "sentence": {"fy_window": 3},
            },
        },
        "tags": [{"kind": "carriage", "value": "ir"}, {"kind": "state", "value": "EXPLICIT_NONE"}],
        "dictionary": None,
        "slots": None,
        "specimens": [],
        "source": "unit test",
        "price": {},
        "status": "loose",
        "caveats": [],
    }
    fs = compile_form_set([rec])
    f = fs.forms[0]
    assert f.binding is not None
    assert f.binding.sentence_query is not None
    assert isinstance(f.binding.sentence_query.legs[0], ENearChain)


def test_between_beacons_accepts_inside_and_rejects_outside():
    ev_in = _eval("note 7 derivatives begin interest rate swap table end footnote")
    ev_out = _eval("interest rate swap note 7 derivatives begin blank end footnote")
    q = EFTSQuery(legs=(EBetween("begin", "swap", "end", max_width=20),))
    assert ev_in.eval_query(q) is True
    assert ev_out.eval_query(q) is False


def test_between_respects_max_width():
    text = "begin " + " ".join(["pad"] * 30) + " swap end"
    ev = _eval(text)
    assert ev.eval_query(EFTSQuery(legs=(EBetween("begin", "swap", "end", max_width=10),))) is False
    assert ev.eval_query(EFTSQuery(legs=(EBetween("begin", "swap", "end", max_width=50),))) is True


def test_formset_compiles_between_roundtrip():
    rec = {
        "id": "test-between",
        "class": "ir",
        "era_branches": ["asu2017"],
        "state_claim": "EXITED_YE",
        "pattern": {
            "form": "test beacon between",
            "content": "test",
            "leaf": {"legs": [{"between": ["begin", "terminated", "end"], "max_width": 40}]},
        },
        "tags": [{"kind": "carriage", "value": "ir"}, {"kind": "state", "value": "EXITED_YE"}],
        "dictionary": None,
        "slots": None,
        "specimens": [],
        "source": "unit test",
        "price": {},
        "status": "loose",
        "caveats": [],
    }
    fs = compile_form_set([rec])
    assert isinstance(fs.forms[0].binding.query.legs[0], EBetween)


if __name__ == "__main__":
    test_shared_anchor_passes_same_y()
    test_independent_y_rejected_separate_paragraphs()
    test_ordered_chain_enforces_sequence()
    test_formset_compiles_near_chain_roundtrip()
    test_between_beacons_accepts_inside_and_rejects_outside()
    test_between_respects_max_width()
    test_formset_compiles_between_roundtrip()
    print("test_near_chain: all passed")
