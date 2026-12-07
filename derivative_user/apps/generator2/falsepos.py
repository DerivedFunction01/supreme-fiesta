"""The falsepos specimen surface (spec §1.4): fiesta's noise —
false-friend senses, cleaner-target forms, NEAR traps, mention
mass. A thin surface over the contracts + engine: it builds an
empty plan (the prose grounds nothing, and the StateRecord proves
exactly that) and renders records from the falsepos scope through
the one engine. Its families live in data/templates/falsepos/,
organized by first-kill.
"""

from __future__ import annotations

import random

from generator2 import composer, sections
from generator2.contracts import ActionPlan, EraId
from generator2.state import build_state


def render_specimen(
    seed: int,
    era: EraId,
    *,
    family: str | None = None,
) -> composer.Specimen:
    """One falsepos specimen. `family` narrows the draw to one
    first-kill family (e.g. 'glue-spans' for the ambiguous-
    distribution specimen form, which files here — never as a
    position in a class family)."""
    data = composer.bundle()
    rng = random.Random(seed)
    surface_persona = composer.surface_persona(data, era, rng)
    plan = ActionPlan()
    ctx = composer.make_context(surface_persona, data, plan)
    index = data.templates
    if family is not None:
        index = {
            key: record
            for key, record in index.items()
            if record.scope.startswith("falsepos") and record.family == family
        }
    renders = sections.render_scope_records(index, "falsepos", ctx, rng)
    state = build_state(surface_persona, plan)
    return composer.Specimen(
        text="\n\n".join(r.text for r in renders),
        state=state,
        persona=surface_persona,
        plan=plan,
        renders=renders,
        seed=seed,
    )
