"""Compiled-cache transport tests: a compiled leaf fires live
once, lands through the harvest ingest form under its compiled
expression, and serves from the cache from then on; the named
boundaries (regex steps, uncomposed cap-split parts) refuse.
"""

from __future__ import annotations

import unittest
from datetime import UTC, datetime

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Intersect,
    Level,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
)
from derivative_user.engine.families.compiledcache import (
    CompiledCacheError,
    CompiledCacheTransport,
)
from derivative_user.engine.families.harvest import ingest_regex_leaf
from derivative_user.engine.families.stageb import (
    CapSplit,
    FiringPlan,
    FiringStep,
    StoreSetProvider,
    execute_plan,
    run_chain,
)
from derivative_user.infra.stores.hitcache import HitCache

STAMP = datetime(2026, 12, 9, tzinfo=UTC)
SNAP = "snap-1"


def row(doc: str) -> dict:
    return {"key": doc, "form": "10-K", "snippet": ""}


class FakeTransport:
    """Query text -> harvest rows, recording every query fired."""

    def __init__(self, by_query: dict[str, list[dict]]) -> None:
        self._by_query = by_query
        self.queries: list[str] = []

    def __call__(self, query: str) -> list[dict]:
        self.queries.append(query)
        return list(self._by_query.get(query, []))


def efts_step(name: str, leaf: str, **kwargs) -> FiringStep:
    return FiringStep(name=name, leaf_id=leaf, expression=leaf, source="efts", **kwargs)


class BridgeFireTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cache = HitCache()
        self.fake = FakeTransport({"leaf.compiled": [row("doc-1"), row("doc-2")]})
        self.transport = CompiledCacheTransport(
            self.cache,
            snapshot_id=SNAP,
            rows_for_query=self.fake,
            harvested_at=STAMP,
        )

    def test_miss_fires_once_and_registers_the_compiled_expression(self) -> None:
        outcome = self.transport(efts_step("s1", "leaf.compiled"), None)
        self.assertEqual(outcome.hit_count, 2)
        self.assertEqual(outcome.documents, frozenset({"doc-1", "doc-2"}))
        self.assertEqual(self.fake.queries, ["leaf.compiled"])
        info = self.cache.leaf_info("leaf.compiled", "efts", SNAP)
        assert info is not None
        self.assertEqual(info["expression"], "leaf.compiled")
        self.assertEqual(info["hit_count"], 2)

    def test_second_resolution_serves_from_cache_without_firing(self) -> None:
        self.transport(efts_step("s1", "leaf.compiled"), None)

        def forbidden(query: str) -> list[dict]:
            raise AssertionError(f"a cached leaf fired live: {query}")

        cached = CompiledCacheTransport(
            self.cache,
            snapshot_id=SNAP,
            rows_for_query=forbidden,
            harvested_at=STAMP,
        )
        outcome = cached(efts_step("s1", "leaf.compiled"), None)
        self.assertEqual(outcome.hit_count, 2)
        self.assertEqual(outcome.documents, frozenset({"doc-1", "doc-2"}))

    def test_regex_miss_refuses_and_names_the_ingest_home(self) -> None:
        step = FiringStep(
            name="s1", leaf_id="leaf.regex", expression="swap", source="regex"
        )
        with self.assertRaises(CompiledCacheError) as caught:
            self.transport(step, None)
        self.assertIn("ingest_regex_leaf", str(caught.exception))
        self.assertEqual(self.fake.queries, [])

    def test_regex_hit_serves_from_cache(self) -> None:
        ingest_regex_leaf(
            self.cache,
            "leaf.regex",
            "swap",
            [("doc-1", "the swap agreement"), ("doc-2", "no derivative here")],
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )
        step = FiringStep(
            name="s1", leaf_id="leaf.regex", expression="swap", source="regex"
        )
        outcome = self.transport(step, None)
        self.assertEqual(outcome.documents, frozenset({"doc-1"}))
        self.assertEqual(self.fake.queries, [])


class SplitPartTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cache = HitCache()
        self.split = CapSplit(key="file_date", parts=("2020", "2021"))
        self.step = efts_step("s1", "leaf.big", split=self.split)
        self.fake = FakeTransport(
            {
                "leaf.big|2020": [row("doc-1"), row("doc-2")],
                "leaf.big|2021": [row("doc-3")],
            }
        )

    def _transport(self, **kwargs) -> CompiledCacheTransport:
        return CompiledCacheTransport(
            self.cache,
            snapshot_id=SNAP,
            rows_for_query=self.fake,
            harvested_at=STAMP,
            **kwargs,
        )

    def test_parts_fire_through_the_composer_and_accumulate(self) -> None:
        transport = self._transport(
            part_query=lambda expr, split, part: f"{expr}|{part}"
        )
        first = transport(self.step, "2020")
        second = transport(self.step, "2021")
        self.assertEqual(first.documents, frozenset({"doc-1", "doc-2"}))
        self.assertEqual(second.documents, frozenset({"doc-3"}))
        self.assertEqual(self.cache.leaf_status("leaf.big", "efts", SNAP), 3)
        whole = transport(self.step, None)
        self.assertEqual(whole.documents, frozenset({"doc-1", "doc-2", "doc-3"}))
        self.assertEqual(self.fake.queries, ["leaf.big|2020", "leaf.big|2021"])

    def test_part_refired_is_idempotent_per_document(self) -> None:
        transport = self._transport(
            part_query=lambda expr, split, part: f"{expr}|{part}"
        )
        transport(self.step, "2020")
        again = transport(self.step, "2020")
        self.assertEqual(again.hit_count, 0)
        self.assertEqual(self.cache.leaf_status("leaf.big", "efts", SNAP), 2)

    def test_part_without_a_composer_refuses_by_name(self) -> None:
        with self.assertRaises(CompiledCacheError) as caught:
            self._transport()(self.step, "2020")
        self.assertIn("part-query composer", str(caught.exception))
        self.assertEqual(self.fake.queries, [])


class PlanRoundTests(unittest.TestCase):
    def test_plan_fires_then_the_chain_serves_from_the_cache(self) -> None:
        cache = HitCache()
        fake = FakeTransport({"leaf.compiled": [row("doc-1"), row("doc-2")]})
        transport = CompiledCacheTransport(
            cache, snapshot_id=SNAP, rows_for_query=fake, harvested_at=STAMP
        )
        plan = FiringPlan(
            steps=(efts_step("compiled", "leaf.compiled"),), snapshot_id=SNAP
        )
        execution = execute_plan(plan, transport)
        self.assertIsNone(execution.refusal)
        self.assertEqual(
            execution.materialized["compiled"], frozenset({"doc-1", "doc-2"})
        )
        ingest_regex_leaf(
            cache,
            "swap",
            "swap",
            [("doc-1", "the swap agreement"), ("doc-3", "a swap mention")],
            snapshot_id=SNAP,
            harvested_at=STAMP,
        )
        provider = StoreSetProvider(cache, snapshot_id=SNAP)
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Intersect(SlotRef("leaf.compiled"), SlotRef("swap")),
            slot_sets=(
                SlotSet("leaf.compiled", SetKind.DOCUMENTS, Level.DOCUMENT),
                SlotSet("swap", SetKind.DOCUMENTS, Level.DOCUMENT),
            ),
        )
        result = run_chain(spec, provider)
        self.assertTrue(result.evaluated)
        self.assertEqual(result.documents, frozenset({"doc-1"}))
        self.assertEqual(fake.queries, ["leaf.compiled"])


if __name__ == "__main__":
    unittest.main()
