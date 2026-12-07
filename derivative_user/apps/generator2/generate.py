"""The public API (spec §1.4, §6.5): generate / generate_panel /
generate_docset.

`generate(request, seed)` — one specimen; a request carrying
`documents > 1` routes to the docsets surface (M8/M9), which is
what `generate_docset` exposes directly. `generate_panel` — the
batch office: draws a panel record (intents/batches) `count` times
under successive derived seeds. The package acquires nothing: no
filing retrieval, no network at import or at run — names come from
the bundled EDGAR population. Both offices return the same pair
shape: (narrative, StateRecord) with traces and leaf shapes, via
composer.Specimen.
"""

from __future__ import annotations

import random

from generator2 import composer, sections
from generator2.contracts import ArmsMix, EraId, Request, RiskClass
from generator2.records import UnresolvedReference


def generate(request: Request, seed: int) -> composer.Specimen:
    if request.documents > 1:
        return generate_docset(request, seed)
    return composer.assemble(request, seed)


def generate_docset(request: Request, seed: int) -> composer.Specimen:
    """The docsets surface: compose a SET of documents across
    multiple registrants/personas with per-document state — the
    population form of `generate`. Each document is assembled on
    the production path as its own book; the returned specimen's
    StateRecord carries every document's positions with their
    document and registrant attribution, so population-level
    cells are realizable and provable per document. Single-book
    requests assemble as `generate` does."""
    return composer.assemble_docset(request, seed)


def generate_panel(
    panel_id: str, seed: int, count: int
) -> tuple[composer.Specimen, ...]:
    """Draw a panel `count` times under successive derived seeds
    (the panels' seed_policy). Each draw cycles the panel's draw
    definitions; the archetype for a draw is itself drawn under
    the derived seed — uniformly, no panel carries weights. One
    draw deck serves the whole panel (G-17): frame and table
    selection deals each pool without replacement until it
    exhausts, so the panel's draws spread over the stock's frames
    instead of concentrating by independent chance."""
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
