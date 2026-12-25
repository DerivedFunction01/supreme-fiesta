"""CooccurrenceSpec (spec §3.5) and its state proofs: the generation-side mirror
of the hitcache grammar — AND / OR / NOT over legs, and NearPair(a, b, width)
with width in the priced set {6, 8, 10, 15, 20, 35}, the grammar's NEAR(n) form
at lane 03's mined widths. Unprovable patterns are refused, never approximated.
"""

from __future__ import annotations

from dataclasses import dataclass

from generator2.contracts import PositionState, RiskClass
from generator2.records import Refusal
from generator2.state import StateRecord

# Authoring convention: exit legs (partner settled / terminated /
# novated) are authored at width 10 or above, on the start-distance
# bucketing of engine._leaf_shapes (measured basis in the Step 2 record).
WIDTHS = frozenset({6, 8, 10, 15, 20, 35})

PRESENCES = frozenset({"position", "absent", "mention"})


@dataclass(frozen=True)
class NearPair:
    """Two forms that must realize within the priced width in one
    sentence. Proved against the render trace at generation; the
    state proof carries it as an obligation."""

    a: str
    b: str
    width: int

    def __post_init__(self) -> None:
        if self.width not in WIDTHS:
            raise Refusal(
                f"NEAR width {self.width} is not a priced width "
                f"(priced set: {sorted(WIDTHS)})"
            )


@dataclass(frozen=True)
class LegExpr:
    """A leg predicate over the state record."""

    risk_class: RiskClass
    presence: str  # position | absent | mention

    def __post_init__(self) -> None:
        if self.presence not in PRESENCES:
            raise Refusal(f"presence {self.presence!r} is not a leg presence")


@dataclass(frozen=True)
class AndExpr:
    children: tuple[SpecExpr, ...]


@dataclass(frozen=True)
class OrExpr:
    children: tuple[SpecExpr, ...]


@dataclass(frozen=True)
class NotExpr:
    child: SpecExpr


SpecExpr = LegExpr | AndExpr | OrExpr | NotExpr


@dataclass(frozen=True)
class CooccurrenceSpec:
    root: SpecExpr | None = None
    near_pairs: tuple[NearPair, ...] = ()


@dataclass(frozen=True)
class ProofResult:
    ok: bool
    failures: tuple[str, ...] = ()
    near_pair_obligations: tuple[NearPair, ...] = ()


def _holds(expr: SpecExpr, record: StateRecord) -> bool:
    if isinstance(expr, LegExpr):
        if expr.presence == "position":
            if expr.risk_class is RiskClass.GEN:
                # A generic position statement is GEN's position
                # truth (M6): it stands as the gen truth, never as
                # a placed position.
                return record.gen_truth
            return record.class_state(expr.risk_class) is PositionState.ACTIVE_YE
        if expr.presence == "absent":
            # Proved absent: no position, and either a non-use leg states it or
            # the class is simply never placed. For GEN, a standing gen truth also
            # defeats absence: the class is spoken of as used.
            if expr.risk_class is RiskClass.GEN and record.gen_truth:
                return False
            return not record.positions_for(expr.risk_class)
        return expr.risk_class in record.mention_classes
    if isinstance(expr, AndExpr):
        return all(_holds(child, record) for child in expr.children)
    if isinstance(expr, OrExpr):
        return any(_holds(child, record) for child in expr.children)
    return not _holds(expr.child, record)


def _describe(expr: SpecExpr) -> str:
    if isinstance(expr, LegExpr):
        return f"{expr.risk_class}:{expr.presence}"
    if isinstance(expr, AndExpr):
        return "AND(" + ", ".join(_describe(c) for c in expr.children) + ")"
    if isinstance(expr, OrExpr):
        return "OR(" + ", ".join(_describe(c) for c in expr.children) + ")"
    return f"NOT({_describe(expr.child)})"


def prove(spec: CooccurrenceSpec, record: StateRecord) -> ProofResult:
    """Prove a spec against a computed state record. NearPairs ride
    as obligations for the render-trace check (§3.5)."""
    if spec.root is None or _holds(spec.root, record):
        return ProofResult(ok=True, near_pair_obligations=spec.near_pairs)
    return ProofResult(
        ok=False,
        failures=(f"spec leg expression does not hold: {_describe(spec.root)}",),
        near_pair_obligations=spec.near_pairs,
    )


@dataclass(frozen=True)
class JobLeg:
    """One leg requirement the composer must realize for a spec."""

    risk_class: RiskClass
    presence: str


def describe_jobs(spec: CooccurrenceSpec) -> tuple[JobLeg, ...]:
    """Flatten a spec's positive leg requirements (under AND, with
    NOT flipping a leg to its forbidden form) into job legs."""
    jobs: list[JobLeg] = []

    def walk(expr: SpecExpr, negated: bool) -> None:
        if isinstance(expr, LegExpr):
            presence = expr.presence
            if negated:
                presence = "absent" if presence == "position" else "position"
            jobs.append(JobLeg(risk_class=expr.risk_class, presence=presence))
        elif isinstance(expr, AndExpr):
            for child in expr.children:
                walk(child, negated)
        elif isinstance(expr, NotExpr):
            walk(expr.child, not negated)
        # OR branches are alternatives: the composer picks at
        # assembly; they are not flattened into required jobs.

    if spec.root is not None:
        walk(spec.root, False)
    return tuple(jobs)
