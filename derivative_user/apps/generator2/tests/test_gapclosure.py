"""Gap-closure lane tests: the conformance audit's open rows,
built and pinned (census/generator2-matrix-conformance.md).

Sections: the banned-form cure and the ported rev2 validators
(Intents 7/14/22); state facts (Intents 13/15, M7); the
index-underlying classing rule (M34); the remaining FP families
(Intent 8, M3); the de minimis and cross-class-presence
constructions (M31); the designation event-form set and the
pre-2001 dedesignation specimens (M18, F3); and the priority-5
completions (Intents 1/2/3/4, M8, M13, F20, F26, noise taxonomy).
"""

from __future__ import annotations

import re

import pytest

from derivative_user.apps.generator2 import formats, validators
from derivative_user.apps.generator2.contracts import (
    Era,
    PositionKind,
    RiskClass,
    SpecimenRequest,
)
from derivative_user.apps.generator2.generate import generate, generate_panel
from derivative_user.apps.generator2.tables import _money, row_locations

# ------------------------------------------------------------------
# Priority 1 — the banned-form cure and the rev2 validators
# (Intents 7, 14, 22)


_ATOM_ERROR = re.compile(r"atom \{([a-z0-9_]+):")


def _panel_requests() -> list[SpecimenRequest]:
    requests = []
    kinds = (
        PositionKind.HELD,
        PositionKind.DESIGNATED,
        PositionKind.EXITED,
        PositionKind.NONUSE,
    )
    for era in Era:
        for seed in range(30):
            positions = {}
            for i, cls in enumerate(RiskClass):
                positions[cls] = kinds[(seed + i) % len(kinds)]
            if not any(
                kind
                in (PositionKind.HELD, PositionKind.DESIGNATED, PositionKind.EXITED)
                for kind in positions.values()
            ):
                positions[RiskClass.IR] = PositionKind.HELD
            requests.append(SpecimenRequest(seed=seed, era=era, positions=positions))
    return requests


def test_panel_surface_carries_no_banned_form():
    """Across the panel surface (every era, every class in every
    position role, 30 seeds per era) no generated narrative
    carries a banned bare phrase or a modal-bare form — the
    rev2 checks, generation-side (Intent 22)."""
    specimens = generate_panel(_panel_requests())
    assert len(specimens) == 120
    for specimen in specimens:
        errors = validators.validate_text(specimen.text, active=True)
        assert errors == [], (specimen.state.seed, specimen.state.era, errors)


def test_mention_surface_is_anchored_and_modal_free():
    """The mention family (the audit's named defect): across
    classes, eras, and seeds, a mention states the exposure and
    the governing policy — and no modal-bare token appears."""
    for era in Era:
        for cls in RiskClass:
            for seed in range(12):
                positions = {c: PositionKind.ABSENT for c in RiskClass}
                positions[RiskClass.IR] = PositionKind.HELD
                positions[cls] = PositionKind.MENTION_ONLY
                if cls is RiskClass.IR:
                    positions[RiskClass.FX] = PositionKind.HELD
                specimen = generate(
                    SpecimenRequest(seed=seed, era=era, positions=positions)
                )
                assert not validators.MODAL_BARE_RE.search(specimen.text)
                assert validators.validate_specimen(specimen) == []


def test_validator_convicts_the_banned_forms():
    """The ported checks convict the forms they name — a
    validator that cannot fail is not a check."""
    banned = (
        "From time to time, the Company may enter into interest "
        "rate swaps to manage its exposure."
    )
    errors = validators.validate_text(banned, active=True)
    assert any(e.startswith("modal_bare_in_active_surface") for e in errors)
    # The same modal form in a non-position surface, unanchored:
    unanchored = "The committee may enter the premises at noon."
    errors = validators.validate_text(unanchored, active=False)
    assert any(e.startswith("modal_bare_unanchored") for e in errors)
    # Anchored and non-active: the FP office's priced form stands.
    anchored = "Management may use derivative instruments to manage risk."
    assert validators.validate_text(anchored, active=False) == []
    # A sentence that is a banned bare phrase, in any surface:
    assert validators.validate_text("Immaterial.", active=False) != []
    assert validators.validate_text("Immaterial.", active=True) != []


def test_banned_phrase_inventory_is_revs2s():
    """The ported tuple is rev2's, not a local paraphrase."""
    assert "accommodate the needs of customers" in validators.BANNED_BARE_PHRASES
    assert "escalator clause" in validators.BANNED_BARE_PHRASES
    assert len(validators.BANNED_BARE_PHRASES) == 13


# ------------------------------------------------------------------
# Priority 2 — state facts (Intents 13/15, M7) and the era-scoped
# subject draw (M13)


def test_placed_instruments_carry_evidence_facts():
    specimen = generate(
        SpecimenRequest(
            seed=11,
            era=Era.FAS161,
            positions={RiskClass.IR: PositionKind.HELD},
        )
    )
    placed = [inst for inst in specimen.state.instruments if inst.composition]
    assert placed
    for inst in placed:
        assert inst.notional_amount is not None
        assert inst.bs_location in row_locations()
        assert inst.valuation_context


def test_crypto_flag_proves_from_state():
    proven = 0
    for seed in range(80):
        specimen = generate(
            SpecimenRequest(
                seed=seed,
                era=Era.OFFSETTING_ASU,
                positions={RiskClass.CP: PositionKind.HELD},
            )
        )
        flagged = [inst for inst in specimen.state.instruments if inst.crypto]
        assert specimen.state.proves_crypto() == bool(flagged)
        proven += bool(flagged)
    assert proven >= 5


def test_notional_sentence_states_the_state_sum():
    import re

    pattern = re.compile(r"aggregate notional amount of \$(\d+) million")
    matched = 0
    for seed in range(40):
        specimen = generate(
            SpecimenRequest(
                seed=seed,
                era=Era.FAS161,
                positions={RiskClass.IR: PositionKind.HELD},
            )
        )
        expected = sum(
            inst.notional_amount
            for inst in specimen.state.instruments
            if inst.risk_class is RiskClass.IR and inst.notional_amount is not None
        )
        for hit in pattern.finditer(specimen.text):
            assert int(hit.group(1)) == expected
            matched += 1
    assert matched >= 3


def test_amount_formatting_one_home():
    assert formats.amount_phrase(250) == "$250 million"
    assert formats.money(7) == "$7"
    assert formats.money(-7) == "($7)"
    assert formats.money("—") == "—"
    assert _money(-7) == formats.money(-7)


def test_feeder_look_through_set():
    """M8: the feeder's statements carry the master's results
    by look-through; positions attribute to the master, and the
    feeder's own document proves none."""
    from derivative_user.apps.generator2.docsets import feeder_set

    docset = feeder_set(5, Era.FAS161, {RiskClass.IR: PositionKind.HELD})
    scenario = docset.state.scenario
    assert scenario["form"] == "master_feeder_look_through"
    feeder, master = docset.documents
    assert feeder.state.scenario["role"] == "feeder"
    for cls in RiskClass:
        assert not feeder.state.proves_position(cls)
    assert master.state.proves_position(RiskClass.IR)
    assert docset.state.proves_position(RiskClass.IR)
    entries = {d["role"]: d for d in scenario["documents"]}
    assert entries["feeder"]["carries"] == []
    assert entries["master"]["carries"] == [RiskClass.IR.value]


def test_creditdq_host_book_integration():
    """F20: the creditdq prose rides an actual generated host
    book — the merged state is the host's, the prose adds no
    instrument, and cr proves nothing."""
    from derivative_user.apps.generator2.falsepos import creditdq_host_specimen

    specimen = creditdq_host_specimen(5, Era.FAS161, RiskClass.IR)
    assert specimen.state.scenario["family"] == "creditdq_host_book"
    assert specimen.state.scenario["grounds_no_cr_position"] is True
    assert specimen.state.proves_position(RiskClass.IR)
    assert not specimen.state.proves_position(RiskClass.CR)
    trap = creditdq_host_specimen(5, Era.FAS161, RiskClass.FX, trap=True)
    assert trap.state.scenario["creditdq_form"] == "trap"
    assert not trap.state.proves_position(RiskClass.CR)
    with pytest.raises(ValueError):
        creditdq_host_specimen(5, Era.FAS161, RiskClass.CR)


def test_compound_context_realization():
    """F26: a compound context is realized over a placed
    composition whose base its head names; the state names the
    cell and the composition it rides."""
    from derivative_user.apps.generator2.constructions import compound_context_specimen
    from derivative_user.apps.generator2.inventory import load_compound_contexts

    contexts = load_compound_contexts()
    assert len(contexts) == 97
    realized = 0
    for cls in RiskClass:
        for seed in range(10):
            try:
                specimen = compound_context_specimen(seed, Era.FAS161, cls)
            except ValueError:
                continue
            scenario = specimen.state.scenario
            assert scenario["compound_phrase"] in specimen.text
            assert scenario["cell"] in contexts
            assert scenario["rides_composition"]
            assert specimen.state.proves_position(cls)
            realized += 1
    assert realized >= 30


def test_exchange_draws_from_the_carried_pool():
    """Intent 4 (tagger row): the CP exchange specimens draw
    the exchange from the shared-context pool — a second
    consumer beyond the tagger glue — and record it in state."""
    from derivative_user.apps.generator2.commodity import (
        collar_basis_specimen,
        exchange_settlement_specimen,
    )
    from derivative_user.apps.generator2.inventory import pool_values

    pool = set(pool_values("shared_context", "EXCHANGE_ACRONYMS"))
    seen = set()
    for seed in range(30):
        specimen = collar_basis_specimen(seed, Era.PRE2001)
        exchange = specimen.state.scenario["exchange"]
        assert exchange in pool
        assert exchange in specimen.text
        seen.add(exchange)
        settled = exchange_settlement_specimen(seed, Era.FAS133)
        assert settled.state.scenario["exchange"] in pool
        assert settled.state.scenario["exchange"] in settled.text
    assert len(seen) >= 4


def test_altstock_renderability_census():
    """M25's gap, closed: the decomposed alt records render
    against the carried sources — the step-6n census measured
    5,180 of 5,794; with the missing sources carried (swap
    types above all) the renderable count stands at 5,770,
    and the only dead-end atoms left are the named residual
    with no carried source in the tree."""
    import random

    from derivative_user.apps.generator2 import atoms

    loaded = atoms.load_atoms()
    pool = atoms.records_for(loaded, source="altstock", status=atoms.DECOMPOSED)
    assert len(pool) == 5794
    context = atoms.AtomContext(
        subject="Meridian Logistics Inc.",
        year=2011,
        rng=random.Random(7),
        era=Era.FAS161,
        month="March",
        day=14,
    )
    residual_atoms = {
        "expedient_description",
        "risk_factors",
        "form",
        "context",
        "swap_definitions",
        "model",
        "ticker",
        "volatility",
    }
    rendered = 0
    dead_atoms = set()
    for record in pool:
        try:
            atoms.render_alt_record(record, 42, context)
            rendered += 1
        except ValueError as error:
            hit = _ATOM_ERROR.search(str(error))
            dead_atoms.add(hit.group(1) if hit else "standing")
    assert rendered >= 5770
    assert dead_atoms <= residual_atoms


def test_industry_profile_factory():
    """Intent 1: persona industry is a drawn dimension with
    per-family default exposure shapes, not a hardcoded
    constant; build_persona's defaults preserve the old form."""
    from derivative_user.apps.generator2.arms import (
        build_persona,
        default_exposures,
        industry_family,
        persona_factory,
    )
    from derivative_user.apps.generator2.contracts import MagnitudeBand

    assert industry_family("commercial banking") == "financial"
    assert industry_family("solar") == "energy_utilities"
    assert industry_family("software") == "technology"
    assert industry_family("mergers & acquisitions") == "general"
    energy = default_exposures("solar")
    assert energy[RiskClass.CP].magnitude is MagnitudeBand.DOMINANT
    assert energy[RiskClass.CR].magnitude is MagnitudeBand.NONE

    persona = build_persona("P", Era.FAS161)
    assert persona.industry == "manufacturing"
    assert persona.fiscal_year == 2024

    industries = set()
    for seed in range(40):
        persona = persona_factory(seed, Era.FAS161)
        industries.add(persona.industry)
        assert 2009 <= persona.fiscal_year <= 2012
        assert persona.era is Era.FAS161
    assert len(industries) >= 8


def test_noise_corpus_taxonomy_and_era_filter():
    """Intent 11 / M14: every noise passage carries genres and
    eras, the loader validates the taxonomy, and the draw
    filters by era (the digital-commerce passage never serves
    pre-2001) while the scenario names the drawn genres."""
    from derivative_user.apps.generator2.arms import (
        exposure_noise,
        load_noise_corpus,
        nonfinancial_noise,
    )

    for kind in ("exposure", "nonfinancial"):
        records = load_noise_corpus(kind)
        assert len(records) == 12
        for record in records:
            assert record["genres"] and record["eras"]

    for seed in range(30):
        specimen = nonfinancial_noise(seed, Era.PRE2001)
        assert "nf-07" not in specimen.state.scenario["passage_ids"]
        assert specimen.state.scenario["genres"]
    seen = set()
    for seed in range(60):
        seen.update(nonfinancial_noise(seed, Era.FAS161).state.scenario["passage_ids"])
    assert "nf-07" in seen
    genres = exposure_noise(2, Era.FAS133).state.scenario["genres"]
    assert genres and all(
        g.endswith("_exposure")
        or g == "aggregate_market_risk"
        or g == "sensitivity_hypothetical"
        for g in genres
    )


def test_paradigm_role_taxonomy():
    """Intent 3: every lexeme carries its source file's role;
    a crossing naming a role the lexeme does not carry raises,
    and the composer's entry-verb crossing is role-checked."""
    from derivative_user.apps.generator2.paradigms import (
        ROLES,
        UnattestedCrossing,
        VerbEngine,
        load_paradigms,
        load_roles,
    )

    roles = load_roles()
    paradigms = load_paradigms()
    assert set(roles) == set(paradigms)
    assert set(roles.values()) == set(ROLES)
    assert roles["enter"] == "position"
    assert roles["record"] == "accounting"
    assert roles["manage"] == "risk_management"

    engine = VerbEngine(paradigms, roles=roles)
    assert engine.role_of("enter") == "position"
    assert engine.inflect("enter", tense="past", role="position") == "entered"
    with pytest.raises(UnattestedCrossing):
        engine.inflect("enter", tense="past", role="accounting")
    with pytest.raises(UnattestedCrossing):
        engine.place("record", "past", role="position")
    # An unroled engine keeps the pre-taxonomy behavior.
    bare = VerbEngine(paradigms)
    assert bare.role_of("enter") is None
    assert bare.inflect("enter", tense="past", role="accounting") == "entered"


def test_alias_binding_and_no_alias_forms():
    """Intent 2 / M28e: the alias form binds an introduction
    phrase to an alias phrase at document level, recorded in
    state; the NO_ALIAS form references the full form only and
    the alias phrase never appears."""
    import re

    from derivative_user.apps.generator2.aliasing import (
        alias_specimen,
        no_alias_specimen,
    )

    for cls in RiskClass:
        for seed in range(6):
            bound = alias_specimen(seed, Era.FAS161, cls)
            scenario = bound.state.scenario
            assert scenario["binding"] == "document_level"
            assert scenario["introduction"] in bound.text
            assert scenario["alias"] in bound.text.lower()
            assert bound.state.proves_position(cls)

            free = no_alias_specimen(seed, Era.FAS161, cls)
            scenario = free.state.scenario
            assert scenario["binding"] == "none"
            assert scenario["alias"] is None
            assert free.text.count(scenario["introduction"]) >= 2
            alias = bound.state.scenario["alias"]
            assert not re.compile(re.escape(alias), re.IGNORECASE).search(free.text)
            assert free.state.proves_position(cls)


def test_designation_event_form_set_is_lane14s_stems():
    """M18: EVENT_FORMS carries the distinct stems of lane 14's
    22 base leaves, and every form realizes a sentence."""
    from derivative_user.apps.generator2 import designation
    from derivative_user.apps.generator2.generate import _Composer

    expected = {
        "dedesignated",
        "de_designated",
        "de_designation",
        "removed_designation",
        "discontinued_hedge_accounting",
        "discontinuance_of_hedge_accounting",
        "discontinued_hedging",
        "ceased_hedge_accounting",
        "lost_hedge_accounting",
        "criteria_failure",
        "designated_cash_flow_hedge",
        "designated_fair_value_hedge",
    }
    assert set(designation.EVENT_FORMS) == expected
    composer = _Composer(
        SpecimenRequest(
            seed=2,
            era=Era.FAS161,
            positions={RiskClass.IR: PositionKind.HELD},
        )
    )
    for form in designation.EVENT_FORMS:
        text = designation.dedesignation_event_sentence(composer, RiskClass.IR, form)
        assert text.endswith(".")
    cf = designation.dedesignation_event_sentence(
        composer, RiskClass.IR, "designated_cash_flow_hedge"
    )
    assert "designated" in cf and "as a cash flow hedge" in cf
    fv = designation.dedesignation_event_sentence(
        composer, RiskClass.IR, "designated_fair_value_hedge"
    )
    assert "as a fair value hedge" in fv
    with pytest.raises(ValueError):
        designation.dedesignation_event_sentence(composer, RiskClass.IR, "designation")


def test_pre2001_dedesignation_both_forms():
    """F3 (ruled): the DEDESIGNATED flag is valid pre-2001 as a
    substance flag — designated-then-ceased, instrument still
    held at the anchor, event year named in state — in the
    prior-event and in-year forms, distinct from never-
    designated and from expiry/termination."""
    from derivative_user.apps.generator2 import designation
    from derivative_user.apps.generator2.contracts import position_at_anchor

    prior = designation.pre2001_dedesignation_specimen(
        7, Era.PRE2001, RiskClass.IR, "prior_event", fiscal_year=1997
    )
    scenario = prior.state.scenario
    assert scenario["event_year"] < scenario["anchor_year"] == 1997
    inst = prior.state.instruments[0]
    assert inst.designated and inst.dedesignated
    assert inst.position is PositionKind.HELD
    assert position_at_anchor(inst, 1997) is PositionKind.HELD
    assert inst.maturity_year > 1997
    assert prior.state.proves_position(RiskClass.IR)
    assert str(scenario["event_year"]) in prior.text

    in_year = designation.pre2001_dedesignation_specimen(
        7, Era.PRE2001, RiskClass.FX, "in_year_event", fiscal_year=2000
    )
    scenario = in_year.state.scenario
    assert scenario["event_year"] == scenario["anchor_year"] == 2000
    inst = in_year.state.instruments[0]
    assert inst.designated and inst.dedesignated
    assert position_at_anchor(inst, 2000) is PositionKind.HELD

    # Distinct from never-designated: the not-designated family
    # carries neither flag.
    from derivative_user.apps.generator2.generate import _Composer

    composer = _Composer(
        SpecimenRequest(
            seed=7,
            era=Era.PRE2001,
            positions={RiskClass.IR: PositionKind.HELD},
            fiscal_year=1997,
        )
    )
    designation.not_designated_sentence(composer, RiskClass.IR)
    never = composer.instruments[0]
    assert not never.designated and not never.dedesignated

    # The family refuses the designation regime's eras and
    # out-of-band years.
    with pytest.raises(ValueError):
        designation.pre2001_dedesignation_specimen(
            7, Era.FAS133, RiskClass.IR, "prior_event"
        )
    with pytest.raises(ValueError):
        designation.pre2001_dedesignation_specimen(
            7, Era.PRE2001, RiskClass.IR, "prior_event", fiscal_year=2005
        )


def test_remaining_nonuser_guard_families():
    """Step D: the FP families 6j did not build — volatility /
    variance (M3's misc remainder), the trading book (M3), and
    the regulatory-context exclusion (Intent 8's last family).
    Each renders in every era, carries its naive terms in its
    prose, and proves no position in any class."""
    from derivative_user.apps.generator2.nonuser import (
        NONUSER_FAMILIES,
        nonuser_specimen,
    )

    for family in (
        "nu_guard_volatility_variance",
        "nu_guard_trading_book",
        "nu_guard_regulatory_context",
    ):
        assert family in NONUSER_FAMILIES
        for era in Era:
            for seed in range(6):
                specimen = nonuser_specimen(family, seed, era)
                terms = specimen.state.scenario["naive_query_terms"]
                assert any(term in specimen.text.lower() for term in terms)
                assert specimen.state.instruments == ()
                for cls in RiskClass:
                    assert not specimen.state.proves_position(cls)


def test_de_minimis_presence_proves_despite_amount():
    """R-D7 (M31): a held position of de minimis aggregate
    amount proves a position — the amount decides nothing."""
    from derivative_user.apps.generator2.constructions import de_minimis_specimen

    for cls in RiskClass:
        specimen = de_minimis_specimen(6, Era.FAS161, cls)
        scenario = specimen.state.scenario
        assert scenario["de_minimis"] is True
        assert scenario["rule"] == "R-D7"
        total = scenario["aggregate_notional_millions"]
        assert 0 < total <= 12
        assert f"${total} million" in specimen.text
        assert specimen.state.proves_position(cls)
        stated = sum(inst.notional_amount for inst in specimen.state.instruments)
        assert stated == total


def test_cross_class_presence_proves_present_only():
    """R-D8 (M31): a position realized inside another class's
    section proves the present class and leaves the judged
    (section) class untouched."""
    from derivative_user.apps.generator2.constructions import (
        cross_class_presence_specimen,
    )

    specimen = cross_class_presence_specimen(6, Era.FAS133, RiskClass.FX, RiskClass.IR)
    assert specimen.text.startswith("Interest Rate Risk")
    assert specimen.state.proves_position(RiskClass.FX)
    assert not specimen.state.proves_position(RiskClass.IR)
    assert specimen.state.scenario["judged_truth"] == "no_position"
    with pytest.raises(ValueError):
        cross_class_presence_specimen(6, Era.FAS133, RiskClass.IR, RiskClass.IR)


def test_index_underlying_classing_rule():
    """M34, second half: a market-index instrument is classed
    by its underlying (inventory.class_for_index), and the EQ
    index constructions derive their class from the rule."""
    from derivative_user.apps.generator2.credit import trs_class
    from derivative_user.apps.generator2.eqforms import (
        index_futures_specimen,
        index_trs_specimen,
    )
    from derivative_user.apps.generator2.inventory import class_for_index

    assert class_for_index("equity_index") is RiskClass.EQ
    assert class_for_index("commodity_index") is RiskClass.CP
    assert class_for_index("credit_index") is RiskClass.CR
    assert class_for_index("interest_rate_index") is RiskClass.IR
    assert class_for_index("currency_index") is RiskClass.FX
    with pytest.raises(ValueError):
        class_for_index("single_name_equity")
    # The index rule and the TRS-by-underlying rule agree where
    # both speak: an equity underlying classes EQ either way.
    assert class_for_index("equity_index") is trs_class("equity")

    futures = index_futures_specimen(3, Era.FAS133)
    assert futures.state.scenario["index_underlying"] == "equity_index"
    assert all(
        inst.risk_class is class_for_index("equity_index")
        for inst in futures.state.instruments
    )
    assert futures.state.proves_position(RiskClass.EQ)

    trs = index_trs_specimen(3, Era.FAS161)
    assert {inst.risk_class for inst in trs.state.instruments} == {
        class_for_index("equity_index")
    }
    assert trs.state.proves_position(RiskClass.EQ)


def test_subject_draw_is_era_scoped():
    for era, allowed in ((Era.PRE2001, True), (Era.FAS161, False)):
        seen = set()
        for seed in range(40):
            specimen = generate(
                SpecimenRequest(
                    seed=seed,
                    era=era,
                    positions={RiskClass.IR: PositionKind.HELD},
                )
            )
            seen.add(specimen.state.scenario["subject"])
        assert ("The Registrant" in seen) == allowed
