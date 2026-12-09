"""Step 5's adapter, proven against both sides' pinned forms: the
compiled artifact as stage-a emitted it (read from the census of
record) and stage-b's FiringPlan construction and execution forms.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from derivative_user.engine.families import proofplan
from derivative_user.engine.families.stageb import FireOutcome, execute_plan

COMPILED_PATH = Path(__file__).resolve().parents[4] / "census" / "stage-a-compiled.json"


def synthetic_counts(compiled: dict) -> dict:
    """A counts master in the harvest form covering every capped
    entry's dependents, so every priced split derives. The
    standing master's keys are the register's leaf ids, and the
    compiled artifact's named sets reuse those ids as their
    names — 177 of the artifact's set names stand in the real
    master as keys — so a set dependent carries a master row in
    the same form as a leaf dependent."""
    counts: dict = {}
    leaf_ids = {leaf["source"] for leaf in compiled["leaves"]}
    set_names = {named["name"] for named in compiled["sets"]}
    for entry in compiled["plan"]["entries"]:
        if "cap_split" not in entry:
            continue
        for dependent in entry["dependents"]:
            if dependent in leaf_ids or dependent in set_names:
                counts[dependent] = {
                    "10-K": {"2001": {"relation": "gte", "total": 10000}},
                    "10-Q": {"2001": {"relation": "eq", "total": 12}},
                }
    return counts


class InversionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.compiled = proofplan.load_compiled(COMPILED_PATH)

    def test_inversion_is_exact_over_the_emitted_artifact(self) -> None:
        proof = proofplan.prove_inversion(self.compiled)
        self.assertEqual(proof.mismatches, ())
        self.assertTrue(proof.ok)
        self.assertEqual(proof.legs, 498)

    def test_every_dependent_resolves(self) -> None:
        proof = proofplan.prove_inversion(self.compiled)
        dependents = {
            dep
            for entry in self.compiled["plan"]["entries"]
            for dep in entry["dependents"]
        }
        self.assertEqual(proof.dependents_resolved, len(dependents))


class AdaptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.compiled = proofplan.load_compiled(COMPILED_PATH)
        cls.counts = synthetic_counts(cls.compiled)

    def test_form_legs_refused_by_name(self) -> None:
        with self.assertRaises(proofplan.AdapterRefusal) as caught:
            proofplan.adapt(self.compiled, self.counts, snapshot_id="proof-test")
        self.assertIn("form(asr)", str(caught.exception))

    def test_plan_carries_the_fireable_legs_in_entry_order(self) -> None:
        adapted = proofplan.adapt(
            self.compiled,
            self.counts,
            snapshot_id="proof-test",
            allow_form_refusals=True,
        )
        entries = [
            entry
            for entry in self.compiled["plan"]["entries"]
            if not proofplan.is_form_leg(entry["leg"])
        ]
        self.assertEqual(len(adapted.form_leg_refusals), 36)
        self.assertEqual(
            [step.name for step in adapted.plan.steps],
            [entry["leg"] for entry in entries],
        )
        # The artifact's graph is two-level: no step reads a step.
        self.assertTrue(all(step.depends_on == () for step in adapted.plan.steps))
        self.assertTrue(all(step.source == "efts" for step in adapted.plan.steps))

    def test_cap_splits_derive_from_the_counts_master(self) -> None:
        adapted = proofplan.adapt(
            self.compiled,
            self.counts,
            snapshot_id="proof-test",
            allow_form_refusals=True,
        )
        capped = {
            entry["leg"]
            for entry in self.compiled["plan"]["entries"]
            if "cap_split" in entry
        }
        split_steps = [s for s in adapted.plan.steps if s.split is not None]
        self.assertEqual({s.name for s in split_steps}, capped)
        self.assertEqual(len(split_steps), 38)
        for step in split_steps:
            self.assertEqual(step.split.key, "year x form")
            self.assertEqual(step.split.parts, ("10-K|2001", "10-Q|2001"))

    def test_capped_entry_without_master_standing_refuses(self) -> None:
        with self.assertRaises(proofplan.AdapterRefusal) as caught:
            proofplan.adapt(
                self.compiled,
                {},
                snapshot_id="proof-test",
                allow_form_refusals=True,
            )
        self.assertIn("counts master", str(caught.exception))

    def test_adapted_plan_executes_through_stage_b(self) -> None:
        adapted = proofplan.adapt(
            self.compiled,
            self.counts,
            snapshot_id="proof-test",
            allow_form_refusals=True,
        )
        calls: list[tuple[str, str | None]] = []

        def fire(step, part):
            calls.append((step.name, part))
            if part is None and step.split is not None:
                return FireOutcome(hit_count=20_000, documents=frozenset())
            return FireOutcome(hit_count=3, documents=frozenset({step.name}))

        execution = execute_plan(adapted.plan, fire)
        self.assertIsNone(execution.refusal)
        self.assertEqual(len(execution.trace), len(adapted.plan.steps))
        capped = next(s for s in adapted.plan.steps if s.split is not None)
        part_calls = [c for c in calls if c[0] == capped.name and c[1] is not None]
        self.assertEqual(len(part_calls), len(capped.split.parts))
        self.assertEqual(execution.materialized[capped.name], frozenset({capped.name}))


class QueryTextTests(unittest.TestCase):
    def test_leg_forms(self) -> None:
        self.assertEqual(
            proofplan.leg_query_text("phrase(credit default swap)"),
            '"credit default swap"',
        )
        self.assertEqual(
            proofplan.leg_query_text("near(notional,swap,20)"),
            "notional NEAR(20) swap",
        )
        self.assertEqual(proofplan.leg_query_text("token(swap)"), "swap")
        self.assertEqual(proofplan.leg_query_text("or(derivatives)"), "derivatives")

    def test_form_leg_carries_no_query_text(self) -> None:
        with self.assertRaises(proofplan.AdapterRefusal):
            proofplan.leg_query_text("form(warrant_liab)")


if __name__ == "__main__":
    unittest.main()


class DocumentTierTests(unittest.TestCase):
    """The compiled verdict gates over document sets, including
    the pair-form member (the phrase / bare-pair NearJoin
    equivalence pair) inside the IR >=2-anchor gate."""

    def _evaluate(self, body: str, name: str):
        from derivative_user.engine.families import proof

        compiled = proofplan.load_compiled(COMPILED_PATH)
        store = proof.build_batch([("doc-1", body)], proof.all_slot_patterns(compiled))
        try:
            leg_docs = proof.leg_doc_sets(store, compiled)
            universe = frozenset(store.doc_ids)
            leaf_docs = proof.leaf_doc_sets(compiled, leg_docs, universe)
            set_docs = proof.set_doc_sets(compiled, leg_docs, universe)
            evaluator = proof.CompositionEvaluator(
                compiled, leaf_docs, set_docs, leg_docs
            )
            return evaluator.evaluate(name)
        finally:
            store.close()

    def test_ge2_gate_fires_on_two_anchor_pairs(self) -> None:
        body = "<p>The swap had a notional amount and a fair value at year end.</p>"
        docs = self._evaluate(body, "ir.anchor.ge2@20")
        self.assertIsNotNone(docs)
        self.assertIn("doc-1", docs)

    def test_ge2_gate_refuses_one_anchor_pair(self) -> None:
        body = "<p>The swap had a notional amount at year end.</p>"
        docs = self._evaluate(body, "ir.anchor.ge2@20")
        self.assertIsNotNone(docs)
        self.assertNotIn("doc-1", docs)

    def test_self_near_set_evaluates(self) -> None:
        # The compiled set gen.nu_nil_nil carries near(nil,nil,4):
        # both operands name the same token slot, so the leg's
        # chain declares that slot set once. The whole compiled
        # set's leg tier must construct, and the self-near set
        # fires on two nil mentions within the width.
        from derivative_user.engine.families import proof

        compiled = proofplan.load_compiled(COMPILED_PATH)
        body = "<p>The balance was nil and nil at year end.</p>"
        store = proof.build_batch([("doc-1", body)], proof.all_slot_patterns(compiled))
        try:
            leg_docs = proof.leg_doc_sets(store, compiled)
            universe = frozenset(store.doc_ids)
            set_docs = proof.set_doc_sets(compiled, leg_docs, universe)
        finally:
            store.close()
        self.assertIn("doc-1", set_docs["gen.nu_nil_nil"])
        self.assertNotIn("doc-1", set_docs["gen.nu_zero_zero"])
