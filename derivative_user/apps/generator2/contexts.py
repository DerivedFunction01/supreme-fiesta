"""The contexts specimen surface (spec §1.4): acct-cik's noise as
document contexts (Intent 8) — the genre arms placed around or
instead of derivative content, incl. the pre-2001 genre map. A
thin surface over the contracts + engine: an empty plan (a context
builds the document world and claims no position) and records from
the contexts scope rendered through the one engine.
"""

from __future__ import annotations

import random

from generator2 import composer, sections
from generator2.contracts import ActionPlan, EraId
from generator2.state import build_state


def render_specimen(
    seed: int, era: EraId, *, genre: str | None = None
) -> composer.Specimen:
    """One contexts specimen; `genre` narrows the draw to one
    genre family (e.g. 'risk-factors', 'genres-pre2001')."""
    data = composer.bundle()
    rng = random.Random(seed)
    persona = composer.surface_persona(data, era, rng)
    plan = ActionPlan()
    ctx = composer.make_context(persona, data, plan)
    index = data.templates
    if genre is not None:
        index = {
            key: record
            for key, record in index.items()
            if record.scope == "contexts" and record.family == genre
        }
    renders = sections.render_scope_records(index, "contexts", ctx, rng)
    state = build_state(persona, plan)
    return composer.Specimen(
        text="\n\n".join(r.text for r in renders),
        state=state,
        persona=persona,
        plan=plan,
        renders=renders,
        seed=seed,
    )
