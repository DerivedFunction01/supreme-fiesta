"""Contract semantics (spec §3.1–§3.3)."""

from __future__ import annotations

import pytest

from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    ArmsMix,
    NonuseSemantics,
    Persona,
    PlanOrigin,
    PositionState,
    Request,
    RequiredFact,
    RiskClass,
)


def test_nonuse_requires_distinguished_semantics() -> None:
    with pytest.raises(ValueError, match="distinguish its semantics"):
        ActionLeg(kind=ActionKind.NONUSE, risk_class=RiskClass.IR)
    leg = ActionLeg(
        kind=ActionKind.NONUSE,
        risk_class=RiskClass.IR,
        nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
    )
    assert leg.nonuse_semantics is NonuseSemantics.DID_NOT_HOLD


def test_stated_zero_is_not_nonuse() -> None:
    with pytest.raises(ValueError, match="stated zero is not a NONUSE"):
        ActionLeg(
            kind=ActionKind.NONUSE,
            risk_class=RiskClass.IR,
            nonuse_semantics=NonuseSemantics.ABSENCE,
            states_zero=True,
        )


def test_dedesignate_is_event_form_only() -> None:
    with pytest.raises(ValueError, match="event form only"):
        ActionLeg(
            kind=ActionKind.DEDESIGNATE,
            risk_class=RiskClass.IR,
            instrument="interest_rate_swap",
        )
    leg = ActionLeg(
        kind=ActionKind.DEDESIGNATE,
        risk_class=RiskClass.IR,
        instrument="interest_rate_swap",
        event_form="dedesignation-upon-credit-deterioration",
    )
    assert leg.event_form is not None
    with pytest.raises(ValueError, match="DEDESIGNATE legs only"):
        ActionLeg(
            kind=ActionKind.HOLD,
            risk_class=RiskClass.IR,
            instrument="interest_rate_swap",
            event_form="some-form",
        )


def test_position_kinds_require_a_composition() -> None:
    with pytest.raises(ValueError, match="must name its composition"):
        ActionLeg(kind=ActionKind.INITIATE, risk_class=RiskClass.FX)


def test_request_documents_rule(persona) -> None:
    Request(era=persona.era, persona=persona)
    with pytest.raises(ValueError, match="docsets"):
        Request(era=persona.era, persona=persona, documents=2)


def test_required_facts_state_state_or_behavior() -> None:
    fact = RequiredFact(
        risk_class=RiskClass.IR,
        target_state=PositionState.EXITED_YE,
        behavior="expired",
        anchor_year=2019,
    )
    assert fact.anchor_year == 2019
    with pytest.raises(ValueError, match="target state or a behavior"):
        RequiredFact(risk_class=RiskClass.IR)


def test_request_carries_requirements(persona) -> None:
    fact = RequiredFact(
        risk_class=RiskClass.IR,
        target_state=PositionState.EXITED_YE,
        behavior="expired",
        anchor_year=2019,
    )
    request = Request(era=persona.era, persona=persona, requirements=(fact,))
    assert request.requirements == (fact,)


def test_persona_pinned_fields_are_marked(persona) -> None:
    pinned = Persona(
        name=persona.name,
        ticker=persona.ticker,
        archetype_id=persona.archetype_id,
        industry_family=persona.industry_family,
        fiscal_year=2019,
        era=persona.era,
        pinned=frozenset({"fiscal_year", "name"}),
    )
    assert pinned.is_pinned("fiscal_year")
    assert not pinned.is_pinned("subject_form")
    with pytest.raises(ValueError, match="no persona field"):
        Persona(
            name=persona.name,
            ticker=persona.ticker,
            archetype_id=persona.archetype_id,
            industry_family=persona.industry_family,
            fiscal_year=2019,
            era=persona.era,
            pinned=frozenset({"nope"}),
        )


def test_plan_origin_drawn_or_derived() -> None:
    fact = RequiredFact(
        risk_class=RiskClass.IR,
        target_state=PositionState.EXITED_YE,
        behavior="expired",
        anchor_year=2019,
    )
    assert ActionPlan().origin is PlanOrigin.DRAWN
    derived = ActionPlan(origin=PlanOrigin.DERIVED, derived_from=(fact,))
    assert derived.derived_from == (fact,)
    with pytest.raises(ValueError, match="names the required facts"):
        ActionPlan(origin=PlanOrigin.DERIVED)
    with pytest.raises(ValueError, match="no derivation facts"):
        ActionPlan(derived_from=(fact,))


def test_arms_mix_weights() -> None:
    with pytest.raises(ValueError, match="at least one arm"):
        ArmsMix(content=0.0, falsepos=0.0, contexts=0.0)
    with pytest.raises(ValueError, match="non-negative"):
        ArmsMix(content=-1.0)
