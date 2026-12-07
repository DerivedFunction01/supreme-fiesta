"""The standards specimen surface (spec §1.4): standards-update
constructions (Intent 9) — pronouncement-as-subject prose whose
phase (announcement / pending / adoption / post) is priced per
pronouncement against its phase windows, with the era register
governing which standards the persona's era can cite. A thin
surface over the contracts + engine: an empty plan (the prose is
about the pronouncement, and grounds no position) and records from
the standards scope rendered through the one engine.
"""

from __future__ import annotations

import random
from dataclasses import replace

from generator2 import composer, engine
from generator2.contracts import ActionPlan, EraId
from generator2.records import CategoryMismatch
from generator2.state import build_state


def _family_stem(pronouncement_id: str) -> str:
    """The standards family a pronouncement's records file under:
    one file per pronouncement family, named by the pronouncement
    (sfas-133 -> fas133, asu-2011-11 -> asu2011-11). A record whose
    slots merely reference another pronouncement (an amendment's
    object) is not that pronouncement's record."""
    stem = pronouncement_id.replace("-", "", 1)
    return stem[1:] if stem.startswith("sfas") else stem


def render_specimen(
    seed: int,
    era: EraId,
    *,
    pronouncement: str | None = None,
    phase: str | None = None,
) -> composer.Specimen:
    """One standards specimen. Where a pronouncement is named, the
    record drawn is one of its family records; where a phase is
    named, the record carries that phase."""
    data = composer.bundle()
    rng = random.Random(seed)
    persona = composer.surface_persona(data, era, rng)
    plan = ActionPlan()
    ctx = composer.make_context(persona, data, plan)
    pool = []
    for key, record in data.templates.items():
        if record.scope != "standards" or era.value not in record.eras:
            continue
        if phase is not None and record.phase != phase:
            continue
        if pronouncement is not None and record.family != _family_stem(pronouncement):
            continue
        pool.append((key, record))
    if not pool:
        raise CategoryMismatch(
            f"no standards record for era {era.value}"
            + (f", pronouncement {pronouncement!r}" if pronouncement else "")
            + (f", phase {phase!r}" if phase else "")
        )
    key, record = rng.choice(pool)
    render = engine.render(record, key, replace(ctx, leg_class=None), rng)
    state = build_state(persona, plan)
    return composer.Specimen(
        text=render.text,
        state=state,
        persona=persona,
        plan=plan,
        renders=(render,),
        seed=seed,
    )
