"""engine.py: the one engine — slot resolution by kind, the render
trace, generator-proposed leaf shapes, and three of the four named
refusals (UnanchoredComposition is pinned in test_composer.py)."""

from __future__ import annotations

import random
from dataclasses import replace as dc_replace

import pytest
from generator2 import composer, engine, sections
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    NonuseSemantics,
    Persona,
    RiskClass,
)
from generator2.cooccurrence import WIDTHS
from generator2.records import (
    CategoryMismatch,
    UnattestedCrossing,
    UnresolvedReference,
)
from generator2.stock.templates import TemplateRecord

SWAP_FACTS = engine.PositionFacts(
    instrument="interest_rate_swap",
    surface_form="interest rate swap",
    position_form="interest rate swaps",
    notional="$312,843,000",
    maturity_year=2004,
    maturity_date="December 31, 2004",
)


@pytest.fixture(scope="module")
def data() -> composer.DataBundle:
    return composer.bundle()


def _record(raw: dict) -> TemplateRecord:
    base = {
        "classes": ["ir"],
        "eras": ["pre2001", "fas133", "fas161", "offsetting_asu"],
        "realizes": ["HOLD"],
        "grounds": "ACTIVE_YE",
        "category": "ir",
        "provenance": {"source": "S6", "evidence": "engine test record"},
    }
    base.update(raw)
    return TemplateRecord.from_dict(base, scope="ir", family="positions")


def _ctx(data: composer.DataBundle, persona: Persona) -> engine.RenderContext:
    return composer.make_context(persona, data, ActionPlan())


def _pre2001_persona() -> Persona:
    return Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=1999,
        era=EraId.PRE2001,
    )


def _swap_render(data: composer.DataBundle) -> engine.RenderResult:
    """One production-path render of a pre2001 IR position record,
    through sections.render_leg over a one-record index."""
    key = "ir/positions:pos_pay_fixed_conversion"
    persona = _pre2001_persona()
    leg = ActionLeg(ActionKind.HOLD, RiskClass.IR, instrument="interest_rate_swap")
    ctx = composer.make_context(persona, data, ActionPlan(legs=(leg,)))
    ctx = dc_replace(
        ctx,
        placed=(("ir", "interest_rate_swap"),),
        position_facts={("ir", "interest_rate_swap"): SWAP_FACTS},
    )
    return sections.render_leg({key: data.templates[key]}, leg, ctx, random.Random(3))


def test_render_trace_covers_every_slot(data) -> None:
    result = _swap_render(data)
    record = data.templates[result.record_key]
    skeleton_slots = {name for name in record.slots if f"{{{name}}}" in record.skeleton}
    assert {f.slot for f in result.fills} == skeleton_slots
    # Trace completeness: every fill's value stands in the text.
    for fill in result.fills:
        assert fill.value in result.text
    assert "{" not in result.text


def test_leaf_shapes_are_generator_proposed(data) -> None:
    result = _swap_render(data)
    assert result.leaf_shapes
    assert all(s.provenance == "generator-proposed" for s in result.leaf_shapes)
    assert all(s.record == result.record_key for s in result.leaf_shapes)
    kinds = {s.kind for s in result.leaf_shapes}
    assert "term" in kinds and "phrase" in kinds
    for shape in result.leaf_shapes:
        if shape.kind == "near":
            assert shape.width in WIDTHS
            assert shape.a and shape.b


def test_unresolved_reference_array(data, persona) -> None:
    record = _record(
        {
            "id": "t_missing_array",
            "skeleton": "{subject} {missing} nothing.",
            "slots": {
                "subject": {"kind": "state", "source": "subject_form"},
                "missing": {"kind": "array", "source": "no_such_array"},
            },
            "fixed_spans": [
                {"text": "nothing.", "reason": "GRAMMAR_FRAME", "citation": "grammar:x"}
            ],
        }
    )
    with pytest.raises(UnresolvedReference, match="no_such_array"):
        engine.render(
            record,
            "ir/positions:t_missing_array",
            _ctx(data, persona),
            random.Random(1),
        )


def test_unresolved_reference_pattern(data, persona) -> None:
    record = _record(
        {
            "id": "t_missing_pattern",
            "skeleton": "{items}.",
            "slots": {"items": {"kind": "list", "source": "no_such_pattern"}},
            "fixed_spans": [
                {"text": ".", "reason": "GRAMMAR_FRAME", "citation": "grammar:x"}
            ],
        }
    )
    with pytest.raises(UnresolvedReference, match="no_such_pattern"):
        engine.render(
            record,
            "ir/positions:t_missing_pattern",
            _ctx(data, persona),
            random.Random(1),
        )


def test_unattested_crossing_paradigm_form(data, persona) -> None:
    # negate_be attests plural/present only: a gerund ask is an
    # unattested crossing, refused by the paradigm seam itself.
    record = _record(
        {
            "id": "t_bad_form",
            "skeleton": "{subject} {neg} hedged.",
            "slots": {
                "subject": {"kind": "state", "source": "subject_form"},
                "neg": {
                    "kind": "paradigm",
                    "source": "negate_be:negation",
                    "filters": {"form": "gerund"},
                },
            },
            "fixed_spans": [
                {"text": "hedged.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}
            ],
        }
    )
    with pytest.raises(UnattestedCrossing, match="gerund"):
        engine.render(
            record, "ir/positions:t_bad_form", _ctx(data, persona), random.Random(1)
        )


def test_unattested_crossing_era_citation(data, persona) -> None:
    # SFAS 161 is not citable in the pre2001 register: the era
    # register governs citation, and the crossing refuses.
    record = _record(
        {
            "id": "t_era_citation",
            "skeleton": "{number} governs.",
            "slots": {
                "number": {
                    "kind": "entity",
                    "source": "pronouncements",
                    "filters": {"id": "sfas-161", "field": "number"},
                },
            },
            "fixed_spans": [
                {"text": "governs.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}
            ],
        }
    )
    pre = dc_replace(_ctx(data, persona), era=data.eras[EraId.PRE2001])
    with pytest.raises(UnattestedCrossing, match="sfas-161"):
        engine.render(record, "ir/positions:t_era_citation", pre, random.Random(1))


def test_seam_subject_fill_drops_duplicated_article(data, persona) -> None:
    # Start seam: a skeleton segment ending "the" before a subject
    # fill opening "the" composes once, never as "the the".
    record = _record(
        {
            "id": "t_seam_subject",
            "skeleton": "the {subject} announced results.",
            "slots": {
                "subject": {"kind": "state", "source": "subject_form"},
            },
            "fixed_spans": [
                {"text": "the", "reason": "GRAMMAR_FRAME", "citation": "grammar:x"},
                {
                    "text": "announced results.",
                    "reason": "ATTESTED_ONLY",
                    "citation": "mined:T1",
                },
            ],
        }
    )
    company = dc_replace(persona, subject_form="the Company")
    result = engine.render(
        record, "ir/positions:t_seam_subject", _ctx(data, company), random.Random(1)
    )
    assert result.text == "the Company announced results."


def test_seam_index_fill_keeps_span_word_only_when_fill_lacks_it(data, persona) -> None:
    # End seam: an index fill ending "rate" against a fixed span opening
    # "rate" composes once; a fill lacking it keeps the span's word.
    def record(pin: str) -> TemplateRecord:
        return _record(
            {
                "id": f"t_seam_index_{pin}",
                "skeleton": "the {index} rate falls below the floor.",
                "slots": {
                    "index": {
                        "kind": "entity",
                        "source": "rates",
                        "filters": {"id": pin},
                    },
                },
                "fixed_spans": [
                    {"text": "the", "reason": "GRAMMAR_FRAME", "citation": "grammar:x"},
                    {
                        "text": "rate falls below the floor.",
                        "reason": "ATTESTED_ONLY",
                        "citation": "mined:T1",
                    },
                ],
            }
        )

    prime = engine.render(
        record("prime-rate"),
        "ir/positions:t_seam_index_prime-rate",
        _ctx(data, persona),
        random.Random(1),
    )
    assert prime.text == "the prime rate falls below the floor."
    libor = engine.render(
        record("libor"),
        "ir/positions:t_seam_index_libor",
        _ctx(data, persona),
        random.Random(1),
    )
    assert libor.text == "the LIBOR rate falls below the floor."


def test_seam_hyphenated_name_is_not_a_seam(data, persona) -> None:
    # A hyphen-joined form against a fill opening with the same word is
    # an attested name (PRIDES expansion), never a seam: both sides stand.
    record = _record(
        {
            "id": "t_seam_hyphen",
            "skeleton": "the zero-premium {instrument} matured.",
            "slots": {
                "instrument": {
                    "kind": "entity",
                    "source": "instruments",
                    "filters": {"instrument": "prepaid_forward"},
                },
            },
            "classes": ["eq"],
            "category": "eq",
            "fixed_spans": [
                {
                    "text": "the zero-premium",
                    "reason": "ATTESTED_ONLY",
                    "citation": "mined:T1",
                },
                {"text": "matured.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"},
            ],
        }
    )
    ctx = dc_replace(
        _ctx(data, persona),
        surface_cache={"prepaid_forward": "Premium Income Equity Securities"},
    )
    result = engine.render(record, "eq/positions:t_seam_hyphen", ctx, random.Random(1))
    assert result.text == "the zero-premium Premium Income Equity Securities matured."


def test_nonuse_leg_fills_no_instrument(data, persona) -> None:
    # A NONUSE leg places no instrument and demands no instrument fill:
    # the gen denials record names its fixed form; no GEN pool draw.
    key = "gen/denials:gen_den_did_not_hold"
    leg = ActionLeg(
        ActionKind.NONUSE,
        RiskClass.GEN,
        nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
    )
    plan = ActionPlan(legs=(leg,))
    ctx = composer.make_context(persona, data, plan)
    facts = engine.PositionFacts(
        instrument="generic_derivative_contracts",
        surface_form="derivative instruments",
        position_form="derivative instruments",
        notional="$10,000,000",
        maturity_year=2013,
        maturity_date="December 31, 2013",
    )
    ctx = dc_replace(ctx, position_facts={("gen", ""): facts})
    result = sections.render_leg({key: data.templates[key]}, leg, ctx, random.Random(4))
    assert "derivative instruments" in result.text
    instrument_fills = [
        f for f in result.fills if f.kind == "entity" and f.source == "instruments"
    ]
    assert (
        instrument_fills
        and instrument_fills[0].detail == "generic_derivative_contracts"
    )


def test_falsepos_amount_slots_bind(data) -> None:
    # The panel-crash records: a falsepos record fills no unbindable state
    # slot — its amount is drawn, and the trap wording stands unchanged.
    surface = composer.surface_persona(data, EraId.FAS161, random.Random(1))
    ctx = composer.make_context(surface, data, ActionPlan())
    for key, wording in (
        (
            "falsepos/wrong-sense/cap:market_capitalization",
            "market capitalization was approximately",
        ),
        ("falsepos/proximity/contextual:pnl_quant_chain", "Net income was"),
    ):
        result = engine.render(data.templates[key], key, ctx, random.Random(3))
        assert wording in result.text
        assert "$" in result.text


def test_seeded_panel_shows_no_collapsed_forms() -> None:
    # Standing panel, fixed seeds: the three collapsed-form seams occur
    # zero times, and the panel entry point runs (act-1 crash class).
    import re

    from generator2.surfaces.generate import generate_panel

    specimens = generate_panel("recurrence-panel", 20261206, 120)
    assert len(specimens) == 120
    forms = (
        re.compile(r"\bthe\s+the\b", re.I),
        re.compile(r"\brate\s+rate\b", re.I),
        re.compile(r"\byear\s+year\b", re.I),
    )
    for specimen in specimens:
        for form in forms:
            assert not form.search(specimen.text), (
                f"collapsed form {form.pattern!r} in panel specimen "
                f"(seed {specimen.seed})"
            )


def test_category_mismatch_realizes(data) -> None:
    key = "ir/positions:pos_pay_fixed_conversion"
    ctx = _ctx(data, _pre2001_persona())
    asked = dc_replace(ctx, expected_realizes="EXIT")
    with pytest.raises(CategoryMismatch, match="not 'EXIT'"):
        engine.render(data.templates[key], key, asked, random.Random(1))


def test_paradigm_agreement_with_subject(data) -> None:
    # A form-free paradigm slot inflects by subject: first-person plural
    # takes the base form, a third-person subject the third-singular.
    record = _record(
        {
            "id": "t_agreement",
            "skeleton": "{subject} {use} swaps.",
            "slots": {
                "subject": {"kind": "state", "source": "subject_form"},
                "use": {"kind": "paradigm", "source": "use:usage"},
            },
            "fixed_spans": [
                {"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}
            ],
        }
    )
    base = dict(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=2010,
        era=EraId.FAS161,
    )
    we = Persona(**base, subject_form="we")
    company = Persona(**base, subject_form="the Company")
    assert (
        engine.render(
            record, "ir/positions:t_agreement", _ctx(data, we), random.Random(1)
        ).text
        == "we use swaps."
    )
    assert (
        engine.render(
            record, "ir/positions:t_agreement", _ctx(data, company), random.Random(1)
        ).text
        == "the Company uses swaps."
    )


# R-2 agreement (spec §4.4): forms selected from bound subject/frame;
# plain=pair, modal/do-neg/inf.=base, be/have=participle; unattested refuses.


def _agr_record(rid: str, skeleton: str, slots: dict, spans: list) -> TemplateRecord:
    return _record(
        {"id": rid, "skeleton": skeleton, "slots": slots, "fixed_spans": spans}
    )


def _agr_render(data, record, persona) -> str:
    return engine.render(
        record, f"ir/positions:{record.id}", _ctx(data, persona), random.Random(1)
    ).text


_SUBJECT = {"subject": {"kind": "state", "source": "subject_form"}}


def test_agreement_plain_frame_selects_the_pair(data, persona) -> None:
    cases = [
        ("designate:intent", "designate", "designates"),
        ("elect:intent", "elect", "elects"),
        ("terminate:transaction", "terminate", "terminates"),
        ("seek:usage", "seek", "seeks"),
        ("enter:intent", "enter into", "enters into"),
        ("hold:usage", "hold", "holds"),
    ]
    for source, base_form, third_form in cases:
        record = _agr_record(
            "t_agr_plain",
            "{subject} {verb} swaps.",
            {**_SUBJECT, "verb": {"kind": "paradigm", "source": source}},
            [{"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}],
        )
        we = dc_replace(persona, subject_form="we")
        company = dc_replace(persona, subject_form="the Company")
        assert _agr_render(data, record, we) == f"we {base_form} swaps."
        assert _agr_render(data, record, company) == f"the Company {third_form} swaps."


def test_agreement_modal_and_infinitive_take_the_base(data, persona) -> None:
    modal = _agr_record(
        "t_agr_modal",
        "{subject} may {verb} swaps.",
        {**_SUBJECT, "verb": {"kind": "paradigm", "source": "enter:intent"}},
        [
            {"text": "may", "reason": "GRAMMAR_FRAME", "citation": "grammar:x"},
            {"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"},
        ],
    )
    infinitive = _agr_record(
        "t_agr_infinitive",
        "{subject} {be} authorized to {verb} swaps.",
        {
            **_SUBJECT,
            "be": {"kind": "state", "source": "aux_be"},
            "verb": {"kind": "paradigm", "source": "enter:intent"},
        },
        [
            {
                "text": "authorized to",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:x",
            },
            {"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"},
        ],
    )
    we = dc_replace(persona, subject_form="we")
    company = dc_replace(persona, subject_form="the Company")
    assert _agr_render(data, modal, we) == "we may enter into swaps."
    assert _agr_render(data, modal, company) == "the Company may enter into swaps."
    assert _agr_render(data, infinitive, we) == "we are authorized to enter into swaps."
    assert (
        _agr_render(data, infinitive, company)
        == "the Company is authorized to enter into swaps."
    )


def test_agreement_negation_takes_the_base(data, persona) -> None:
    record = _agr_record(
        "t_agr_negated",
        "{subject} {neg} {verb} swaps.",
        {
            **_SUBJECT,
            "neg": {"kind": "paradigm", "source": "negate_do:negation"},
            "verb": {"kind": "paradigm", "source": "use:usage"},
        },
        [{"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}],
    )
    we = dc_replace(persona, subject_form="we")
    company = dc_replace(persona, subject_form="the Company")
    assert _agr_render(data, record, we) == "we do not use swaps."
    assert _agr_render(data, record, company) == "the Company does not use swaps."


def test_agreement_auxiliary_state_values(data, persona) -> None:
    perfect = _agr_record(
        "t_agr_perfect",
        "{subject} {have} {verb} swaps.",
        {
            **_SUBJECT,
            "have": {"kind": "state", "source": "aux_have"},
            "verb": {"kind": "paradigm", "source": "enter:intent"},
        },
        [{"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}],
    )
    do_negation = _agr_record(
        "t_agr_do",
        "{subject} {do} not {verb} swaps.",
        {
            **_SUBJECT,
            "do": {"kind": "state", "source": "aux_do"},
            "verb": {"kind": "paradigm", "source": "use:usage"},
        },
        [
            {"text": "not", "reason": "GRAMMAR_FRAME", "citation": "grammar:x"},
            {"text": "swaps.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"},
        ],
    )
    past_be = _agr_record(
        "t_agr_past_be",
        "{subject} {was} party to swaps.",
        {**_SUBJECT, "was": {"kind": "state", "source": "aux_be_past"}},
        [
            {
                "text": "party to swaps.",
                "reason": "ATTESTED_ONLY",
                "citation": "mined:T1",
            }
        ],
    )
    we = dc_replace(persona, subject_form="we")
    company = dc_replace(persona, subject_form="the Company")
    assert _agr_render(data, perfect, we) == "we have entered into swaps."
    assert _agr_render(data, perfect, company) == "the Company has entered into swaps."
    assert _agr_render(data, do_negation, we) == "we do not use swaps."
    assert _agr_render(data, do_negation, company) == "the Company does not use swaps."
    assert _agr_render(data, past_be, we) == "we were party to swaps."
    assert _agr_render(data, past_be, company) == "the Company was party to swaps."


def test_agreement_passive_takes_the_participle(data, persona) -> None:
    record = _agr_record(
        "t_agr_passive",
        "{subject} holds swaps that cannot be {verb} as hedges.",
        {**_SUBJECT, "verb": {"kind": "paradigm", "source": "designate:intent"}},
        [
            {
                "text": "holds swaps that cannot be",
                "reason": "GRAMMAR_FRAME",
                "citation": "grammar:x",
            },
            {"text": "as hedges.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"},
        ],
    )
    we = dc_replace(persona, subject_form="we")
    company = dc_replace(persona, subject_form="the Company")
    assert (
        _agr_render(data, record, we)
        == "we holds swaps that cannot be designated as hedges."
    )
    assert (
        _agr_render(data, record, company)
        == "the Company holds swaps that cannot be designated as hedges."
    )


def test_agreement_unattested_selection_refuses(data, persona) -> None:
    # seek carries no past form: a perfect frame over seek is an unattested
    # crossing and refuses — the mechanism never approximates.
    record = _agr_record(
        "t_agr_refusal",
        "{subject} {have} {verb} cover.",
        {
            **_SUBJECT,
            "have": {"kind": "state", "source": "aux_have"},
            "verb": {"kind": "paradigm", "source": "seek:usage"},
        },
        [{"text": "cover.", "reason": "ATTESTED_ONLY", "citation": "mined:T1"}],
    )
    with pytest.raises(UnattestedCrossing):
        _agr_render(data, record, dc_replace(persona, subject_form="we"))


def test_agreement_named_stock_specimens(data, persona) -> None:
    # The register's named glitch specimens, on the stock records: each
    # rendered wrong before the mechanism and renders right under it.
    cases = [
        (
            "shared/programme:sh_prg_programme_may",
            "the Company",
            "may enter into",
            "may enters",
        ),
        (
            "cp/denials:den-no-entry-year",
            "the Company",
            "does not enter into",
            "does not enters",
        ),
        (
            "cp/npns:npns-policy-bar",
            "the Company",
            "cannot be designated",
            "cannot be designate as",
        ),
        (
            "contexts/market-risk:mr_value_at_risk",
            "we",
            "we use value at risk",
            "we uses",
        ),
        (
            "cr/denials:cr_den_does_not_use_credit_derivatives",
            "the Company",
            "the Company does not use",
            "do not use",
        ),
        (
            "cr/denials:cr_den_does_not_use_credit_derivatives",
            "we",
            "we do not use",
            "we does not",
        ),
        (
            "eq/denials:eq-den-do-not-hedge",
            "we",
            "we do not use",
            "we does not",
        ),
        (
            "eq/denials:eq-den-do-not-hedge",
            "the Company",
            "the Company does not use",
            "the Company do not",
        ),
    ]
    for key, subject_form, expected, forbidden in cases:
        record = data.templates[key]
        subject = dc_replace(persona, subject_form=subject_form)
        text = _agr_render(data, record, subject)
        assert expected in text, (key, text)
        assert forbidden not in text, (key, text)


def test_agreement_leg_render_carries_the_subjects_auxiliary(data) -> None:
    # The convicted leg specimen: a position record rendered through
    # sections.render_leg under a first-person persona carried 3rd-person aux.
    persona = dc_replace(_pre2001_persona(), subject_form="we")
    leg = ActionLeg(ActionKind.HOLD, RiskClass.IR, instrument="interest_rate_swap")
    ctx = composer.make_context(persona, data, ActionPlan(legs=(leg,)))
    ctx = dc_replace(
        ctx,
        placed=(("ir", "interest_rate_swap"),),
        position_facts={("ir", "interest_rate_swap"): SWAP_FACTS},
    )
    key = "ir/positions:pos_pay_fixed_conversion"
    result = sections.render_leg({key: data.templates[key]}, leg, ctx, random.Random(3))
    assert "we have entered into" in result.text
    assert "we has" not in result.text


def _institution_record(filters: dict) -> TemplateRecord:
    return _record(
        {
            "id": "t_institution_kind",
            "skeleton": "{subject} {institution}.",
            "slots": {
                "subject": {"kind": "state", "source": "subject_form"},
                "institution": {
                    "kind": "entity",
                    "source": "institutions",
                    "filters": filters,
                },
            },
            "fixed_spans": [
                {
                    "text": ".",
                    "reason": "GRAMMAR_FRAME",
                    "citation": "grammar:statement-terminator",
                }
            ],
        }
    )


def test_entity_draw_kind_filter_admits_only_that_kind(data, persona) -> None:
    kinds = {e.id: e.kind for e in data.institutions}
    record = _institution_record({"kind": "clearinghouse"})
    drawn = set()
    for seed in range(40):
        result = engine.render(
            record,
            "ir/positions:t_institution_kind",
            _ctx(data, persona),
            random.Random(seed),
        )
        fill = next(f for f in result.fills if f.slot == "institution")
        assert kinds[fill.detail] == "clearinghouse"
        drawn.add(fill.detail)
    # The clearinghouse pool is plural in the stock: both names draw.
    assert len(drawn) >= 2


def test_entity_draw_kind_filter_no_admissible_kind_refuses(data, persona) -> None:
    record = _institution_record({"kind": "no_such_kind"})
    with pytest.raises(UnresolvedReference, match="empty for this render"):
        engine.render(
            record,
            "ir/positions:t_institution_kind",
            _ctx(data, persona),
            random.Random(1),
        )


def test_entity_draw_pinned_id_must_match_kind_filter(data, persona) -> None:
    kinds = {e.id: e.kind for e in data.institutions}
    exchange_id = next(i for i, k in kinds.items() if k == "exchange")
    record = _institution_record({"id": exchange_id, "kind": "clearinghouse"})
    with pytest.raises(UnresolvedReference, match="not the 'clearinghouse'"):
        engine.render(
            record,
            "ir/positions:t_institution_kind",
            _ctx(data, persona),
            random.Random(1),
        )
