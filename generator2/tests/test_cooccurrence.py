"""CooccurrenceSpec: priced widths and state proofs (spec §3.5)."""

from __future__ import annotations

import pytest

from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    NonuseSemantics,
    RiskClass,
)
from generator2.cooccurrence import (
    AndExpr,
    CooccurrenceSpec,
    LegExpr,
    NearPair,
    NotExpr,
    describe_jobs,
    prove,
)
from generator2.records import Refusal
from generator2.state import build_state


def test_near_widths_are_the_priced_set() -> None:
    for width in (6, 8, 10, 15, 20, 35):
        assert NearPair("notional", "fair value", width).width == width
    with pytest.raises(Refusal, match="not a priced width"):
        NearPair("notional", "fair value", 7)


def test_prove_conjunction_and_not(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.IR,
                instrument="interest_rate_swap",
            ),
        )
    )
    record = build_state(persona, plan)
    spec = CooccurrenceSpec(
        root=AndExpr(
            children=(
                LegExpr(RiskClass.IR, "position"),
                NotExpr(LegExpr(RiskClass.CR, "position")),
            )
        ),
        near_pairs=(NearPair("notional", "fair value", 15),),
    )
    result = prove(spec, record)
    assert result.ok
    assert result.near_pair_obligations == spec.near_pairs

    failing = prove(CooccurrenceSpec(root=LegExpr(RiskClass.FX, "position")), record)
    assert not failing.ok and failing.failures


def test_prove_gen_position_reads_the_gen_truth(persona) -> None:
    # GEN's position presence is the gen truth (M6): a generic
    # holding proves a gen position leg and defeats a gen absence
    # leg, although no GEN position is ever placed.
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.GEN,
                instrument="generic_swap",
            ),
        )
    )
    record = build_state(persona, plan)
    assert record.gen_truth and not record.positions_for(RiskClass.GEN)
    assert prove(CooccurrenceSpec(root=LegExpr(RiskClass.GEN, "position")), record).ok
    assert not prove(CooccurrenceSpec(root=LegExpr(RiskClass.GEN, "absent")), record).ok

    nonuse = build_state(
        persona,
        ActionPlan(
            legs=(
                ActionLeg(
                    kind=ActionKind.NONUSE,
                    risk_class=RiskClass.GEN,
                    nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
                ),
            )
        ),
    )
    assert prove(CooccurrenceSpec(root=LegExpr(RiskClass.GEN, "absent")), nonuse).ok


def test_describe_jobs_flattens_required_legs() -> None:
    spec = CooccurrenceSpec(
        root=AndExpr(
            children=(
                LegExpr(RiskClass.IR, "position"),
                NotExpr(LegExpr(RiskClass.CR, "position")),
            )
        )
    )
    jobs = {(j.risk_class, j.presence) for j in describe_jobs(spec)}
    assert jobs == {(RiskClass.IR, "position"), (RiskClass.CR, "absent")}
