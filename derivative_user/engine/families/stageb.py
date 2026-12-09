"""Stage B execution: the firing plan's runner, the set
provider, and the chain runner.

Stage A emits a dependency-ordered firing plan; this module
is the execution side that consumes it. Three services:

- the plan runner: fires the plan's leaves in dependency
  order through an injected transport (the harvest seam's
  form — the endpoint lives at the call site, never in this
  package), materializing each leaf's document set once. A
  leaf already fired under an earlier step is reused, never
  re-fired: the shared legs the plan orders first are fired
  once and every dependent step reads the stored set. The
  10,000-hit cap executes here as the plan directs: a leaf
  whose count breaches the cap fires its priced cap-split
  (the plan's partition of the leaf) instead, each part
  itself under the cap; a breach with no split priced, or a
  split part still over the cap, refuses the plan at that
  step with the count named — a capped leaf is never
  silently truncated, and no later step runs on a partial
  plan.
- the set provider: assembles the `sets` mapping a ChainSpec
  declares, in hierarchy order (documents, then section,
  paragraph/table, sentence, phrase, word sets), from the
  hit cache's postings and spans, the plan runner's
  materialized sets, and the partition index. A set it
  cannot supply is a named miss with its level and reason —
  the chain does not evaluate on a partial mapping, and a
  miss is never a silent empty.
- the chain runner: evaluates the chain over the supplied
  sets (the chainspec evaluator, (spec, sets) and nothing
  else) and shapes the detection: the surviving spans are
  the evidence, grouped by document; a refusal is the
  evaluator's named algebra step.

The plan form consumed here is this module's contract:
ordered steps, each naming its leaf, its source, the
earlier steps it depends on, and its priced cap-split when
one is priced. Stage A's landed emission form reconciles
against it at the fan-in.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Level,
    SetKind,
    Span,
    StepRefusal,
    StepTrace,
    evaluate_chain,
)
from derivative_user.engine.families.partitions import PartitionIndex
from derivative_user.infra.stores.hitcache import HitCache

HIT_CAP = 10_000

_SOURCES = ("efts", "regex")


class PlanError(ValueError):
    """A firing plan violates the consumption contract."""


# -- The firing plan ----------------------------------------------


@dataclass(frozen=True, slots=True)
class CapSplit:
    """A leaf's priced cap-split: the partition dimension the
    plan splits the leaf on (filing year, form, ...) and the
    partition values fired separately in its place."""

    key: str
    parts: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.parts:
            raise PlanError("a cap-split names at least one partition value")


@dataclass(frozen=True, slots=True)
class FiringStep:
    """One ordered leaf fire: the leaf, its source, the
    earlier steps whose sets this step's composition reads,
    and its priced cap-split when one is priced."""

    name: str
    leaf_id: str
    expression: str
    source: str
    depends_on: tuple[str, ...] = ()
    split: CapSplit | None = None

    def __post_init__(self) -> None:
        if self.source not in _SOURCES:
            raise PlanError(
                f"step {self.name!r} names source {self.source!r}; "
                f"the store's sources are {_SOURCES}"
            )


@dataclass(frozen=True, slots=True)
class FiringPlan:
    """The dependency-ordered plan entire: steps in firing
    order, every dependency naming an earlier step, so the
    order the plan carries is the order execution honors."""

    steps: tuple[FiringStep, ...]
    snapshot_id: str

    def __post_init__(self) -> None:
        seen: set[str] = set()
        for step in self.steps:
            if step.name in seen:
                raise PlanError(f"plan names step {step.name!r} twice")
            for dependency in step.depends_on:
                if dependency not in seen:
                    raise PlanError(
                        f"step {step.name!r} depends on {dependency!r}, "
                        "which is not an earlier step; the plan is "
                        "dependency-ordered or it is not a plan"
                    )
            seen.add(step.name)


@dataclass(frozen=True, slots=True)
class FireOutcome:
    """One fire's return through the transport: the hit count
    the cap reads, and the document set the fire materializes."""

    hit_count: int
    documents: frozenset[str]


# The transport seam: (step, split part or None) -> outcome.
# The whole-leaf fire passes None; a cap-split part passes its
# partition value. Counts come back on every fire — counts
# first, sets after, in the program's probe discipline.
FireTransport = Callable[[FiringStep, str | None], FireOutcome]


@dataclass(frozen=True, slots=True)
class PlanStepTrace:
    name: str
    leaf_id: str
    hit_count: int
    splits_fired: tuple[str, ...] = ()
    reused: bool = False


@dataclass(frozen=True, slots=True)
class PlanRefusal:
    """The step the plan stopped at, and why: a cap breach
    with no split priced, a split part still over the cap, or
    a transport that returned no outcome."""

    step: str
    reason: str


@dataclass(frozen=True, slots=True)
class PlanExecution:
    materialized: dict[str, frozenset[str]]
    trace: tuple[PlanStepTrace, ...]
    refusal: PlanRefusal | None
    not_run: tuple[str, ...]


def execute_plan(plan: FiringPlan, fire: FireTransport) -> PlanExecution:
    """Fire the plan in its order. Each leaf fires once per
    (leaf, source); a later step naming the same leaf reads
    the stored set. A cap breach fires the step's priced
    split in place of the whole leaf; an unpriced or
    still-breaching breach refuses and halts the plan."""
    materialized: dict[str, frozenset[str]] = {}
    fired: dict[tuple[str, str], tuple[frozenset[str], int]] = {}
    trace: list[PlanStepTrace] = []
    names = [step.name for step in plan.steps]
    for position, step in enumerate(plan.steps):
        key = (step.leaf_id, step.source)
        if key in fired:
            documents, count = fired[key]
            materialized[step.name] = documents
            trace.append(
                PlanStepTrace(
                    name=step.name, leaf_id=step.leaf_id, hit_count=count, reused=True
                )
            )
            continue
        outcome = fire(step, None)
        if outcome.hit_count <= HIT_CAP:
            fired[key] = (outcome.documents, outcome.hit_count)
            materialized[step.name] = outcome.documents
            trace.append(
                PlanStepTrace(
                    name=step.name, leaf_id=step.leaf_id, hit_count=outcome.hit_count
                )
            )
            continue
        if step.split is None:
            return PlanExecution(
                materialized=materialized,
                trace=tuple(trace),
                refusal=PlanRefusal(
                    step=step.name,
                    reason=(
                        f"leaf {step.leaf_id!r} counted {outcome.hit_count} "
                        f"over the {HIT_CAP}-hit cap and the plan prices "
                        "no cap-split for it; the leaf is not truncated "
                        "and the plan does not proceed"
                    ),
                ),
                not_run=tuple(names[position + 1 :]),
            )
        documents: set[str] = set()
        count = 0
        for part in step.split.parts:
            part_outcome = fire(step, part)
            if part_outcome.hit_count > HIT_CAP:
                return PlanExecution(
                    materialized=materialized,
                    trace=tuple(trace),
                    refusal=PlanRefusal(
                        step=step.name,
                        reason=(
                            f"cap-split part {part!r} of leaf "
                            f"{step.leaf_id!r} counted "
                            f"{part_outcome.hit_count} over the "
                            f"{HIT_CAP}-hit cap; the split the plan "
                            "prices does not bring the leaf under the "
                            "cap, so the leaf does not fire"
                        ),
                    ),
                    not_run=tuple(names[position + 1 :]),
                )
            documents.update(part_outcome.documents)
            count += part_outcome.hit_count
        materialized[step.name] = frozenset(documents)
        fired[key] = (frozenset(documents), count)
        trace.append(
            PlanStepTrace(
                name=step.name,
                leaf_id=step.leaf_id,
                hit_count=count,
                splits_fired=step.split.parts,
            )
        )
    return PlanExecution(
        materialized=materialized, trace=tuple(trace), refusal=None, not_run=()
    )


# -- The set provider ----------------------------------------------

_LEVEL_ORDER = {
    Level.DOCUMENT: 0,
    Level.SECTION: 1,
    Level.PARAGRAPH_TABLE: 2,
    Level.SENTENCE: 3,
    Level.PHRASE: 4,
    Level.WORD: 5,
}


@dataclass(frozen=True, slots=True)
class SetMiss:
    """A declared set the provider cannot supply: its name,
    its level, and the reason — a miss is named, never an
    empty set passed off as a reading."""

    name: str
    level: Level
    reason: str


class StoreSetProvider:
    """Assembles a chain's sets from the store: the plan
    runner's materialized document sets by step name, leaf
    postings and spans from the hit cache under the run's
    snapshot, and partition sets from the partition index.
    Resolution follows the cache's provenance discipline: a
    leaf registered under both sources is a miss until a run
    states its source, and a span set over an EFTS leaf is a
    miss — EFTS postings carry no positions."""

    def __init__(
        self,
        cache: HitCache,
        *,
        snapshot_id: str,
        partitions: PartitionIndex | None = None,
        plan_sets: Mapping[str, frozenset[str]] | None = None,
    ) -> None:
        self._cache = cache
        self._snapshot_id = snapshot_id
        self._partitions = partitions
        self._plan_sets = dict(plan_sets or {})

    def materialize(
        self, spec: ChainSpec
    ) -> tuple[dict[str, frozenset], tuple[SetMiss, ...]]:
        sets: dict[str, frozenset] = {}
        misses: list[SetMiss] = []
        ordered = sorted(
            spec.slot_sets, key=lambda slot_set: _LEVEL_ORDER[slot_set.level]
        )
        for slot_set in ordered:
            value, miss = self._resolve(slot_set.name, slot_set.kind)
            if miss is not None:
                misses.append(
                    SetMiss(name=slot_set.name, level=slot_set.level, reason=miss)
                )
            else:
                assert value is not None
                sets[slot_set.name] = value
        return sets, tuple(misses)

    def _resolve(self, name: str, kind: SetKind) -> tuple[frozenset | None, str | None]:
        if name in self._plan_sets:
            if kind is not SetKind.DOCUMENTS:
                return None, (
                    "the plan materializes document sets; a span set "
                    "is read from postings' spans or partitions"
                )
            return self._plan_sets[name], None
        if name.startswith("partition:"):
            if self._partitions is None:
                return None, "no partition index stands behind this run"
            if kind is not SetKind.SPANS:
                return None, "a partition set holds spans"
            value = self._partitions.sets(name)
            if value is None:
                return None, "no indexed body carries this partition set"
            return value, None
        sources = self._cache.registered_sources(name, self._snapshot_id)
        if not sources:
            return None, (
                f"leaf {name!r} is not registered in the cache "
                f"under snapshot {self._snapshot_id!r}"
            )
        if len(sources) > 1:
            return None, (
                f"leaf {name!r} is registered under sources {sources}; "
                "the run states no source, and an unstated mix is "
                "refused, not resolved by preference"
            )
        source = sources[0]
        if kind is SetKind.DOCUMENTS:
            rows = self._cache.fetch_postings(name, source, self._snapshot_id)
            return frozenset(str(row["doc_id"]) for row in rows), None
        if source == "efts":
            return None, (
                "EFTS postings carry no positions; a span set over "
                "an EFTS leaf is refused, never degraded"
            )
        return frozenset(self._cache.fetch_spans(name, source, self._snapshot_id)), None


# -- The chain runner ----------------------------------------------


@dataclass(frozen=True, slots=True)
class StageBResult:
    """One chain's detection: the surviving spans grouped by
    document are the evidence; for a document-kind chain the
    document set itself is the result. `evaluated` is False
    when the provider's misses stopped the run before
    evaluation — the misses name what the store lacks."""

    target_state: str
    evaluated: bool
    value: frozenset
    documents: frozenset[str]
    evidence: tuple[tuple[str, tuple[Span, ...]], ...]
    trace: tuple[StepTrace, ...]
    refusal: StepRefusal | None
    misses: tuple[SetMiss, ...]


def run_chain(spec: ChainSpec, provider: StoreSetProvider) -> StageBResult:
    sets, misses = provider.materialize(spec)
    if misses:
        return StageBResult(
            target_state=spec.target_state.value,
            evaluated=False,
            value=frozenset(),
            documents=frozenset(),
            evidence=(),
            trace=(),
            refusal=None,
            misses=misses,
        )
    result = evaluate_chain(spec, sets)
    if spec.result_kind is SetKind.DOCUMENTS:
        documents = frozenset(result.value)
        evidence: tuple[tuple[str, tuple[Span, ...]], ...] = ()
    else:
        by_doc: dict[str, list[Span]] = {}
        for span in result.value:
            by_doc.setdefault(span[0], []).append(span)
        documents = frozenset(by_doc)
        evidence = tuple(
            (doc_id, tuple(sorted(spans))) for doc_id, spans in sorted(by_doc.items())
        )
    return StageBResult(
        target_state=spec.target_state.value,
        evaluated=True,
        value=result.value,
        documents=documents,
        evidence=evidence,
        trace=result.trace,
        refusal=result.refusal,
        misses=(),
    )
