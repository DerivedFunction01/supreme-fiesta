"""The StateRecord: the specimen's structured truth (spec §3.4).

(narrative, StateRecord) is the specimen pair. The record replaces
old2's evidence objects, exposure maps, and JSON summaries: no count
or JSON summary ever stands as proof (D5) — every count a consumer
wants is derived from this record. The record is computed from the
ActionPlan's legs, never asserted separately.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from generator2.contracts import (
    ActionKind,
    ActionPlan,
    EraId,
    NonuseSemantics,
    Persona,
    PositionState,
    RiskClass,
    Side,
)
from generator2.records import Refusal

USE_KINDS = frozenset(
    {
        ActionKind.INITIATE,
        ActionKind.HOLD,
        ActionKind.INCREASE,
        ActionKind.DECREASE,
    }
)
EVENT_KINDS = frozenset({ActionKind.DEDESIGNATE, ActionKind.DISCONTINUE})


class DesignationStatus(StrEnum):
    """Designated vs not designated — never merged (R-B6). Neither
    value is the DEDESIGNATED event flag."""

    DESIGNATED = "designated"
    NOT_DESIGNATED = "not_designated"


@dataclass
class Position:
    """One placed instrument. Exposure exists only as positions
    placed by the plan; policy prose manufactures none (D1)."""

    id: str
    risk_class: RiskClass
    instrument: str
    side: Side = Side.ENTERED
    state: PositionState = PositionState.ACTIVE_YE
    dedesignated: bool = False
    designation: DesignationStatus = DesignationStatus.NOT_DESIGNATED
    discontinued_hedge_accounting: bool = False
    terminated: bool = False
    # Accounting classification (Intent 20, R-B7): an unbifurcated
    # embedded feature is non-usage and produces no position at all.
    accounting: str | None = None
    bifurcated: bool | None = None
    # Futures stance (R-B11): party vs CFTC frame.
    futures_stance: str | None = None
    # Credit-protection side, where a protection-family realization
    # over the position's leg grounds it: "bought" / "sold".
    protection_side: str | None = None
    # Anchor dating facts (M10/R-A1/R-D1/R-D2).
    stated_maturity_year: int | None = None
    # Proof-carrier fields, filled from the render trace (§3.4).
    bs_location: str | None = None
    remaining_term: str | None = None
    valuation_terms: bool = False
    notional_present: bool = False
    fv_present: bool = False
    maturity_present: bool = False
    # Per-document attribution (M8/M9).
    document: str = "doc-1"
    registrant: str = ""
    # CCIRS projection marker (R-B1 v3).
    ccirs: bool = False

    def quantitative_shape(self) -> frozenset[str]:
        shape = set()
        if self.notional_present:
            shape.add("notional")
        if self.fv_present:
            shape.add("fv")
        if self.maturity_present:
            shape.add("maturity")
        return frozenset(shape)


@dataclass(frozen=True)
class Corroboration:
    """A corroboration fact (the register's creditdq.context
    reading): benign counterparty / ISDA / collateral prose over a
    host book corroborates that book's activity. It is a proof fact,
    never a grounding fact — it grounds no position, in any class,
    alone or otherwise."""

    risk_class: RiskClass
    kind: str = "counterparty-context"
    fact: str = "counterparty-context-present"


@dataclass(frozen=True)
class ListSlotProof:
    """The compounded-list proof obligation: for one rendered list
    slot, the (class x instrument) pairs it realized and the
    distribution binding it drew under (the conjunction pattern's
    distribution over the list's members). A pair that does not
    stand as a position in the record is a contradiction, refused
    at build."""

    pattern: str
    pairs: tuple[tuple[str, str], ...]
    distribution: str


@dataclass(frozen=True)
class CompositionFacts:
    """What a composition's inventory record declares, carried into
    the state build so the classification fields are computed from
    the compositions placed — never asserted by a caller. A field
    stands only where a placed composition's record grounds it."""

    crypto: bool = False
    side_default: str | None = None


def classification_map(
    positions: tuple[Position, ...],
) -> dict[str, dict[str, object]]:
    """The per-position classification facts, keyed by position id:
    the proof-obligation form of the classification fields — each
    value is the field as the legs, the compositions placed, and
    the renders over them ground it (None is the explicit
    ungrounded value, not a missing proof)."""
    return {
        p.id: {
            "designation": p.designation.value,
            "side": p.side.value,
            "bifurcated": p.bifurcated,
            "futures_stance": p.futures_stance,
            "protection_side": p.protection_side,
        }
        for p in positions
    }


@dataclass(frozen=True)
class ProofObligations:
    """Each tagger check function (Intent 13) names a fact the record
    must prove; the record carries the fact, not the check. Per-position
    maps are keyed by position id; a None value is the explicit none
    (e.g. a specimen with no balance-sheet leg), not a missing proof."""

    anchor_year: int
    derivative_present: bool
    bs_location: dict[str, str | None]
    remaining_term: dict[str, str | None]
    valuation_context: dict[str, bool]
    quantitative_evidence: dict[str, frozenset[str]]
    transaction_actions: dict[str, tuple[ActionKind, ...]]
    realization: tuple[str, ...]
    future_maturity_consistent: bool
    corroborated_classes: frozenset[RiskClass] = frozenset()
    list_slot_proofs: tuple[ListSlotProof, ...] = ()
    classification: dict[str, dict[str, object]] = field(default_factory=dict)


@dataclass(frozen=True)
class StateRecord:
    positions: tuple[Position, ...] = ()
    nonuse: dict[RiskClass, NonuseSemantics] = field(default_factory=dict)
    mention_classes: frozenset[RiskClass] = frozenset()
    era: EraId = EraId.FAS133
    fiscal_year: int = 0
    persona_name: str = ""
    archetype_id: str = ""
    documents: tuple[str, ...] = ("doc-1",)
    # Projections (§3.4).
    gen_truth: bool = False
    gen_resolved_to: RiskClass | None = None
    cp_crypto: bool = False
    ccirs_notes: tuple[str, ...] = ()
    corroborations: tuple[Corroboration, ...] = ()
    proofs: ProofObligations | None = None

    def positions_for(self, risk_class: RiskClass) -> tuple[Position, ...]:
        return tuple(p for p in self.positions if p.risk_class is risk_class)

    def class_state(self, risk_class: RiskClass) -> PositionState:
        """Derived per-class state. Another class's position decides
        nothing for this class (R-D8); de minimis positions are
        present-use positions (R-D7)."""
        placed = self.positions_for(risk_class)
        if any(p.state is PositionState.ACTIVE_YE for p in placed):
            return PositionState.ACTIVE_YE
        if placed and all(p.state is PositionState.EXITED_YE for p in placed):
            return PositionState.EXITED_YE
        return PositionState.INACTIVE


# CCIRS priced configurations (R-B1 v3): which class positions one
# CCIRS instrument projects.
CCIRS_BOTH = frozenset({"floating_leg", "fixed_fixed_framed", "pre133_combined"})
CCIRS_FX_ONLY = frozenset({"plain_beside_no_ir", "fixed_fixed_unframed"})


def _realization_of(kind: ActionKind) -> str:
    if kind in USE_KINDS:
        return "use"
    if kind is ActionKind.MENTION:
        return "mention"
    if kind is ActionKind.NONUSE:
        return "nonuse"
    return "event"


def build_state(
    persona: Persona,
    plan: ActionPlan,
    *,
    ccirs_configs: dict[str, str] | None = None,
    gen_resolved_to: RiskClass | None = None,
    cp_crypto: bool = False,
    composition_facts: dict[str, CompositionFacts] | None = None,
    document: str = "doc-1",
    corroborations: tuple[Corroboration, ...] = (),
    list_slot_proofs: tuple[ListSlotProof, ...] = (),
) -> StateRecord:
    """Compute the record from the plan's legs. `ccirs_configs` maps a
    CCIRS composition id to its priced configuration (§3.4); the
    composer supplies it from the composition record.
    `composition_facts` carries what the placed compositions'
    inventory records declare (crypto, issued side): the record's
    classification projections are computed from them here. The
    remaining classification fields (designation, bifurcated,
    futures stance, protection side) are grounded by the renders
    over the legs and filled by the composer from the trace."""
    ccirs_configs = ccirs_configs or {}
    composition_facts = composition_facts or {}
    by_key: dict[tuple[RiskClass, str], Position] = {}
    order: list[Position] = []
    actions: dict[str, list[ActionKind]] = {}
    nonuse: dict[RiskClass, NonuseSemantics] = {}
    mentions: set[RiskClass] = set()
    notes: list[str] = []
    gen_truth = False

    def place(leg_kind: ActionKind, risk_class: RiskClass, instrument: str) -> Position:
        key = (risk_class, instrument)
        pos = by_key.get(key)
        if pos is None:
            pos = Position(
                id=f"p{len(order) + 1}",
                risk_class=risk_class,
                instrument=instrument,
                document=document,
                registrant=persona.name,
            )
            facts = composition_facts.get(instrument)
            if facts is not None and facts.side_default == "issued":
                # The composition's own record declares the issued
                # side (Intent 20): the position stands issued, and
                # own-share classification splits on it (R-B2 v4).
                pos.side = Side.ISSUED
            by_key[key] = pos
            order.append(pos)
            actions[pos.id] = []
        actions[pos.id].append(leg_kind)
        return pos

    for leg in plan.legs:
        if leg.kind in USE_KINDS:
            if leg.risk_class is RiskClass.GEN:
                # Present use stated only generically: a gen truth,
                # distinct from every class row (M6).
                gen_truth = True
                continue
            place(leg.kind, leg.risk_class, leg.instrument or "")
        elif leg.kind is ActionKind.DEDESIGNATE:
            pos = place(leg.kind, leg.risk_class, leg.instrument or "")
            pos.dedesignated = True
        elif leg.kind is ActionKind.DISCONTINUE:
            pos = place(leg.kind, leg.risk_class, leg.instrument or "")
            pos.discontinued_hedge_accounting = True
        elif leg.kind is ActionKind.EXIT:
            pos = place(leg.kind, leg.risk_class, leg.instrument or "")
            pos.terminated = True
            if leg.risk_class in plan.none_at_anchor:
                # Termination + the separate none-at-anchor component
                # is the only combination that spots EXITED_YE.
                pos.state = PositionState.EXITED_YE
        elif leg.kind is ActionKind.NONUSE:
            if leg.nonuse_semantics is not None:
                nonuse[leg.risk_class] = leg.nonuse_semantics
        elif leg.kind is ActionKind.MENTION:
            mentions.add(leg.risk_class)

    positions = list(order)
    # CCIRS double-grounding projection (R-B1 v3).
    for pos in list(positions):
        config = ccirs_configs.get(pos.instrument)
        if config is None:
            continue
        pos.ccirs = True
        if config in CCIRS_BOTH:
            mirror = Position(
                id=f"p{len(positions) + 1}",
                risk_class=RiskClass.IR
                if pos.risk_class is RiskClass.FX
                else RiskClass.FX,
                instrument=pos.instrument,
                side=pos.side,
                state=pos.state,
                document=pos.document,
                registrant=pos.registrant,
                ccirs=True,
            )
            positions.append(mirror)
            actions[mirror.id] = actions[pos.id]
            notes.append(f"ccirs {config}: grounds fx + ir")
        elif config in CCIRS_FX_ONLY:
            notes.append(
                f"ccirs {config}: fx only; ir side carries the "
                "defeating evidence on its own record"
            )

    # The crypto flag (R-B14): a strict-crypto composition placed
    # as a CP position stands the record's cp_crypto projection —
    # derived from the composition placed, never asserted.
    cp_crypto = cp_crypto or any(
        p.risk_class is RiskClass.CP
        and composition_facts.get(p.instrument, CompositionFacts()).crypto
        for p in positions
    )

    # List-slot proofs: every claimed (class x instrument) pair must
    # stand as a position in the record.
    standing = {(p.risk_class.value, p.instrument) for p in positions}
    for proof in list_slot_proofs:
        for pair in proof.pairs:
            if pair not in standing:
                raise Refusal(
                    f"list-slot proof under pattern {proof.pattern!r} "
                    f"claims pair {pair}, which stands as no position "
                    "in the record"
                )

    # Corroborations attach only where the host book carries
    # positions; alone they prove nothing and create nothing.
    kept_corroborations = tuple(
        c
        for c in corroborations
        if any(p.risk_class is c.risk_class for p in positions)
    )

    anchor = persona.fiscal_year
    proofs = ProofObligations(
        anchor_year=anchor,
        derivative_present=bool(positions) or bool(mentions),
        bs_location={p.id: p.bs_location for p in positions},
        remaining_term={p.id: p.remaining_term for p in positions},
        valuation_context={p.id: p.valuation_terms for p in positions},
        quantitative_evidence={p.id: p.quantitative_shape() for p in positions},
        transaction_actions={k: tuple(v) for k, v in actions.items()},
        realization=tuple(_realization_of(leg.kind) for leg in plan.legs),
        future_maturity_consistent=all(
            p.stated_maturity_year is None
            or p.stated_maturity_year >= anchor
            or p.terminated
            for p in positions
        ),
        corroborated_classes=frozenset(c.risk_class for c in kept_corroborations),
        list_slot_proofs=list_slot_proofs,
        classification=classification_map(tuple(positions)),
    )
    return StateRecord(
        positions=tuple(positions),
        nonuse=nonuse,
        mention_classes=frozenset(mentions),
        era=persona.era,
        fiscal_year=persona.fiscal_year,
        persona_name=persona.name,
        archetype_id=persona.archetype_id,
        documents=(document,),
        gen_truth=gen_truth,
        gen_resolved_to=gen_resolved_to if gen_truth else None,
        cp_crypto=cp_crypto,
        ccirs_notes=tuple(notes),
        corroborations=kept_corroborations,
        proofs=proofs,
    )
