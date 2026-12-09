"""Stage B execution tests: the firing plan's runner (order,
reuse, the 10,000-hit cap and its priced splits), the set
provider over the hit cache and the partition index, and the
chain runner's detection shape.
"""

from __future__ import annotations

import unittest
from datetime import UTC, datetime

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Intersect,
    Level,
    NearJoin,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    Within,
)
from derivative_user.engine.families.harvest import ingest_efts_shard, ingest_regex_leaf
from derivative_user.engine.families.partitions import PartitionIndex
from derivative_user.engine.families.stageb import (
    HIT_CAP,
    CapSplit,
    FireOutcome,
    FiringPlan,
    FiringStep,
    PlanError,
    StoreSetProvider,
    execute_plan,
    run_chain,
)
from derivative_user.infra.stores.hitcache import HitCache

STAMP = datetime(2026, 12, 7, tzinfo=UTC)
SNAP = "snap-1"
DOC = "doc-1"
DOC2 = "doc-2"


def step(name: str, leaf: str, **kwargs) -> FiringStep:
    return FiringStep(name=name, leaf_id=leaf, expression=leaf, source="efts", **kwargs)


class PlanFormTests(unittest.TestCase):
    def test_dependency_must_be_earlier(self) -> None:
        with self.assertRaises(PlanError):
            FiringPlan(
                steps=(
                    step("second", "leaf.b", depends_on=("first",)),
                    step("first", "leaf.a"),
                ),
                snapshot_id=SNAP,
            )

    def test_duplicate_step_name_refused(self) -> None:
        with self.assertRaises(PlanError):
            FiringPlan(
                steps=(step("same", "leaf.a"), step("same", "leaf.b")),
                snapshot_id=SNAP,
            )

    def test_unknown_source_refused(self) -> None:
        with self.assertRaises(PlanError):
            FiringStep(name="x", leaf_id="leaf.a", expression="a", source="live")


class PlanExecutionTests(unittest.TestCase):
    def test_order_reuse_and_materialization(self) -> None:
        calls: list[tuple[str, str | None]] = []

        def fire(firing_step: FiringStep, part: str | None) -> FireOutcome:
            calls.append((firing_step.leaf_id, part))
            return FireOutcome(hit_count=3, documents=frozenset({DOC}))

        plan = FiringPlan(
            steps=(
                step("shared", "leaf.core"),
                step("class_leg", "leaf.ir", depends_on=("shared",)),
                step("again", "leaf.core", depends_on=("class_leg",)),
            ),
            snapshot_id=SNAP,
        )
        execution = execute_plan(plan, fire)
        self.assertIsNone(execution.refusal)
        self.assertEqual(execution.not_run, ())
        # The shared leaf fired once; the third step reused it.
        self.assertEqual(calls, [("leaf.core", None), ("leaf.ir", None)])
        self.assertEqual(set(execution.materialized), {"shared", "class_leg", "again"})
        self.assertTrue(execution.trace[2].reused)

    def test_cap_breach_fires_the_priced_split(self) -> None:
        def fire(firing_step: FiringStep, part: str | None) -> FireOutcome:
            if part is None:
                return FireOutcome(hit_count=HIT_CAP + 15_000, documents=frozenset())
            docs = {"2020": frozenset({DOC}), "2021": frozenset({DOC2})}[part]
            return FireOutcome(hit_count=9_000, documents=docs)

        plan = FiringPlan(
            steps=(
                step(
                    "wide",
                    "leaf.wide",
                    split=CapSplit(key="year", parts=("2020", "2021")),
                ),
            ),
            snapshot_id=SNAP,
        )
        execution = execute_plan(plan, fire)
        self.assertIsNone(execution.refusal)
        self.assertEqual(execution.materialized["wide"], frozenset({DOC, DOC2}))
        self.assertEqual(execution.trace[0].splits_fired, ("2020", "2021"))
        self.assertEqual(execution.trace[0].hit_count, 18_000)

    def test_cap_breach_without_split_refuses_and_halts(self) -> None:
        def fire(firing_step: FiringStep, part: str | None) -> FireOutcome:
            return FireOutcome(hit_count=HIT_CAP + 1, documents=frozenset({DOC}))

        plan = FiringPlan(
            steps=(step("wide", "leaf.wide"), step("later", "leaf.later")),
            snapshot_id=SNAP,
        )
        execution = execute_plan(plan, fire)
        assert execution.refusal is not None
        self.assertEqual(execution.refusal.step, "wide")
        self.assertIn(str(HIT_CAP + 1), execution.refusal.reason)
        self.assertEqual(execution.not_run, ("later",))
        self.assertNotIn("wide", execution.materialized)

    def test_split_part_still_over_cap_refuses(self) -> None:
        def fire(firing_step: FiringStep, part: str | None) -> FireOutcome:
            if part is None:
                return FireOutcome(hit_count=HIT_CAP + 5_000, documents=frozenset())
            return FireOutcome(hit_count=HIT_CAP + 500, documents=frozenset({DOC}))

        plan = FiringPlan(
            steps=(
                step(
                    "wide",
                    "leaf.wide",
                    split=CapSplit(key="year", parts=("2020",)),
                ),
            ),
            snapshot_id=SNAP,
        )
        execution = execute_plan(plan, fire)
        assert execution.refusal is not None
        self.assertIn("2020", execution.refusal.reason)


def stocked_cache() -> HitCache:
    cache = HitCache()
    bodies = [
        (DOC, "the interest rate swap had a notional amount"),
        (DOC2, "the interest rate swap stood alone"),
    ]
    ingest_regex_leaf(
        cache, "swap", r"\bswap\b", bodies, snapshot_id=SNAP, harvested_at=STAMP
    )
    ingest_regex_leaf(
        cache, "notional", r"\bnotional\b", bodies, snapshot_id=SNAP, harvested_at=STAMP
    )
    ingest_efts_shard(
        cache,
        [{"doc_id": DOC, "adsh": "a1", "ciks": ["1"], "file_date": "2026-01-01"}],
        leaf_id="leaf.efts",
        snapshot_id=SNAP,
        harvested_at=STAMP,
    )
    return cache


class ProviderRunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cache = stocked_cache()
        self.provider = StoreSetProvider(self.cache, snapshot_id=SNAP)

    def test_near_chain_over_cache_spans(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=NearJoin(SlotRef("swap"), SlotRef("notional"), 6),
            slot_sets=(
                SlotSet("swap", SetKind.SPANS, Level.WORD),
                SlotSet("notional", SetKind.SPANS, Level.WORD),
            ),
        )
        result = run_chain(spec, self.provider)
        self.assertTrue(result.evaluated)
        self.assertEqual(result.documents, frozenset({DOC}))
        self.assertEqual(dict(result.evidence)[DOC], ((DOC, 3, 4),))

    def test_document_chain_intersects_postings(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Intersect(SlotRef("leaf.efts"), SlotRef("swap")),
            slot_sets=(
                SlotSet("leaf.efts", SetKind.DOCUMENTS, Level.DOCUMENT),
                SlotSet("swap", SetKind.DOCUMENTS, Level.DOCUMENT),
            ),
        )
        result = run_chain(spec, self.provider)
        self.assertEqual(result.documents, frozenset({DOC}))

    def test_unregistered_leaf_is_a_named_miss(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=SlotRef("ghost"),
            slot_sets=(SlotSet("ghost", SetKind.SPANS, Level.WORD),),
        )
        result = run_chain(spec, self.provider)
        self.assertFalse(result.evaluated)
        self.assertEqual(len(result.misses), 1)
        self.assertEqual(result.misses[0].name, "ghost")
        self.assertIs(result.misses[0].level, Level.WORD)

    def test_efts_span_set_is_a_named_miss(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=SlotRef("leaf.efts"),
            slot_sets=(SlotSet("leaf.efts", SetKind.SPANS, Level.WORD),),
        )
        result = run_chain(spec, self.provider)
        self.assertFalse(result.evaluated)
        self.assertIn("no positions", result.misses[0].reason)

    def test_partition_scoped_chain(self) -> None:
        index = PartitionIndex()
        index.add(
            DOC,
            "<p>Item 1. Business</p><p>The swap is held.</p>"
            "<p>Item 2. Properties</p><p>The swap is mentioned.</p>",
        )
        provider = StoreSetProvider(self.cache, snapshot_id=SNAP, partitions=index)
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(SlotRef("swap"), SlotRef("partition:section:item-1")),
            slot_sets=(
                SlotSet("swap", SetKind.SPANS, Level.WORD),
                SlotSet("partition:section:item-1", SetKind.SPANS, Level.SECTION),
            ),
        )
        result = run_chain(spec, provider)
        self.assertTrue(result.evaluated)
        self.assertEqual(result.misses, ())
        # The stocked swap span (3, 4) stands in Item 1 on this
        # body's axis; the second document's span has no
        # section to stand in and drops.
        self.assertEqual(result.value, frozenset({(DOC, 3, 4)}))
        self.assertEqual(result.documents, frozenset({DOC}))


if __name__ == "__main__":
    unittest.main()
