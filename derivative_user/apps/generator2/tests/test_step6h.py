"""Step-6h tests: the recovered old2 template stock — variant
records on the frame families, the stock renderer's slot fills,
the pending-slot discipline, and the persona name draw.

The stock's claim is narrow: every drawable variant renders with
no unfilled placeholder, its verb crossings (where the record
carries a `{verb}` slot) are the paradigm engine's attested forms,
and a variant naming a pending slot is carried in the data and
never drawn.
"""

from __future__ import annotations

import pytest

from derivative_user.apps.generator2 import names, stock
from derivative_user.apps.generator2.contracts import (
    Era,
    LengthBand,
    PositionKind,
    RiskClass,
    SpecimenRequest,
)
from derivative_user.apps.generator2.generate import _Composer, generate
from derivative_user.apps.generator2.inventory import STOCK_SLOTS, load_frame_families


def _composer(**overrides) -> _Composer:
    kwargs = {
        "seed": 20261206,
        "era": Era.FAS161,
        "positions": {
            RiskClass.IR: PositionKind.HELD,
            RiskClass.FX: PositionKind.DESIGNATED,
            RiskClass.CP: PositionKind.NONUSE,
            RiskClass.EQ: PositionKind.EXITED,
            RiskClass.CR: PositionKind.MENTION_ONLY,
        },
        "length_band": LengthBand.LONG,
    }
    kwargs.update(overrides)
    return _Composer(SpecimenRequest(**kwargs))


def test_families_carry_the_recovered_stock():
    families = load_frame_families()
    total = sum(len(f.variants) for f in families.values())
    assert total >= 550
    for family in families.values():
        for variant in family.variants:
            assert set(variant.slots) <= STOCK_SLOTS
            assert variant.source.startswith("old2 ")


def test_pending_variants_are_carried_but_never_drawn():
    families = load_frame_families()
    pending = [v for f in families.values() for v in f.variants if v.pending_slot]
    assert pending  # the named-slot carry exists
    for family in families.values():
        for variant in stock.drawable_variants(family.id):
            assert not variant.pending_slot


def test_new_document_families_stand():
    families = load_frame_families()
    for family_id in ("legal_proceedings", "ownership", "forward_looking"):
        assert family_id in families
        assert families[family_id].variants


@pytest.mark.parametrize(
    "family_id,cls,kind",
    [
        ("policy", None, None),
        ("standards", None, None),
        ("forward_looking", None, None),
        ("legal_proceedings", None, None),
        ("ownership", None, None),
        ("position", RiskClass.IR, PositionKind.HELD),
        ("position", RiskClass.CP, PositionKind.HELD),
        ("notional", RiskClass.FX, PositionKind.HELD),
        ("purpose", RiskClass.IR, PositionKind.HELD),
        ("designation", RiskClass.FX, PositionKind.DESIGNATED),
        ("designation", RiskClass.IR, PositionKind.DESIGNATED),
    ],
)
def test_stock_sentence_renders_fully_filled(family_id, cls, kind):
    composer = _composer()
    if not stock.drawable_variants(family_id, cls):
        pytest.skip(f"no drawable variant for {family_id}/{cls}")
    if cls is not None:
        # The compose flow places the section's instruments before
        # the stock step runs; the direct call mirrors that order.
        composer.place_instruments(cls, kind)
    text = stock.stock_sentence(composer, family_id, cls, kind)
    assert text
    assert "{" not in text and "}" not in text


def test_stock_verb_crossings_are_engine_placed():
    composer = _composer()
    composer.place_instruments(RiskClass.IR, PositionKind.HELD)
    before = len(composer.engine.crossings)
    drew_verb = False
    for _ in range(30):
        text = stock.stock_sentence(
            composer, "notional", RiskClass.IR, PositionKind.HELD
        )
        assert "{" not in text
    assert len(composer.engine.crossings) >= before
    drew_verb = len(composer.engine.crossings) > before
    assert drew_verb  # the notional stock carries {verb} templates


def test_generate_with_stock_is_deterministic():
    request = SpecimenRequest(
        seed=777,
        era=Era.FAS133,
        positions={RiskClass.IR: PositionKind.DESIGNATED},
        length_band=LengthBand.LONG,
    )
    first = generate(request)
    second = generate(request)
    assert first.text == second.text
    assert "{" not in first.text and "}" not in first.text


def test_stock_never_places_instruments_as_a_side_effect():
    composer = _composer()
    # With nothing placed for the class, a nonuse stock step may
    # only draw variants that need no placement — and rendering it
    # must leave the placed state untouched.
    step = stock.class_stock_step(
        composer, RiskClass.CP, PositionKind.NONUSE, LengthBand.LONG
    )
    if step is not None:
        text = step[1]()
        assert "{" not in text and "}" not in text
    assert composer._placed.get(RiskClass.CP) is None


def test_class_stock_step_respects_band_and_family_stock():
    composer = _composer()
    step = stock.class_stock_step(
        composer, RiskClass.IR, PositionKind.HELD, LengthBand.LONG
    )
    assert step is not None and step[0] == "position"
    assert (
        stock.class_stock_step(
            composer, RiskClass.IR, PositionKind.HELD, LengthBand.SHORT
        )
        is None
    )


def test_draw_company_name_is_seeded_and_shaped():
    import random

    first = names.draw_company_name(random.Random(42))
    second = names.draw_company_name(random.Random(42))
    assert first == second
    assert len(first.split()) >= 2
