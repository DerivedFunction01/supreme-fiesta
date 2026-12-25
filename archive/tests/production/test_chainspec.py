"""ChainSpec contract tests: set composition over supplied sets,
no text input to the evaluator; a refusal is an empty result at
a named algebra step.
"""

from __future__ import annotations

import inspect
import unittest

from derivative_user.engine.families.chainspec import (
    ChainError,
    ChainSpec,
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
        # The purity pin: the evaluator's inputs are the spec and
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
        # "entered" occurrences minus those within 4 of a negation
        # fence occurrence: the survivor is the chain's evidence.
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
        # The section partition is a supplied set: only the verb
        # occurrence inside the notes-section span survives.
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


if __name__ == "__main__":
    unittest.main()
