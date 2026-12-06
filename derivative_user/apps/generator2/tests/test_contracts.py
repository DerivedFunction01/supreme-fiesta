"""Contract tests for the generator2 shared shapes (plan step 2)."""

import pytest

from derivative_user.apps.generator2.contracts import (
    ActionKind,
    CooccurrenceSpec,
    Era,
    ExposureState,
    InstrumentState,
    MagnitudeBand,
    NearPair,
    Persona,
    PlannedAction,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    StateRecord,
    VerbParadigm,
)


def full_persona(**overrides):
    exposures = {
        RiskClass.IR: ExposureState(MagnitudeBand.MATERIAL, "debt_stack"),
        RiskClass.FX: ExposureState(MagnitudeBand.MATERIAL, "eur_receivables"),
        RiskClass.CP: ExposureState(MagnitudeBand.NONE),
        RiskClass.CR: ExposureState(MagnitudeBand.IMMATERIAL, "receivables"),
        RiskClass.EQ: ExposureState(MagnitudeBand.NONE),
    }
    kwargs = {
        "name": "Acme Industrial Holdings",
        "industry": "manufacturing",
        "era": Era.FAS161,
        "fiscal_year": 2019,
        "exposures": exposures,
        "policy_coverage": "full",
        "trading_stance": "stated_no_trading",
        "hedge_accounting": True,
    }
    kwargs.update(overrides)
    return Persona(**kwargs)


def test_persona_requires_every_class():
    exposures = {RiskClass.IR: ExposureState(MagnitudeBand.MATERIAL, "debt_stack")}
    with pytest.raises(ValueError, match="must state every class"):
        full_persona(exposures=exposures)


def test_exposure_state_rejects_composition_when_absent():
    with pytest.raises(ValueError, match="no composition"):
        ExposureState(MagnitudeBand.NONE, "debt_stack")


def test_request_persona_era_must_match():
    with pytest.raises(ValueError, match="persona's era"):
        held_request(era=Era.FAS133, persona=full_persona())


def test_request_action_requires_persona_exposure():
    persona = full_persona()
    with pytest.raises(ValueError, match="does not hold an exposure"):
        held_request(
            persona=persona,
            actions=(PlannedAction(RiskClass.CP, ActionKind.INITIATE),),
        )
    req = held_request(
        persona=persona,
        actions=(
            PlannedAction(RiskClass.IR, ActionKind.INITIATE),
            PlannedAction(RiskClass.CP, ActionKind.NONUSE),
            PlannedAction(RiskClass.IR, ActionKind.DEDESIGNATE),
        ),
    )
    assert len(req.actions) == 3


def held_request(**overrides):
    kwargs = {
        "seed": 7,
        "era": Era.FAS161,
        "positions": {RiskClass.IR: PositionKind.DESIGNATED},
    }
    kwargs.update(overrides)
    return SpecimenRequest(**kwargs)


def test_request_accepts_held_position():
    req = held_request()
    assert req.positions[RiskClass.IR] is PositionKind.DESIGNATED


def test_request_accepts_pure_nonuse():
    req = SpecimenRequest(
        seed=7,
        era=Era.PRE2001,
        positions={RiskClass.FX: PositionKind.NONUSE},
    )
    assert req.positions[RiskClass.FX] is PositionKind.NONUSE


def test_request_rejects_empty_positions():
    with pytest.raises(ValueError, match="no held position"):
        SpecimenRequest(
            seed=7,
            era=Era.FAS133,
            positions={RiskClass.IR: PositionKind.MENTION_ONLY},
        )


def test_near_pair_rejects_unpriced_width():
    with pytest.raises(ValueError, match="not a priced width"):
        NearPair(RiskClass.IR, RiskClass.FX, 7)


def test_near_pair_rejects_same_class():
    with pytest.raises(ValueError, match="distinct classes"):
        NearPair(RiskClass.IR, RiskClass.IR, 10)


def test_cooccurrence_rejects_absent_class():
    spec = CooccurrenceSpec(near_pairs=(NearPair(RiskClass.IR, RiskClass.CP, 10),))
    with pytest.raises(ValueError, match="marked ABSENT"):
        held_request(cooccurrence=spec)


def test_paradigm_requires_all_forms_and_attestation():
    paradigm = VerbParadigm(
        lexeme="enter",
        base="enter",
        third_singular="enters",
        past="entered",
        past_participle="entered",
        present_participle="entering",
        attestation="gold register decided evidence",
    )
    assert paradigm.form("past") == "entered"
    with pytest.raises(ValueError, match="empty form"):
        VerbParadigm(
            lexeme="enter",
            base="enter",
            third_singular="",
            past="entered",
            past_participle="entered",
            present_participle="entering",
            attestation="gold register decided evidence",
        )
    with pytest.raises(ValueError, match="no attestation"):
        VerbParadigm(
            lexeme="enter",
            base="enter",
            third_singular="enters",
            past="entered",
            past_participle="entered",
            present_participle="entering",
            attestation=" ",
        )


def test_state_record_proves_position_from_instruments_not_json():
    state = StateRecord(
        seed=7,
        era=Era.FAS161,
        era_register_version="fas161-1",
        scenario={},
        instruments=(
            InstrumentState(
                risk_class=RiskClass.IR,
                composition="interest_rate_swap",
                position=PositionKind.DESIGNATED,
                designated=True,
            ),
        ),
        exposure_counts={RiskClass.IR: 1},
        exposure_map={RiskClass.IR: True},
        realized_near_pairs=(),
        json_summary={"derivatives": []},
    )
    # The JSON summary claims no derivatives; the instrument state
    # still proves the position. Proof never reads the summary.
    assert state.proves_position(RiskClass.IR)
    assert not state.proves_position(RiskClass.FX)
