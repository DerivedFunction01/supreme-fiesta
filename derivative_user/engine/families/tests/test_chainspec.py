"""ChainSpec contract tests: the chain is set algebra over
named slot sets — pure set composition over supplied sets, no
text input to the evaluator — and a refusal is an empty result
at a named algebra step.
"""

from __future__ import annotations

import inspect
import unittest

from derivative_user.engine.families.chainspec import (
    ChainError,
    ChainSpec,
    CountDistinct,
    Difference,
    Intersect,
    Level,
    NamedStep,
    NearJoin,
    OrderedJoin,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    Union,
    Within,
    evaluate_chain,
)

DOC = "doc-1"


def span(start: int, end: int, doc: str = DOC) -> tuple[str, int, int]:
    return (doc, start, end)


def span_set(name: str, level: Level = Level.PHRASE) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, level)


class AlgebraFormTests(unittest.TestCase):
    def test_undeclared_reference_refused(self) -> None:
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.HOLDING,
                root=SlotRef("ghost"),
                slot_sets=(span_set("verb"),),
            )

    def test_unused_declaration_refused(self) -> None:
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.HOLDING,
                root=SlotRef("verb"),
                slot_sets=(span_set("verb"), span_set("unused")),
            )

    def test_positional_join_over_document_sets_refused(self) -> None:
        docs = SlotSet("docs", SetKind.DOCUMENTS, Level.DOCUMENT)
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.HOLDING,
                root=NearJoin(SlotRef("docs"), SlotRef("docs"), 10),
                slot_sets=(docs,),
            )

    def test_mixed_kind_intersection_refused(self) -> None:
        docs = SlotSet("docs", SetKind.DOCUMENTS, Level.DOCUMENT)
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.HOLDING,
                root=Intersect(SlotRef("docs"), SlotRef("verb")),
                slot_sets=(docs, span_set("verb")),
            )

    def test_document_set_at_a_span_level_refused(self) -> None:
        with self.assertRaises(ChainError):
            SlotSet("docs", SetKind.DOCUMENTS, Level.SECTION)

    def test_named_states_are_distinct_where_records_distinguish(self) -> None:
        # R-B6: not designated is never dedesignated.
        self.assertNotEqual(TargetState.NOT_DESIGNATED, TargetState.DEDESIGNATED)
        for state in (
            TargetState.ACTIVE_YE,
            TargetState.EXITED_YE,
            TargetState.NONE_AT_ANCHOR,
            TargetState.TERMINATION_CLOSURE,
            TargetState.TERMINATION_COMPLETION,
            TargetState.TERMINATION_CAUSATION,
            TargetState.TERMINATION_S3,
            TargetState.DEDESIGNATION_EVENT_PRIOR,
            TargetState.DEDESIGNATION_EVENT_IN_YEAR,
            TargetState.NONUSE_PERMISSION,
            TargetState.NONUSE_PROGRAMME,
            TargetState.NONUSE_POTENTIAL_ONLY,
            TargetState.NONUSE_POLICY_MECHANICS,
            TargetState.AOCI_RESIDUE,
            TargetState.NPNS_ELECTION,
            TargetState.MENTION_ONLY,
        ):
            self.assertIsInstance(state, TargetState)


class EvaluationTests(unittest.TestCase):
    def test_evaluator_takes_only_a_spec_and_a_sets_mapping(self) -> None:
        # The purity pin: no text, body, path, or fetch parameter
        # exists on the evaluator — its inputs are the spec and
        # the store's supplied sets, nothing else.
        params = list(inspect.signature(evaluate_chain).parameters)
        self.assertEqual(params, ["spec", "sets"])

    def test_near_join_is_a_positional_merge(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=NearJoin(SlotRef("verb"), SlotRef("instrument"), 10),
            slot_sets=(span_set("verb"), span_set("instrument")),
        )
        sets = {
            "verb": frozenset({span(0, 1), span(100, 101)}),
            "instrument": frozenset({span(5, 6), span(130, 131)}),
        }
        result = evaluate_chain(spec, sets)
        self.assertEqual(result.value, frozenset({span(0, 1)}))
        self.assertIsNone(result.refusal)

    def test_ordered_join_requires_written_order(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.INITIATION,
            root=OrderedJoin(
                (SlotRef("subject"), SlotRef("verb"), SlotRef("instrument")),
                (3, 12),
            ),
            slot_sets=(
                span_set("subject"),
                span_set("verb"),
                span_set("instrument"),
            ),
        )
        sets = {
            "subject": frozenset({span(0, 1)}),
            "verb": frozenset({span(2, 3)}),
            "instrument": frozenset({span(10, 11)}),
        }
        result = evaluate_chain(spec, sets)
        self.assertEqual(result.value, frozenset({span(0, 11)}))
        # The same occurrences in reverse order chain to nothing.
        reversed_sets = {
            "subject": frozenset({span(10, 11)}),
            "verb": frozenset({span(2, 3)}),
            "instrument": frozenset({span(0, 1)}),
        }
        self.assertEqual(evaluate_chain(spec, reversed_sets).value, frozenset())

    def test_polarity_fence_is_a_difference_over_a_near_join(self) -> None:
        # "entered" occurrences minus those within 4 of a
        # negation fence occurrence: the surviving occurrence is
        # the chain's evidence.
        spec = ChainSpec(
            target_state=TargetState.INITIATION,
            root=Difference(
                SlotRef("verb"),
                NearJoin(SlotRef("verb"), SlotRef("negation"), 4),
            ),
            slot_sets=(span_set("verb"), span_set("negation")),
        )
        sets = {
            "verb": frozenset({span(0, 1), span(50, 51)}),
            "negation": frozenset({span(2, 3)}),
        }
        result = evaluate_chain(spec, sets)
        self.assertEqual(result.value, frozenset({span(50, 51)}))

    def test_partition_scoping_is_a_within_over_an_ingest_set(self) -> None:
        # The section partition is a supplied set, not something
        # the chain computes: only the verb occurrence inside the
        # notes-section span survives.
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(SlotRef("verb"), SlotRef("section_notes")),
            slot_sets=(
                span_set("verb"),
                span_set("section_notes", Level.SECTION),
            ),
        )
        sets = {
            "verb": frozenset({span(10, 11), span(500, 501)}),
            "section_notes": frozenset({span(0, 200)}),
        }
        result = evaluate_chain(spec, sets)
        self.assertEqual(result.value, frozenset({span(10, 11)}))

    def test_document_set_algebra(self) -> None:
        docs = SlotSet("hits", SetKind.DOCUMENTS, Level.DOCUMENT)
        fence = SlotSet("fence", SetKind.DOCUMENTS, Level.DOCUMENT)
        spec = ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            root=Difference(Union(SlotRef("hits"), SlotRef("hits")), SlotRef("fence")),
            slot_sets=(docs, fence),
        )
        result = evaluate_chain(
            spec, {"hits": frozenset({"a", "b"}), "fence": frozenset({"b"})}
        )
        self.assertEqual(result.value, frozenset({"a"}))

    def test_refusal_names_the_required_step_and_its_slot_sets(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            root=NamedStep(
                "verb-near-instrument",
                NearJoin(SlotRef("verb"), SlotRef("instrument"), 10),
                require=True,
            ),
            slot_sets=(span_set("verb"), span_set("instrument")),
        )
        sets = {
            "verb": frozenset({span(0, 1)}),
            "instrument": frozenset({span(90, 91)}),
        }
        result = evaluate_chain(spec, sets)
        self.assertEqual(result.value, frozenset())
        assert result.refusal is not None
        self.assertEqual(result.refusal.step, "verb-near-instrument")
        self.assertEqual(result.refusal.slot_sets, ("verb", "instrument"))
        self.assertTrue(any(trace.size == 0 for trace in result.trace))

    def test_unsupplied_or_undeclared_sets_are_errors(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=SlotRef("verb"),
            slot_sets=(span_set("verb"),),
        )
        with self.assertRaises(ChainError):
            evaluate_chain(spec, {})
        with self.assertRaises(ChainError):
            evaluate_chain(spec, {"verb": frozenset(), "extra": frozenset()})
        with self.assertRaises(ChainError):
            evaluate_chain(spec, {"verb": frozenset({"not-a-span"})})


class CountDistinctTests(unittest.TestCase):
    """F2's evaluator arm: distinct-probe accumulation over
    document sets — a document counts once per operand set it
    stands in, and >= threshold distinct sets satisfy the form."""

    def _spec(self, threshold: int = 2) -> ChainSpec:
        docs = tuple(
            SlotSet(name, SetKind.DOCUMENTS, Level.DOCUMENT)
            for name in ("notional", "designated", "outstanding")
        )
        return ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            root=CountDistinct(tuple(SlotRef(s.name) for s in docs), threshold),
            slot_sets=docs,
        )

    def test_distinct_sets_satisfy_same_set_twice_does_not(self) -> None:
        sets = {
            # "a" stands in two distinct anchor sets; "b" in one
            # only (its second appearance would have to come from
            # a second probe, and there is none); "c" in all three.
            "notional": frozenset({"a", "b", "c"}),
            "designated": frozenset({"a", "c"}),
            "outstanding": frozenset({"c"}),
        }
        result = evaluate_chain(self._spec(2), sets)
        self.assertEqual(result.value, frozenset({"a", "c"}))
        self.assertTrue(any(trace.op == "count_distinct" for trace in result.trace))
        result3 = evaluate_chain(self._spec(3), sets)
        self.assertEqual(result3.value, frozenset({"c"}))

    def test_same_operand_twice_refused_at_construction(self) -> None:
        docs = SlotSet("notional", SetKind.DOCUMENTS, Level.DOCUMENT)
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.ACTIVE_YE,
                root=CountDistinct((SlotRef("notional"), SlotRef("notional")), 2),
                slot_sets=(docs,),
            )

    def test_mixed_kind_operands_refused(self) -> None:
        # Re-pointed at the fan-in unification: the unified node
        # carries the span arm on this same node (stage-b's
        # form), so span operands as such are the node's span
        # form; the kind discipline this pin protected survives
        # as the like-kind rule — a document set and a span set
        # do not accumulate into one count.
        docs = SlotSet("notional", SetKind.DOCUMENTS, Level.DOCUMENT)
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.ACTIVE_YE,
                root=CountDistinct((SlotRef("notional"), SlotRef("verb")), 2),
                slot_sets=(docs, span_set("verb")),
            )

    def test_threshold_bounds_refused(self) -> None:
        docs = tuple(
            SlotSet(name, SetKind.DOCUMENTS, Level.DOCUMENT)
            for name in ("notional", "designated")
        )
        refs = tuple(SlotRef(s.name) for s in docs)
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.ACTIVE_YE,
                root=CountDistinct(refs, 1),
                slot_sets=docs,
            )
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.ACTIVE_YE,
                root=CountDistinct(refs, 3),
                slot_sets=docs,
            )
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.ACTIVE_YE,
                root=CountDistinct(refs[:1], 1),
                slot_sets=docs[:1],
            )

    def test_empty_accumulation_is_a_root_refusal(self) -> None:
        sets = {
            "notional": frozenset({"a"}),
            "designated": frozenset({"b"}),
            "outstanding": frozenset(),
        }
        result = evaluate_chain(self._spec(2), sets)
        self.assertEqual(result.value, frozenset())
        assert result.refusal is not None
        self.assertEqual(result.refusal.step, "root")


if __name__ == "__main__":
    unittest.main()
