"""Step 5's leg-2 chains over specimen bodies, assembled exactly
as the campaign assembles them (proof.build_batch + stage-b's
run_chain): each priced family fires on its positive specimen
and refuses its named trap.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from derivative_user.engine.families import proof, proofchains, proofplan
from derivative_user.engine.families.stageb import run_chain

COMPILED_PATH = Path(__file__).resolve().parents[4] / "census" / "stage-a-compiled.json"


def evaluate(chain, body: str) -> bool:
    compiled = proofplan.load_compiled(COMPILED_PATH)
    patterns = proof.all_slot_patterns(compiled)
    store = proof.build_batch([("doc-1", body)], patterns)
    try:
        result = run_chain(chain, store.provider())
    finally:
        store.close()
    return "doc-1" in result.documents


def para(*sentences: str) -> str:
    return "<p>" + " ".join(sentences) + "</p>"


class TerminationTests(unittest.TestCase):
    def test_combination_fires_on_terminated_swap(self) -> None:
        body = para("The interest rate swap was terminated during the year.")
        self.assertTrue(evaluate(proofchains.termination_combination(), body))

    def test_combination_refuses_held_swap(self) -> None:
        body = para("The interest rate swap remained outstanding at year end.")
        self.assertFalse(evaluate(proofchains.termination_combination(), body))

    def test_none_at_anchor(self) -> None:
        body = para("None of the swaps were outstanding at December 31.")
        self.assertTrue(evaluate(proofchains.none_at_anchor(), body))
        self.assertTrue(evaluate(proofchains.nu_absence_chain(_compiled()), body))


class Mc1Tests(unittest.TestCase):
    def test_two_distinct_anchors_fire(self) -> None:
        body = para(
            "The swap agreements had an aggregate notional amount and "
            "were designated as cash flow hedges at year end."
        )
        self.assertTrue(evaluate(proofchains.mc1_ir(), body))

    def test_one_anchor_refuses(self) -> None:
        body = para("The swap had a notional amount at year end.")
        self.assertFalse(evaluate(proofchains.mc1_ir(), body))


class AociTests(unittest.TestCase):
    LIVE = para(
        "Amounts reclassified from accumulated other comprehensive "
        "income into earnings are reported in interest expense."
    )
    RESIDUE = para(
        "During the year the company settled its interest rate swap.",
        "The deferred gains in accumulated other comprehensive income "
        "will be amortized into earnings over the remaining term.",
    )

    def test_live_fires_live_only(self) -> None:
        self.assertTrue(evaluate(proofchains.aoci_live(), self.LIVE))
        self.assertFalse(evaluate(proofchains.aoci_residue(), self.LIVE))

    def test_residue_fires_on_settled_swap_amortization(self) -> None:
        self.assertTrue(evaluate(proofchains.aoci_residue(), self.RESIDUE))


class TrapTests(unittest.TestCase):
    def test_issuer_side_fires_on_liability_classification(self) -> None:
        body = para(
            "The warrants are classified as liabilities and are "
            "measured at fair value each period."
        )
        self.assertTrue(evaluate(proofchains.issuer_side(), body))

    def test_issuer_side_refuses_equity_classification(self) -> None:
        body = para(
            "The warrants are classified within stockholders equity "
            "and are not remeasured."
        )
        self.assertFalse(evaluate(proofchains.issuer_side(), body))

    def test_npns_election_detected_and_not_a_termination(self) -> None:
        body = para(
            "The company elected the normal purchases and normal "
            "sales exception for these power contracts."
        )
        self.assertTrue(evaluate(proofchains.npns_election(), body))
        self.assertFalse(evaluate(proofchains.termination_combination(), body))

    def test_futures_stance_fires_on_party_language(self) -> None:
        body = para(
            "The company enters into futures contracts to hedge "
            "price risk in its operations."
        )
        self.assertTrue(evaluate(proofchains.futures_stance(), body))

    def test_futures_stance_fenced_by_cftc_mention(self) -> None:
        body = para(
            "The company enters into futures contracts subject to "
            "regulation by the Commodity Futures Trading Commission."
        )
        self.assertFalse(evaluate(proofchains.futures_stance(), body))

    def test_permission_and_potential_forms(self) -> None:
        permission = para(
            "The company is authorized to enter into swap agreements "
            "under its risk policy."
        )
        self.assertTrue(evaluate(proofchains.nu_permission(), permission))
        potential = para(
            "From time to time, the company may enter into futures contracts."
        )
        self.assertTrue(evaluate(proofchains.nu_potential(), potential))


def _compiled() -> dict:
    return proofplan.load_compiled(COMPILED_PATH)


if __name__ == "__main__":
    unittest.main()
