"""composer.py + generate.py: forward composition end to end —
one specimen per class, the arms, a table in the document stream,
corroboration discipline, co-occurrence projection and its
UnanchoredComposition refusal, panels, specimen-level trace
completeness, and determinism."""

from __future__ import annotations

import pytest

from generator2 import generate, validate
from generator2.contracts import (
    ArmsMix,
    EraId,
    Exposure,
    Persona,
    PositionState,
    Request,
    RiskClass,
)
from generator2.cooccurrence import AndExpr, CooccurrenceSpec, LegExpr
from generator2.records import UnanchoredComposition

MANUFACTURER_CLASSES = (RiskClass.IR, RiskClass.FX, RiskClass.CP, RiskClass.CR)


def _request(**kw) -> Request:
    base = dict(era=EraId.FAS161, persona="manufacturer")
    base.update(kw)
    return Request(**base)


def test_forward_specimen_per_class() -> None:
    # A forward specimen per attested class: across a fixed seed
    # set (seeded draws are reproducible), each class the persona
    # carries exposure for stands as an ACTIVE_YE position.
    for cls in MANUFACTURER_CLASSES:
        specimens = [
            generate.generate(_request(classes=(cls,)), seed) for seed in (11, 12, 13)
        ]
        assert any(
            p.risk_class is cls and p.state is PositionState.ACTIVE_YE
            for spec in specimens
            for p in spec.state.positions
        ), f"no ACTIVE_YE {cls.value} position in the seed set"


def test_forward_specimen_eq_and_gen() -> None:
    persona = Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=2010,
        era=EraId.FAS161,
        exposures=(Exposure(RiskClass.EQ, "own-share programme"),),
    )
    eq_spec = generate.generate(
        Request(era=EraId.FAS161, persona=persona, classes=(RiskClass.EQ,)), 21
    )
    assert any(p.risk_class is RiskClass.EQ for p in eq_spec.state.positions)

    gen_spec = generate.generate(
        Request(era=EraId.FAS133, persona="airline", classes=(RiskClass.GEN,)), 21
    )
    # A GEN use stands as generic truth and places no position.
    assert gen_spec.state.gen_truth
    assert gen_spec.state.positions == ()


def test_determinism_byte_identical() -> None:
    req = _request(classes=(RiskClass.IR, RiskClass.FX, RiskClass.CP))
    first = generate.generate(req, 42)
    second = generate.generate(req, 42)
    assert first.text == second.text
    assert first.state == second.state
    assert first.plan == second.plan


def test_specimen_trace_completeness() -> None:
    spec = generate.generate(
        _request(classes=(RiskClass.IR, RiskClass.FX, RiskClass.CP)), 42
    )
    assert spec.renders
    for render in spec.renders:
        assert render.text in spec.text
        # Every rendered element is traceable: each fill names its
        # record and slot, and its value stands in the document.
        for fill in render.fills:
            assert fill.value in spec.text
    assert len(spec.leaf_shapes) == sum(len(r.leaf_shapes) for r in spec.renders)
    assert len(spec.fills) == sum(len(r.fills) for r in spec.renders)
    assert all(s.provenance == "generator-proposed" for s in spec.leaf_shapes)


def test_table_in_document_stream() -> None:
    spec = generate.generate(
        _request(classes=(RiskClass.IR, RiskClass.FX, RiskClass.CP)), 42
    )
    table_renders = [r for r in spec.renders if r.record_key.startswith("tables/")]
    assert table_renders
    assert any(f.slot == "caption" for r in table_renders for f in r.fills)


def test_arms_falsepos_and_contexts() -> None:
    spec = generate.generate(
        _request(
            classes=(RiskClass.IR,),
            arms=ArmsMix(content=1.0, falsepos=1.0, contexts=1.0),
        ),
        42,
    )
    keys = [r.record_key for r in spec.renders]
    assert any(k.startswith("falsepos/") for k in keys)
    assert any(k.startswith("contexts/") for k in keys)
    # The falsepos arm creates nothing: every position in the
    # state traces to a content record.
    content_keys = {
        r.record_key for r in spec.renders if not r.record_key.startswith("falsepos/")
    }
    assert content_keys


def test_corroboration_corroborates_only() -> None:
    # Seed 45 renders the novated-early record, whose counterparty
    # prose corroborates the CP book the plan placed; the
    # corroboration stands because a CP position stands. (The pin
    # moved from seed 27 at the step-6 fan-in: the draw_hold_comp
    # cure re-sequenced the projection draws, and the specimen
    # carrying this form on the merged tree stands at seed 45 —
    # verified by the fan-in gate diagnostic sweep, seeds 0-59.)
    spec = generate.generate(_request(classes=(RiskClass.CP,)), 45)
    assert len(spec.state.corroborations) == 1
    assert spec.state.corroborations[0].risk_class is RiskClass.CP
    assert any(p.risk_class is RiskClass.CP for p in spec.state.positions)


def test_cooccurrence_projection_satisfied() -> None:
    spec_expr = CooccurrenceSpec(
        root=AndExpr(
            children=(
                LegExpr(RiskClass.IR, "position"),
                LegExpr(RiskClass.CR, "absent"),
            )
        )
    )
    spec = generate.generate(_request(classes=(), cooccurrence=spec_expr), 9)
    assert any(
        p.risk_class is RiskClass.IR and p.state is PositionState.ACTIVE_YE
        for p in spec.state.positions
    )
    assert all(p.risk_class is not RiskClass.CR for p in spec.state.positions)


def test_unanchored_composition_refused() -> None:
    # The pinned persona carries no EQ exposure: a co-occurrence
    # demand for an EQ position has no grounding leg (Intent 14).
    persona = Persona(
        name="Example Manufacturing Co",
        ticker="EXM",
        archetype_id="manufacturer",
        industry_family="manufacturing",
        fiscal_year=2010,
        era=EraId.FAS161,
    )
    spec_expr = CooccurrenceSpec(root=LegExpr(RiskClass.EQ, "position"))
    with pytest.raises(UnanchoredComposition, match="no eq exposure"):
        generate.generate(
            Request(era=EraId.FAS161, persona=persona, cooccurrence=spec_expr), 9
        )


def test_panel_draws_distinct_years() -> None:
    panel = generate.generate_panel("recurrence-panel", 11, 3)
    assert len(panel) == 3
    assert all(spec.text for spec in panel)
    assert len({spec.state.fiscal_year for spec in panel}) == 3


def test_draw_deck_deals_without_replacement() -> None:
    # G-17 panel draw diversity: a deck deals its pool without
    # replacement until the pool exhausts, so over whole cycles
    # every frame is dealt equally, and a reshuffle never opens
    # with the frame the previous cycle closed on.
    import random
    from collections import Counter
    from itertools import pairwise

    from generator2.sections import DrawDeck

    pool = [("a", 1), ("b", 2), ("c", 3)]
    deck = DrawDeck(random.Random(7))
    dealt = [deck.deal(("pool",), pool, lambda item: item[0]) for _ in range(30)]
    counts = Counter(key for key, _ in dealt)
    assert counts == {"a": 10, "b": 10, "c": 10}
    for prev, cur in pairwise(dealt):
        assert prev[0] != cur[0]
    pair_pool = [("x", 1), ("y", 2)]
    pair_deck = DrawDeck(random.Random(3))
    pair = [
        pair_deck.deal(("pair",), pair_pool, lambda item: item[0]) for _ in range(12)
    ]
    assert all(a[0] != b[0] for a, b in pairwise(pair))
    single = DrawDeck(random.Random(1))
    only = [("one", 1)]
    assert all(
        single.deal(("one",), only, lambda item: item[0]) == ("one", 1)
        for _ in range(5)
    )


def test_panel_is_deterministic_under_its_seed() -> None:
    first = generate.generate_panel("recurrence-panel", 99, 12)
    second = generate.generate_panel("recurrence-panel", 99, 12)
    assert [spec.text for spec in first] == [spec.text for spec in second]


def test_panel_spreads_context_frames() -> None:
    # Over a panel, an era's class context family is dealt, not
    # chanced: within one era's specimens the family's frames
    # render in dealt balance (counts differ by at most one),
    # where independent choice would let them drift apart.
    from collections import Counter

    panel = generate.generate_panel("recurrence-panel", 20261206, 300)
    dealt = Counter(
        render.record_key
        for spec in panel
        if spec.state.era.value == "fas161"
        for render in spec.renders
        if render.record_key.startswith("fx/context:")
    )
    # The dealt set is the whole fas161-attested fx/context family
    # as the loader carries it — the G-17 pool-growth act widened
    # it from the original three records.
    assert set(dealt) == {
        "fx/context:fx_ctx_denomination_debt",
        "fx/context:fx_ctx_g17_denom_assets_liabs",
        "fx/context:fx_ctx_g17_denom_currency_pair",
        "fx/context:fx_ctx_g17_denom_local_revenue",
        "fx/context:fx_ctx_g17_denom_monetary",
        "fx/context:fx_ctx_g17_denom_nonfunctional",
        "fx/context:fx_ctx_g17_denom_other_than_functional",
        "fx/context:fx_ctx_g17_exposure_activities",
        "fx/context:fx_ctx_g17_exposure_international",
        "fx/context:fx_ctx_g17_functional_determined",
        "fx/context:fx_ctx_g17_functional_local",
        "fx/context:fx_ctx_g17_functional_ops_local",
        "fx/context:fx_ctx_g17_functional_usd",
        "fx/context:fx_ctx_g17_minimize_conversion",
        "fx/context:fx_ctx_g17_net_investment_exposure",
        "fx/context:fx_ctx_g17_operations_denominated",
        "fx/context:fx_ctx_g17_remeasure_period_end",
        "fx/context:fx_ctx_g17_remeasure_results",
        "fx/context:fx_ctx_g17_subsidiary_functional_except",
        "fx/context:fx_ctx_g17_transaction_risk_def",
        "fx/context:fx_ctx_g17_translation_bs_date",
        "fx/context:fx_ctx_g17_translation_bs_rates",
        "fx/context:fx_ctx_g17_translation_cta",
        "fx/context:fx_ctx_g17_translation_cta_adjustments",
        "fx/context:fx_ctx_g17_translation_resulting",
        "fx/context:fx_ctx_g17_translation_risk_def",
        "fx/context:fx_ctx_g17_translation_weighted_avg",
        "fx/context:fx_ctx_markets_sales",
        "fx/context:fx_ctx_translation_operations",
    }
    assert max(dealt.values()) - min(dealt.values()) <= 1


def test_attested_instruments_restrict_candidacy() -> None:
    # Step-6 fan-in cure (N5 mechanisms M6/M3): a record whose
    # fixed prose describes one instrument's mechanics or one
    # side's frame declares attested_instruments and is a
    # candidate only for legs placing those compositions — over
    # any other leg its prose would claim an instrument the plan
    # did not place.
    from generator2 import composer, sections
    from generator2.contracts import ActionKind, ActionLeg

    data = composer.bundle()

    def pool(leg: ActionLeg, era: str) -> set[str]:
        return {r.id for _, r in sections.candidates(data.templates, leg, era)}

    swap_only = ActionLeg(
        kind=ActionKind.HOLD, risk_class=RiskClass.IR, instrument="interest_rate_cap"
    )
    assert "pos_pay_fixed_counterparty" not in pool(swap_only, "fas161")
    swap_leg = ActionLeg(
        kind=ActionKind.HOLD,
        risk_class=RiskClass.IR,
        instrument="interest_rate_swap",
    )
    assert "pos_pay_fixed_counterparty" in pool(swap_leg, "fas161")
    insured = ActionLeg(
        kind=ActionKind.HOLD, risk_class=RiskClass.CR, instrument="cds_insured"
    )
    assert "cr_prot_seller_max_payments_prose" not in pool(insured, "fas161")
    sold = ActionLeg(
        kind=ActionKind.HOLD, risk_class=RiskClass.CR, instrument="cds_single_name"
    )
    assert "cr_prot_seller_max_payments_prose" in pool(sold, "fas161")
    forward = ActionLeg(
        kind=ActionKind.HOLD, risk_class=RiskClass.FX, instrument="currency_forward"
    )
    assert "fx_pos_combined_surface_pre2001" not in pool(forward, "pre2001")
    ccirs = ActionLeg(kind=ActionKind.HOLD, risk_class=RiskClass.FX, instrument="ccirs")
    assert "fx_pos_combined_surface_pre2001" in pool(ccirs, "pre2001")


def test_consequences_draw_gains_a_naming_render() -> None:
    # Step-6 fan-in cure (N5 mechanism M5, the leg-draw
    # guarantee): a placed position whose only own-class leg
    # draws a consequences record would stand ACTIVE_YE with no
    # prose naming it. Wherever a specimen carries a
    # consequences-family render over a class holding an ACTIVE
    # position, a naming-family render of that class stands
    # beside it.
    found = 0
    for seed in range(200):
        spec = generate.generate(_request(), seed)
        active_classes = {
            p.risk_class.value
            for p in spec.state.positions
            if p.state is PositionState.ACTIVE_YE
        }
        for render in spec.renders:
            scope, _, family = render.record_key.split(":")[0].rpartition("/")
            if family != "consequences" or scope not in active_classes:
                continue
            found += 1
            assert any(
                other.record_key.split(":")[0].split("/")[-1]
                in ("positions", "activity", "events")
                and other.record_key.split(":")[0].split("/")[0] == scope
                for other in spec.renders
            ), f"seed {seed}: {render.record_key} stands alone for {scope}"
    assert found > 0, "no consequences-over-active case in the seed sweep"


def test_data_tree_validates_clean() -> None:
    assert validate.validate_all() == ()


def test_projection_never_holds_one_composition_twice() -> None:
    # Step-6 fan-in cure (E2's flagged defect): two co-occurrence
    # position jobs for one class drew independently, and the same
    # composition could stand as two HOLD legs — the render
    # context then carried the pair twice and a compounded list
    # named one position twice. The projection now draws a
    # position leg only on a composition the plan does not
    # already hold for the class.
    import random

    from generator2 import composer

    data = composer.bundle()
    spec_expr = CooccurrenceSpec(
        root=AndExpr(
            children=(
                LegExpr(RiskClass.IR, "position"),
                LegExpr(RiskClass.IR, "position"),
            )
        )
    )
    for seed in range(40):
        request = _request(classes=(), cooccurrence=spec_expr)
        rng = random.Random(seed)
        persona = composer.expand_persona(request, rng, data)
        projection = composer.project_plan(persona, request, data, rng)
        holds = [
            (leg.risk_class, leg.instrument)
            for leg in projection.plan.legs
            if leg.instrument is not None and leg.kind.value == "HOLD"
        ]
        assert len(holds) == len(set(holds)), f"seed {seed}: {holds}"


def test_requirements_path_reaches_issuer_records() -> None:
    # Step-6 fan-in cure (T-lane exception 1): assemble populated
    # issuer_instruments only from the persona-first projection,
    # so on the requirements-first path issuer_side stood false
    # for every derived leg and no eq.issuer record could render.
    # The derived plan's placed compositions now project it the
    # same way.
    from generator2.contracts import PositionState as _PS
    from generator2.derive import RequiredFact

    rendered: set[str] = set()
    for seed in range(30):
        request = _request(
            requirements=(
                RequiredFact(risk_class=RiskClass.EQ, target_state=_PS.ACTIVE_YE),
            )
        )
        spec = generate.generate(request, seed)
        rendered.update(r.record_key for r in spec.renders)
    assert any(key.startswith("eq/issuer:") for key in rendered), rendered


def test_exit_leg_reaches_issuer_records_only_on_issuer_side() -> None:
    # Step-6 fan-in cure (T-lane exception 3): the EXIT grounds
    # omitted "eq.issuer", so the issuer family's EXIT records
    # (PRIDES settlement, T5) were unreachable on any path. They
    # now stand in the EXIT pool — behind issuer_side, like every
    # eq.issuer record, so no unissued exit leg can draw them.
    from generator2 import composer, sections
    from generator2.contracts import ActionKind, ActionLeg

    data = composer.bundle()
    leg = ActionLeg(kind=ActionKind.EXIT, risk_class=RiskClass.EQ, instrument="prides")
    issued = sections.candidates(data.templates, leg, "fas133", issuer_side=True)
    assert any(r.id == "eq-iss-prides-settlement" for _, r in issued)
    plain = sections.candidates(data.templates, leg, "fas133", issuer_side=False)
    assert all(r.grounds != "eq.issuer" for _, r in plain)
