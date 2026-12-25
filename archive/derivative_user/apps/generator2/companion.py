"""Companion renders (G2G-009 form 1a): second positions/designation
renders drawn on derived streams, joining `renders` only in the caller —
ground-truth state is untouched by either draw."""

from __future__ import annotations

import random

from generator2 import engine, sections
from generator2.contracts import ActionLeg
from generator2.records import Refusal


def pos_companion(
    data,
    leg: ActionLeg,
    ctx: engine.RenderContext,
    *,
    seed: int,
    renders_count: int,
    era: str,
    issuer_side: bool,
    standing_pairs: int,
    glue_ready: bool,
    deck: sections.DrawDeck | None,
    leg_renders: list,
) -> engine.RenderResult | None:
    """A second positions-family render for this leg, on a distinct
    record; None where no record remains or the draw refuses."""
    try:
        rendered_ids = {
            data.templates[render.record_key].id
            for _, render in leg_renders
            if _ is leg and render.record_key in data.templates
        }
        pool = sections.candidates(
            data.templates,
            leg,
            era,
            issuer_side=issuer_side,
            standing_pairs=standing_pairs,
            glue_ready=glue_ready,
            families=("positions",),
        )
        remaining = {record.id for _, record in pool} - rendered_ids
        if not remaining:
            return None
        return sections.render_leg(
            data.templates,
            leg,
            ctx,
            random.Random(
                f"companion-pos:{seed}:{leg.risk_class.value}:{renders_count}"
            ),
            issuer_side=issuer_side,
            standing_pairs=standing_pairs,
            glue_ready=glue_ready,
            families=("positions",),
            record_ids=frozenset(remaining),
            deck=deck,
        )
    except Refusal:
        return None


def des_companion(
    data,
    probe: ActionLeg,
    ctx: engine.RenderContext,
    *,
    seed: int,
    era: str,
    drawn: engine.RenderResult,
    deck: sections.DrawDeck | None,
) -> engine.RenderResult | None:
    """A second designation render on a distinct record from the drawn
    one; None where no record remains or the draw refuses."""
    try:
        drawn_id = (
            data.templates[drawn.record_key].id
            if drawn.record_key in data.templates
            else None
        )
        pool = sections.candidates(
            data.templates,
            probe,
            era,
            families=("designation",),
        )
        remaining = {record.id for _, record in pool} - {drawn_id}
        if not remaining:
            return None
        return sections.render_leg(
            data.templates,
            probe,
            ctx,
            random.Random(f"companion-des:{seed}:{probe.risk_class.value}"),
            families=("designation",),
            record_ids=frozenset(remaining),
            deck=deck,
        )
    except Refusal:
        return None
