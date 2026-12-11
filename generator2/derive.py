"""Requirements-first backward derivation (plan Rulings: two
construction directions, one contract set; spec §3.1, §3.3).

A Request's required facts are stated upfront; this module works
BACKWARD from them: each fact forces its antecedents (an on-time
expiry in XXXX forces an initiation before it, a holding across
it, no dedesignation after it; a dedesignation forces a designated
holding before the event), the persona fields those antecedents pin
are derived and marked pinned, and the resulting plan — origin
DERIVED, derived_from naming the facts — is verified against a
computed StateRecord before it is returned: the record must prove
every required fact holds of the derived history. A requirement
set that cannot be satisfied refuses with the contradiction named
— no rejection sampling, no silently weakened fact.
"""

from __future__ import annotations

import random
from dataclasses import replace
from functools import lru_cache

from generator2 import eras as eras_module
from generator2 import templates as templates_module
from generator2.contracts import (
    ActionKind,
    ActionLeg,
    ActionPlan,
    EraId,
    Exposure,
    NonuseSemantics,
    Persona,
    PlanOrigin,
    PositionState,
    Request,
    RequiredFact,
    RiskClass,
)
from generator2.cooccurrence import CooccurrenceSpec, describe_jobs, prove
from generator2.inventory import Inventory
from generator2.records import Refusal
from generator2.state import USE_KINDS, StateRecord, build_state

# The composer's event-form name for dedesignation legs: the form
# the dedesignation family records themselves cite
# (specimen:dedesignation-event).
DEDESIGNATION_EVENT_FORM = "dedesignation-event"

# The behavior vocabulary the derivation interprets. A behavior
# outside it is not silently ignored: it is an unsatisfiable fact,
# refused by name.
_BEHAVIOR_KINDS = {
    "initiate": ActionKind.INITIATE,
    "hold": ActionKind.HOLD,
    "increase": ActionKind.INCREASE,
    "decrease": ActionKind.DECREASE,
    "exit": ActionKind.EXIT,
    "terminated": ActionKind.EXIT,
    "unwound": ActionKind.EXIT,
    "novated": ActionKind.EXIT,
    "expired": ActionKind.EXIT,
    "matured": ActionKind.EXIT,
    "discontinued": ActionKind.DISCONTINUE,
}


def _draw_instrument(
    inventory: Inventory, risk_class: RiskClass, era: EraId, rng: random.Random
) -> str:
    """The antecedent instrument for one fact: drawn from the
    attested stock for the class x era. GEN's stock is the generic
    compositions — a generic form is the only instrument a gen
    leg may name (R-B12), the composer's own GEN draw."""
    if risk_class is RiskClass.GEN:
        pool = inventory.generic_compositions(era)
        if not pool:
            raise Refusal(
                f"no attested generic compositions for gen x {era.value} "
                "fill this antecedent"
            )
        return rng.choice(pool).id
    return inventory.draw(rng, risk_class, era).id


@lru_cache(maxsize=1)
def _template_index() -> dict:
    return templates_module.load_templates()


def _dedesignation_instrument(
    fact: RequiredFact, inventory: Inventory, era: EraId, rng: random.Random
) -> str:
    """The antecedent instrument for a dedesignation fact, drawn
    against the dedesignation stock itself: the event's carriers
    for the class x era decide what the event may speak of. A
    carrier pinning a composition (the form-source form — the IR
    stock's swap forms) binds the antecedent to the pinned set; an
    unpinned carrier (a position-form form) speaks of any drawn
    instrument. No carrier at all is the gap, named: the event has
    no attested form for this class x era, and none is invented."""
    risk_class = fact.risk_class
    assert risk_class is not None  # guarded by the caller
    scopes = {risk_class.value}
    if risk_class is RiskClass.GEN:
        scopes.add("shared")
    carriers = [
        record
        for record in _template_index().values()
        if record.scope.split("/")[0] in scopes
        and risk_class.value in record.classes
        and era.value in record.eras
        and "DEDESIGNATE" in record.realizes
    ]
    if not carriers:
        raise Refusal(
            f"{_fact_label(fact)} cannot be satisfied: no attested "
            f"dedesignation carrier for {risk_class.value} x {era.value} "
            "stands in the stock — the dedesignation event has no form "
            "for this class and era (the R-B6 substance forms are "
            "unstocked there), and no carrier is invented"
        )
    pins = {
        pin
        for record in carriers
        for slot in record.slots.values()
        if slot.kind == "entity" and slot.source == "instruments"
        for pin in (
            (slot.filters or {}).get("instrument")
            or (slot.filters or {}).get("composition")
            or (slot.filters or {}).get("id"),
        )
        if pin
    }
    if pins:
        live = sorted(pin for pin in pins if era in inventory.get(str(pin)).eras)
        if not live:
            raise Refusal(
                f"{_fact_label(fact)} cannot be satisfied: the "
                f"dedesignation carriers for {risk_class.value} pin "
                f"only compositions unattested in era {era.value}"
            )
        return rng.choice(live)
    return _draw_instrument(inventory, risk_class, era, rng)


def _fact_label(fact: RequiredFact) -> str:
    parts = [f"class={fact.risk_class.value if fact.risk_class else 'any'}"]
    if fact.target_state is not None:
        parts.append(f"state={fact.target_state.value}")
    if fact.behavior is not None:
        parts.append(f"behavior={fact.behavior}")
    if fact.anchor_year is not None:
        parts.append(f"anchor_year={fact.anchor_year}")
    return "RequiredFact(" + ", ".join(parts) + ")"


def _derive_legs(
    fact: RequiredFact,
    inventory: Inventory,
    era: EraId,
    rng: random.Random,
    legs: list[ActionLeg],
    none_at_anchor: set[RiskClass],
) -> None:
    """Append one fact's antecedent chain. The instrument is drawn
    from the attested stock for the fact's class x era; a class the
    stock cannot serve in the era is the contradiction, named."""
    risk_class = fact.risk_class
    if risk_class is None:
        raise Refusal(
            f"{_fact_label(fact)}: a fact with no class names no "
            "antecedent this derivation can construct"
        )
    drawn: list[str] = []

    def leg(kind: ActionKind, **kwargs: object) -> ActionLeg:
        if not drawn:
            # The instrument is drawn only where an antecedent leg
            # places one: non-use and absence facts need none.
            try:
                drawn.append(_draw_instrument(inventory, risk_class, era, rng))
            except Refusal as exc:
                raise Refusal(
                    f"{_fact_label(fact)} cannot be satisfied: {exc}"
                ) from exc
        return ActionLeg(
            kind=kind, risk_class=risk_class, instrument=drawn[0], **kwargs
        )

    behavior = fact.behavior
    if behavior == "dedesignated":
        # A dedesignation forces a designated holding before the
        # event: the holding leg, then the event-form leg. The
        # antecedent instrument is drawn against the dedesignation
        # stock itself — the event's carriers decide what the
        # event may speak of, and an era with no carrier refuses
        # with the gap named.
        drawn.append(_dedesignation_instrument(fact, inventory, era, rng))
        legs.append(leg(ActionKind.HOLD))
        legs.append(leg(ActionKind.DEDESIGNATE, event_form=DEDESIGNATION_EVENT_FORM))
        return
    if behavior == "nonuse":
        legs.append(
            ActionLeg(
                kind=ActionKind.NONUSE,
                risk_class=risk_class,
                nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
            )
        )
        return
    if behavior == "absence":
        # No-mention is its own evidence class: the antecedent is
        # the absence itself — no leg is placed for the class.
        return
    if behavior == "mention":
        legs.append(ActionLeg(kind=ActionKind.MENTION, risk_class=risk_class))
        return
    if behavior is not None:
        kind = _BEHAVIOR_KINDS.get(behavior)
        if kind is None:
            raise Refusal(
                f"{_fact_label(fact)}: behavior {behavior!r} is not a "
                "behavior this derivation interprets — the fact is "
                "unsatisfiable as stated"
            )
        if risk_class is RiskClass.GEN and kind in (
            ActionKind.INCREASE,
            ActionKind.DECREASE,
        ):
            # Gen x change is empty in the stock, confirmed on
            # stock evidence: no gen- or shared-scope record
            # realizes a change. The derivation refuses with the
            # gap named rather than manufacturing a form.
            raise Refusal(
                f"{_fact_label(fact)}: behavior {behavior!r} demands "
                "a generic change form — no attested generic change "
                "form stands in the stock (gen x change is empty); "
                "the fact is unsatisfiable as stated"
            )
        if kind is ActionKind.EXIT:
            # An exit at the anchor forces an initiation before it
            # and a holding across it; the none-at-anchor component
            # is what spots EXITED_YE (Intent 19).
            legs.append(leg(ActionKind.INITIATE))
            legs.append(leg(ActionKind.EXIT))
            none_at_anchor.add(risk_class)
        elif kind is ActionKind.DISCONTINUE:
            legs.append(leg(ActionKind.HOLD))
            legs.append(leg(ActionKind.DISCONTINUE))
        else:
            legs.append(leg(kind))
        return
    # Target-state facts.
    if fact.target_state is PositionState.ACTIVE_YE:
        legs.append(leg(ActionKind.HOLD))
    elif fact.target_state is PositionState.EXITED_YE:
        legs.append(leg(ActionKind.INITIATE))
        legs.append(leg(ActionKind.EXIT))
        none_at_anchor.add(risk_class)
    elif fact.target_state is PositionState.INACTIVE:
        legs.append(
            ActionLeg(
                kind=ActionKind.NONUSE,
                risk_class=risk_class,
                nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
            )
        )


def _check_conflicts(facts: tuple[RequiredFact, ...]) -> int | None:
    """Cross-fact contradictions, checked before any leg is drawn:
    two anchor years for one specimen, or two target states for one
    class, cannot both hold."""
    years = {f.anchor_year for f in facts if f.anchor_year is not None}
    if len(years) > 1:
        raise Refusal(
            f"contradictory requirements: anchor years {sorted(years)} "
            "are demanded of one specimen, which has one anchor"
        )
    states: dict[RiskClass, PositionState] = {}
    for fact in facts:
        if fact.risk_class is None or fact.target_state is None:
            continue
        prior = states.setdefault(fact.risk_class, fact.target_state)
        if prior is not fact.target_state:
            raise Refusal(
                f"contradictory requirements: class "
                f"{fact.risk_class.value} is required to stand both "
                f"{prior.value} and {fact.target_state.value} at the anchor"
            )
    return years.pop() if years else None


def _fact_holds(
    fact: RequiredFact, record: StateRecord, plan: ActionPlan
) -> str | None:
    """The proof obligation, checked per fact against the computed
    record. Returns the contradiction text, or None where the fact
    holds."""
    if fact.anchor_year is not None and record.fiscal_year != fact.anchor_year:
        return (
            f"{_fact_label(fact)}: the record anchors at "
            f"{record.fiscal_year}, not {fact.anchor_year}"
        )
    risk_class = fact.risk_class
    if risk_class is None:
        return None
    if fact.target_state is not None:
        if risk_class is RiskClass.GEN and fact.target_state is PositionState.ACTIVE_YE:
            # Generic use stands as the gen truth, never as a
            # placed position (M6): the fact holds iff it stands.
            if not record.gen_truth:
                return f"{_fact_label(fact)}: no generic use stands in the record"
        elif (
            risk_class is RiskClass.GEN and fact.target_state is PositionState.INACTIVE
        ):
            if record.gen_truth or record.positions_for(RiskClass.GEN):
                return (
                    f"{_fact_label(fact)}: generic use stands in "
                    "the record; inactivity does not hold"
                )
        else:
            actual = record.class_state(risk_class)
            if actual is not fact.target_state:
                return (
                    f"{_fact_label(fact)}: the record proves "
                    f"{risk_class.value} stands {actual.value} at the anchor"
                )
    behavior = fact.behavior
    if behavior == "dedesignated":
        if not any(
            p.risk_class is risk_class and p.dedesignated for p in record.positions
        ):
            return (
                f"{_fact_label(fact)}: no dedesignated "
                f"{risk_class.value} position stands in the record"
            )
    elif behavior == "nonuse":
        if record.nonuse.get(risk_class) is not NonuseSemantics.DID_NOT_HOLD:
            return f"{_fact_label(fact)}: no explicit non-use stands in the record"
    elif behavior == "absence":
        if record.positions_for(risk_class) or risk_class in record.nonuse:
            return (
                f"{_fact_label(fact)}: the class is spoken of in the "
                "record; absence does not hold"
            )
    elif behavior == "mention":
        if risk_class not in record.mention_classes:
            return f"{_fact_label(fact)}: the class is not mention-only in the record"
    elif behavior in _BEHAVIOR_KINDS:
        kind = _BEHAVIOR_KINDS[behavior]
        if not any(
            leg.kind is kind and leg.risk_class is risk_class for leg in plan.legs
        ):
            return f"{_fact_label(fact)}: no {kind.value} leg stands in the plan"
    return None


def _discharge_cooccurrence(
    spec: CooccurrenceSpec,
    facts: tuple[RequiredFact, ...],
    inventory: Inventory,
    era: EraId,
    rng: random.Random,
    legs: list[ActionLeg],
    exposures: list[Exposure],
    pinned: set[str],
    persona: Persona,
) -> None:
    """Derive antecedents for the request's co-occurrence demand
    alongside its facts: a position job forces a holding (anchored
    in an exposure, as an active fact does), an absent job is kept
    positionless (a non-use leg where nothing else speaks for the
    class, nothing where an absence fact already keeps it silent),
    a mention job places a mention leg where the class is otherwise
    unspoken. A job the facts contradict — a position demanded of a
    class the facts exit, absence demanded of a class the facts
    place — is left for the proof below to refuse by name."""
    for job in describe_jobs(spec):
        risk_class = job.risk_class
        class_legs = [leg for leg in legs if leg.risk_class is risk_class]
        if job.presence == "position":
            if any(leg.kind in USE_KINDS for leg in class_legs):
                continue
            if any(leg.kind is ActionKind.EXIT for leg in class_legs):
                continue  # an exited class is not standing; proof refuses
            try:
                instrument = _draw_instrument(inventory, risk_class, era, rng)
            except Refusal as exc:
                raise Refusal(
                    f"co-occurrence demand for a {risk_class.value} "
                    f"position cannot be satisfied: {exc}"
                ) from exc
            legs.append(
                ActionLeg(
                    kind=ActionKind.HOLD, risk_class=risk_class, instrument=instrument
                )
            )
            if risk_class not in persona.exposure_classes() and all(
                e.risk_class is not risk_class for e in exposures
            ):
                exposures.append(
                    Exposure(risk_class=risk_class, shape="derived-requirement")
                )
                pinned.add("exposures")
        elif job.presence == "absent":
            placing = [
                leg
                for leg in class_legs
                if leg.kind not in (ActionKind.NONUSE, ActionKind.MENTION)
            ]
            if placing:
                raise Refusal(
                    f"co-occurrence demand: class {risk_class.value} "
                    "must stand absent, but the requirements place a "
                    f"{risk_class.value} position — the demand and "
                    "the facts contradict"
                )
            if class_legs:
                continue
            if any(
                fact.risk_class is risk_class and fact.behavior == "absence"
                for fact in facts
            ):
                continue
            legs.append(
                ActionLeg(
                    kind=ActionKind.NONUSE,
                    risk_class=risk_class,
                    nonuse_semantics=NonuseSemantics.DID_NOT_HOLD,
                )
            )
        else:  # mention
            if class_legs:
                continue  # the proof arbitrates mention-only
            legs.append(ActionLeg(kind=ActionKind.MENTION, risk_class=risk_class))


def derive_plan(
    request: Request,
    persona: Persona,
    inventory: Inventory,
    rng: random.Random,
) -> tuple[Persona, ActionPlan]:
    """Derive the plan backward from the request's required facts.

    Returns the persona with its derived fields pinned (fiscal year
    and era where an anchor year forces them, exposures where an
    active fact forces an anchor) and the DERIVED plan. Raises
    Refusal with the contradiction named where the set cannot be
    satisfied — including against a supplied persona's own dating
    anchor."""
    facts = request.requirements
    anchor_year = _check_conflicts(facts)
    era_records = eras_module.era_records()
    era = persona.era
    pinned = set(persona.pinned)
    if anchor_year is not None:
        if persona.fiscal_year != anchor_year:
            raise Refusal(
                f"contradictory requirements: an anchor year of "
                f"{anchor_year} is demanded, but the persona anchors "
                f"at {persona.fiscal_year} — the derivation does not "
                "re-date a supplied persona"
            )
        era = eras_module.era_for_fiscal_year(anchor_year, era_records)
        if era is not persona.era:
            raise Refusal(
                f"contradictory requirements: anchor year {anchor_year} "
                f"falls in era {era.value}, but the persona stands in "
                f"era {persona.era.value}"
            )
        # The anchor year pins the persona's dating fields: they
        # are derived by the requirement, never re-drawn.
        pinned.update({"fiscal_year", "era"})
    legs: list[ActionLeg] = []
    none_at_anchor: set[RiskClass] = set()
    exposures = list(persona.exposures)
    for fact in facts:
        _derive_legs(fact, inventory, era, rng, legs, none_at_anchor)
        if (
            fact.target_state is PositionState.ACTIVE_YE
            and fact.risk_class is not None
            and fact.risk_class not in persona.exposure_classes()
            and all(e.risk_class is not fact.risk_class for e in exposures)
        ):
            # An active position exists only where an exposure
            # anchors it (Intent 14): the fact pins the exposure.
            exposures.append(
                Exposure(risk_class=fact.risk_class, shape="derived-requirement")
            )
            pinned.add("exposures")
    if request.cooccurrence is not None:
        _discharge_cooccurrence(
            request.cooccurrence,
            facts,
            inventory,
            era,
            rng,
            legs,
            exposures,
            pinned,
            persona,
        )
    derived_persona = replace(
        persona,
        exposures=tuple(exposures),
        pinned=frozenset(pinned),
    )
    plan = ActionPlan(
        legs=tuple(legs),
        none_at_anchor=frozenset(none_at_anchor),
        origin=PlanOrigin.DERIVED,
        derived_from=facts,
    )
    record = build_state(derived_persona, plan)
    for fact in facts:
        contradiction = _fact_holds(fact, record, plan)
        if contradiction is not None:
            raise Refusal(contradiction)
    if request.cooccurrence is not None:
        # The co-occurrence demand is verified against the same
        # computed record before the plan returns (near pairs ride
        # as obligations for the composer's render-trace check).
        result = prove(request.cooccurrence, record)
        if not result.ok:
            raise Refusal(
                "the derived plan does not discharge the request's "
                "co-occurrence demand: " + "; ".join(result.failures)
            )
    return derived_persona, plan
