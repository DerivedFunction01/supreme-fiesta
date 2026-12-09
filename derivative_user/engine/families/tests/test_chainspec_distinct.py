"""The CountDistinct span arm: the F2 amendment's distinctness
semantics in the ChainSpec evaluator (inventory section 10,
inherited by step 4 per section 11), on the unified count node
the fan-in stands up (this file's form landed as DistinctCount
on compiler/stage-b and was re-pointed to the survivor).
Satisfaction counts DISTINCT probe children — two hits on the
same anchor set never satisfy a >=2-distinct-anchor combination.
"""

from __future__ import annotations

import unittest

from derivative_user.engine.families.chainspec import (
    ChainError,
    ChainSpec,
    CountDistinct,
    Level,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    evaluate_chain,
)

DOC = "doc-1"
DOC2 = "doc-2"


def span(start: int, end: int, doc: str = DOC) -> tuple[str, int, int]:
    return (doc, start, end)


def span_set(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.PHRASE)


def count_spec(threshold: int, *, scoped: bool = False) -> ChainSpec:
    operands = (SlotRef("anchor_a"), SlotRef("anchor_b"), SlotRef("anchor_c"))
    slot_sets = [span_set("anchor_a"), span_set("anchor_b"), span_set("anchor_c")]
    scope = None
    if scoped:
        scope = SlotRef("sentences")
        slot_sets.append(SlotSet("sentences", SetKind.SPANS, Level.SENTENCE))
    return ChainSpec(
        target_state=TargetState.HOLDING,
        root=CountDistinct(operands=operands, threshold=threshold, scope=scope),
        slot_sets=tuple(slot_sets),
    )


class CountDistinctSatisfactionTests(unittest.TestCase):
    def test_two_distinct_anchors_satisfy(self) -> None:
        result = evaluate_chain(
            count_spec(2),
            {
                "anchor_a": frozenset({span(0, 2)}),
                "anchor_b": frozenset({span(5, 7)}),
                "anchor_c": frozenset(),
            },
        )
        self.assertEqual(result.value, frozenset({span(0, 2), span(5, 7)}))
        self.assertIsNone(result.refusal)

    def test_same_anchor_twice_never_satisfies(self) -> None:
        # The section-10 refusal specimen: two hits on the SAME
        # anchor set do not pin a >=2-distinct-anchor verdict.
        result = evaluate_chain(
            count_spec(2),
            {
                "anchor_a": frozenset({span(0, 2), span(5, 7)}),
                "anchor_b": frozenset(),
                "anchor_c": frozenset(),
            },
        )
        self.assertEqual(result.value, frozenset())
        self.assertIsNotNone(result.refusal)

    def test_threshold_three_needs_three_distinct(self) -> None:
        sets = {
            "anchor_a": frozenset({span(0, 2)}),
            "anchor_b": frozenset({span(5, 7)}),
            "anchor_c": frozenset(),
        }
        result = evaluate_chain(count_spec(3), sets)
        self.assertEqual(result.value, frozenset())
        sets["anchor_c"] = frozenset({span(9, 10)})
        result = evaluate_chain(count_spec(3), sets)
        self.assertEqual(len(result.value), 3)

    def test_documents_qualify_independently(self) -> None:
        result = evaluate_chain(
            count_spec(2),
            {
                "anchor_a": frozenset({span(0, 2), span(0, 2, DOC2)}),
                "anchor_b": frozenset({span(5, 7)}),
                "anchor_c": frozenset(),
            },
        )
        # doc-1 carries both anchors; doc-2 carries one — only
        # doc-1's spans project.
        self.assertEqual(result.value, frozenset({span(0, 2), span(5, 7)}))

    def test_scoped_count_binds_inside_the_unit(self) -> None:
        sentences = frozenset({span(0, 10), span(10, 20)})
        base = {
            "anchor_a": frozenset({span(1, 3)}),
            "anchor_b": frozenset({span(12, 14)}),
            "anchor_c": frozenset(),
            "sentences": sentences,
        }
        # The anchors stand in different sentences of one
        # document: unscoped they satisfy, sentence-scoped
        # they do not.
        result = evaluate_chain(count_spec(2, scoped=True), base)
        self.assertEqual(result.value, frozenset())
        base["anchor_b"] = frozenset({span(4, 6)})
        result = evaluate_chain(count_spec(2, scoped=True), base)
        self.assertEqual(result.value, frozenset({span(1, 3), span(4, 6)}))


class CountDistinctFormTests(unittest.TestCase):
    def test_one_child_refused(self) -> None:
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.HOLDING,
                root=CountDistinct(operands=(SlotRef("anchor_a"),), threshold=1),
                slot_sets=(span_set("anchor_a"),),
            )

    def test_threshold_above_children_refused(self) -> None:
        with self.assertRaises(ChainError):
            count_spec(4)

    def test_threshold_zero_refused(self) -> None:
        with self.assertRaises(ChainError):
            count_spec(0)

    def test_document_operand_refused(self) -> None:
        docs = SlotSet("anchor_a", SetKind.DOCUMENTS, Level.DOCUMENT)
        with self.assertRaises(ChainError):
            ChainSpec(
                target_state=TargetState.HOLDING,
                root=CountDistinct(
                    operands=(SlotRef("anchor_a"), SlotRef("anchor_b")), threshold=2
                ),
                slot_sets=(docs, span_set("anchor_b")),
            )


if __name__ == "__main__":
    unittest.main()
