"""Stage B contracts: the chain as set algebra.

The compiler never parses text, and chain evaluation never
fetches or parses a body. A ChainSpec is an algebra expression
over named slot sets — sets of spans or of documents, read from
the store's postings and span sets, which are harvested and
ingested before any chain runs. The operators are the algebra's
whole repertoire:

- intersection, union, difference over like-kind sets
  (negation and polarity enter as a fence set subtracted within
  a window: Difference(x, NearJoin(x, fence, w)) removes the
  occurrences of x that stand within w of a fence occurrence);
- NearJoin, the hitcache's two-pointer positional merge over
  span sets (gap in token offsets <= width, overlaps gap 0),
  projecting the left operand's spans that satisfy proximity;
- OrderedJoin, the NEARCHAIN form: occurrences of 2+ operands in
  written order, non-overlapping, each hop within its own
  width, projecting the joined span;
- Within, positional containment: the inner spans that fall
  inside an outer span of the same document;
- CountDistinct, the F2 amendment's distinct count (inventory
  section 10): satisfaction counted over DISTINCT probe
  operands — two hits on the same operand count once, so a
  same-anchor double-count never satisfies a >=2-distinct-
  anchor combination. Over document sets it projects the
  documents standing in >= threshold of the operand sets (the
  verdict tier); over span sets it projects the satisfying
  operands' spans inside the units — documents, or scope spans
  when a scope is given — that meet the threshold.

Scoping down the hierarchy (document -> section ->
paragraph/table -> sentence -> phrase -> word) is composition,
not a procedure: section, paragraph/table, and sentence
partitions are ingest-time span sets in the store — computed
once when a body enters the store — and a chain consumes them
as ordinary sets (Within(slot, section_set) restricts a slot to
a section). Nothing in this module names a text, a body, or a
fetch.

Every ChainSpec names its target state: the register states and
the priced semantics beneath them (the plan's Rulings read them
from the records). A refusal is an empty result at a named
algebra step: evaluation returns a trace of step sizes, and the
first required step (or the root) that empties is the refusal,
naming the step and the slot sets under it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

# A span posting: (doc_id, start, end) in token offsets — the
# hitcache's span shape.
Span = tuple[str, int, int]


class Level(StrEnum):
    """The granularity a set is taken at. DOCUMENT sets hold doc
    ids; the rest hold spans of that partition granularity,
    computed at ingest time."""

    DOCUMENT = "document"
    SECTION = "section"
    PARAGRAPH_TABLE = "paragraph_table"
    SENTENCE = "sentence"
    PHRASE = "phrase"
    WORD = "word"


class SetKind(StrEnum):
    DOCUMENTS = "documents"
    SPANS = "spans"


class TargetState(StrEnum):
    """The register's states and the priced semantics beneath
    them, as the records name them. Rule citations ride the
    member names: R-B5 programme-without-use, R-B6 dedesignation
    as an event read (never the not-designated form), R-B8
    permission, R-B9 NPNS, R-B11 stance, R-B2/R-B7 issuer-side
    and bifurcated forms, R-D2 AOCI live vs residue, R-D3
    policy/mechanics false-friend, R-D4 potential-only."""

    ACTIVE_YE = "active_ye"
    INACTIVE = "inactive"
    EXITED_YE = "exited_ye"
    DEDESIGNATED = "dedesignated"
    INITIATION = "initiation"
    HOLDING = "holding"
    INCREASE = "increase"
    DECREASE = "decrease"
    TERMINATION_CLOSURE = "termination_closure"
    TERMINATION_COMPLETION = "termination_completion"
    TERMINATION_CAUSATION = "termination_causation"
    TERMINATION_S3 = "termination_s3"
    NONE_AT_ANCHOR = "none_at_anchor"
    DEDESIGNATION_EVENT_PRIOR = "dedesignation_event_prior"
    DEDESIGNATION_EVENT_IN_YEAR = "dedesignation_event_in_year"
    NONUSE_ABSENCE = "nonuse_absence"
    NONUSE_DID_NOT_HOLD = "nonuse_did_not_hold"
    NONUSE_DENIAL = "nonuse_denial"
    NONUSE_PERMISSION = "nonuse_permission"
    NONUSE_PROGRAMME = "nonuse_programme"
    NONUSE_POTENTIAL_ONLY = "nonuse_potential_only"
    NONUSE_POLICY_MECHANICS = "nonuse_policy_mechanics"
    NOT_DESIGNATED = "not_designated"
    AOCI_LIVE = "aoci_live"
    AOCI_RESIDUE = "aoci_residue"
    ISSUER_SIDE = "issuer_side"
    EMBEDDED_BIFURCATED = "embedded_bifurcated"
    FUTURES_STANCE = "futures_stance"
    NPNS_ELECTION = "npns_election"
    MENTION_ONLY = "mention_only"


class ChainError(ValueError):
    """A chain form violates the algebra contracts."""


@dataclass(frozen=True, slots=True)
class SlotSet:
    """One named set the store supplies: its name, its kind, and
    the granularity it is taken at. A partition set (a section,
    paragraph/table, or sentence partition) is a SlotSet like
    any other — ingest computed it; the chain only names it."""

    name: str
    kind: SetKind
    level: Level

    def __post_init__(self) -> None:
        if self.kind is SetKind.DOCUMENTS and self.level is not Level.DOCUMENT:
            raise ChainError(
                f"slot set {self.name!r} holds documents but names "
                f"level {self.level.value!r}"
            )
        if self.kind is SetKind.SPANS and self.level is Level.DOCUMENT:
            raise ChainError(
                f"slot set {self.name!r} holds spans but names "
                "the document level; a span set is taken at a "
                "partition granularity"
            )


# -- The algebra expression --------------------------------------


@dataclass(frozen=True, slots=True)
class SlotRef:
    name: str


@dataclass(frozen=True, slots=True)
class Intersect:
    left: ChainExpr
    right: ChainExpr


@dataclass(frozen=True, slots=True)
class Union:
    left: ChainExpr
    right: ChainExpr


@dataclass(frozen=True, slots=True)
class Difference:
    """Left minus right. Polarity/negation fences are expressed
    here: Difference(x, NearJoin(x, fence, w))."""

    left: ChainExpr
    right: ChainExpr


@dataclass(frozen=True, slots=True)
class NearJoin:
    """The left operand's spans standing within `width` of a
    right-operand span in the same document (token-offset gap,
    the hitcache merge semantics)."""

    left: ChainExpr
    right: ChainExpr
    width: int


@dataclass(frozen=True, slots=True)
class OrderedJoin:
    """Occurrences of the operands in written order,
    non-overlapping, each hop within its own width; projects
    the joined span (first start to last end) per occurrence
    chain."""

    operands: tuple[ChainExpr, ...]
    widths: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Within:
    """The inner spans contained in an outer span of the same
    document — how a slot is scoped to a partition set."""

    inner: ChainExpr
    outer: ChainExpr


@dataclass(frozen=True, slots=True)
class CountDistinct:
    """The distinct-probe count: >= `threshold` distinct
    operands satisfied, each operand counting once — two hits
    on the same operand never satisfy a >=2-distinct-anchor
    combination, and a structurally repeated operand is one
    probe stated twice, refused at validation. Operands are
    like-kind probe sets. Over document sets the count
    accumulates per document and projects the qualifying
    documents (the verdict tier; a document count has no
    scope — its units are the documents themselves). Over span
    sets the count reads satisfaction per unit — a document,
    or one scope span when `scope` is given — and projects the
    satisfying operands' spans inside the qualifying units.
    The threshold is 2+ by the form's office (1 is a union),
    never above the operand count."""

    operands: tuple[ChainExpr, ...]
    threshold: int
    scope: ChainExpr | None = None


@dataclass(frozen=True, slots=True)
class NamedStep:
    """Annotates a subexpression as a named algebra step. A
    required step that evaluates empty is the chain's refusal,
    naming the step and the slot sets under it."""

    name: str
    expr: ChainExpr
    require: bool = False


ChainExpr = (
    SlotRef
    | Intersect
    | Union
    | Difference
    | NearJoin
    | OrderedJoin
    | Within
    | CountDistinct
    | NamedStep
)


def _refs(expr: ChainExpr) -> list[str]:
    found: list[str] = []

    def walk(node: ChainExpr) -> None:
        if isinstance(node, SlotRef):
            if node.name not in found:
                found.append(node.name)
        elif isinstance(node, NamedStep):
            walk(node.expr)
        elif isinstance(node, OrderedJoin):
            for operand in node.operands:
                walk(operand)
        elif isinstance(node, CountDistinct):
            for operand in node.operands:
                walk(operand)
            if node.scope is not None:
                walk(node.scope)
        elif isinstance(node, Within):
            walk(node.inner)
            walk(node.outer)
        elif isinstance(node, (Intersect, Union, Difference, NearJoin)):
            walk(node.left)
            walk(node.right)
        else:
            raise ChainError(f"unknown chain node: {node!r}")

    walk(expr)
    return found


def _kind_of(expr: ChainExpr, declared: Mapping[str, SlotSet]) -> SetKind:
    if isinstance(expr, SlotRef):
        return declared[expr.name].kind
    if isinstance(expr, NamedStep):
        return _kind_of(expr.expr, declared)
    if isinstance(expr, CountDistinct):
        if len(expr.operands) < 2:
            raise ChainError("a distinct count carries 2+ operands")
        if not 2 <= expr.threshold <= len(expr.operands):
            raise ChainError(
                "a distinct count's threshold is >= 2 (the form's "
                "office is the distinct tier; 1 is a union) and "
                "never above its operand count"
            )
        if len(set(expr.operands)) != len(expr.operands):
            raise ChainError(
                "a distinct count's operands are distinct probes: "
                "the same operand twice is one probe, and counting "
                "it twice is the same-anchor double-count"
            )
        kinds = {_kind_of(operand, declared) for operand in expr.operands}
        if len(kinds) != 1:
            raise ChainError(
                "a distinct count composes like-kind probe sets; "
                "document sets and span sets do not accumulate "
                "into one count"
            )
        kind = kinds.pop()
        if kind is SetKind.DOCUMENTS:
            if expr.scope is not None:
                raise ChainError(
                    "a distinct count over document sets has no "
                    "scope; its units are the documents themselves"
                )
            return SetKind.DOCUMENTS
        if (
            expr.scope is not None
            and _kind_of(expr.scope, declared) is not SetKind.SPANS
        ):
            raise ChainError("a distinct count's scope is a span set")
        return SetKind.SPANS
    if isinstance(expr, (NearJoin, OrderedJoin, Within)):
        if isinstance(expr, OrderedJoin):
            operands = expr.operands
        elif isinstance(expr, Within):
            operands = (expr.inner, expr.outer)
        else:
            operands = (expr.left, expr.right)
        for operand in operands:
            if _kind_of(operand, declared) is not SetKind.SPANS:
                raise ChainError(
                    "a positional join composes span sets only; a "
                    "document set has no positions to join"
                )
        if isinstance(expr, OrderedJoin):
            if len(expr.operands) < 2:
                raise ChainError("an ordered join carries 2+ operands")
            if len(expr.widths) != len(expr.operands) - 1:
                raise ChainError("an ordered join carries one width per hop")
            if any(width < 0 for width in expr.widths):
                raise ChainError("a positional join width is non-negative")
        if isinstance(expr, NearJoin) and expr.width < 0:
            raise ChainError("a positional join width is non-negative")
        return SetKind.SPANS
    if isinstance(expr, (Intersect, Union, Difference)):
        left = _kind_of(expr.left, declared)
        right = _kind_of(expr.right, declared)
        if left is not right:
            raise ChainError(
                "set algebra composes like-kind sets; an "
                f"{type(expr).__name__} over {left.value} and "
                f"{right.value} does not compose"
            )
        return left
    raise ChainError(f"unknown chain node: {expr!r}")


@dataclass(frozen=True, slots=True)
class ChainSpec:
    """One target state's detector: an algebra expression over
    the declared slot sets. Every referenced set is declared,
    every declared set is referenced, and the expression's kind
    is the chain's result kind."""

    target_state: TargetState
    root: ChainExpr
    slot_sets: tuple[SlotSet, ...]

    def __post_init__(self) -> None:
        declared = {slot_set.name: slot_set for slot_set in self.slot_sets}
        if len(declared) != len(self.slot_sets):
            raise ChainError("a chain declares each slot set once")
        referenced = _refs(self.root)
        for name in referenced:
            if name not in declared:
                raise ChainError(
                    f"chain for {self.target_state.value} references "
                    f"undeclared slot set {name!r}; the store "
                    "supplies only declared sets"
                )
        for name in declared:
            if name not in referenced:
                raise ChainError(
                    f"chain for {self.target_state.value} declares "
                    f"slot set {name!r} its expression never uses"
                )
        _kind_of(self.root, declared)

    @property
    def result_kind(self) -> SetKind:
        declared = {slot_set.name: slot_set for slot_set in self.slot_sets}
        return _kind_of(self.root, declared)


# -- Evaluation: pure set composition over supplied sets ---------


@dataclass(frozen=True, slots=True)
class StepTrace:
    step: str
    op: str
    size: int


@dataclass(frozen=True, slots=True)
class StepRefusal:
    """An empty result at a named algebra step: the step's name
    and the slot sets under it."""

    step: str
    slot_sets: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ChainResult:
    value: frozenset
    trace: tuple[StepTrace, ...]
    refusal: StepRefusal | None


def _gap(a: Span, b: Span) -> int:
    return max(0, max(a[1], b[1]) - min(a[2], b[2]))


def _near_join(left: frozenset, right: frozenset, width: int) -> frozenset:
    right_by_doc: dict[str, list[Span]] = {}
    for span in right:
        right_by_doc.setdefault(span[0], []).append(span)
    out = set()
    for span in left:
        for other in right_by_doc.get(span[0], ()):
            if _gap(span, other) <= width:
                out.add(span)
                break
    return frozenset(out)


def _ordered_join(operands: list[frozenset], widths: tuple[int, ...]) -> frozenset:
    # Group every operand's spans per document, then walk chains.
    grouped: dict[str, list[list[Span]]] = {}
    for index, spans in enumerate(operands):
        for span in spans:
            doc_lists = grouped.setdefault(span[0], [[] for _ in operands])
            doc_lists[index].append(span)
    out: set[Span] = set()
    for doc_id, doc_lists in grouped.items():
        chains: list[Span] = sorted(doc_lists[0])
        for hop, width in enumerate(widths):
            next_chains: list[Span] = []
            for chain in chains:
                for span in sorted(doc_lists[hop + 1]):
                    if span[1] >= chain[2] and span[1] - chain[2] <= width:
                        next_chains.append((doc_id, chain[1], span[2]))
            chains = next_chains
            if not chains:
                break
        out.update(chains)
    return frozenset(out)


def _count_distinct_documents(
    operand_sets: list[frozenset], threshold: int
) -> frozenset:
    counts: dict[str, int] = {}
    for docs in operand_sets:
        for doc in docs:
            counts[doc] = counts.get(doc, 0) + 1
    return frozenset(doc for doc, hits in counts.items() if hits >= threshold)


def _count_distinct_spans(
    operand_sets: list[frozenset], threshold: int, scope: frozenset | None
) -> frozenset:
    if scope is None:
        satisfied: dict[str, set[int]] = {}
        for index, spans in enumerate(operand_sets):
            for span in spans:
                satisfied.setdefault(span[0], set()).add(index)
        qualifying = {
            doc_id for doc_id, indexes in satisfied.items() if len(indexes) >= threshold
        }
        return frozenset(
            span for spans in operand_sets for span in spans if span[0] in qualifying
        )
    by_doc: dict[str, list[list[Span]]] = {}
    for index, spans in enumerate(operand_sets):
        for span in spans:
            doc_lists = by_doc.setdefault(span[0], [[] for _ in operand_sets])
            doc_lists[index].append(span)
    out: set[Span] = set()
    for unit in scope:
        doc_lists = by_doc.get(unit[0])
        if doc_lists is None:
            continue
        members: list[Span] = []
        distinct = 0
        for spans in doc_lists:
            inside = [
                span for span in spans if span[1] >= unit[1] and span[2] <= unit[2]
            ]
            if inside:
                distinct += 1
                members.extend(inside)
        if distinct >= threshold:
            out.update(members)
    return frozenset(out)


def _within(inner: frozenset, outer: frozenset) -> frozenset:
    outer_by_doc: dict[str, list[Span]] = {}
    for span in outer:
        outer_by_doc.setdefault(span[0], []).append(span)
    return frozenset(
        span
        for span in inner
        if any(
            span[1] >= outer_span[1] and span[2] <= outer_span[2]
            for outer_span in outer_by_doc.get(span[0], ())
        )
    )


def evaluate_chain(spec: ChainSpec, sets: Mapping[str, frozenset]) -> ChainResult:
    """Evaluate a chain over the supplied sets — the only input
    besides the spec. No text is read, fetched, or parsed: a
    name in `sets` the spec does not declare, or a declared set
    missing from `sets`, is a ChainError; a set whose members do
    not match its declared kind is a ChainError.
    """
    declared = {slot_set.name: slot_set for slot_set in spec.slot_sets}
    for name in sets:
        if name not in declared:
            raise ChainError(f"supplied set {name!r} is not declared by the chain")
    for name, slot_set in declared.items():
        if name not in sets:
            raise ChainError(f"declared slot set {name!r} was not supplied")
        for member in sets[name]:
            if slot_set.kind is SetKind.DOCUMENTS and not isinstance(member, str):
                raise ChainError(f"slot set {name!r} holds documents, got {member!r}")
            if slot_set.kind is SetKind.SPANS and not (
                isinstance(member, tuple) and len(member) == 3
            ):
                raise ChainError(f"slot set {name!r} holds spans, got {member!r}")

    trace: list[StepTrace] = []
    refusal: list[StepRefusal] = []

    def record(
        step: str, op: str, value: frozenset, expr: ChainExpr, required: bool
    ) -> frozenset:
        trace.append(StepTrace(step=step, op=op, size=len(value)))
        if required and not value and not refusal:
            refusal.append(StepRefusal(step=step, slot_sets=tuple(_refs(expr))))
        return value

    def run(expr: ChainExpr, path: str) -> frozenset:
        if isinstance(expr, SlotRef):
            return record(path, "slot", frozenset(sets[expr.name]), expr, False)
        if isinstance(expr, NamedStep):
            value = run(expr.expr, f"{path}/{expr.name}")
            if expr.require and not value and not refusal:
                refusal.append(
                    StepRefusal(step=expr.name, slot_sets=tuple(_refs(expr.expr)))
                )
            return value
        if isinstance(expr, Intersect):
            value = run(expr.left, f"{path}.left") & run(expr.right, f"{path}.right")
            return record(path, "intersect", value, expr, False)
        if isinstance(expr, Union):
            value = run(expr.left, f"{path}.left") | run(expr.right, f"{path}.right")
            return record(path, "union", value, expr, False)
        if isinstance(expr, Difference):
            value = run(expr.left, f"{path}.left") - run(expr.right, f"{path}.right")
            return record(path, "difference", value, expr, False)
        if isinstance(expr, NearJoin):
            value = _near_join(
                run(expr.left, f"{path}.left"),
                run(expr.right, f"{path}.right"),
                expr.width,
            )
            return record(path, "near_join", value, expr, False)
        if isinstance(expr, OrderedJoin):
            value = _ordered_join(
                [
                    run(operand, f"{path}.{i}")
                    for i, operand in enumerate(expr.operands)
                ],
                expr.widths,
            )
            return record(path, "ordered_join", value, expr, False)
        if isinstance(expr, Within):
            value = _within(
                run(expr.inner, f"{path}.inner"), run(expr.outer, f"{path}.outer")
            )
            return record(path, "within", value, expr, False)
        if isinstance(expr, CountDistinct):
            operand_values = [
                run(operand, f"{path}.{i}") for i, operand in enumerate(expr.operands)
            ]
            if expr.scope is not None:
                value = _count_distinct_spans(
                    operand_values,
                    expr.threshold,
                    run(expr.scope, f"{path}.scope"),
                )
            elif any(
                isinstance(element, tuple)
                for values in operand_values
                for element in values
            ):
                value = _count_distinct_spans(operand_values, expr.threshold, None)
            else:
                value = _count_distinct_documents(operand_values, expr.threshold)
            return record(path, "count_distinct", value, expr, False)
        raise ChainError(f"unknown chain node: {expr!r}")

    value = run(spec.root, "root")
    if not value and not refusal:
        refusal.append(StepRefusal(step="root", slot_sets=tuple(_refs(spec.root))))
    return ChainResult(
        value=value,
        trace=tuple(trace),
        refusal=refusal[0] if refusal else None,
    )
