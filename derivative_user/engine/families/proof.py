"""Step 5's campaign library: the three oracle legs over the
stores the call site supplies.

Leg 1 reads a fresh counts fire (the standing harvest form's
output, produced by the campaign job on the venue — no EFTS fire
happens in this package) and runs the adapted plan through
stage-b's execute_plan against it: the whole-leg counts exercise
the plan's cap mechanics against the adapter's derived splits,
and every emitted leaf's counts compare against the register's
expectations in the counts master.

Legs 2 and 3 share one evaluation form: bodies ingest into a
hit cache as regex leaves (the slot vocabulary of proofchains
plus every compiled leaf's leg slots) with their partition sets,
in bounded batches; the span chains run through stage-b's
run_chain over each batch's store, and the document tier
evaluates the compiled compositions over leg document sets —
the document arm of the same algebra. Leg 2's bodies are the
held register bodies with the adjudicated register as truth;
leg 3's are the generator's renders with their state records as
truth. The faces never mix.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime

from derivative_user.engine.families import proofchains
from derivative_user.engine.families.bodyread import html_to_text
from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Level,
    SetKind,
    SlotSet,
    TargetState,
)
from derivative_user.engine.families.harvest import ingest_regex_leaf
from derivative_user.engine.families.partitions import PartitionError, PartitionIndex
from derivative_user.engine.families.proofplan import AdaptedPlan
from derivative_user.engine.families.stageb import (
    FireOutcome,
    StageBResult,
    StoreSetProvider,
    execute_plan,
    run_chain,
)
from derivative_user.infra.stores.hitcache import HitCache

SNAPSHOT_ID = "stage-proof"


def era_of(fiscal_year: int) -> str:
    if fiscal_year <= 2000:
        return "pre2001"
    if fiscal_year <= 2008:
        return "fas133"
    if fiscal_year <= 2012:
        return "fas161"
    return "offsetting_asu"


# -- Shared ingest ----------------------------------------------------


def all_slot_patterns(compiled: dict) -> dict[str, str]:
    """Every regex leaf the campaign ingests: the chain slot
    vocabulary plus every compiled leaf's leg slots."""
    patterns: dict[str, str] = dict(proofchains.SLOT_PATTERNS)
    for leaf in compiled["leaves"]:
        patterns.update(proofchains.leaf_slot_patterns(leaf))
    for named in compiled["sets"]:
        for leg in named["legs"]:
            pattern = proofchains.leg_pattern(leg)
            if pattern is not None:
                patterns.setdefault(proofchains.leg_slot_name(leg), pattern)
            elif leg.startswith("near(") and leg.endswith(")"):
                left, right, _w = leg[len("near(") : -1].rsplit(",", 2)
                patterns.setdefault(
                    proofchains.token_slot_name(left),
                    proofchains.token_pattern(left),
                )
                patterns.setdefault(
                    proofchains.token_slot_name(right),
                    proofchains.token_pattern(right),
                )
    return patterns


@dataclass
class BatchStore:
    """One batch's store: its hit cache and partition index."""

    cache: HitCache
    partitions: PartitionIndex
    doc_ids: tuple[str, ...]
    refused_bodies: tuple[tuple[str, str], ...] = ()

    def provider(self) -> StoreSetProvider:
        return StoreSetProvider(
            self.cache, snapshot_id=SNAPSHOT_ID, partitions=self.partitions
        )

    def close(self) -> None:
        self.cache.close()


def build_batch(
    bodies: list[tuple[str, str]],
    patterns: dict[str, str],
    *,
    cache_path: str = ":memory:",
) -> BatchStore:
    """Ingest a batch of (doc_id, raw body) pairs: every slot
    leaf over each body's canonical text, and the body's
    partition sets. A body the partitioner refuses is named in
    refused_bodies and carries no partition sets (its chains
    read misses for partition sets, never a silent empty)."""
    cache = HitCache(cache_path)
    index = PartitionIndex()
    stamp = datetime.now(UTC)
    refused: list[tuple[str, str]] = []
    ingested: list[str] = []
    for doc_id, raw in bodies:
        text = html_to_text(raw, collapse=True)
        for name, pattern in patterns.items():
            ingest_regex_leaf(
                cache,
                name,
                pattern,
                [(doc_id, text)],
                snapshot_id=SNAPSHOT_ID,
                harvested_at=stamp,
            )
        try:
            index.add(doc_id, raw)
        except PartitionError as error:
            refused.append((doc_id, str(error)))
        ingested.append(doc_id)
    return BatchStore(
        cache=cache,
        partitions=index,
        doc_ids=tuple(ingested),
        refused_bodies=tuple(refused),
    )


def run_span_chains(
    store: BatchStore, chains: tuple[tuple[str, ChainSpec], ...]
) -> dict[str, StageBResult]:
    """Each named chain over the batch's store through stage-b's
    runner, keyed by detector name."""
    provider = store.provider()
    return {name: run_chain(spec, provider) for name, spec in chains}


# -- Document tier ----------------------------------------------------


def leg_doc_sets(store: BatchStore, compiled: dict) -> dict[str, frozenset[str]]:
    """Each distinct leg's document set over the batch: phrase,
    token and or legs read their slot's postings; a NEAR leg
    evaluates its join over the token slots' spans. A form leg
    has no document set (None by omission)."""
    out: dict[str, frozenset[str]] = {}
    legs: set[str] = set()
    for leaf in compiled["leaves"]:
        legs.update(leaf["legs"])
    for named in compiled["sets"]:
        legs.update(named["legs"])
    for comp in compiled["compositions"]:
        for member in comp["members"]:
            if member.startswith(("phrase(", "token(", "near(", "or(", "nearjoin(")):
                legs.add(member)
    for leg in sorted(legs):
        pattern = proofchains.leg_pattern(leg)
        if pattern is not None:
            name = proofchains.leg_slot_name(leg)
            rows = store.cache.fetch_postings(name, "regex", SNAPSHOT_ID)
            out[leg] = frozenset(str(row["doc_id"]) for row in rows)
            continue
        near_form = None
        if leg.startswith("near(") and leg.endswith(")"):
            near_form = leg[len("near(") : -1]
        elif leg.startswith("nearjoin(") and leg.endswith(")"):
            near_form = leg[len("nearjoin(") : -1]
        if near_form is not None:
            left, right, width = near_form.rsplit(",", 2)
            slot_names = {
                proofchains.token_slot_name(left),
                proofchains.token_slot_name(right),
            }
            spec = ChainSpec(
                target_state=TargetState.MENTION_ONLY,
                root=proofchains.NearJoin(
                    proofchains.SlotRef(proofchains.token_slot_name(left)),
                    proofchains.SlotRef(proofchains.token_slot_name(right)),
                    int(width),
                ),
                slot_sets=tuple(
                    SlotSet(name=name, kind=SetKind.SPANS, level=Level.WORD)
                    for name in sorted(slot_names)
                ),
            )
            out[leg] = run_chain(spec, store.provider()).documents
    return out


def leaf_doc_sets(
    compiled: dict, leg_docs: dict[str, frozenset[str]], universe: frozenset[str]
) -> dict[str, frozenset[str] | None]:
    """A leaf's document set: its legs intersect, its or-series
    unions. None when a leg has no document set (a form leg)."""
    out: dict[str, frozenset[str] | None] = {}
    for leaf in compiled["leaves"]:
        docs: frozenset[str] | None = universe
        for leg in leaf["legs"]:
            leg_set = leg_docs.get(leg)
            if leg_set is None:
                docs = None
                break
            docs = docs & leg_set
        if docs is not None and leaf["or_series"]:
            union: frozenset[str] = frozenset()
            for term in leaf["or_series"]:
                term_set = leg_docs.get(f"or({term.lower()})")
                if term_set is None:
                    docs = None
                    break
                union = union | term_set
            if docs is not None:
                docs = docs & union
        out[leaf["key"]] = docs
    return out


def set_doc_sets(
    compiled: dict, leg_docs: dict[str, frozenset[str]], universe: frozenset[str]
) -> dict[str, frozenset[str] | None]:
    out: dict[str, frozenset[str] | None] = {}
    for named in compiled["sets"]:
        docs: frozenset[str] | None = universe
        for leg in named["legs"]:
            leg_set = leg_docs.get(leg)
            if leg_set is None:
                docs = None
                break
            docs = docs & leg_set
        out[named["name"]] = docs
    return out


@dataclass
class CompositionEvaluator:
    """The compiled compositions over document sets: and / or /
    count-distinct members resolve recursively (leaf keys, named
    sets, leg strings, composition names); any other kind is not
    a document verdict and evaluates to None, named."""

    compiled: dict
    leaf_docs: dict[str, frozenset[str] | None]
    set_docs: dict[str, frozenset[str] | None]
    leg_docs: dict[str, frozenset[str]]
    _memo: dict[str, frozenset[str] | None] = field(default_factory=dict)

    def evaluate(self, name: str) -> frozenset[str] | None:
        if name in self._memo:
            return self._memo[name]
        comp = next(
            (c for c in self.compiled["compositions"] if c["name"] == name), None
        )
        if comp is None:
            return None
        self._memo[name] = None  # cycle guard; compositions are acyclic
        result = self._evaluate_comp(comp)
        self._memo[name] = result
        return result

    def _member(self, member: str) -> frozenset[str] | None:
        if member in self.leaf_docs:
            return self.leaf_docs[member]
        if member in self.set_docs:
            return self.set_docs[member]
        if member in self.leg_docs:
            return self.leg_docs[member]
        return self.evaluate(member)

    def _evaluate_comp(self, comp: dict) -> frozenset[str] | None:
        kind = comp["kind"]
        if kind not in ("and", "or", "count-distinct", "pair-form"):
            return None
        member_sets: list[frozenset[str]] = []
        for member in comp["members"]:
            member_set = self._member(member)
            if member_set is None:
                return None
            member_sets.append(member_set)
        if kind == "pair-form":
            # The equivalence pair of record: the phrase and its
            # bare-pair NearJoin are two carriers of one form;
            # the document set is their union.
            out = frozenset()
            for member_set in member_sets:
                out = out | member_set
            return out
        if kind == "and":
            out = member_sets[0]
            for member_set in member_sets[1:]:
                out = out & member_set
            return out
        if kind == "or":
            out = frozenset()
            for member_set in member_sets:
                out = out | member_set
            return out
        threshold = comp.get("threshold") or 2
        counts: dict[str, int] = {}
        for member_set in member_sets:
            for doc in member_set:
                counts[doc] = counts.get(doc, 0) + 1
        return frozenset(doc for doc, n in counts.items() if n >= threshold)


# -- Leg 1 --------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Leg1Result:
    executed_steps: int
    refusal: str | None
    not_run: tuple[str, ...]
    split_fires: tuple[str, ...]
    leaf_comparison: tuple[dict, ...]
    zero_families: tuple[str, ...]


def leg1_counts_transport(fresh_counts: dict, split_log: list[str] | None = None):
    """The execute_plan transport over a fresh counts fire: the
    whole-leg count on part=None, the (form, year) cell count on
    a split part. Counts only — leg 1's product is counts, and
    the transport materializes no documents."""

    def fire(step, part):
        if part is not None and split_log is not None:
            split_log.append(step.name)
        row = fresh_counts.get(step.leaf_id)
        if row is None:
            return FireOutcome(hit_count=0, documents=frozenset())
        if part is None:
            total = sum(
                cell["total"]
                for form, years in row.items()
                if form != "splits"
                for cell in years.values()
            )
            return FireOutcome(hit_count=total, documents=frozenset())
        form, year = part.split("|")
        cell = row.get(form, {}).get(year)
        return FireOutcome(
            hit_count=cell["total"] if cell else 0, documents=frozenset()
        )

    return fire


def leaf_query_text(leaf: dict) -> str | None:
    """A compiled leaf's EFTS query text in the standing harvest
    form: legs AND-joined (phrases quoted), an or-series as its
    parenthesized group. None when the leaf carries a form leg."""
    from derivative_user.engine.families.proofplan import leg_query_text as leg_text

    parts: list[str] = []
    for leg in leaf["legs"]:
        if leg.startswith("form("):
            return None
        parts.append(leg_text(leg))
    if leaf["or_series"]:
        parts.append("(" + " OR ".join(leaf["or_series"]) + ")")
    return " AND ".join(parts)


def master_leaf_total(master: dict, leaf_id: str) -> int | None:
    row = master.get(leaf_id)
    if row is None:
        return None
    return sum(
        cell["total"]
        for form, years in row.items()
        if form != "splits"
        for cell in years.values()
    )


def run_leg1(
    adapted: AdaptedPlan,
    compiled: dict,
    fresh_counts: dict,
    fresh_leaf_counts: dict,
    master: dict,
) -> Leg1Result:
    """Execute the adapted plan over the fresh leg counts and
    compare every emitted leaf's fresh count against the counts
    master's standing total for the identical query text. The
    comparison is the mechanism reading — zero against nonzero
    is the disagreement; magnitude drift is reported, not
    verdicted."""
    split_log: list[str] = []
    execution = execute_plan(
        adapted.plan, leg1_counts_transport(fresh_counts, split_log)
    )
    comparison: list[dict] = []
    zero_families: list[str] = []
    for leaf in compiled["leaves"]:
        source = leaf["source"]
        expected = master_leaf_total(master, source)
        fresh = fresh_leaf_counts.get(source)
        if fresh is None:
            continue
        fresh_total = sum(
            cell["total"]
            for form, years in fresh.items()
            if form != "splits"
            for cell in years.values()
        )
        entry = {
            "leaf": source,
            "class": leaf["class"],
            "expected_total": expected,
            "fresh_total": fresh_total,
        }
        if expected is not None and (expected == 0) != (fresh_total == 0):
            entry["disagreement"] = "zero-vs-nonzero"
            zero_families.append(source)
        comparison.append(entry)
    return Leg1Result(
        executed_steps=len(execution.trace),
        refusal=execution.refusal.reason if execution.refusal else None,
        not_run=execution.not_run,
        split_fires=tuple(sorted(set(split_log))),
        leaf_comparison=tuple(comparison),
        zero_families=tuple(zero_families),
    )


# -- Precision / recall --------------------------------------------------


def precision_recall(
    fires: dict[str, set[str]], truth: dict[str, str], target: str
) -> dict:
    """fires: detector name -> doc ids credited. truth: doc id ->
    register state for the cell's class. Per detector: precision
    over credited docs with adjudicated truth, recall over the
    target-state population."""
    out: dict = {}
    population = {doc for doc, state in truth.items() if state == target}
    for name, docs in fires.items():
        credited = {doc for doc in docs if doc in truth}
        tp = len(credited & population)
        fp = len(credited - population)
        fn = len(population - credited)
        out[name] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": (tp / (tp + fp)) if (tp + fp) else None,
            "recall": (tp / (tp + fn)) if (tp + fn) else None,
        }
    return out
