"""Fictional unit tests for the 3 Round 55 EXITED_YE ENearChain bindings."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from classifier.boilerplate import boilerplate_sentence_indices
from classifier.formset import compile_form_set
from classifier.index_builder import build_filing_index
from classifier.leaves import ENearChain, LeafEvaluator

FORMS_DIR = ROOT / "classifier" / "forms"
TARGET_FILES = (
    "eq-gen2-6m-issuer-prides-settlement.json",
    "fx-gen2-6m-t10-anchor-pair.json",
    "fx-gen2-6m-t15-acquisition-forward.json",
)


def _load(fname: str) -> dict:
    return json.loads((FORMS_DIR / fname).read_text(encoding="utf-8"))


def _eval_text(text: str, fy: int = 2016) -> tuple[dict, LeafEvaluator]:
    rec = build_filing_index("100001_2016", "acc_fictional", [{"name": "primary", "role": "primary", "text": text}])
    return rec, LeafEvaluator.from_record(rec, fy)


def test_all_three_compile_as_near_chain_loose_exited_ye() -> None:
    recs = [_load(f) for f in TARGET_FILES]
    fs = compile_form_set(recs)
    assert len(fs.forms) == 3
    for form in fs.forms:
        assert form.state_claim == "EXITED_YE"
        assert form.status == "loose"
        assert form.binding is not None
        assert form.binding.sentence_query is not None
        assert isinstance(form.binding.sentence_query.legs[0], ENearChain)


def test_eq_prides_settlement_positive_and_separated_negative() -> None:
    fs = compile_form_set([_load("eq-gen2-6m-issuer-prides-settlement.json")])
    leg = fs.forms[0].binding.sentence_query.legs[0]
    _, ev_pos = _eval_text(
        "During 2016 the PRIDES financing purchase contract settled in newly issued shares at maturity."
    )
    assert ev_pos.eval_query(fs.forms[0].binding.sentence_query) is True
    assert ev_pos.leg_anchor_positions(leg)

    pad = " ".join(["filler"] * 30)
    _, ev_neg = _eval_text(f"The PRIDES program began earlier. {pad} The purchase contract remained unmentioned. {pad} Another debt settled.")
    assert ev_neg.eval_query(fs.forms[0].binding.sentence_query) is False


def test_fx_t10_anchor_pair_positive_and_separated_negative() -> None:
    fs = compile_form_set([_load("fx-gen2-6m-t10-anchor-pair.json")])
    _, ev_pos = _eval_text(
        "We used forward contracts against foreign receivables during 2005 with no open contracts at year end."
    )
    assert ev_pos.eval_query(fs.forms[0].binding.sentence_query) is True

    pad = " ".join(["filler"] * 30)
    _, ev_neg = _eval_text(f"Forward hedging existed in 2005. {pad} Trade receivables grew. {pad} There were no open contracts in a separate note.")
    assert ev_neg.eval_query(fs.forms[0].binding.sentence_query) is False


def test_fx_t15_acquisition_forward_positive_and_boilerplate_tag() -> None:
    rec = _load("fx-gen2-6m-t15-acquisition-forward.json")
    fs = compile_form_set([rec])
    _, ev_pos = _eval_text(
        "A forward contract hedged the acquisition purchase price and the realized gain remained in 2010 results."
    )
    assert ev_pos.eval_query(fs.forms[0].binding.sentence_query) is True

    idx_bp, _ = _eval_text(
        "From time to time we may enter into a forward contract for an acquisition with realized amounts noted."
    )
    bp_labels = rec["pattern"]["leaf"]["exclude_boilerplate"]
    assert 0 in boilerplate_sentence_indices(idx_bp, labels=bp_labels)


if __name__ == "__main__":
    test_all_three_compile_as_near_chain_loose_exited_ye()
    test_eq_prides_settlement_positive_and_separated_negative()
    test_fx_t10_anchor_pair_positive_and_separated_negative()
    test_fx_t15_acquisition_forward_positive_and_boilerplate_tag()
    print("PASS test_exited_ye_bindings (4/4)")
