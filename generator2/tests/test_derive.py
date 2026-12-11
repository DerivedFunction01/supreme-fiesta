"""derive.py: backward derivation — requirements derive their
antecedents (persona pins, plan legs, anchor), the derived plan is
verified against the state channel before it returns, and an
unsatisfiable requirement set refuses with the contradiction
named. Absence and explicit non-use stay distinct."""

from __future__ import annotations

import pytest

from generator2 import generate
from generator2.contracts import (
    ActionKind,
    EraId,
    NonuseSemantics,
    PositionState,
    Request,
    RequiredFact,
    RiskClass,
)
from generator2.cooccurrence import AndExpr, CooccurrenceSpec, LegExpr, NotExpr
from generator2.records import Refusal


def _origin_value(plan) -> str:
    return getattr(plan.origin, "value", plan.origin)


def test_expired_requirement_derives_antecedents() -> None:
    req = Request(
        era=EraId.OFFSETTING_ASU,
        persona="manufacturer",
        requirements=(
            RequiredFact(risk_class=RiskClass.IR, behavior="expired", anchor_year=2015),
        ),
    )
    spec = generate.generate(req, 7)
    assert _origin_value(spec.plan) == "derived"
    assert spec.plan.derived_from == req.requirements
    kinds = [leg.kind for leg in spec.plan.legs if leg.risk_class is RiskClass.IR]
    assert kinds == [ActionKind.INITIATE, ActionKind.EXIT]
    assert RiskClass.IR in spec.plan.none_at_anchor
    assert spec.state.class_state(RiskClass.IR) is PositionState.EXITED_YE
    # The derivation pins the persona fields it depends on.
    assert {"fiscal_year", "era"} <= set(spec.persona.pinned)
    assert spec.state.fiscal_year == 2015


def test_dedesignated_requirement_derives_event_leg() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="airline",
        requirements=(
            RequiredFact(
                risk_class=RiskClass.FX, behavior="dedesignated", anchor_year=2010
            ),
        ),
    )
    spec = generate.generate(req, 3)
    dedes = [
        leg
        for leg in spec.plan.legs
        if leg.kind is ActionKind.DEDESIGNATE and leg.risk_class is RiskClass.FX
    ]
    assert dedes and dedes[0].event_form == "dedesignation-event"
    assert any(
        p.risk_class is RiskClass.FX and p.dedesignated for p in spec.state.positions
    )


def test_active_requirement_pins_exposure() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(
            RequiredFact(risk_class=RiskClass.IR, target_state=PositionState.ACTIVE_YE),
        ),
    )
    spec = generate.generate(req, 5)
    assert any(
        p.risk_class is RiskClass.IR and p.state is PositionState.ACTIVE_YE
        for p in spec.state.positions
    )
    assert any(e.risk_class is RiskClass.IR for e in spec.persona.exposures)


def test_nonuse_and_absence_stay_distinct() -> None:
    nonuse = generate.generate(
        Request(
            era=EraId.FAS161,
            persona="manufacturer",
            requirements=(RequiredFact(risk_class=RiskClass.CR, behavior="nonuse"),),
        ),
        5,
    )
    assert [leg.kind for leg in nonuse.plan.legs] == [ActionKind.NONUSE]
    assert nonuse.state.nonuse[RiskClass.CR] is NonuseSemantics.DID_NOT_HOLD
    assert all(p.risk_class is not RiskClass.CR for p in nonuse.state.positions)

    absence = generate.generate(
        Request(
            era=EraId.FAS161,
            persona="manufacturer",
            requirements=(RequiredFact(risk_class=RiskClass.CR, behavior="absence"),),
        ),
        5,
    )
    # Absence is kept distinct from explicit non-use: no leg at
    # all, and no non-use semantics recorded.
    assert absence.plan.legs == ()
    assert RiskClass.CR not in absence.state.nonuse
    assert all(p.risk_class is not RiskClass.CR for p in absence.state.positions)


def test_ir_dedesignated_requirement_derives_swap_antecedent() -> None:
    # The IR dedesignation stock speaks only of the swap (its
    # carriers pin it): the derivation draws the antecedent
    # against the dedesignation stock itself, so the event leg
    # renders and the position stands dedesignated.
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(
            RequiredFact(
                risk_class=RiskClass.IR, behavior="dedesignated", anchor_year=2010
            ),
        ),
    )
    spec = generate.generate(req, 3)
    dedes = [
        leg
        for leg in spec.plan.legs
        if leg.kind is ActionKind.DEDESIGNATE and leg.risk_class is RiskClass.IR
    ]
    assert dedes and dedes[0].instrument == "interest_rate_swap"
    assert any(
        p.risk_class is RiskClass.IR and p.dedesignated for p in spec.state.positions
    )


def test_ir_dedesignated_pre2001_names_the_carrier_gap() -> None:
    # IR carries no dedesignation carrier at all pre2001 (the
    # R-B6 substance forms are unstocked there): the derivation
    # refuses with the gap named and invents no carrier.
    req = Request(
        era=EraId.PRE2001,
        persona="manufacturer",
        requirements=(
            RequiredFact(
                risk_class=RiskClass.IR, behavior="dedesignated", anchor_year=1999
            ),
        ),
    )
    with pytest.raises(Refusal, match="no attested dedesignation carrier"):
        generate.generate(req, 3)


def test_gen_requirements_derive_all_four_states() -> None:
    # GEN held / inactive / dedesignated / exited, requirements-
    # first: the antecedent draw is the generic pool, a nonuse
    # leg places and fills no instrument, and the event forms
    # stand on their generic carriers.
    held = generate.generate(
        Request(
            era=EraId.FAS161,
            persona="manufacturer",
            requirements=(
                RequiredFact(
                    risk_class=RiskClass.GEN, target_state=PositionState.ACTIVE_YE
                ),
            ),
        ),
        5,
    )
    assert held.state.gen_truth
    assert not held.state.positions_for(RiskClass.GEN)

    inactive = generate.generate(
        Request(
            era=EraId.PRE2001,
            persona="manufacturer",
            requirements=(RequiredFact(risk_class=RiskClass.GEN, behavior="nonuse"),),
        ),
        5,
    )
    assert [leg.kind for leg in inactive.plan.legs] == [ActionKind.NONUSE]
    assert inactive.state.nonuse[RiskClass.GEN] is NonuseSemantics.DID_NOT_HOLD
    assert not inactive.state.positions

    dedesignated = generate.generate(
        Request(
            era=EraId.PRE2001,
            persona="manufacturer",
            requirements=(
                RequiredFact(risk_class=RiskClass.GEN, behavior="dedesignated"),
            ),
        ),
        5,
    )
    assert any(
        p.risk_class is RiskClass.GEN and p.dedesignated
        for p in dedesignated.state.positions
    )

    exited = generate.generate(
        Request(
            era=EraId.PRE2001,
            persona="manufacturer",
            requirements=(
                RequiredFact(
                    risk_class=RiskClass.GEN, target_state=PositionState.EXITED_YE
                ),
            ),
        ),
        5,
    )
    assert exited.state.class_state(RiskClass.GEN) is PositionState.EXITED_YE


def test_gen_change_requirement_refuses_with_the_gap_named() -> None:
    # Gen x change is empty in the stock: the derivation refuses
    # honestly, naming the missing form, and manufactures none.
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(RequiredFact(risk_class=RiskClass.GEN, behavior="increase"),),
    )
    with pytest.raises(Refusal, match="gen x change is empty"):
        generate.generate(req, 3)


def test_cooccurrence_demand_is_discharged_by_the_derivation() -> None:
    # A conjunction demand riding a requirements-first request:
    # the derivation derives the uncovered class's holding and
    # keeps the forbidden class positionless, then verifies the
    # whole spec against the computed record.
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(
            RequiredFact(risk_class=RiskClass.IR, target_state=PositionState.ACTIVE_YE),
        ),
        cooccurrence=CooccurrenceSpec(
            root=AndExpr(
                (
                    LegExpr(RiskClass.IR, "position"),
                    LegExpr(RiskClass.CP, "position"),
                    NotExpr(LegExpr(RiskClass.CR, "position")),
                )
            )
        ),
    )
    spec = generate.generate(req, 5)
    assert spec.state.class_state(RiskClass.CP) is PositionState.ACTIVE_YE
    assert not spec.state.positions_for(RiskClass.CR)
    assert spec.state.nonuse[RiskClass.CR] is NonuseSemantics.DID_NOT_HOLD


def test_cooccurrence_demand_contradicting_facts_refuses() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(
            RequiredFact(risk_class=RiskClass.CP, target_state=PositionState.EXITED_YE),
        ),
        cooccurrence=CooccurrenceSpec(root=LegExpr(RiskClass.CP, "position")),
    )
    with pytest.raises(Refusal, match="does not discharge"):
        generate.generate(req, 3)


def test_unsatisfiable_two_anchor_years() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="airline",
        requirements=(
            RequiredFact(risk_class=RiskClass.FX, behavior="expired", anchor_year=2010),
            RequiredFact(risk_class=RiskClass.IR, behavior="expired", anchor_year=2012),
        ),
    )
    with pytest.raises(Refusal, match="contradictory requirements"):
        generate.generate(req, 3)


def test_unsatisfiable_anchor_outside_registers() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="airline",
        requirements=(
            RequiredFact(
                risk_class=RiskClass.IR,
                target_state=PositionState.ACTIVE_YE,
                anchor_year=1975,
            ),
        ),
    )
    with pytest.raises(Refusal, match="no era register covers fiscal year 1975"):
        generate.generate(req, 3)


def test_unsatisfiable_unknown_behavior() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(RequiredFact(risk_class=RiskClass.CR, behavior="did_not_hold"),),
    )
    with pytest.raises(Refusal, match="is not a behavior"):
        generate.generate(req, 3)


def test_unsatisfiable_two_target_states_one_class() -> None:
    req = Request(
        era=EraId.FAS161,
        persona="manufacturer",
        requirements=(
            RequiredFact(risk_class=RiskClass.IR, target_state=PositionState.ACTIVE_YE),
            RequiredFact(risk_class=RiskClass.IR, target_state=PositionState.EXITED_YE),
        ),
    )
    with pytest.raises(Refusal):
        generate.generate(req, 3)
