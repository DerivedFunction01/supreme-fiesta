"""Assembly (spec §1.3, Intents 1/16): persona -> plan -> render jobs -> specimen. It
holds no prose or data: persona seed-expanded or pinned; plan projected or derived;
rendering via the one engine; StateRecord computed from the plan's legs, never
asserted; proof fields from traces. Draws seeded and uniform (shelved-priors ruling)."""

from __future__ import annotations

import random
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import PurePosixPath

from generator2 import companion, derive, engine, quantities, sections, table_engine
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Exposure,
    NonuseSemantics,
    Persona,
    PolicyStance,
    Request,
    RiskClass,
)
from generator2.cooccurrence import describe_jobs, prove
from generator2.fills import (
    _classification_fill,
    _near_pair_failures,
    _proof_fill,
)
from generator2.records import Refusal, UnanchoredComposition, UnresolvedReference
from generator2.state import (
    CCIRS_BOTH,
    CCIRS_FX_ONLY,
    CompositionFacts,
    Corroboration,
    StateRecord,
    build_state,
)
from generator2.stock import arrays, entities, eras, intents, names, templates
from generator2.stock import paradigms as paradigms_module
from generator2.stock.inventory import Inventory, load_inventory
from generator2.stock.tables import table_records

USE_KINDS = frozenset(
    {ActionKind.INITIATE, ActionKind.HOLD, ActionKind.INCREASE, ActionKind.DECREASE}
)
EVENT_KINDS = frozenset(
    {ActionKind.DEDESIGNATE, ActionKind.DISCONTINUE, ActionKind.EXIT}
)


@dataclass(frozen=True)
class DataBundle:
    """The loaded indexes, materialized once (port-map §1)."""

    templates: dict
    arrays: dict
    paradigms: dict
    inventory: Inventory
    underlyings: dict
    institutions: tuple
    pronouncements: dict
    intents: intents.Intents
    eras: dict


@lru_cache(maxsize=1)
def bundle() -> DataBundle:
    pronouncements = {p.id: p for p in entities.load_pronouncements()}
    return DataBundle(
        templates=templates.load_templates(),
        arrays=arrays.load_arrays(),
        paradigms=paradigms_module.load_paradigms(),
        inventory=load_inventory(),
        underlyings=entities.load_underlyings(),
        institutions=entities.load_institutions(),
        pronouncements=pronouncements,
        intents=intents.load_intents(),
        eras=eras.era_records(),
    )


@dataclass
class Specimen:
    """The specimen pair plus its evidence: (narrative, StateRecord)
    with every render trace and every proposed leaf shape."""

    text: str
    state: StateRecord
    persona: Persona
    plan: ActionPlan
    renders: tuple[engine.RenderResult, ...]
    seed: int

    @property
    def leaf_shapes(self) -> tuple[engine.LeafShape, ...]:
        return tuple(shape for render in self.renders for shape in render.leaf_shapes)

    @property
    def fills(self) -> tuple[engine.SlotFill, ...]:
        return tuple(fill for render in self.renders for fill in render.fills)


def expand_persona(
    request: Request,
    rng: random.Random,
    data: DataBundle,
    *,
    fiscal_year: int | None = None,
) -> Persona:
    """A pinned Persona stands as supplied; an archetype id expands under the seed —
    name from the registrant population, anchor in the era register's span, subject form
    from the archetype's era forms, exposures and stance from the archetype record."""
    if isinstance(request.persona, Persona):
        return request.persona
    archetype = data.intents.archetypes.get(request.persona)
    if archetype is None:
        raise UnresolvedReference(
            f"archetype {request.persona!r} is not an intents/personas record"
        )
    era_record = data.eras[request.era]
    first, last = era_record.years
    year = fiscal_year or rng.randint(first, last if last is not None else first + 11)
    company = names.draw(rng)
    forms = [f for f in archetype.subject_forms if f in era_record.subject_forms]
    subject = rng.choice(forms or list(era_record.subject_forms))
    exposures = tuple(
        Exposure(risk_class=RiskClass(class_name), shape=shape)
        for class_name, shapes in archetype.exposure_shapes.items()
        for shape in shapes
    )
    stance = PolicyStance(
        hedging_policy=archetype.stance_defaults.get("hedging_policy"),
        no_trading_manner=archetype.stance_defaults.get("no_trading_manner"),
        npns_elected=bool(archetype.stance_defaults.get("npns_elected", False)),
    )
    return Persona(
        name=company.name,
        ticker=company.ticker,
        archetype_id=archetype.id,
        industry_family=archetype.industry_family,
        fiscal_year=year,
        era=request.era,
        exposures=exposures,
        policy_stance=stance,
        subject_form=subject,
    )


def surface_persona(data: DataBundle, era: EraId, rng: random.Random) -> Persona:
    """The no-exposure persona a specimen surface speaks with: a population name at the
    era register's mid-span and one of its subject forms, no exposures — its state
    record proves absence by construction."""
    era_record = data.eras[era]
    first, last = era_record.years
    year = first + 5 if last is None else (first + last) // 2
    company = names.draw(rng)
    subject = rng.choice(era_record.subject_forms) if era_record.subject_forms else "we"
    return Persona(
        name=company.name,
        ticker=company.ticker,
        archetype_id="surface",
        industry_family="",
        fiscal_year=year,
        era=era,
        subject_form=subject,
    )


@dataclass
class _Projection:
    plan: ActionPlan
    ccirs_configs: dict[str, str]
    issuer_instruments: frozenset[str]


def _availability(
    data: DataBundle, leg: ActionLeg, era: str
) -> list[tuple[str, object]]:
    return sections.candidates(data.templates, leg, era)


def project_plan(
    persona: Persona, request: Request, data: DataBundle, rng: random.Random
) -> _Projection:
    """Persona-first projection: exposures project to use legs, unexposed classes to
    non-use; a co-occurrence spec, if carried, drives the legs — demands must anchor
    in the persona's exposures or assembly refuses: UnanchoredComposition."""
    era = persona.era.value
    legs: list[ActionLeg] = []
    none_at_anchor: set[RiskClass] = set()
    ccirs_configs: dict[str, str] = {}
    issuer: set[str] = set()

    def register_comp(comp) -> str:
        if len(comp.grounds) >= 2 and comp.id not in ccirs_configs:
            ccirs_configs[comp.id] = rng.choice(sorted(CCIRS_BOTH | CCIRS_FX_ONLY))
        if comp.side_default == "issued":
            issuer.add(comp.id)
        return comp.id

    def draw_comp(risk_class: RiskClass) -> str:
        return register_comp(data.inventory.draw(rng, risk_class, persona.era))

    held_holds: set[tuple[RiskClass, str]] = set()

    def draw_hold_comp(risk_class: RiskClass) -> str | None:
        """Draw a composition never held by this plan for the class: two HOLD legs on
        one composition name one position twice. None where the era pool stands fully
        held — demand met; the duplicate leg is dropped, not drawn."""
        pool = data.inventory.compositions_for(risk_class, persona.era)
        held = {c for rc, c in held_holds if rc is risk_class}
        if all(c.id in held for c in pool):
            return None
        for _ in range(64):
            comp_id = draw_comp(risk_class)
            if comp_id not in held:
                held_holds.add((risk_class, comp_id))
                return comp_id
        comp = rng.choice([c for c in pool if c.id not in held])
        held_holds.add((risk_class, comp.id))
        return register_comp(comp)

    if request.cooccurrence is not None:
        for job in describe_jobs(request.cooccurrence):
            if job.presence == "position":
                if job.risk_class not in persona.exposure_classes():
                    raise UnanchoredComposition(
                        f"co-occurrence demands a {job.risk_class.value} "
                        "position, but the persona carries no "
                        f"{job.risk_class.value} exposure to anchor it "
                        "(Intent 14)"
                    )
                comp_id = draw_hold_comp(job.risk_class)
                if comp_id is None:
                    continue
                legs.append(
                    ActionLeg(
                        kind=ActionKind.HOLD,
                        risk_class=job.risk_class,
                        instrument=comp_id,
                    )
                )
            elif job.presence == "absent":
                legs.append(
                    ActionLeg(
                        kind=ActionKind.NONUSE,
                        risk_class=job.risk_class,
                        nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
                    )
                )
            else:
                legs.append(
                    ActionLeg(kind=ActionKind.MENTION, risk_class=job.risk_class)
                )
        return _Projection(
            ActionPlan(legs=tuple(legs)), ccirs_configs, frozenset(issuer)
        )

    classes = request.classes or tuple(
        sorted(persona.exposure_classes(), key=lambda c: c.value)
    )
    for risk_class in classes:
        if risk_class is RiskClass.GEN:
            pool = data.inventory.generic_compositions(persona.era)
            held = {c for rc, c in held_holds if rc is RiskClass.GEN}
            rest = [c for c in pool if c.id not in held]
            if not rest:
                continue
            comp = rng.choice(rest)
            held_holds.add((RiskClass.GEN, comp.id))
            legs.append(
                ActionLeg(
                    kind=ActionKind.HOLD, risk_class=risk_class, instrument=comp.id
                )
            )
            continue
        if risk_class in persona.exposure_classes():
            drawn = draw_hold_comp(risk_class)
            if drawn is None:
                continue
            comp_id = drawn
            kind = ActionKind.HOLD
            probe = ActionLeg(kind=kind, risk_class=risk_class, instrument=comp_id)
            if not _availability(data, probe, era):
                kind = ActionKind.INITIATE
            legs.append(ActionLeg(kind=kind, risk_class=risk_class, instrument=comp_id))
            _maybe_extra_leg(
                data, persona, risk_class, comp_id, rng, legs, none_at_anchor
            )
        else:
            legs.append(_nonuse_leg(data, persona, risk_class, rng))
    return _Projection(
        ActionPlan(legs=tuple(legs), none_at_anchor=frozenset(none_at_anchor)),
        ccirs_configs,
        frozenset(issuer),
    )


def _maybe_extra_leg(
    data: DataBundle,
    persona: Persona,
    risk_class: RiskClass,
    comp_id: str,
    rng: random.Random,
    legs: list[ActionLeg],
    none_at_anchor: set[RiskClass],
) -> None:
    """At most one further leg per exposed class, drawn from the kinds the era's stock
    can realize for the class — activity, event, or (where the era carries
    designation language) the dedesignation event form."""
    if rng.random() >= 0.35:
        return
    options: list[ActionKind] = []
    for kind in (
        ActionKind.INCREASE,
        ActionKind.DECREASE,
        ActionKind.EXIT,
        ActionKind.DISCONTINUE,
    ):
        probe = ActionLeg(kind=kind, risk_class=risk_class, instrument=comp_id)
        if _availability(data, probe, persona.era.value):
            options.append(kind)
    era_record = data.eras[persona.era]
    if era_record.designation_language:
        probe = ActionLeg(
            kind=ActionKind.DEDESIGNATE,
            risk_class=risk_class,
            instrument=comp_id,
            event_form=derive.DEDESIGNATION_EVENT_FORM,
        )
        if _availability(data, probe, persona.era.value):
            options.append(ActionKind.DEDESIGNATE)
    if not options:
        return
    kind = rng.choice(options)
    kwargs: dict = {}
    if kind is ActionKind.DEDESIGNATE:
        kwargs["event_form"] = derive.DEDESIGNATION_EVENT_FORM
    legs.append(
        ActionLeg(kind=kind, risk_class=risk_class, instrument=comp_id, **kwargs)
    )
    if kind is ActionKind.EXIT:
        none_at_anchor.add(risk_class)


def _nonuse_leg(
    data: DataBundle, persona: Persona, risk_class: RiskClass, rng: random.Random
) -> ActionLeg:
    """An unexposed class speaks as explicit non-use, in a semantics
    the era's stock realizes for it; mention is the fallback where
    no non-use form stands."""
    semantics = [
        NonuseSemantics.DID_NOT_HOLD,
        NonuseSemantics.DENIAL,
        NonuseSemantics.ABSENCE,
    ]
    rng.shuffle(semantics)
    for sem in semantics:
        probe = ActionLeg(
            kind=ActionKind.NONUSE, risk_class=risk_class, nonuse_semantics=sem
        )
        if _availability(data, probe, persona.era.value):
            return probe
    return ActionLeg(kind=ActionKind.MENTION, risk_class=risk_class)


def make_context(
    persona: Persona,
    data: DataBundle,
    plan: ActionPlan,
    *,
    list_pattern_override: str | None = None,
) -> engine.RenderContext:
    era_record = data.eras[persona.era]
    placed = tuple(
        (leg.risk_class.value, leg.instrument)
        for leg in plan.legs
        if leg.instrument and (leg.kind in USE_KINDS or leg.kind in EVENT_KINDS)
    )
    # Auxiliary forms are functions of the one bound subject, computed here where the
    # subject is bound (the R-2 agreement mechanism's state side): an auxiliary slot in
    # a record reads the form its clause's subject takes, never a fixed word.
    first_plural = persona.subject_form == "we"
    state_values = {
        "subject_form": persona.subject_form,
        "persona_name": persona.name,
        "ticker": persona.ticker,
        "fiscal_year": str(persona.fiscal_year),
        "anchor_date": quantities.anchor_date(persona.fiscal_year),
        "prior_date": quantities.anchor_date(persona.fiscal_year - 1),
        "aux_have": "have" if first_plural else "has",
        "aux_be": "are" if first_plural else "is",
        "aux_be_past": "were" if first_plural else "was",
        "aux_do": "do" if first_plural else "does",
    }
    return engine.RenderContext(
        persona=persona,
        era=era_record,
        arrays=data.arrays,
        paradigms=data.paradigms,
        inventory=data.inventory,
        underlyings=data.underlyings,
        institutions=data.institutions,
        pronouncements=data.pronouncements,
        patterns=data.intents.patterns,
        state_values=state_values,
        placed=placed,
        list_pattern_override=list_pattern_override,
    )


def _fix_position_facts(
    ctx: engine.RenderContext,
    data: DataBundle,
    plan: ActionPlan,
    rng: random.Random,
) -> None:
    """Fix each position's facts once, in plan order: surface form, notional (amounts
    parameters), maturity past the anchor. NONUSE legs get facts too — fills only,
    never in the state record; their prose names a form/figures."""
    facts: dict[tuple[str, str], engine.PositionFacts] = {}

    def fix(class_name: str, comp_id: str) -> None:
        if (class_name, comp_id) in facts:
            return
        comp = data.inventory.get(comp_id)
        tenor = rng.randint(1, 10)
        facts[(class_name, comp_id)] = engine.PositionFacts(
            instrument=comp_id,
            surface_form=ctx.surface_form(comp, rng),
            position_form=engine.plural_form(comp),
            notional=quantities.format_amount(rng, data.arrays, "notional"),
            maturity_year=ctx.persona.fiscal_year + tenor,
            maturity_date=quantities.maturity_date(ctx.persona.fiscal_year, tenor),
        )

    for class_name, comp_id in ctx.placed:
        fix(class_name, comp_id)
    for leg in plan.legs:
        if leg.kind is ActionKind.NONUSE:
            # Facts for every composition of the class: whichever
            # form-source record the section draws, its state-slot
            # fills name the form its instrument slots render.
            if leg.risk_class is RiskClass.GEN:
                pool = data.inventory.generic_compositions(ctx.persona.era)
            else:
                pool = data.inventory.grounding_for(leg.risk_class, ctx.persona.era)
            for comp in pool:
                fix(leg.risk_class.value, comp.id)
            if pool:
                facts[(leg.risk_class.value, "")] = facts[
                    (leg.risk_class.value, pool[0].id)
                ]
    ctx.position_facts = facts


# `companion_renders` (G2G-009 form 1a): opt-in, default off, population-changing.
# False: no companion path runs, rng unchanged; True: joins `renders` only.
def assemble(
    request: Request,
    seed: int,
    *,
    list_pattern_override: str | None = None,
    document: str = "doc-1",
    deck: sections.DrawDeck | None = None,
    companion_renders: bool = False,
) -> Specimen:
    """Assemble a specimen: persona, plan (derived where requirements are carried, else
    projected), sections via the one engine, computed StateRecord, any co-occurrence
    proof. `document`: attribution (M8/M9); a single book is doc-1."""
    data = bundle()
    rng = random.Random(seed)
    anchor_years = {f.anchor_year for f in request.requirements if f.anchor_year}
    persona = expand_persona(
        request,
        rng,
        data,
        fiscal_year=anchor_years.pop() if len(anchor_years) == 1 else None,
    )
    issuer_instruments: frozenset[str] = frozenset()
    ccirs_configs: dict[str, str] = {}
    gen_resolved_to: RiskClass | None = None
    if request.requirements:
        persona, plan = derive.derive_plan(request, persona, data.inventory, rng)
        # The derived plan's compositions carry the issued side on their inventory
        # records, as the persona projection reads them: project it here too, or every
        # eq.issuer record is unreachable on this path (candidates behind issuer_side).
        issuer_instruments = frozenset(
            leg.instrument
            for leg in plan.legs
            if leg.instrument is not None
            and data.inventory.get(leg.instrument).side_default == "issued"
        )
    else:
        projection = project_plan(persona, request, data, rng)
        plan = projection.plan
        ccirs_configs = projection.ccirs_configs
        issuer_instruments = projection.issuer_instruments

    ctx = make_context(persona, data, plan, list_pattern_override=list_pattern_override)
    _fix_position_facts(ctx, data, plan, rng)
    standing = tuple(p for p in ctx.placed if p[0] != RiskClass.GEN.value)
    generic_ids = {c.id for c in data.inventory.generic_compositions(persona.era)}
    glue_ready = any(pair[1] in generic_ids for pair in standing)
    if any(leg.risk_class is RiskClass.GEN for leg in plan.legs) and glue_ready:
        for pair in standing:
            if pair[1] in generic_ids:
                gen_resolved_to = RiskClass(pair[0])
                break

    renders: list[engine.RenderResult] = []
    leg_renders: list[tuple[ActionLeg, engine.RenderResult]] = []
    corroboration_classes: set[RiskClass] = set()
    # The classification and in-book-context draws run on derived streams, so the
    # specimen's standing draws are untouched by them; each stream is seeded from the
    # specimen seed, so the whole specimen stays deterministic.
    cls_rng = random.Random(f"classification:{seed}")
    ctx_rng = random.Random(f"in-book-context:{seed}")

    def note_corroborations(result: engine.RenderResult, risk_class: RiskClass) -> None:
        # Benign counterparty prose over a host book corroborates that book's class (the
        # creditdq.context reading): a proof fact only — build_state retains it solely
        # where the book carries positions, and it creates nothing.
        if any(f.source == "counterparties" for f in result.fills):
            corroboration_classes.add(risk_class)

    if request.arms.contexts > 0 and rng.random() < request.arms.contexts:
        for result in sections.render_scope_records(
            data.templates, "contexts", ctx, rng, deck=deck
        ):
            renders.append(result)
    # In-book class context: for each class the book carries, its context family renders
    # in the book as surroundings — claiming no position and grounding nothing. Its
    # counterparty prose corroborates (retained only for carried classes).
    for class_value in sorted({pair[0] for pair in standing}):
        risk_class = RiskClass(class_value)
        if not sections.family_pool(
            data.templates, class_value, "context", persona.era.value
        ):
            continue
        if ctx_rng.random() >= 0.75:
            continue
        facts = next(
            (
                ctx.position_facts.get(pair)
                for pair in standing
                if pair[0] == class_value
            ),
            None,
        )
        book_ctx = replace(ctx, leg_class=risk_class, leg_facts=facts)
        for result in sections.render_family_records(
            data.templates, class_value, "context", book_ctx, ctx_rng, deck=deck
        ):
            renders.append(result)
            note_corroborations(result, risk_class)
    for leg in plan.legs:
        if leg.kind is ActionKind.MENTION and leg.risk_class is not RiskClass.GEN:
            continue  # mention legs ride the class context family below
        result = sections.render_leg(
            data.templates,
            leg,
            ctx,
            rng,
            issuer_side=leg.instrument in issuer_instruments,
            standing_pairs=len(standing),
            glue_ready=glue_ready,
            deck=deck,
        )
        renders.append(result)
        leg_renders.append((leg, result))
        note_corroborations(result, leg.risk_class)
        if (
            leg.kind in USE_KINDS
            and leg.instrument is not None
            and PurePosixPath(result.record_key.split(":")[0]).name == "consequences"
        ):
            # Leg-draw guarantee (step-6 N5, M5): a position whose only own-class leg
            # draws a consequences record stands ACTIVE_YE unevidenced — manufactured
            # truth. A naming render joins; unrealizable ones refuse (CategoryMismatch).
            naming = sections.render_leg(
                data.templates,
                leg,
                ctx,
                random.Random(f"naming:{seed}:{len(renders)}"),
                issuer_side=leg.instrument in issuer_instruments,
                standing_pairs=len(standing),
                glue_ready=glue_ready,
                families=("positions", "activity", "events"),
                deck=deck,
            )
            renders.append(naming)
            leg_renders.append((leg, naming))
            note_corroborations(naming, leg.risk_class)
        if (
            companion_renders
            and leg.kind in USE_KINDS
            and leg.risk_class is not RiskClass.GEN
        ):
            # Companion positions render (G2G-009 form 1a): a second positions-family
            # render for this leg, distinct record, `renders` only — state untouched.
            extra = companion.pos_companion(
                data,
                leg,
                ctx,
                seed=seed,
                renders_count=len(renders),
                era=persona.era.value,
                issuer_side=leg.instrument in issuer_instruments,
                standing_pairs=len(standing),
                glue_ready=glue_ready,
                deck=deck,
                leg_renders=leg_renders,
            )
            if extra is not None:
                renders.append(extra)
    for risk_class in {
        leg.risk_class for leg in plan.legs if leg.kind is ActionKind.MENTION
    }:
        mention_leg = ActionLeg(kind=ActionKind.MENTION, risk_class=risk_class)
        result = sections.render_leg(
            data.templates,
            mention_leg,
            ctx,
            rng,
            standing_pairs=len(standing),
            deck=deck,
        )
        renders.append(result)
        leg_renders.append((mention_leg, result))
        note_corroborations(result, risk_class)
    # Designation prose over held positions: a designation-family render over a use
    # leg's own position grounds its status (trace-filled below), in eras carrying
    # designation language; pre-2001 positions stand not_designated by construction.
    classification_renders: list[tuple[ActionLeg, engine.RenderResult]] = []
    if data.eras[persona.era].designation_language:
        for leg in plan.legs:
            if leg.kind not in USE_KINDS or leg.risk_class is RiskClass.GEN:
                continue
            if cls_rng.random() >= 0.65:
                continue
            probe = ActionLeg(
                kind=ActionKind.HOLD,
                risk_class=leg.risk_class,
                instrument=leg.instrument,
            )
            if not sections.candidates(
                data.templates, probe, persona.era.value, families=("designation",)
            ):
                continue
            result = sections.render_leg(
                data.templates,
                probe,
                ctx,
                cls_rng,
                families=("designation",),
                deck=deck,
            )
            renders.append(result)
            classification_renders.append((leg, result))
            if companion_renders:
                # Companion designation render (G2G-009 form 1a): a second designation
                # render, distinct record, `renders` only — not classification_renders.
                extra = companion.des_companion(
                    data,
                    probe,
                    ctx,
                    seed=seed,
                    era=persona.era.value,
                    drawn=result,
                    deck=deck,
                )
                if extra is not None:
                    renders.append(extra)
    # Futures stance (R-B11): a stance-family render over a futures leg grounds stance —
    # party-frame records ground "party"; CFTC-frame records are mention-form, grounding
    # nothing. No such records: positions keep the ungrounded value.
    stance_ids = frozenset(
        record.id
        for record in data.templates.values()
        if record.family == "stance"
        and (record.id.startswith("sta-party") or record.id.startswith("sta-frame"))
    )
    for leg in plan.legs:
        if (
            leg.kind not in USE_KINDS
            or leg.instrument is None
            or "future" not in leg.instrument
        ):
            continue
        if cls_rng.random() >= 0.65:
            continue
        probe = ActionLeg(
            kind=ActionKind.HOLD,
            risk_class=leg.risk_class,
            instrument=leg.instrument,
        )
        if not sections.candidates(
            data.templates,
            probe,
            persona.era.value,
            families=("stance",),
            record_ids=stance_ids,
        ):
            continue
        result = sections.render_leg(
            data.templates,
            probe,
            ctx,
            cls_rng,
            families=("stance",),
            record_ids=stance_ids,
            deck=deck,
        )
        renders.append(result)
        classification_renders.append((leg, result))
    table = _maybe_table(data, ctx, rng, deck=deck)
    if table is not None:
        renders.append(table)
    if request.arms.falsepos > 0 and rng.random() < request.arms.falsepos:
        for result in sections.render_scope_records(
            data.templates, "falsepos", ctx, rng, deck=deck
        ):
            renders.append(result)

    list_proofs = tuple(p for render in renders for p in render.list_proofs)
    corroborations = tuple(
        Corroboration(risk_class=c) for c in sorted(corroboration_classes, key=str)
    )
    composition_facts = {
        comp.id: CompositionFacts(crypto=comp.crypto, side_default=comp.side_default)
        for comp in data.inventory.all()
    }
    state = build_state(
        persona,
        plan,
        ccirs_configs=ccirs_configs,
        gen_resolved_to=gen_resolved_to,
        corroborations=corroborations,
        list_slot_proofs=list_proofs,
        composition_facts=composition_facts,
        document=document,
    )
    state = _proof_fill(state, tuple(renders))
    state = _classification_fill(state, data, leg_renders + classification_renders)
    if request.cooccurrence is not None:
        proof = prove(request.cooccurrence, state)
        failures = list(proof.failures) + list(
            _near_pair_failures(request.cooccurrence, tuple(renders))
        )
        if failures:
            raise Refusal(
                "co-occurrence spec is not proved by the specimen: "
                + "; ".join(failures)
            )
    text = "\n\n".join(render.text for render in renders)
    return Specimen(
        text=text,
        state=state,
        persona=persona,
        plan=plan,
        renders=tuple(renders),
        seed=seed,
    )


def _maybe_table(
    data: DataBundle,
    ctx: engine.RenderContext,
    rng: random.Random,
    *,
    deck: sections.DrawDeck | None = None,
) -> engine.RenderResult | None:
    """Table placement rides the era register: where the specimen
    carries placed positions, one attested table kind whose classes
    cover a placed class renders into the stream."""
    if not ctx.placed:
        return None
    records = table_records()
    placed_classes = {pair[0] for pair in ctx.placed}
    pool = [
        record
        for record in records.values()
        if ctx.era_id.value in record.eras
        and placed_classes & set(record.classes)
        and record.kind != "statements"
    ]
    if not pool:
        return None
    if deck is not None:
        record = deck.deal(
            tuple(record.id for record in pool), pool, lambda item: item.id
        )
    else:
        record = rng.choice(pool)
    return table_engine.render_table(record, data.templates, ctx, rng)
