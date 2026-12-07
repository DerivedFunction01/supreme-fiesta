"""Step-6 E1 acts: production-path classification fields, the
docsets surface, and in-book class context (gap register G-1/G-2/G-3
in census/step6-coverage-measurement.md).

Classification fields stand only where a leg, a placed composition,
or a render over the leg grounds them; the docset is the population
form of generate(); class context renders inside a composed book
as surroundings, grounding nothing."""

from __future__ import annotations

from generator2 import composer, engine, generate
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Exposure,
    Persona,
    PositionState,
    Request,
    RequiredFact,
    RiskClass,
)
from generator2.cooccurrence import CooccurrenceSpec, LegExpr
from generator2.state import CompositionFacts, DesignationStatus, build_state


def _probe_persona(era: EraId, year: int) -> Persona:
    return Persona(
        name="Measurement Co",
        ticker="MSR",
        archetype_id="measurement",
        industry_family="measurement",
        fiscal_year=year,
        era=era,
        exposures=tuple(
            Exposure(RiskClass(c), "measurement")
            for c in ("ir", "fx", "cp", "cr", "eq")
        ),
        subject_form="we",
    )


def _active(cls: RiskClass, era: EraId, year: int, seed: int):
    return generate.generate(
        Request(
            era=era,
            persona=_probe_persona(era, year),
            requirements=(RequiredFact(cls, target_state=PositionState.ACTIVE_YE),),
        ),
        seed,
    )


# --- Act 1: classification fields -----------------------------------


def test_composition_facts_ground_side_and_crypto(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.CP,
                instrument="crypto_futures",
            ),
            ActionLeg(
                kind=ActionKind.HOLD, risk_class=RiskClass.EQ, instrument="warrant"
            ),
        )
    )
    facts = {
        "crypto_futures": CompositionFacts(crypto=True),
        "warrant": CompositionFacts(side_default="issued"),
    }
    record = build_state(persona, plan, composition_facts=facts)
    # A strict-crypto composition placed as CP stands the flag (R-B14).
    assert record.cp_crypto is True
    warrant = record.positions_for(RiskClass.EQ)[0]
    assert warrant.side.value == "issued"
    assert record.proofs is not None
    assert record.proofs.classification[warrant.id]["side"] == "issued"


def test_fields_stand_only_where_grounded(persona) -> None:
    plan = ActionPlan(
        legs=(
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.CP,
                instrument="crypto_futures",
            ),
        )
    )
    record = build_state(persona, plan)
    pos = record.positions[0]
    # No composition facts, no grounding render: every classification
    # field keeps its explicit ungrounded value.
    assert record.cp_crypto is False
    assert pos.side.value == "entered"
    assert pos.designation is DesignationStatus.NOT_DESIGNATED
    assert pos.bifurcated is None
    assert pos.futures_stance is None
    assert pos.protection_side is None


def test_trace_renders_ground_classification(persona) -> None:
    data = composer.bundle()
    cases = (
        (
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.IR,
                instrument="interest_rate_swap",
            ),
            "shared/designation:sh_des_cash_flow_hedge",
            "designation",
            DesignationStatus.DESIGNATED,
        ),
        (
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.CP,
                instrument="crypto_futures",
            ),
            "cp/stance:sta-party-long",
            "futures_stance",
            "party",
        ),
        (
            ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=RiskClass.CR,
                instrument="cds_single_name",
            ),
            "cr/protection:cr_prot_participation_bought",
            "protection_side",
            "bought",
        ),
        (
            ActionLeg(
                kind=ActionKind.HOLD, risk_class=RiskClass.EQ, instrument="warrant"
            ),
            "eq/issuer:eq-iss-bcf-bifurcated",
            "bifurcated",
            True,
        ),
    )
    for leg, record_key, field, expected in cases:
        state = build_state(persona, ActionPlan(legs=(leg,)))
        render = engine.RenderResult(text="x", record_key=record_key)
        filled = composer._classification_fill(state, data, [(leg, render)])
        pos = filled.positions[0]
        assert getattr(pos, field) == expected, record_key
        assert filled.proofs is not None
        assert filled.proofs.classification[pos.id][field] == (
            expected.value if isinstance(expected, DesignationStatus) else expected
        )


def test_designated_cell_realized_and_proved() -> None:
    # F2: in the designation regime, an ACTIVE specimen's position
    # stands designated, proved on the record; pre-2001 books carry
    # no designation language and never stand designated.
    designated = 0
    for seed in range(1000, 1012):
        spec = _active(RiskClass.IR, EraId.FAS161, 2010, seed)
        designated += sum(
            1
            for p in spec.state.positions
            if p.risk_class is RiskClass.IR
            and p.designation is DesignationStatus.DESIGNATED
        )
    assert designated > 0
    for seed in range(1000, 1012):
        spec = _active(RiskClass.IR, EraId.PRE2001, 1998, seed)
        assert all(
            p.designation is DesignationStatus.NOT_DESIGNATED
            for p in spec.state.positions
        )


def test_futures_stance_and_crypto_cells() -> None:
    # F19/F21 state side: a placed CP futures position stands its
    # stance from stance prose over its leg, and a placed crypto
    # composition stands the record's cp_crypto flag.
    stanced = []
    crypto = 0
    for seed in range(2000, 2040):
        spec = _active(RiskClass.CP, EraId.OFFSETTING_ASU, 2016, seed)
        if spec.state.cp_crypto:
            crypto += 1
            assert any(
                p.risk_class is RiskClass.CP and p.instrument == "crypto_futures"
                for p in spec.state.positions
            )
        stanced.extend(
            p
            for p in spec.state.positions
            if p.futures_stance is not None and "future" in p.instrument
        )
    assert crypto > 0
    assert stanced and all(p.futures_stance == "party" for p in stanced)


def test_protection_side_and_bifurcated_cells() -> None:
    # The sweep range moved from 3000-3023 at the step-6 fan-in:
    # the draw_hold_comp cure re-sequenced the projection draws,
    # and on the merged tree the grounding specimens stand in
    # 0-199 (14 of 200, all "sold", verified by the fan-in gate
    # diagnostic sweep). The pin's claim is unchanged: a
    # protection-family render over a CR leg grounds the side,
    # and grounded sides stay within the bought/sold vocabulary.
    sides = set()
    for seed in range(0, 200):
        spec = _active(RiskClass.CR, EraId.FAS161, 2010, seed)
        sides |= {p.protection_side for p in spec.state.positions if p.protection_side}
    assert sides and sides <= {"bought", "sold"}

    persona = Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=2010,
        era=EraId.FAS161,
        exposures=(Exposure(RiskClass.EQ, "own-share programme"),),
    )
    bifurcated = 0
    for seed in range(5000, 5090):
        spec = generate.generate(
            Request(era=EraId.FAS161, persona=persona, classes=(RiskClass.EQ,)),
            seed,
        )
        bifurcated += sum(1 for p in spec.state.positions if p.bifurcated)
    assert bifurcated > 0


# --- Act 2: docsets ---------------------------------------------------


def _docset_request(documents: int = 3) -> Request:
    return Request(
        era=EraId.FAS161,
        persona="manufacturer",
        documents=documents,
        cooccurrence=CooccurrenceSpec(root=LegExpr(RiskClass.IR, "position")),
    )


def test_docset_population_form() -> None:
    spec = generate.generate(_docset_request(), 99)
    state = spec.state
    assert state.documents == ("doc-1", "doc-2", "doc-3")
    registrants = {p.registrant for p in state.positions}
    assert len(registrants) == 3
    per_doc: dict[str, set] = {}
    for pos in state.positions:
        per_doc.setdefault(pos.document, set()).add(
            (pos.risk_class.value, pos.instrument, pos.registrant)
        )
    # Every document carries positions, and the documents' states
    # are distinct populations, provable per document.
    assert set(per_doc) == {"doc-1", "doc-2", "doc-3"}
    assert len({frozenset(v) for v in per_doc.values()}) == 3
    # The merged proof obligations are keyed by the merged ids.
    assert state.proofs is not None
    ids = sorted(p.id for p in state.positions)
    assert sorted(state.proofs.bs_location) == ids
    assert sorted(state.proofs.classification) == ids


def test_docset_determinism_and_entry() -> None:
    req = _docset_request()
    first = generate.generate_docset(req, 99)
    second = generate.generate(req, 99)
    assert first.text == second.text
    assert first.state == second.state
    # A single book is untouched by the surface.
    single = generate.generate(
        Request(era=EraId.FAS161, persona="manufacturer", classes=(RiskClass.IR,)),
        7,
    )
    assert single.state.documents == ("doc-1",)
    assert all(p.document == "doc-1" for p in single.state.positions)


# --- Act 3: in-book context -------------------------------------------


def test_class_context_renders_in_book_and_grounds_nothing() -> None:
    seen = 0
    for seed in range(4000, 4020):
        spec = generate.generate(
            Request(
                era=EraId.FAS161,
                persona="manufacturer",
                classes=(RiskClass.IR, RiskClass.CR),
            ),
            seed,
        )
        context_renders = [
            r
            for r in spec.renders
            if r.record_key.split(":")[0].endswith("/context")
            and not r.record_key.startswith("contexts/")
        ]
        if not context_renders:
            continue
        seen += 1
        # The context prose grounded nothing: every position in the
        # record traces to a plan leg.
        leg_pairs = {
            (leg.risk_class, leg.instrument) for leg in spec.plan.legs if leg.instrument
        }
        assert all(
            (p.risk_class, p.instrument) in leg_pairs for p in spec.state.positions
        )
        # Corroboration discipline unchanged: a corroboration fact
        # stands only for a class the book carries.
        for corr in spec.state.corroborations:
            assert any(p.risk_class is corr.risk_class for p in spec.state.positions)
    assert seen > 0
