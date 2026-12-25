"""Class-section realization (spec §1.3): turns one class's legs
into render jobs against its template families — no prose or data
of its own; selects index records by scope, class, era, and the
leg's realization via the one engine. `tables` excluded (§4.6)."""

from __future__ import annotations

import random
from dataclasses import replace
from pathlib import PurePosixPath

from generator2 import engine
from generator2.contracts import ActionKind, ActionLeg, RiskClass
from generator2.records import CategoryMismatch
from generator2.stock.templates import TemplateRecord

# Grounds a leg kind may realize against: use grounds an active position (or
# the eq issuer payload); exit grounds exited state or issuer payload (PRIDES
# T5 precedent, issuer_side-gated); non-use inactivity; mention/event: realizes.
_GROUNDS_BY_KIND = {
    ActionKind.INITIATE: ("ACTIVE_YE", "eq.issuer"),
    ActionKind.HOLD: ("ACTIVE_YE", "eq.issuer"),
    ActionKind.INCREASE: ("ACTIVE_YE", "eq.issuer"),
    ActionKind.DECREASE: ("ACTIVE_YE", "eq.issuer"),
    ActionKind.EXIT: ("EXITED_YE", "eq.issuer"),
    ActionKind.NONUSE: ("INACTIVE",),
}


def realizes_key(leg: ActionLeg) -> str:
    """The `realizes` value a record must declare for this leg:
    the kind, with the non-use semantics suffixed where the leg
    carries them (the stock's NONUSE:<semantics> form)."""
    if leg.kind is ActionKind.NONUSE and leg.nonuse_semantics is not None:
        return f"NONUSE:{leg.nonuse_semantics.value}"
    return leg.kind.value


def candidates(
    index: dict[str, TemplateRecord],
    leg: ActionLeg,
    era: str,
    *,
    issuer_side: bool = False,
    standing_pairs: int = 0,
    glue_ready: bool = False,
    families: tuple[str, ...] | None = None,
    record_ids: frozenset[str] | None = None,
) -> list[tuple[str, TemplateRecord]]:
    """Records that may realize this leg: own scope (gen also shared; shared joins
    for named `families`), era-attested, class-matching, declaring the realization,
    with allowed grounds; sorted. List slots need pairs/glue; `record_ids` narrows."""
    scopes = {leg.risk_class.value}
    if leg.risk_class is RiskClass.GEN or families is not None:
        scopes.add("shared")
    key = realizes_key(leg)
    grounds = _GROUNDS_BY_KIND.get(leg.kind)
    found: list[tuple[str, TemplateRecord]] = []
    for record_key, record in index.items():
        family = PurePosixPath(record_key.split(":")[0]).name
        if families is not None and record.family not in families:
            continue
        if record_ids is not None and record.id not in record_ids:
            continue
        if PurePosixPath(record.scope).parts[0] not in scopes or family == "tables":
            continue
        if era not in record.eras or leg.risk_class.value not in record.classes:
            continue
        if key not in record.realizes:
            continue
        if grounds is not None and record.grounds not in grounds:
            continue
        if record.grounds == "eq.issuer" and not issuer_side:
            continue
        if record.attested_instruments is not None and (
            leg.instrument is None or leg.instrument not in record.attested_instruments
        ):
            # Fixed prose describes one instrument's mechanics, attested for the
            # named compositions only: over another leg it would claim an
            # instrument the plan did not place (step-6 M6/M3 misdescription).
            continue
        if leg.instrument is not None and any(
            s.kind == "entity"
            and s.source == "instruments"
            and (
                (s.filters or {}).get("instrument")
                or (s.filters or {}).get("composition")
                or (s.filters or {}).get("id")
            )
            not in (None, leg.instrument)
            for s in record.slots.values()
        ):
            # A record pinning a different composition than the
            # leg's would speak of another instrument than the one
            # the plan placed — never a candidate for this leg.
            continue
        list_sources = [s.source for s in record.slots.values() if s.kind == "list"]
        if any(
            source != "generic-glue-assigns" and standing_pairs < 2
            for source in list_sources
        ):
            continue
        if "generic-glue-assigns" in list_sources and not glue_ready:
            continue
        found.append((record_key, record))
    return found


class DrawDeck:
    """Panel draw diversity (G-17): deals a pool without replacement until it
    exhausts, then reshuffles (never dealing the last frame first if >1 frame).
    Panel-scoped state; single-specimen generation carries no deck."""

    def __init__(self, rng: random.Random) -> None:
        self._rng = rng
        self._bags: dict[tuple, list] = {}
        self._last: dict[tuple, object] = {}

    def deal(self, key: tuple, items: list, ident) -> object:
        bag = self._bags.get(key)
        if not bag:
            bag = list(items)
            self._rng.shuffle(bag)
            if len(bag) > 1 and ident(bag[-1]) == self._last.get(key):
                bag[-1], bag[-2] = bag[-2], bag[-1]
            self._bags[key] = bag
        item = bag.pop()
        self._last[key] = ident(item)
        return item


def _deal_or_choice(deck: DrawDeck | None, pool: list, rng: random.Random):
    """One draw from a (record_key, record) pool: dealt from the
    panel deck where the assembly carries one, else the standing
    seeded choice."""
    if deck is None:
        return rng.choice(pool)
    return deck.deal(tuple(key for key, _ in pool), pool, lambda item: item[0])


def render_leg(
    index: dict[str, TemplateRecord],
    leg: ActionLeg,
    ctx: engine.RenderContext,
    rng: random.Random,
    *,
    issuer_side: bool = False,
    standing_pairs: int = 0,
    glue_ready: bool = False,
    families: tuple[str, ...] | None = None,
    record_ids: frozenset[str] | None = None,
    deck: DrawDeck | None = None,
) -> engine.RenderResult:
    """Render one leg through the engine. A leg no record can realize is a
    CategoryMismatch naming the leg — never papered over with a record that
    declares a different realization."""
    pool = candidates(
        index,
        leg,
        ctx.era_id.value,
        issuer_side=issuer_side,
        standing_pairs=standing_pairs,
        glue_ready=glue_ready,
        families=families,
        record_ids=record_ids,
    )
    if not pool:
        raise CategoryMismatch(
            f"no template record realizes {realizes_key(leg)} for "
            f"class {leg.risk_class.value} in era {ctx.era_id.value}"
            + (" on the issuer side" if issuer_side else "")
        )
    record_key, record = _deal_or_choice(deck, pool, rng)
    # Where the record pins its own composition (non-use form-source form), the
    # leg's facts follow the record's instrument, so state-slot fills name the
    # same form its instrument slots render.
    pinned = next(
        (
            (s.filters or {}).get("instrument")
            or (s.filters or {}).get("composition")
            or (s.filters or {}).get("id")
            for s in record.slots.values()
            if s.kind == "entity" and s.source == "instruments"
        ),
        None,
    )
    facts_key = (leg.risk_class.value, pinned or leg.instrument or "")
    leg_ctx = replace(
        ctx,
        leg_instrument=leg.instrument,
        leg_class=leg.risk_class,
        leg_facts=ctx.position_facts.get(facts_key)
        or ctx.position_facts.get((leg.risk_class.value, leg.instrument or "")),
        expected_realizes=realizes_key(leg),
    )
    return engine.render(record, record_key, leg_ctx, rng)


def render_scope_records(
    index: dict[str, TemplateRecord],
    scope_prefix: str,
    ctx: engine.RenderContext,
    rng: random.Random,
    *,
    count: int = 1,
    deck: DrawDeck | None = None,
) -> tuple[engine.RenderResult, ...]:
    """Render records from a whole scope (the falsepos and
    contexts arms and surfaces): era-attested records of the scope,
    seeded draws, no leg demanded of them."""
    pool = [
        (key, record)
        for key, record in index.items()
        if PurePosixPath(record.scope).is_relative_to(scope_prefix)
        and ctx.era_id.value in record.eras
    ]
    if not pool:
        raise CategoryMismatch(
            f"no template record in scope {scope_prefix!r} is attested "
            f"in era {ctx.era_id.value}"
        )
    results = []
    for _ in range(count):
        record_key, record = _deal_or_choice(deck, pool, rng)
        results.append(
            engine.render(record, record_key, replace(ctx, leg_class=None), rng)
        )
    return tuple(results)


def family_pool(
    index: dict[str, TemplateRecord], scope: str, family: str, era: str
) -> list[tuple[str, TemplateRecord]]:
    """The era-attested records of one scope's one family — the
    availability probe for surroundings renders, where an empty
    family in an era is a stock fact, not a mismatch."""
    return [
        (key, record)
        for key, record in index.items()
        if record.scope == scope and record.family == family and era in record.eras
    ]


def render_family_records(
    index: dict[str, TemplateRecord],
    scope: str,
    family: str,
    ctx: engine.RenderContext,
    rng: random.Random,
    *,
    count: int = 1,
    deck: DrawDeck | None = None,
) -> tuple[engine.RenderResult, ...]:
    """Render records of one family of one scope (class context families in a
    composed book): era-attested, seeded draws, no leg demanded; they claim no
    position and ground nothing. An unattested era renders nothing."""
    pool = family_pool(index, scope, family, ctx.era_id.value)
    results = []
    for _ in range(min(count, len(pool))):
        record_key, record = _deal_or_choice(deck, pool, rng)
        results.append(engine.render(record, record_key, ctx, rng))
    return tuple(results)
