"""List-slot rendering through the patterns stock: a compounded
multi-class list and a same-class list conjunction render with
their ListSlotProof discharged and standing in the computed
state; the glue-assignment distribution binds generic pairs to
the classes they resolve to; and the ambiguous-distribution
specimen renders as the falsepos proximity form, never as a
position."""

from __future__ import annotations

import random
from dataclasses import replace as dc_replace

import pytest

from generator2 import composer, engine, falsepos, sections
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    RiskClass,
)
from generator2.state import build_state

KEY = "cr/positions:cr_pos_related_party"
GLUE_KEY = "gen/glue:gen_glue_menu_assigns"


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


def _ctx(data, persona, plan, pairs):
    ctx = composer.make_context(persona, data, plan)
    return dc_replace(ctx, placed=pairs, position_facts=_facts(*pairs))


def test_multi_class_conjunction_proof(data, persona) -> None:
    pairs = (
        ("ir", "interest_rate_swap"),
        ("fx", "currency_forward"),
        ("cr", "cds_single_name"),
    )
    plan = ActionPlan(
        legs=tuple(
            ActionLeg(ActionKind.HOLD, RiskClass(cls), instrument=comp)
            for cls, comp in pairs
        )
    )
    ctx = _ctx(data, persona, plan, pairs)
    result = sections.render_leg(
        {KEY: data.templates[KEY]},
        ActionLeg(ActionKind.HOLD, RiskClass.CR, instrument="cds_single_name"),
        ctx,
        random.Random(4),
        standing_pairs=3,
    )
    assert len(result.list_proofs) == 1
    proof = result.list_proofs[0]
    assert proof.pattern == "multi-class-conjunction"
    assert set(proof.pairs) == set(pairs)
    assert proof.distribution in ("distributed-prefixing", "per-item")
    # The compounded list stands in the text: the list fill names
    # every pair's composition by its head form.
    list_fill = next(f for f in result.fills if f.kind == "list")
    for cls, comp_id in pairs:
        comp = next(
            c
            for c in data.inventory.compositions_for(RiskClass(cls), EraId.FAS161)
            if c.id == comp_id
        )
        assert comp.head in list_fill.value
    assert list_fill.value in result.text
    state = build_state(persona, plan, list_slot_proofs=result.list_proofs)
    assert state.proofs.list_slot_proofs == result.list_proofs


def test_same_class_list_conjunction_proof(data, persona) -> None:
    pairs = (("cr", "cds_basket_ftd"), ("cr", "cds_insured"))
    plan = ActionPlan(
        legs=tuple(
            ActionLeg(ActionKind.HOLD, RiskClass.CR, instrument=comp)
            for _, comp in pairs
        )
    )
    ctx = dc_replace(
        _ctx(data, persona, plan, pairs),
        list_pattern_override="same-class-list-conjunction",
    )
    result = sections.render_leg(
        {KEY: data.templates[KEY]},
        ActionLeg(ActionKind.HOLD, RiskClass.CR, instrument="cds_basket_ftd"),
        ctx,
        random.Random(4),
        standing_pairs=2,
    )
    assert len(result.list_proofs) == 1
    proof = result.list_proofs[0]
    assert proof.pattern == "same-class-list-conjunction"
    assert set(proof.pairs) == set(pairs)
    state = build_state(persona, plan, list_slot_proofs=result.list_proofs)
    assert state.proofs.list_slot_proofs == result.list_proofs


def test_glue_assignment_proof(data, persona) -> None:
    pairs = (("ir", "generic_swap"), ("gen", "generic_swap"))
    plan = ActionPlan(
        legs=(
            ActionLeg(ActionKind.HOLD, RiskClass.IR, instrument="generic_swap"),
            ActionLeg(ActionKind.HOLD, RiskClass.GEN, instrument="generic_swap"),
        )
    )
    ctx = _ctx(data, persona, plan, pairs)
    result = sections.render_leg(
        {GLUE_KEY: data.templates[GLUE_KEY]},
        ActionLeg(ActionKind.HOLD, RiskClass.GEN, instrument="generic_swap"),
        ctx,
        random.Random(4),
        standing_pairs=1,
        glue_ready=True,
    )
    assert len(result.list_proofs) == 1
    proof = result.list_proofs[0]
    assert proof.pattern == "generic-glue-assigns"
    assert proof.distribution == "glue-assignment"
    assert proof.pairs == (("ir", "generic_swap"),)
    state = build_state(
        persona,
        plan,
        gen_resolved_to=RiskClass.IR,
        list_slot_proofs=result.list_proofs,
    )
    assert state.proofs.list_slot_proofs == result.list_proofs
    assert state.gen_truth


def test_ambiguous_distribution_is_falsepos_never_position() -> None:
    # The glue-spans family carries the ambiguous distribution:
    # rendered as the distinct falsepos proximity specimen, it
    # discharges no list proof and stands no position.
    spec = falsepos.render_specimen(5, EraId.FAS133, family="glue-spans")
    assert spec.text
    assert any("glue-spans" in r.record_key for r in spec.renders)
    assert all(r.list_proofs == () for r in spec.renders)
    assert spec.state.positions == ()
