"""The public API (spec §1.4, §6.5): generate / generate_panel / generate_docset.
`generate(request, seed)`: one specimen; `documents > 1` routes to the docsets surface
(M8/M9) `generate_docset` exposes. `generate_panel`: a panel record (intents/batches)
drawn `count` times on derived seeds; both return (narrative, StateRecord) specimens.
"""

from __future__ import annotations

import random

from generator2 import composer, docset, sections
from generator2.contracts import ArmsMix, EraId, Request, RiskClass
from generator2.records import UnresolvedReference


def generate(request: Request, seed: int) -> composer.Specimen:
    if request.documents > 1:
        return generate_docset(request, seed)
    return composer.assemble(request, seed)


def generate_docset(request: Request, seed: int) -> composer.Specimen:
    """The docsets surface: a SET of documents across registrants/personas, per-document
    state — `generate`'s population form. Each assembles as its own book; the returned
    StateRecord attributes every position to its document/registrant, proving cells."""
    return docset.assemble_docset(request, seed)


def generate_panel(
    panel_id: str, seed: int, count: int
) -> tuple[composer.Specimen, ...]:
    """Draw a panel `count` times under successive derived seeds (seed_policy); no
    weights. Each draw cycles the panel's definitions; its archetype is drawn under
    the derived seed, uniformly. One deck (G-17) deals pools without replacement."""
    data = composer.bundle()
    panel = data.intents.panels.get(panel_id)
    if panel is None:
        raise UnresolvedReference(
            f"panel {panel_id!r} is not an intents/batches record"
        )
    deck = sections.DrawDeck(random.Random(f"panel-diversity:{panel_id}:{seed}"))
    specimens: list[composer.Specimen] = []
    archetype_ids = sorted(data.intents.archetypes)
    for i in range(count):
        draw = panel.draws[i % len(panel.draws)]
        derived_seed = seed + i
        archetype = random.Random(derived_seed).choice(archetype_ids)
        request = Request(
            era=EraId(draw["era"]),
            persona=archetype,
            classes=tuple(RiskClass(c) for c in draw.get("classes", ())),
            arms=ArmsMix(**{k: float(v) for k, v in draw.get("arms", {}).items()}),
        )
        specimens.append(composer.assemble(request, derived_seed, deck=deck))
    return tuple(specimens)
