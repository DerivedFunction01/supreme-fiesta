"""Inflection and variation tests for the generator2 core (plan step 3).

The bars are the census record's: on the 60-document seeded panel
(30 no-position-style + 30 user-style requests, seed 20261205),
unattested/collapsed forms count zero and distinct-sentence
recurrence is at or under 0.010 with no sentence in more than two
documents. The old2 sample measured 32 collapsed-form hits and a
recurrence rate of 0.029 on the same panel form.
"""

from __future__ import annotations

import re
from collections import Counter

import pytest

from derivative_user.apps.generator2.contracts import (
    ActionKind,
    CooccurrenceSpec,
    Era,
    ExposureState,
    LengthBand,
    MagnitudeBand,
    NearPair,
    Persona,
    PlannedAction,
    PositionKind,
    RiskClass,
    SpecimenRequest,
    StatementLocation,
)
from derivative_user.apps.generator2.generate import generate
from derivative_user.apps.generator2.inventory import (
    Composition,
    load_compositions,
    load_frame_families,
)
from derivative_user.apps.generator2.paradigms import (
    UnattestedCrossing,
    VerbEngine,
    load_paradigms,
)

PARADIGMS = load_paradigms()

# The census's documented collapsed forms (census of record,
# weakness 2). None may appear in generated prose.
BAD_FORMS = [
    " in in ",
    "document our hedging",
    "agreements is",
    "positions requires",
    " the the ",
    "foreign exchange future",
]


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


def test_paradigm_inventory_loads_complete():
    assert len(PARADIGMS) >= 30
    for lexeme in ("enter", "hold", "designate", "offset", "bear", "write"):
        paradigm = PARADIGMS[lexeme]
        assert paradigm.attestation.strip()
    # Irregular paradigms carry their attested irregular forms.
    assert PARADIGMS["hold"].past == "held"
    assert PARADIGMS["bear"].past_participle == "borne"
    assert PARADIGMS["write"].past == "wrote"
    assert PARADIGMS["offset"].past == "offset"


def test_validator_rejects_unattested_crossings():
    engine = VerbEngine(PARADIGMS)
    engine.validate_crossing("require", "third_singular", "requires")
    with pytest.raises(UnattestedCrossing):
        # The old2 collapse class: a base form in a third-singular slot.
        engine.validate_crossing("require", "third_singular", "require")
    with pytest.raises(UnattestedCrossing):
        engine.validate_crossing("hold", "past", "holded")
    with pytest.raises(UnattestedCrossing):
        engine.validate_crossing("document", "base", "documents")
    with pytest.raises(UnattestedCrossing):
        engine.form("teleport", "base")
    with pytest.raises(UnattestedCrossing):
        engine.form("hold", "future")


def test_engine_resolves_agreement_mechanically():
    engine = VerbEngine(PARADIGMS)
    assert engine.inflect("hold", tense="present") == "holds"
    assert engine.inflect("hold", tense="present", subject_plural=True) == "hold"
    assert engine.inflect("use", tense="present", negated=True) == "does not use"
    assert (
        engine.inflect("use", tense="present", subject_plural=True, negated=True)
        == "do not use"
    )
    assert engine.inflect("hold", tense="past", negated=True) == "did not hold"
    assert engine.inflect("hold", tense="present_perfect") == "has held"
    assert (
        engine.inflect("hold", tense="present_perfect", subject_plural=True)
        == "have held"
    )
    assert engine.inflect("enter", tense="infinitive") == "to enter"


def _panel_requests() -> list[SpecimenRequest]:
    eras = list(Era)
    bands = list(LengthBand)
    locations_cycle = [
        (StatementLocation.NOTES,),
        (StatementLocation.MDNA, StatementLocation.NOTES),
        (StatementLocation.NOTES, StatementLocation.FINANCIAL_STATEMENTS),
        (StatementLocation.RISK_FACTORS, StatementLocation.NOTES),
        (
            StatementLocation.MDNA,
            StatementLocation.NOTES,
            StatementLocation.RISK_FACTORS,
        ),
    ]
    requests: list[SpecimenRequest] = []
    for i in range(30):
        requests.append(
            SpecimenRequest(
                seed=20261205 + i,
                era=eras[i % len(eras)],
                positions={cls: PositionKind.NONUSE for cls in RiskClass},
                length_band=bands[i % len(bands)],
                locations=locations_cycle[i % len(locations_cycle)],
            )
        )
    primary_kinds = [
        PositionKind.DESIGNATED,
        PositionKind.HELD,
        PositionKind.EXITED,
    ]
    secondary_kinds = [
        PositionKind.HELD,
        PositionKind.MENTION_ONLY,
        PositionKind.NONUSE,
        PositionKind.EXITED,
    ]
    classes = list(RiskClass)
    for i in range(30):
        requests.append(
            SpecimenRequest(
                seed=20261205 + 100 + i,
                era=eras[(i + 1) % len(eras)],
                positions={
                    classes[i % 5]: primary_kinds[i % 3],
                    classes[(i + 2) % 5]: secondary_kinds[i % 4],
                },
                length_band=bands[(i + 1) % len(bands)],
                locations=locations_cycle[(i + 2) % len(locations_cycle)],
            )
        )
    return requests


def _sentences(text: str) -> list[str]:
    # Split at sentence-final punctuation followed by a capital, so
    # abbreviations inside a sentence ("SFAS No. 133", "Inc.") do
    # not fragment it — the census's own splitting glued headings
    # and abbreviations into their sentences the same way.
    flat = text.replace("\n", " ")
    return [
        piece.strip()
        for piece in _SENTENCE_SPLIT.split(flat)
        if len(piece.strip()) > 25
    ]


def test_determinism_same_seed_same_request():
    request = _panel_requests()[37]
    first = generate(request)
    second = generate(request)
    assert first.text == second.text
    assert first.state == second.state


def test_state_record_proves_positions_from_instruments():
    request = SpecimenRequest(
        seed=11,
        era=Era.FAS161,
        positions={
            RiskClass.IR: PositionKind.DESIGNATED,
            RiskClass.FX: PositionKind.NONUSE,
        },
    )
    specimen = generate(request)
    assert specimen.state.proves_position(RiskClass.IR)
    assert not specimen.state.proves_position(RiskClass.FX)
    designated = [i for i in specimen.state.instruments if i.risk_class is RiskClass.IR]
    assert designated and all(i.designated for i in designated)
    assert specimen.state.exposure_counts[RiskClass.IR] == len(designated)
    assert specimen.state.exposure_map[RiskClass.FX] is False


def test_composition_class_enforces_anchor_and_suffix_rules():
    compositions = load_compositions()
    assert len(compositions) >= 20
    # The old2 bare form is unrepresentable: a display that drops
    # the class anchor or the protected base fails to construct.
    with pytest.raises(ValueError, match="class anchor"):
        Composition(
            key="bad",
            risk_class=RiskClass.FX,
            base="future",
            context="foreign exchange",
            display="foreign future",
            display_plural="foreign futures",
        )
    with pytest.raises(ValueError, match="protected base"):
        Composition(
            key="bad",
            risk_class=RiskClass.IR,
            base="swap",
            context="interest rate",
            display="interest rate exchange",
            display_plural="interest rate exchanges",
        )
    with pytest.raises(ValueError, match="bare base"):
        Composition(
            key="bad",
            risk_class=RiskClass.IR,
            base="swap",
            context="",
            display="swap",
            display_plural="swaps",
        )


def test_cp_composition_carries_unit_rule():
    gas = load_compositions()["natural_gas_forward"]
    assert gas.check_unit("MMBtu") == "MMBtu"
    with pytest.raises(ValueError, match="does not carry unit"):
        gas.check_unit("barrels")


def test_frame_family_era_restriction_binds_designation():
    families = load_frame_families()
    designation = families["designation"]
    assert not designation.allows(
        era=Era.PRE2001,
        location=StatementLocation.NOTES,
        role="designated",
    )
    assert designation.allows(
        era=Era.FAS161, location=StatementLocation.NOTES, role="designated"
    )

    # And in generation: a pre-2001 designated specimen carries no
    # designation frame, while a FAS 161 one does.
    def designated_specimen(era):
        return generate(
            SpecimenRequest(
                seed=5,
                era=era,
                positions={RiskClass.IR: PositionKind.DESIGNATED},
            )
        )

    assert "inception of the hedging relationship" not in (
        designated_specimen(Era.PRE2001).text
    )
    assert "inception of the hedging relationship" in (
        designated_specimen(Era.FAS161).text
    )


def _persona(**overrides) -> Persona:
    kwargs = {
        "name": "Apex Industries Inc.",
        "industry": "industrial manufacturing",
        "era": Era.FAS161,
        "fiscal_year": 2011,
        "exposures": {
            RiskClass.IR: ExposureState(
                MagnitudeBand.MATERIAL, "ir_variable_rate_debt"
            ),
            RiskClass.FX: ExposureState(MagnitudeBand.DOMINANT, ""),
            RiskClass.CP: ExposureState(MagnitudeBand.NONE, ""),
            RiskClass.CR: ExposureState(MagnitudeBand.IMMATERIAL, ""),
            RiskClass.EQ: ExposureState(MagnitudeBand.NONE, ""),
        },
        "policy_coverage": "full",
        "trading_stance": "stated_no_trading",
        "hedge_accounting": True,
    }
    kwargs.update(overrides)
    return Persona(**kwargs)


def test_persona_plan_projects_position_semantics():
    persona = _persona()
    request = SpecimenRequest(
        seed=42,
        era=Era.FAS161,
        positions={
            RiskClass.IR: PositionKind.DESIGNATED,
            RiskClass.FX: PositionKind.HELD,
            RiskClass.CP: PositionKind.NONUSE,
        },
        persona=persona,
        actions=(
            PlannedAction(RiskClass.IR, ActionKind.INITIATE),
            PlannedAction(RiskClass.FX, ActionKind.HOLD),
            PlannedAction(RiskClass.CP, ActionKind.NONUSE),
            PlannedAction(RiskClass.EQ, ActionKind.MENTION),
        ),
    )
    specimen = generate(request)
    projection = specimen.state.scenario["projection"]
    # Initiate and hold under hedge accounting project to designated;
    # the immaterial CR class with no action projects to mention-only;
    # the none-magnitude EQ class takes the planned mention.
    assert projection["IR"] == "designated"
    assert projection["FX"] == "designated"
    assert projection["CP"] == "nonuse"
    assert projection["CR"] == "mention_only"
    assert projection["EQ"] == "mention_only"
    assert specimen.state.proves_position(RiskClass.IR)
    assert specimen.state.proves_position(RiskClass.FX)
    assert not specimen.state.proves_position(RiskClass.CP)
    assert specimen.state.scenario["persona"]["name"] == persona.name
    # Determinism holds on the persona path as well.
    assert generate(request).text == specimen.text


def test_persona_dedesignate_action_marks_instrument():
    persona = _persona()
    request = SpecimenRequest(
        seed=43,
        era=Era.FAS161,
        positions={RiskClass.IR: PositionKind.HELD},
        persona=persona,
        actions=(PlannedAction(RiskClass.IR, ActionKind.DEDESIGNATE),),
    )
    specimen = generate(request)
    ir_instruments = [
        i for i in specimen.state.instruments if i.risk_class is RiskClass.IR
    ]
    assert ir_instruments and all(i.dedesignated for i in ir_instruments)
    assert specimen.state.scenario["projection"]["IR"] == "held"


def test_generate_refuses_near_pairs_until_cooccurrence_step():
    request = SpecimenRequest(
        seed=11,
        era=Era.FAS161,
        positions={
            RiskClass.IR: PositionKind.HELD,
            RiskClass.FX: PositionKind.HELD,
        },
        cooccurrence=CooccurrenceSpec(
            near_pairs=(NearPair(RiskClass.IR, RiskClass.FX, 10),)
        ),
    )
    with pytest.raises(ValueError, match="co-occurrence step"):
        generate(request)


def test_panel_unattested_forms_zero_and_recurrence_under_bar():
    specimens = [generate(request) for request in _panel_requests()]
    assert len(specimens) == 60

    # (a) Unattested forms: every placed crossing is the paradigm's
    # attested form for its slot, the form token stands in the text,
    # and none of the census's collapsed forms appears anywhere.
    for specimen in specimens:
        lowered = f" {specimen.text.lower()} "
        for bad in BAD_FORMS:
            assert bad not in lowered, f"collapsed form {bad!r} in specimen"
        crossings = specimen.state.scenario["crossings"]
        assert crossings, "a specimen with no placed crossings is a defect"
        for crossing in crossings:
            paradigm = PARADIGMS[crossing["lexeme"]]
            assert paradigm.form(crossing["slot"]) == crossing["form"]
            assert crossing["form"] in specimen.text

    # (b) Recurrence: distinct sentences appearing in more than one
    # document, over all distinct sentences — the census's measure.
    doc_counts: Counter[str] = Counter()
    for specimen in specimens:
        for sentence in set(_sentences(specimen.text)):
            doc_counts[sentence] += 1
    distinct = len(doc_counts)
    recurring = {s: n for s, n in doc_counts.items() if n > 1}
    rate = len(recurring) / distinct
    assert max(doc_counts.values()) <= 2, (
        f"sentence in more than two documents: {max(doc_counts, key=doc_counts.get)!r}"
    )
    assert rate <= 0.010, (
        f"recurrence rate {rate:.4f} over bar 0.010; recurring: {sorted(recurring)[:5]}"
    )
