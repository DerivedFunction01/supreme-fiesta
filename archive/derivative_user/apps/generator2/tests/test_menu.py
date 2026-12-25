"""R-1 menu restoration: programme-menu construction per class in its
positions family — placed instruments enumerated, ListSlotProof on the
StateRecord, R-2 agreement, per-era F10 proofs, potential/FX/credit menus."""

from __future__ import annotations

import random
from dataclasses import replace as dc_replace

import pytest
from generator2 import composer, docset, engine, sections
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Exposure,
    Persona,
    Request,
    RiskClass,
)
from generator2.cooccurrence import AndExpr, CooccurrenceSpec, LegExpr
from generator2.state import build_state
from generator2.surfaces import falsepos

BASE_SEED = 20261206
ERAS = ("pre2001", "fas133", "fas161", "offsetting_asu")
ERA_YEAR = {"pre2001": 1998, "fas133": 2004, "fas161": 2010, "offsetting_asu": 2016}
CLASSES = ("ir", "fx", "cp", "cr", "eq")

MENUS = {
    "ir": (
        "ir/positions:pos_menu_list",
        "same-class-list-conjunction-ir",
        (
            ("ir", "interest_rate_swap"),
            ("ir", "basis_swap"),
            ("ir", "interest_rate_cap"),
        ),
    ),
    "fx": (
        "fx/positions:fx_pos_menu_list",
        "same-class-list-conjunction",
        (
            ("fx", "currency_forward"),
            ("fx", "currency_futures"),
            ("fx", "currency_collar"),
        ),
    ),
    "cp": (
        "cp/positions:pos-menu-list",
        "same-class-list-conjunction-cp",
        (
            ("cp", "commodity_forward"),
            ("cp", "commodity_swap"),
            ("cp", "commodity_collar"),
        ),
    ),
    "cr": (
        "cr/positions:cr_pos_menu_list",
        "same-class-list-conjunction-cr",
        (
            ("cr", "cds_single_name"),
            ("cr", "credit_linked_note"),
            ("cr", "cds_insured"),
        ),
    ),
    "eq": (
        "eq/positions:eq-pos-menu-list",
        "same-class-list-conjunction-eq",
        (
            ("eq", "warrant"),
            ("eq", "prepaid_forward"),
            ("eq", "equity_collar"),
        ),
    ),
}


@pytest.fixture(scope="module")
def data() -> composer.DataBundle:
    return composer.bundle()


def _facts(*pairs: tuple[str, str]) -> dict[tuple[str, str], engine.PositionFacts]:
    return {
        pair: engine.PositionFacts(
            instrument=pair[1],
            surface_form=pair[1].replace("_", " "),
            position_form=pair[1].replace("_", " "),
            notional="$10,000,000",
            maturity_year=2013,
            maturity_date="December 31, 2013",
        )
        for pair in pairs
    }


def _render_menu(data, persona, key, pairs):
    plan = ActionPlan(
        legs=tuple(
            ActionLeg(ActionKind.HOLD, RiskClass(cls), instrument=comp)
            for cls, comp in pairs
        )
    )
    ctx = composer.make_context(persona, data, plan)
    ctx = dc_replace(ctx, placed=pairs, position_facts=_facts(*pairs))
    record = data.templates[key]
    result = sections.render_leg(
        {key: record},
        ActionLeg(ActionKind.HOLD, RiskClass(pairs[0][0]), instrument=pairs[0][1]),
        ctx,
        random.Random(4),
        standing_pairs=len(pairs),
    )
    return plan, result


@pytest.mark.parametrize("cls", CLASSES)
def test_menu_renders_every_placed_instrument(data, persona, cls: str) -> None:
    key, pattern, pairs = MENUS[cls]
    plan, result = _render_menu(data, persona, key, pairs)
    assert len(result.list_proofs) == 1
    proof = result.list_proofs[0]
    assert proof.pattern == pattern
    assert set(proof.pairs) == set(pairs)
    # Every listed instrument is named in the fill by its attested
    # plural form (or head, where the stock declares no plural).
    list_fill = next(f for f in result.fills if f.kind == "list")
    for cls_, comp_id in pairs:
        comp = next(
            c
            for c in data.inventory.compositions_for(RiskClass(cls_), EraId.FAS161)
            if c.id == comp_id
        )
        assert engine.plural_form(comp) in list_fill.value
    assert list_fill.value in result.text
    # State carriage: the proof stands on the computed record and every
    # claimed pair stands as a position (build_state refuses otherwise).
    state = build_state(persona, plan, list_slot_proofs=result.list_proofs)
    assert state.proofs.list_slot_proofs == result.list_proofs
    assert {(p.risk_class.value, p.instrument) for p in state.positions} == set(pairs)


@pytest.mark.parametrize("cls", CLASSES)
def test_menu_agreement_both_subjects(data, persona, cls: str) -> None:
    key, _pattern, pairs = MENUS[cls]
    texts = {}
    for subject in ("we", "the Company"):
        subject_persona = dc_replace(persona, subject_form=subject)
        _plan, result = _render_menu(data, subject_persona, key, pairs)
        texts[subject] = result.text
    if cls == "eq":
        # The EQ frame is its attested fixed-subject menu sentence: no persona
        # subject governs its verb, so the render is subject-invariant.
        assert texts["we"] == texts["the Company"]
        assert texts["we"].startswith("Such instruments to date have been limited to")
    else:
        # Frame selection via R-2: the paradigm slot takes base under "we",
        # third singular under "the Company" — selected, never repaired.
        assert " we use " in f" {texts['we']} "
        assert " the Company uses " in f" {texts['the Company']} "


def _probe_persona(era: str, classes: tuple[str, ...]) -> Persona:
    return Persona(
        name="Measurement Co",
        ticker="MSR",
        archetype_id="measurement",
        industry_family="measurement",
        fiscal_year=ERA_YEAR[era],
        era=EraId(era),
        exposures=tuple(
            Exposure(risk_class=RiskClass(c), shape="measurement") for c in classes
        ),
        subject_form="we",
    )


@pytest.mark.parametrize("cls", CLASSES)
@pytest.mark.parametrize("era", ERAS)
def test_same_class_list_proves_per_class_era(cls: str, era: str) -> None:
    """The F10 same-class form, in the harness's request shape: over a
    fixed seed range, a ListSlotProof names >= 2 placed positions (base: CR)."""
    ei, ci = ERAS.index(era), CLASSES.index(cls)
    hits = 0
    for s in range(120):
        seed = BASE_SEED + 15000 + ei * 1000 + ci * 100 + s
        req = Request(
            era=EraId(era),
            persona=_probe_persona(era, CLASSES),
            cooccurrence=CooccurrenceSpec(
                root=AndExpr(
                    (
                        LegExpr(RiskClass(cls), "position"),
                        LegExpr(RiskClass(cls), "position"),
                    )
                )
            ),
        )
        try:
            spec = docset.render_pattern_specimen(
                "same-class-list-conjunction", req, seed
            )
        except Exception:
            continue
        mine = {
            pair
            for pr in spec.state.proofs.list_slot_proofs
            if pr.pattern == "same-class-list-conjunction"
            for pair in pr.pairs
            if pair[0] == cls
        }
        if len(mine) >= 2:
            hits += 1
            break
    assert hits >= 1, f"no same-class list proof for {cls} in {era} over 120 seeds"


@pytest.mark.parametrize("era", ERAS)
def test_conjunction_proves_per_era(era: str) -> None:
    """The F10 conjunction form: a persona-first IR+FX book's list slot
    under multi-class-conjunction proves both classes (base: no era)."""
    ei = ERAS.index(era)
    hits = 0
    for s in range(60):
        seed = BASE_SEED + 13000 + ei * 100 + s
        req = Request(era=EraId(era), persona=_probe_persona(era, ("ir", "fx")))
        try:
            spec = docset.render_pattern_specimen("multi-class-conjunction", req, seed)
        except Exception:
            continue
        if any(
            p.pattern == "multi-class-conjunction"
            for p in spec.state.proofs.list_slot_proofs
        ) and {p.risk_class.value for p in spec.state.positions} >= {"ir", "fx"}:
            hits += 1
            break
    assert hits >= 1, f"no conjunction proof in {era} over 60 seeds"


def test_potential_menu_grounds_nothing(data, persona) -> None:
    """Potential carriage is carried stock: the IR objectives menu (T10)
    realizes MENTION, grounds nothing (R-B8), and discharges no list proof."""
    key = "ir/positions:pos_menu_programme"
    record = data.templates[key]
    assert record.grounds == "none"
    assert list(record.realizes) == ["MENTION"]
    assert not any(s.kind == "list" for s in record.slots.values())
    # A MENTION leg names no instrument: the record pins its own five
    # compositions, and a leg naming one is excluded by the pin filter.
    leg = ActionLeg(ActionKind.MENTION, RiskClass.IR)
    plan = ActionPlan(legs=(leg,))
    ctx = composer.make_context(persona, data, plan)
    result = sections.render_leg(
        {key: record},
        leg,
        ctx,
        random.Random(4),
        standing_pairs=0,
    )
    assert result.list_proofs == ()
    assert result.text


def test_fx_definition_enumeration_is_mention_only(data) -> None:
    """The FX definition enumeration (mined T2) stands in its falsepos
    home: renders in its attested era and stands no position."""
    seen = 0
    for seed in range(40):
        spec = falsepos.render_specimen(seed, EraId.PRE2001, family="definitions")
        assert spec.state.positions == ()
        if any("swap_contract_enumeration" in r.record_key for r in spec.renders):
            seen += 1
            assert "interest rate swap agreement, basis swap" in spec.text
            assert "cross-currency rate swap agreement" in spec.text
    assert seen >= 1, "definition enumeration never rendered over 40 seeds"


def test_credit_event_enumeration_era_forms(data, persona) -> None:
    """Credit-events era forms: T1 three-event definition (pre2001/fas133)
    and T16 standalone enumeration (fas161+) with full attested membership."""
    plan = ActionPlan()
    early = dc_replace(persona, era=EraId.PRE2001, fiscal_year=1998)
    ctx = composer.make_context(early, data, plan)
    key = "cr/protection:cr_prot_credit_event_definition"
    result = engine.render(data.templates[key], key, ctx, random.Random(4))
    assert result.text == (
        "A credit event is defined as bankruptcy, failure to pay "
        "or obligation acceleration."
    )
    ctx = composer.make_context(persona, data, plan)
    key = "cr/protection:cr_prot_credit_event_extended"
    result = engine.render(data.templates[key], key, ctx, random.Random(4))
    for member in (
        "bankruptcy",
        "dissolution or insolvency of the referenced entity",
        "failure to pay",
        "obligation acceleration",
        "repudiation and payment moratorium",
        "Debt restructurings are also considered a credit event in some cases.",
    ):
        assert member in result.text
