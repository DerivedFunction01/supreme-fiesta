"""StateRecord computation and projections (spec §3.4)."""

from __future__ import annotations

import pytest

from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    NonuseSemantics,
    PositionState,
    RiskClass,
)
from generator2.records import Refusal
from generator2.state import (
    Corroboration,
    DesignationStatus,
    ListSlotProof,
    build_state,
)


def _leg(kind: ActionKind, rc: RiskClass, instrument: str = "interest_rate_swap"):
    return ActionLeg(kind=kind, risk_class=rc, instrument=instrument)


def test_initiate_places_an_active_position(persona) -> None:
    plan = ActionPlan(legs=(_leg(ActionKind.INITIATE, RiskClass.IR),))
    record = build_state(persona, plan)
    assert len(record.positions) == 1
    assert record.class_state(RiskClass.IR) is PositionState.ACTIVE_YE
    assert record.proofs is not None and record.proofs.derivative_present
    assert record.proofs.realization == ("use",)


def test_exit_needs_the_none_at_anchor_component(persona) -> None:
    legs = (
        _leg(ActionKind.INITIATE, RiskClass.IR),
        _leg(ActionKind.EXIT, RiskClass.IR),
    )
    unproved = build_state(persona, ActionPlan(legs=legs))
    pos = unproved.positions[0]
    assert pos.terminated and pos.state is PositionState.ACTIVE_YE

    proved = build_state(
        persona,
        ActionPlan(legs=legs, none_at_anchor=frozenset({RiskClass.IR})),
    )
    assert proved.positions[0].state is PositionState.EXITED_YE
    assert proved.class_state(RiskClass.IR) is PositionState.EXITED_YE


def test_dedesignated_is_a_flag_not_a_designation_status(persona) -> None:
    plan = ActionPlan(
        legs=(
            _leg(ActionKind.INITIATE, RiskClass.IR),
            ActionLeg(
                kind=ActionKind.DEDESIGNATE,
                risk_class=RiskClass.IR,
                instrument="interest_rate_swap",
                event_form="dedesignation-upon-credit-deterioration",
            ),
        )
    )
    pos = build_state(persona, plan).positions[0]
    assert pos.dedesignated is True
    # Not-designated and dedesignated never merge (R-B6).
    assert pos.designation is DesignationStatus.NOT_DESIGNATED


def test_nonuse_states_no_position(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.NONUSE,
                risk_class=RiskClass.CP,
                nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
            ),
        )
    )
    record = build_state(persona, plan)
    assert record.positions == ()
    assert record.nonuse[RiskClass.CP] is NonuseSemantics.DID_NOT_HOLD
    assert record.class_state(RiskClass.CP) is PositionState.INACTIVE


def test_mention_grounds_nothing(persona) -> None:
    plan = ActionPlan(
        legs=(ActionLeg(kind=ActionKind.MENTION, risk_class=RiskClass.CR),)
    )
    record = build_state(persona, plan)
    assert record.positions == ()
    assert record.mention_classes == frozenset({RiskClass.CR})
    assert record.proofs is not None
    assert record.proofs.realization == ("mention",)


def test_gen_use_is_a_gen_truth_not_a_class_row(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.GEN,
                instrument="generic_derivative",
            ),
        )
    )
    record = build_state(persona, plan)
    assert record.gen_truth is True
    assert record.positions == ()


def test_ccirs_double_grounding_configurations(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.FX,
                instrument="ccirs",
            ),
        )
    )
    both = build_state(persona, plan, ccirs_configs={"ccirs": "floating_leg"})
    assert {p.risk_class for p in both.positions} == {RiskClass.FX, RiskClass.IR}
    assert all(p.ccirs for p in both.positions)

    fx_only = build_state(persona, plan, ccirs_configs={"ccirs": "plain_beside_no_ir"})
    assert [p.risk_class for p in fx_only.positions] == [RiskClass.FX]
    assert fx_only.ccirs_notes  # the defeating evidence is recorded


def test_counterparty_context_corroborates_but_never_grounds(persona) -> None:
    plan = ActionPlan(legs=(_leg(ActionKind.HOLD, RiskClass.CR, "cds_single_name"),))
    corr = (Corroboration(risk_class=RiskClass.CR),)
    record = build_state(persona, plan, corroborations=corr)
    assert record.corroborations == corr
    assert record.proofs is not None
    assert record.proofs.corroborated_classes == frozenset({RiskClass.CR})
    # The corroboration created nothing: the one position is the leg's.
    assert len(record.positions) == 1

    alone = build_state(persona, ActionPlan(), corroborations=corr)
    assert alone.corroborations == ()
    assert alone.positions == ()
    assert alone.class_state(RiskClass.CR) is PositionState.INACTIVE


def test_list_slot_proof_obligation(persona) -> None:
    plan = ActionPlan(
        legs=(
            _leg(ActionKind.HOLD, RiskClass.IR),
            _leg(ActionKind.HOLD, RiskClass.FX, "currency_forward"),
        )
    )
    proof = ListSlotProof(
        pattern="multi-class-conjunction",
        pairs=(("ir", "interest_rate_swap"), ("fx", "currency_forward")),
        distribution="distributed-prefixing",
    )
    record = build_state(persona, plan, list_slot_proofs=(proof,))
    assert record.proofs is not None
    assert record.proofs.list_slot_proofs == (proof,)

    unproved = ListSlotProof(
        pattern="multi-class-conjunction",
        pairs=(("cr", "cds_single_name"),),
        distribution="distributed-prefixing",
    )
    with pytest.raises(Refusal, match="stands as no position"):
        build_state(persona, plan, list_slot_proofs=(unproved,))


def test_cross_class_presence_decides_nothing(persona) -> None:
    plan = ActionPlan(legs=(_leg(ActionKind.HOLD, RiskClass.FX, "currency_forward"),))
    record = build_state(persona, plan)
    assert record.class_state(RiskClass.IR) is PositionState.INACTIVE
