"""Vocabulary types and the three input contracts (spec §2, §3.1–3.3).

Request, Persona, ActionPlan. No rendering, no data loading: what is
realized is decided by persona + action plan + co-occurrence spec, and
the StateRecord (state.py) is computed from the plan's legs, never
asserted separately.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from generator2.cooccurrence import CooccurrenceSpec


class RiskClass(StrEnum):
    """The six register classes. GEN is a register class (M6: present
    use stated only generically), not an absence of class. Crypto is
    not a class: strict crypto positions are CP with the cp.crypto
    flag on the state record (M7, R-B14)."""

    IR = "ir"
    FX = "fx"
    CP = "cp"
    CR = "cr"
    EQ = "eq"
    GEN = "gen"


class EraId(StrEnum):
    """The four era registers (spec §8). No fifth register is owed:
    the clf5 re-cut changes no family verdict (census §3)."""

    PRE2001 = "pre2001"
    FAS133 = "fas133"
    FAS161 = "fas161"
    OFFSETTING_ASU = "offsetting_asu"


class PositionState(StrEnum):
    """Anchor states. DEDESIGNATED is an orthogonal flag on a position,
    never a fourth state (register state vocabulary)."""

    ACTIVE_YE = "ACTIVE_YE"
    INACTIVE = "INACTIVE"
    EXITED_YE = "EXITED_YE"


class ActionKind(StrEnum):
    INITIATE = "INITIATE"
    HOLD = "HOLD"
    INCREASE = "INCREASE"
    DECREASE = "DECREASE"
    DEDESIGNATE = "DEDESIGNATE"
    DISCONTINUE = "DISCONTINUE"
    EXIT = "EXIT"
    NONUSE = "NONUSE"
    MENTION = "MENTION"


class NonuseSemantics(StrEnum):
    """The three non-use truths, distinguished on the leg (Intent 6).
    A filer-stated zero is none of these (FEATURES ZERO verdict)."""

    ABSENCE = "absence"
    DID_NOT_HOLD = "did_not_hold"
    DENIAL = "denial"


class Side(StrEnum):
    """Entered vs issued (Intent 20): a position's side is a state
    fact, and own-share classification splits on it (R-B2 v4)."""

    ENTERED = "entered"
    ISSUED = "issued"


@dataclass(frozen=True)
class Exposure:
    """One underlying exposure the firm actually has. A usage
    realization exists only where an exposure anchors it (Intent 14);
    the shape names an archetype exposure shape (intents/personas)."""

    risk_class: RiskClass
    shape: str


@dataclass(frozen=True)
class PolicyStance:
    """The persona's stated policies (Intent 5). Stance facts ground
    nothing by themselves: permission is not use (R-B8), a
    programme-without-use is INACTIVE, and a no-trading manner value
    never spots a class (M11)."""

    hedging_policy: str | None = None
    no_trading_manner: str | None = None
    npns_elected: bool = False
    permissions: tuple[str, ...] = ()


@dataclass(frozen=True)
class RequiredFact:
    """One required fact on a Request: a target state per class, a
    specific behavior, an anchor year — stated upfront (type case:
    expired swaps in year XXXX). The backward derivation from facts
    to plan (antecedent chain per fact, contradiction refusal) is
    the composer's stage; the contract carries the facts."""

    risk_class: RiskClass | None
    target_state: PositionState | None = None
    behavior: str | None = None
    anchor_year: int | None = None

    def __post_init__(self) -> None:
        if self.target_state is None and self.behavior is None:
            raise ValueError("a required fact states a target state or a behavior")


@dataclass(frozen=True)
class Persona:
    """Persona-first (Intent 1): exposures come from the persona's
    stated profile; instruments come from the action plan's projection
    of it. Any field may be pinned by the request; a pinned field is
    never re-drawn. Pinning runs in both directions: requirements pin
    the fields their antecedents force, and `pinned` names them; the
    rest draw under the seed."""

    name: str
    ticker: str
    archetype_id: str
    industry_family: str
    fiscal_year: int
    era: EraId
    exposures: tuple[Exposure, ...] = ()
    policy_stance: PolicyStance = PolicyStance()
    subject_form: str = "we"
    pinned: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        known = {f.name for f in fields(self)}
        unknown = self.pinned - known
        if unknown:
            raise ValueError(f"pinned names no persona field: {sorted(unknown)}")

    def is_pinned(self, field_name: str) -> bool:
        return field_name in self.pinned

    def exposure_classes(self) -> frozenset[RiskClass]:
        return frozenset(e.risk_class for e in self.exposures)


@dataclass(frozen=True)
class ActionLeg:
    """One projected action. `instrument` is a composition id resolved
    through inventory.py at assembly, never a name string."""

    kind: ActionKind
    risk_class: RiskClass
    instrument: str | None = None
    era: EraId | None = None
    nonuse_semantics: NonuseSemantics | None = None
    event_form: str | None = None
    states_zero: bool = False

    def __post_init__(self) -> None:
        if self.kind is ActionKind.NONUSE:
            if self.nonuse_semantics is None:
                raise ValueError(
                    "NONUSE leg must distinguish its semantics: "
                    "absence / did_not_hold / denial"
                )
            if self.states_zero:
                raise ValueError(
                    "a filer-stated zero is not a NONUSE leg "
                    "(FEATURES ZERO verdict): zero-quant configurations "
                    "are quantity forms, not absence"
                )
        elif self.nonuse_semantics is not None:
            raise ValueError("nonuse_semantics belongs to NONUSE legs only")
        if self.kind is ActionKind.DEDESIGNATE:
            # The event form only (Intent 19/M18): the bare designation
            # term is unanchored and never generated.
            if not self.event_form:
                raise ValueError(
                    "DEDESIGNATE is the event form only: the leg must "
                    "name its event form (lane 14 inventory)"
                )
        elif self.event_form is not None:
            raise ValueError("event_form belongs to DEDESIGNATE legs only")
        if (
            self.kind
            in (
                ActionKind.INITIATE,
                ActionKind.HOLD,
                ActionKind.INCREASE,
                ActionKind.DECREASE,
                ActionKind.DEDESIGNATE,
                ActionKind.DISCONTINUE,
                ActionKind.EXIT,
            )
            and self.instrument is None
        ):
            raise ValueError(f"{self.kind} leg must name its composition")


class PlanOrigin(StrEnum):
    """A plan is DRAWN (persona-first projection) or DERIVED
    (constructed backward from a Request's required facts)."""

    DRAWN = "drawn"
    DERIVED = "derived"


@dataclass(frozen=True)
class ActionPlan:
    """The specimen's events. `none_at_anchor` is the separate state
    component an EXIT leg combines with: termination legs spot
    EXITED_YE only in combination with a none-at-anchor attestation,
    which no single leg supplies (Intent 19)."""

    legs: tuple[ActionLeg, ...] = ()
    none_at_anchor: frozenset[RiskClass] = frozenset()
    origin: PlanOrigin = PlanOrigin.DRAWN
    derived_from: tuple[RequiredFact, ...] = ()

    def __post_init__(self) -> None:
        if self.origin is PlanOrigin.DERIVED and not self.derived_from:
            raise ValueError(
                "a DERIVED plan names the required facts it was constructed from"
            )
        if self.origin is PlanOrigin.DRAWN and self.derived_from:
            raise ValueError("a DRAWN plan carries no derivation facts")

    def legs_for(self, risk_class: RiskClass) -> tuple[ActionLeg, ...]:
        return tuple(leg for leg in self.legs if leg.risk_class is risk_class)


@dataclass(frozen=True)
class ArmsMix:
    """The specimen's arm weights (Intent 16): the noise fraction is
    carried by the mix, not by a probability table in code."""

    content: float = 1.0
    falsepos: float = 0.0
    contexts: float = 0.0

    def __post_init__(self) -> None:
        if min(self.content, self.falsepos, self.contexts) < 0:
            raise ValueError("arm weights are non-negative")
        if self.content + self.falsepos + self.contexts <= 0:
            raise ValueError("at least one arm carries weight")


@dataclass(frozen=True)
class Request:
    """The on-demand generation request (Intent 16). Carries no prose,
    no template ids, and no instrument names. `requirements` states
    the required facts upfront, alongside the persona-first draw
    form: where requirements stand, assembly derives backward from
    them; where they do not, persona + seed decide."""

    era: EraId
    persona: Persona | str
    classes: tuple[RiskClass, ...] = ()
    requirements: tuple[RequiredFact, ...] = ()
    cooccurrence: CooccurrenceSpec | None = None
    arms: ArmsMix = field(default_factory=ArmsMix)
    documents: int = 1

    def __post_init__(self) -> None:
        if self.documents < 1:
            raise ValueError("a request carries at least one document")
        if self.documents > 1 and self.cooccurrence is None:
            raise ValueError(
                "multi-document specimens go through the docsets "
                "surface with a co-occurrence spec (M8/M9)"
            )
