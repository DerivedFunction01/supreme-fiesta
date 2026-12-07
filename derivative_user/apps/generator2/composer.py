"""Document assembly (spec §1.3, Intents 1/16): persona -> action
plan -> section plan -> render jobs -> specimen.

The composer holds no prose and no data. It expands a persona from
an archetype under the seed (or takes the request's pinned
persona), projects the action plan forward (persona-first) or
derives it backward from the request's required facts
(requirements-first, derive.py), fixes the per-position environment
facts, renders every section through the one engine, computes the
StateRecord from the plan's legs — never asserted separately — and
fills the record's proof-carrier fields from the render traces.
Draws are seeded and uniform over the attested stock: no inherited
probability or weight stands anywhere in the draw path (the
shelved-priors ruling).
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, replace
from functools import lru_cache

from generator2 import (
    arrays,
    derive,
    engine,
    entities,
    eras,
    intents,
    names,
    quantities,
    sections,
    table_engine,
    templates,
)
from generator2 import paradigms as paradigms_module
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Exposure,
    NonuseSemantics,
    Persona,
    PlanOrigin,
    PolicyStance,
    Request,
    RiskClass,
)
from generator2.cooccurrence import describe_jobs, prove
from generator2.inventory import Inventory, load_inventory
from generator2.records import Refusal, UnanchoredComposition, UnresolvedReference
from generator2.state import (
    CCIRS_BOTH,
    CCIRS_FX_ONLY,
    CompositionFacts,
    Corroboration,
    DesignationStatus,
    ProofObligations,
    StateRecord,
    build_state,
    classification_map,
)
from generator2.tables import table_records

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
    """The persona factory: a pinned Persona stands as supplied; an
    archetype id expands under the seed — name from the EDGAR
    population, dating anchor inside the era register's span,
    subject form from the archetype's forms the era carries,
    exposures and stance from the archetype record."""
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
    """The no-exposure persona a specimen surface speaks with: a
    population name at the era register's mid-span and one of its
    subject forms, no exposures — its state record proves absence
    by construction."""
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
    """The persona-first projection: exposures project to use legs,
    unexposed requested classes to explicit non-use, and a
    co-occurrence spec — where the request carries one — drives the
    legs instead (its position demands must anchor in the persona's
    exposures, or assembly refuses: UnanchoredComposition)."""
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
        """Draw a composition for a position leg, never one this
        plan already holds for the class: two HOLD legs on one
        composition put the (class, composition) pair in the
        render context twice, and a compounded list then names
        one position twice. Returns None where the class's era
        pool already stands fully held — the position demand is
        met by the standing leg, so the duplicate leg is dropped,
        not drawn."""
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
    """At most one further leg per exposed class, drawn from the
    kinds the era's stock can realize for the class — activity,
    event, or (where the era carries designation language) the
    dedesignation event form."""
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
    # The auxiliary forms are functions of the one bound subject,
    # computed here where the subject is bound (the R-2 agreement
    # mechanism's state side): an auxiliary slot in a record reads
    # the form its clause's subject takes, never a fixed word.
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
    """Fix each placed position's environment facts once, in plan
    order: its surface form, its notional under the amounts
    parameters, and a maturity past the anchor (temporal
    consistency by construction). A NONUSE leg also gets facts —
    its prose names a representative form and figures without
    placing a position; the facts are environment fills only and
    never enter the state record."""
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


def _proof_fill(
    state: StateRecord, renders: tuple[engine.RenderResult, ...]
) -> StateRecord:
    """Fill the record's proof-carrier fields from the render
    traces (§3.4: the obligations are proved against the trace, not
    asserted) and rebuild the proof obligations over them. A
    render's fills attach to the positions its instrument fills
    name; state-slot fills attach to every position the render's
    leg placed (the leg's own position, named by the trace)."""
    by_pair = {(p.risk_class.value, p.instrument): p for p in state.positions}
    for render in renders:
        named = {
            f.detail
            for f in render.fills
            if f.kind == "entity" and f.source == "instruments"
        }
        targets = [pos for pair, pos in by_pair.items() if pair[1] in named]
        if not targets:
            continue
        for fill in render.fills:
            for pos in targets:
                if fill.kind == "array" and fill.source == "locations":
                    if pos.bs_location is None:
                        pos.bs_location = fill.value
                elif fill.kind == "array" and fill.source == "rem_term":
                    if pos.remaining_term is None:
                        pos.remaining_term = fill.value
                elif fill.kind == "array" and fill.source == "fv_terms":
                    pos.valuation_terms = True
                elif fill.kind == "array" and fill.detail == "amount:fair_value":
                    pos.fv_present = True
                elif fill.kind == "state" and fill.detail == "position":
                    if fill.source == "notional":
                        pos.notional_present = True
                    elif fill.source == "maturity_date":
                        pos.maturity_present = True
                        pos.stated_maturity_year = int(fill.value[-4:])
    if state.proofs is not None:
        proofs = replace(
            state.proofs,
            bs_location={p.id: p.bs_location for p in state.positions},
            remaining_term={p.id: p.remaining_term for p in state.positions},
            valuation_context={p.id: p.valuation_terms for p in state.positions},
            quantitative_evidence={
                p.id: p.quantitative_shape() for p in state.positions
            },
            future_maturity_consistent=all(
                p.stated_maturity_year is None
                or p.stated_maturity_year >= state.fiscal_year
                or p.terminated
                for p in state.positions
            ),
        )
        state = replace(state, proofs=proofs)
    return state


# The designation family's grounding records (shared/designation):
# the hedge-form records ground DESIGNATED, the not-designated
# record grounds NOT_DESIGNATED. Neither value is the DEDESIGNATED
# event flag (R-B6) — that stands from the DEDESIGNATE leg alone.
_DESIGNATED_RECORDS = frozenset(
    {
        "sh_des_cash_flow_hedge",
        "sh_des_fair_value_hedge",
        "sh_des_net_investment_hedge",
        "sh_des_elect_hedge_accounting",
        # G-17 pool growth: fixture-extracted designation frames
        # (census/g17-pool-census.md) ground DESIGNATED identically.
        "sh_des_g17_acct_purposes",
        "sh_des_g17_hedging_instruments",
        "sh_des_g17_cf_acct_purposes",
        "sh_des_g17_fv_acct_purposes",
        "sh_des_g17_cf_method",
        "sh_des_g17_fv_of_debt",
        "sh_des_g17_cf_forecasted",
        "sh_des_g17_ni_foreign_op",
        "sh_des_g17_at_inception",
        "sh_des_g17_upon_entering",
        "sh_des_g17_elect_designate",
        "sh_des_g17_passive_inception",
    }
)
_NOT_DESIGNATED_RECORDS = frozenset(
    {
        "sh_des_not_designated",
        # G-17 pool growth: fixture-extracted not-designated frames.
        "sh_notdes_g17_no_designate_any",
        "sh_notdes_g17_not_designated_gaap",
        "sh_notdes_g17_not_designated_earnings",
        "sh_notdes_g17_economic_hedges",
        "sh_notdes_g17_no_designate_instruments",
    }
)


def _classification_fill(
    state: StateRecord,
    data: DataBundle,
    leg_renders: list[tuple[ActionLeg, engine.RenderResult]],
) -> StateRecord:
    """Ground the classification fields the render trace proves
    (§3.4): a field stands only where a render over the position's
    own leg grounds it — designation prose over the leg grounds
    the designation status, a protection-family realization
    grounds the protection side, a stance-family realization over
    a futures position grounds its stance (R-B11), and a
    bifurcation realization grounds the bifurcated flag (R-B7).
    A position no such render speaks of keeps the explicit
    ungrounded value. The proof obligations' classification map
    is rebuilt over the filled fields."""
    by_pair = {(p.risk_class, p.instrument): p for p in state.positions}
    for leg, render in leg_renders:
        if leg.instrument is None:
            continue
        pos = by_pair.get((leg.risk_class, leg.instrument))
        if pos is None:
            continue
        record = data.templates.get(render.record_key)
        if record is None:
            continue
        if record.id in _DESIGNATED_RECORDS:
            pos.designation = DesignationStatus.DESIGNATED
        elif record.id in _NOT_DESIGNATED_RECORDS:
            pos.designation = DesignationStatus.NOT_DESIGNATED
        if record.family == "protection":
            if "bought" in record.id:
                pos.protection_side = "bought"
            elif "sold" in record.id or "seller" in record.id:
                pos.protection_side = "sold"
        if record.family == "stance" and "future" in pos.instrument:
            if record.id.startswith("sta-party"):
                pos.futures_stance = "party"
            elif record.id.startswith("sta-frame"):
                pos.futures_stance = "cftc"
        if "bifurc" in record.id or "bifurc" in record.skeleton.lower():
            pos.bifurcated = True
    if state.proofs is not None:
        state = replace(
            state,
            proofs=replace(
                state.proofs, classification=classification_map(state.positions)
            ),
        )
    return state


def _near_pair_failures(
    spec: object, renders: tuple[engine.RenderResult, ...]
) -> tuple[str, ...]:
    """NearPairs are proved against the render trace (§3.5): both
    forms in one rendered sentence, within the priced width."""
    failures: list[str] = []
    sentences: list[list[str]] = []
    for render in renders:
        for sentence in re.split(r"(?<=[.!?])\s+", render.text):
            sentences.append(sentence.replace(",", " ").lower().split())
    for pair in getattr(spec, "near_pairs", ()):
        ok = False
        for tokens in sentences:
            if pair.a in tokens and pair.b in tokens:
                if abs(tokens.index(pair.a) - tokens.index(pair.b)) <= pair.width:
                    ok = True
                    break
            joined = " ".join(tokens)
            if pair.a in joined and pair.b in joined:
                a_at = joined.index(pair.a)
                b_at = joined.index(pair.b)
                if (
                    abs(len(joined[:a_at].split()) - len(joined[:b_at].split()))
                    <= pair.width
                ):
                    ok = True
                    break
        if not ok:
            failures.append(
                f"near pair ({pair.a!r}, {pair.b!r}) does not realize "
                f"within width {pair.width} in one sentence"
            )
    return tuple(failures)


def assemble(
    request: Request,
    seed: int,
    *,
    list_pattern_override: str | None = None,
    document: str = "doc-1",
    deck: sections.DrawDeck | None = None,
) -> Specimen:
    """Assemble one specimen: persona, plan (derived where the
    request carries requirements, projected otherwise), sections
    and arms through the one engine, the computed StateRecord, and
    the co-occurrence proof where the request carries a spec.
    `document` is the specimen's per-document attribution inside a
    docset (M8/M9); a single book is always doc-1."""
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
        # The derived plan's placed compositions carry the issued
        # side on their inventory records, exactly as the persona
        # projection reads them: project it here too, or every
        # eq.issuer record is unreachable on this path (its
        # candidates all stand behind issuer_side).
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
    # The classification and in-book-context draws run on derived
    # streams, so the specimen's standing draws are untouched by
    # them; each stream is seeded from the specimen seed, so the
    # whole specimen stays deterministic.
    cls_rng = random.Random(f"classification:{seed}")
    ctx_rng = random.Random(f"in-book-context:{seed}")

    def note_corroborations(result: engine.RenderResult, risk_class: RiskClass) -> None:
        # Benign counterparty prose over a host book corroborates
        # that book's class (the creditdq.context reading): a proof
        # fact only — build_state retains it solely where the book
        # carries positions, and it creates nothing.
        if any(f.source == "counterparties" for f in result.fills):
            corroboration_classes.add(risk_class)

    if request.arms.contexts > 0 and rng.random() < request.arms.contexts:
        for result in sections.render_scope_records(
            data.templates, "contexts", ctx, rng, deck=deck
        ):
            renders.append(result)
    # In-book class context: for each class the book carries, the
    # class's context family renders inside the book as the
    # position prose's surroundings — the underlying in its risk
    # roles, claiming no position and grounding nothing. Its
    # counterparty prose corroborates under the standing
    # discipline (retained only where the book carries the class).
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
            and result.record_key.split(":")[0].split("/")[-1] == "consequences"
        ):
            # The leg-draw guarantee (step-6 N5 mechanism M5): a
            # placed position whose only own-class leg draws a
            # consequences record stands ACTIVE_YE with no prose
            # naming or evidencing it — manufactured truth. The
            # draw is repaired here: a naming-family render over
            # the same leg joins the specimen, on a derived stream
            # so the standing draws are untouched. A leg no naming
            # record can realize refuses (CategoryMismatch from
            # render_leg), never stands unevidenced.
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
    # Classification prose over held positions. Designation prose,
    # in the eras whose register carries designation language: a
    # designation-family
    # render over a use leg's own position grounds that position's
    # designation status in the record (filled from the trace
    # below). Pre-2001 books carry no designation language, and
    # their positions stand not_designated by construction.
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
    # Futures stance prose over futures positions (R-B11): a
    # stance-family render over a futures leg grounds the
    # position's stance — party-frame records ground "party"; the
    # CFTC-frame records are mention-form and ground no position's
    # stance. Classes whose stock carries no futures-stance
    # records render none, and their futures positions keep the
    # ungrounded value.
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


def render_pattern_specimen(pattern_id: str, request: Request, seed: int) -> Specimen:
    """A pattern-driven assembly (§5.3: a pattern in the stock must
    be realizable on demand): the named pattern governs the list
    draw of the specimen assembled from the request."""
    data = bundle()
    if pattern_id not in data.intents.patterns:
        raise UnresolvedReference(
            f"pattern {pattern_id!r} is not an intents/patterns record"
        )
    return assemble(request, seed, list_pattern_override=pattern_id)


def assemble_docset(request: Request, seed: int) -> Specimen:
    """The docsets surface (M8/M9): a SET of documents composed as
    one specimen — one document per registrant, each assembled on
    the production path with its own persona, plan, and state,
    then merged into a population record whose positions carry
    their document and registrant, so the set's cells are provable
    per document. The first document is the request's own persona
    (a pinned persona stands as supplied; an archetype expands
    under the seed); the remaining registrants are drawn from the
    EDGAR population under the seed, distinct, carrying the first
    persona's profile. Seeded determinism holds at the set level:
    the same (request, seed) draws the same registrants, the same
    per-document seeds, and the same documents."""
    if request.documents < 2:
        return assemble(request, seed)
    data = bundle()
    rng = random.Random(f"docset:{seed}")
    first = expand_persona(request, rng, data)
    personas = [first]
    seen = {first.name}
    while len(personas) < request.documents:
        company = names.draw(rng)
        if company.name in seen:
            continue
        seen.add(company.name)
        personas.append(
            replace(
                first,
                name=company.name,
                ticker=company.ticker,
                pinned=frozenset(),
            )
        )
    specimens = [
        assemble(
            replace(request, persona=doc_persona, documents=1),
            seed + 7919 * i,
            document=f"doc-{i + 1}",
        )
        for i, doc_persona in enumerate(personas)
    ]
    return _merge_docset(specimens, seed)


def _merge_docset(specimens: list[Specimen], seed: int) -> Specimen:
    """Merge per-document specimens into the population specimen:
    positions re-keyed across the set, the proof obligations
    merged over the new keys, per-document attribution carried on
    every position (document, registrant). A class any document
    carries as a position is not non-use in the merged record;
    corroborations stand only for classes the set carries, as in
    a single book."""
    first = specimens[0]
    positions = []
    id_maps: list[dict[str, str]] = []
    for spec in specimens:
        mapping: dict[str, str] = {}
        for pos in spec.state.positions:
            new_id = f"p{len(positions) + 1}"
            mapping[pos.id] = new_id
            positions.append(replace(pos, id=new_id))
        id_maps.append(mapping)

    def merged_map(attr: str) -> dict:
        out: dict = {}
        for spec, mapping in zip(specimens, id_maps, strict=True):
            if spec.state.proofs is None:
                continue
            for old, value in getattr(spec.state.proofs, attr).items():
                out[mapping[old]] = value
        return out

    proofs = ProofObligations(
        anchor_year=first.state.fiscal_year,
        derivative_present=any(
            spec.state.proofs is not None and spec.state.proofs.derivative_present
            for spec in specimens
        ),
        bs_location=merged_map("bs_location"),
        remaining_term=merged_map("remaining_term"),
        valuation_context=merged_map("valuation_context"),
        quantitative_evidence=merged_map("quantitative_evidence"),
        transaction_actions=merged_map("transaction_actions"),
        realization=tuple(
            item
            for spec in specimens
            if spec.state.proofs is not None
            for item in spec.state.proofs.realization
        ),
        future_maturity_consistent=all(
            spec.state.proofs is None or spec.state.proofs.future_maturity_consistent
            for spec in specimens
        ),
        corroborated_classes=frozenset(
            cls
            for spec in specimens
            if spec.state.proofs is not None
            for cls in spec.state.proofs.corroborated_classes
        ),
        list_slot_proofs=tuple(
            proof
            for spec in specimens
            if spec.state.proofs is not None
            for proof in spec.state.proofs.list_slot_proofs
        ),
        classification=classification_map(tuple(positions)),
    )
    placed_classes = {p.risk_class for p in positions}
    nonuse: dict[RiskClass, NonuseSemantics] = {}
    for spec in specimens:
        for risk_class, semantics in spec.state.nonuse.items():
            if risk_class not in placed_classes:
                nonuse.setdefault(risk_class, semantics)
    corroborations: list[Corroboration] = []
    for spec in specimens:
        for corr in spec.state.corroborations:
            if corr not in corroborations and corr.risk_class in placed_classes:
                corroborations.append(corr)
    all_derived = all(spec.plan.origin is PlanOrigin.DERIVED for spec in specimens)
    derived_from: list = []
    if all_derived:
        for spec in specimens:
            for fact in spec.plan.derived_from:
                if fact not in derived_from:
                    derived_from.append(fact)
    plan = ActionPlan(
        legs=tuple(leg for spec in specimens for leg in spec.plan.legs),
        none_at_anchor=frozenset(
            cls for spec in specimens for cls in spec.plan.none_at_anchor
        ),
        origin=PlanOrigin.DERIVED if all_derived else PlanOrigin.DRAWN,
        derived_from=tuple(derived_from),
    )
    gen_truth = any(spec.state.gen_truth for spec in specimens)
    state = replace(
        first.state,
        positions=tuple(positions),
        nonuse=nonuse,
        mention_classes=frozenset(
            cls for spec in specimens for cls in spec.state.mention_classes
        ),
        documents=tuple(f"doc-{i + 1}" for i in range(len(specimens))),
        gen_truth=gen_truth,
        gen_resolved_to=next(
            (spec.state.gen_resolved_to for spec in specimens if spec.state.gen_truth),
            None,
        )
        if gen_truth
        else None,
        cp_crypto=any(spec.state.cp_crypto for spec in specimens),
        ccirs_notes=tuple(
            note for spec in specimens for note in spec.state.ccirs_notes
        ),
        corroborations=tuple(corroborations),
        proofs=proofs,
    )
    return Specimen(
        text="\n\n".join(spec.text for spec in specimens),
        state=state,
        persona=first.persona,
        plan=plan,
        renders=tuple(render for spec in specimens for render in spec.renders),
        seed=seed,
    )
