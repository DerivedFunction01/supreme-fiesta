"""Co-occurrence and control-arm tests for generator2 (plan step 4).

Every assertion of realization reads the state record — generator
state — never the prose. Where a test also reads the text (the NEAR
token gap, the absent-class anchor), it is a construction check on
top of the state proof, not the proof itself.
"""

import pytest

from derivative_user.apps.generator2 import arms
from derivative_user.apps.generator2.contracts import (
    NEAR_WIDTHS,
    ActionKind,
    CooccurrenceSpec,
    Era,
    ExposureState,
    MagnitudeBand,
    NearPair,
    Persona,
    PlannedAction,
    PositionKind,
    RiskClass,
    SpecimenRequest,
)
from derivative_user.apps.generator2.cooccurrence import (
    ANCHORS,
    PATTERN_INVENTORY,
    compose,
    project_actions,
)

ERA = Era.FAS161
POSITION_KINDS = (
    PositionKind.HELD,
    PositionKind.DESIGNATED,
    PositionKind.EXITED,
)


def request(positions, near_pairs=(), seed=11):
    return SpecimenRequest(
        seed=seed,
        era=ERA,
        positions=positions,
        cooccurrence=CooccurrenceSpec(near_pairs=tuple(near_pairs)),
    )


def token_gap(text, left_cls, right_cls):
    """Words strictly between the two anchor phrases in the text."""
    tokens = text.replace(".", " ").split()
    left = ANCHORS[left_cls].split()
    right = ANCHORS[right_cls].split()

    def find(phrase, start=0):
        for i in range(start, len(tokens) - len(phrase) + 1):
            if tokens[i : i + len(phrase)] == phrase:
                return i
        raise AssertionError(f"anchor {phrase} not found")

    left_end = find(left) + len(left)
    right_start = find(right, left_end)
    return right_start - left_end


# ----------------------------------------------------------------
# Pattern inventory: every named pattern realized on demand
# ----------------------------------------------------------------


def test_pattern_inventory_names_every_width():
    for width in NEAR_WIDTHS:
        assert f"near_width_{width}" in PATTERN_INVENTORY


def test_multi_class_conjunction():
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.FX: PositionKind.DESIGNATED,
            }
        )
    )
    state = specimen.state
    assert state.proves_position(RiskClass.IR)
    assert state.proves_position(RiskClass.FX)
    assert state.exposure_counts[RiskClass.IR] == 1
    assert state.exposure_counts[RiskClass.FX] == 1
    pattern = state.scenario["pattern"]
    assert pattern["conjoined"] == ["IR", "FX"]
    assert pattern["split"] == []


def test_mention_only_class():
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.CP: PositionKind.MENTION_ONLY,
            }
        )
    )
    state = specimen.state
    assert not state.proves_position(RiskClass.CP)
    assert state.exposure_map[RiskClass.CP] is False
    assert all(inst.risk_class is not RiskClass.CP for inst in state.instruments)
    assert state.scenario["pattern"]["mention_only"] == ["CP"]
    # Construction check: the class is named in the prose.
    assert "commodity price risk" in specimen.text


def test_absent_class_guarantee():
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.EQ: PositionKind.ABSENT,
            }
        )
    )
    state = specimen.state
    assert not state.proves_position(RiskClass.EQ)
    assert state.exposure_map[RiskClass.EQ] is False
    assert state.scenario["pattern"]["absent"] == ["FX", "CP", "CR", "EQ"]
    # Construction check: the absent class's anchor never renders.
    assert ANCHORS[RiskClass.EQ] not in specimen.text


def test_nonuse_not_leg():
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.CR: PositionKind.NONUSE,
            }
        )
    )
    state = specimen.state
    assert not state.proves_position(RiskClass.CR)
    assert state.exposure_map[RiskClass.CR] is False
    assert state.scenario["pattern"]["nonuse"] == ["CR"]
    # Construction check: express non-use prose stands in the text.
    assert "does not use" in specimen.text


@pytest.mark.parametrize("width", NEAR_WIDTHS)
def test_near_widths_realized_by_construction(width):
    pair = NearPair(RiskClass.IR, RiskClass.FX, width)
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.FX: PositionKind.DESIGNATED,
            },
            near_pairs=(pair,),
        )
    )
    state = specimen.state
    # The proof is state: the realized pair and its planned gap.
    assert state.realized_near_pairs == (pair,)
    near = state.scenario["pattern"]["near"]
    assert near == [{"left": "IR", "right": "FX", "width": width, "gap_tokens": width}]
    assert state.proves_position(RiskClass.IR)
    assert state.proves_position(RiskClass.FX)
    # Construction check: the rendered gap matches the planned gap.
    assert token_gap(specimen.text, RiskClass.IR, RiskClass.FX) == width


def test_cross_class_split():
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.FX: PositionKind.HELD,
                RiskClass.EQ: PositionKind.HELD,
            }
        )
    )
    state = specimen.state
    pattern = state.scenario["pattern"]
    assert pattern["conjoined"] == ["IR", "FX"]
    assert pattern["split"] == ["EQ"]
    for cls in (RiskClass.IR, RiskClass.FX, RiskClass.EQ):
        assert state.proves_position(cls)
        assert state.exposure_counts[cls] == 1
    # Construction check: the split class stands in its own block.
    assert len(specimen.text.split("\n\n")) >= 2


def test_full_pattern_combination():
    pair = NearPair(RiskClass.IR, RiskClass.FX, 15)
    specimen = compose(
        request(
            {
                RiskClass.IR: PositionKind.HELD,
                RiskClass.FX: PositionKind.HELD,
                RiskClass.CP: PositionKind.MENTION_ONLY,
                RiskClass.CR: PositionKind.NONUSE,
                RiskClass.EQ: PositionKind.ABSENT,
            },
            near_pairs=(pair,),
        )
    )
    state = specimen.state
    pattern = state.scenario["pattern"]
    assert [entry["width"] for entry in pattern["near"]] == [15]
    assert pattern["mention_only"] == ["CP"]
    assert pattern["nonuse"] == ["CR"]
    assert pattern["absent"] == ["EQ"]
    assert state.exposure_map == {
        RiskClass.IR: True,
        RiskClass.FX: True,
        RiskClass.CP: False,
        RiskClass.CR: False,
        RiskClass.EQ: False,
    }


def test_compose_is_deterministic():
    req = request(
        {
            RiskClass.IR: PositionKind.DESIGNATED,
            RiskClass.FX: PositionKind.HELD,
            RiskClass.EQ: PositionKind.EXITED,
        },
        near_pairs=(NearPair(RiskClass.IR, RiskClass.FX, 20),),
        seed=99,
    )
    first = compose(req)
    second = compose(req)
    assert first.text == second.text
    assert first.state == second.state


# ----------------------------------------------------------------
# Persona-first derivation: the realized pattern is the action
# plan's projection across classes
# ----------------------------------------------------------------


def make_persona(hedge_accounting=True, none_classes=()):
    def exposure(cls):
        if cls in none_classes:
            return ExposureState(MagnitudeBand.NONE)
        return ExposureState(MagnitudeBand.MATERIAL, f"{cls.value.lower()}_exposure")

    return Persona(
        name="Test Persona",
        industry="manufacturing",
        era=ERA,
        fiscal_year=2024,
        exposures={cls: exposure(cls) for cls in RiskClass},
        policy_coverage="full",
        hedge_accounting=hedge_accounting,
    )


def persona_request(persona, actions, near_pairs=(), seed=11):
    return SpecimenRequest(
        seed=seed,
        era=persona.era,
        positions=project_actions(persona, actions),
        cooccurrence=CooccurrenceSpec(near_pairs=tuple(near_pairs)),
        persona=persona,
        actions=tuple(actions),
    )


def test_cross_class_action_pattern():
    # Dedesignate in IR while initiating in FX: one cross-class
    # pattern, realized as the plan's projection.
    assert "cross_class_action_pattern" in PATTERN_INVENTORY
    persona = make_persona()
    actions = (
        PlannedAction(RiskClass.IR, ActionKind.DEDESIGNATE),
        PlannedAction(RiskClass.FX, ActionKind.INITIATE),
    )
    specimen = compose(persona_request(persona, actions))
    state = specimen.state
    ir = next(i for i in state.instruments if i.risk_class is RiskClass.IR)
    fx = next(i for i in state.instruments if i.risk_class is RiskClass.FX)
    assert ir.position is PositionKind.HELD
    assert ir.dedesignated is True
    assert ir.designated is False
    assert fx.position is PositionKind.DESIGNATED
    assert state.proves_position(RiskClass.IR)
    assert state.proves_position(RiskClass.FX)
    assert state.scenario["pattern"]["actions"] == {
        "IR": ["dedesignate"],
        "FX": ["initiate"],
    }
    assert state.scenario["persona"] == "Test Persona"


def test_projection_hold_under_hedge_accounting_is_designated():
    persona = make_persona(hedge_accounting=True)
    actions = (PlannedAction(RiskClass.CP, ActionKind.HOLD),)
    specimen = compose(persona_request(persona, actions))
    inst = specimen.state.instruments[0]
    assert inst.position is PositionKind.DESIGNATED
    assert inst.designated is True
    assert inst.dedesignated is False


def test_projection_hold_without_hedge_accounting_is_held():
    persona = make_persona(hedge_accounting=False)
    actions = (PlannedAction(RiskClass.CP, ActionKind.HOLD),)
    specimen = compose(persona_request(persona, actions))
    assert specimen.state.instruments[0].position is PositionKind.HELD


def test_projection_exit_is_exited_and_proves_position():
    persona = make_persona()
    actions = (PlannedAction(RiskClass.EQ, ActionKind.EXIT),)
    specimen = compose(persona_request(persona, actions))
    inst = specimen.state.instruments[0]
    assert inst.position is PositionKind.EXITED
    assert specimen.state.proves_position(RiskClass.EQ)


def test_projection_nonuse_beside_position_action_raises():
    persona = make_persona()
    actions = (
        PlannedAction(RiskClass.IR, ActionKind.NONUSE),
        PlannedAction(RiskClass.IR, ActionKind.HOLD),
    )
    req = SpecimenRequest(
        seed=11,
        era=ERA,
        positions={RiskClass.IR: PositionKind.HELD},
        persona=persona,
        actions=actions,
    )
    with pytest.raises(ValueError, match="contradicts itself"):
        compose(req)


def test_positions_diverging_from_projection_are_rejected():
    persona = make_persona()
    actions = (PlannedAction(RiskClass.FX, ActionKind.INITIATE),)
    req = SpecimenRequest(
        seed=11,
        era=ERA,
        positions={RiskClass.IR: PositionKind.HELD},
        persona=persona,
        actions=actions,
    )
    with pytest.raises(ValueError, match="diverge from the action plan"):
        compose(req)


def test_projection_mention_and_nonuse_legs():
    persona = make_persona()
    actions = (
        PlannedAction(RiskClass.IR, ActionKind.INITIATE),
        PlannedAction(RiskClass.CP, ActionKind.MENTION),
        PlannedAction(RiskClass.CR, ActionKind.NONUSE),
    )
    specimen = compose(persona_request(persona, actions))
    pattern = specimen.state.scenario["pattern"]
    assert pattern["mention_only"] == ["CP"]
    assert pattern["nonuse"] == ["CR"]
    assert pattern["actions"] == {
        "IR": ["initiate"],
        "CP": ["mention"],
        "CR": ["nonuse"],
    }


# ----------------------------------------------------------------
# Control arms: each arm's state record proves its claim
# ----------------------------------------------------------------


@pytest.mark.parametrize("seed", range(5))
def test_no_position_arm_proves_no_positions(seed):
    specimen = arms.no_position(seed, ERA, policy=True)
    state = specimen.state
    assert state.instruments == ()
    assert not any(state.exposure_map.values())
    assert not any(state.exposure_counts.values())
    for cls in RiskClass:
        assert not state.proves_position(cls)


def test_no_position_arm_policy_manufactures_no_exposure():
    # D1 regression: a policy object stands in the scenario, and the
    # exposure sources still read zero for every class.
    specimen = arms.no_position(3, ERA, policy=True)
    state = specimen.state
    assert state.scenario["policy_present"] is True
    assert state.exposure_map == {cls: False for cls in RiskClass}
    assert state.json_summary["derivatives"] == []


def test_no_position_arm_pure_variant():
    specimen = arms.no_position(3, ERA, policy=False)
    assert specimen.state.scenario["policy_present"] is False
    assert specimen.state.instruments == ()


def test_no_position_arm_is_persona_first():
    # The persona stands in the scenario with its policy stance and
    # exposures stated, its plan carries no position action, and
    # none of it manufactures exposure in the record.
    specimen = arms.no_position(3, ERA, policy=True)
    scenario = specimen.state.scenario
    assert scenario["persona"] == "Arm A persona"
    assert scenario["policy_coverage"] == "full"
    assert scenario["persona_exposures"]["IR"] == "material"
    assert scenario["persona_exposures"]["EQ"] == "none"
    assert scenario["actions"] == {"IR": ["mention"], "FX": ["nonuse"]}
    assert specimen.state.exposure_map == {cls: False for cls in RiskClass}


def test_positive_single_arm_is_persona_first():
    specimen = arms.positive_single(5, ERA, RiskClass.IR)
    scenario = specimen.state.scenario
    assert scenario["persona"] == "Arm P persona"
    assert scenario["actions"] == {"IR": ["initiate"]}
    designated = arms.positive_single(5, ERA, RiskClass.IR, designated=True)
    assert designated.state.scenario["actions"] == {"IR": ["hold"]}
    assert designated.state.instruments[0].position is PositionKind.DESIGNATED


@pytest.mark.parametrize("cls", list(RiskClass))
def test_positive_single_arm_per_class(cls):
    specimen = arms.positive_single(5, ERA, cls)
    state = specimen.state
    assert len(state.instruments) == 1
    assert state.instruments[0].risk_class is cls
    assert state.proves_position(cls)
    assert state.exposure_counts[cls] == 1
    for other in RiskClass:
        if other is not cls:
            assert not state.proves_position(other)
            assert state.exposure_counts[other] == 0


def test_positive_single_arm_designated():
    specimen = arms.positive_single(5, ERA, RiskClass.IR, designated=True)
    inst = specimen.state.instruments[0]
    assert inst.designated is True
    assert inst.position is PositionKind.DESIGNATED


@pytest.mark.parametrize("seed", range(5))
def test_exposure_noise_arm_proves_no_positions(seed):
    specimen = arms.exposure_noise(seed, ERA)
    state = specimen.state
    assert state.instruments == ()
    assert not any(state.exposure_map.values())
    assert len(state.scenario["passage_ids"]) == 3


@pytest.mark.parametrize("seed", range(5))
def test_nonfinancial_noise_arm_proves_no_positions(seed):
    specimen = arms.nonfinancial_noise(seed, ERA)
    state = specimen.state
    assert state.instruments == ()
    assert not any(state.exposure_map.values())
    # Construction check: no derivative anchor renders in the text.
    for anchor in ANCHORS.values():
        assert anchor not in specimen.text


def test_noise_arms_are_deterministic_and_seed_varied():
    first = arms.nonfinancial_noise(7, ERA)
    again = arms.nonfinancial_noise(7, ERA)
    assert first.text == again.text
    assert first.state == again.state
    texts = {arms.nonfinancial_noise(seed, ERA).text for seed in range(6)}
    assert len(texts) == 6


def test_noise_corpora_replace_the_five_text_cache():
    # N1 guard: each corpus is a real seeded corpus, not a cache.
    for kind in ("exposure", "nonfinancial"):
        records = arms.load_noise_corpus(kind)
        assert len(records) >= 12
        assert len({record["id"] for record in records}) == len(records)
        assert len({record["text"] for record in records}) == len(records)
