"""The specimen demonstration: the machinery over the
standing specimen stock — the census's convicted specimens
must NOT fire in their span-bound forms, the emission-form
and governed-product specimens must fire, and the token-path
forms discriminate use from non-use by the path, as the
inventory rules. Specimen sentences are the inventory's own
(sections 2, 4, 5, 6) and the plan's named level specimens.
"""

from __future__ import annotations

import unittest
from datetime import UTC, datetime

from derivative_user.engine.families.bodyread import html_to_text
from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Difference,
    Intersect,
    Level,
    NearJoin,
    OrderedJoin,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    Within,
    evaluate_chain,
)
from derivative_user.engine.families.harvest import ingest_regex_leaf
from derivative_user.engine.families.hitcache import evaluate as hitcache_evaluate
from derivative_user.engine.families.partitions import build_partitions
from derivative_user.infra.stores.hitcache import HitCache

STAMP = datetime(2026, 12, 7, tzinfo=UTC)
SNAP = "snap-1"
DOC = "doc-1"


def spans_of(text: str, phrase: str, doc: str = DOC) -> frozenset:
    """Token spans of a phrase's contiguous occurrences.
    Specimen-local: trailing punctuation is stripped from
    tokens before matching — the algebra under test is
    unaffected by the specimen tokens' dress."""

    def norm(token: str) -> str:
        return token.strip(".,;:").lower()

    tokens = [norm(token) for token in text.split()]
    words = [norm(word) for word in phrase.split()]
    out = set()
    for start in range(len(tokens) - len(words) + 1):
        if tokens[start : start + len(words)] == words:
            out.add((doc, start, start + len(words)))
    return frozenset(out)


def word_set(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.WORD)


def chain(root, names, target=TargetState.HOLDING) -> ChainSpec:
    return ChainSpec(
        target_state=target,
        root=root,
        slot_sets=tuple(word_set(name) for name in names),
    )


class EmissionFormTests(unittest.TestCase):
    """Inventory section 4: the phrase-NEAR emission — two
    OrderedJoin phrase chains bound by the cross-over
    conjunct. Without the cross-over the emission is two
    unbound chains in one document (the section-2 defect in
    chain dress); the cross-over is load-bearing."""

    SENTENCE = "The interest rate swap carried a notional amount at year end."
    DISTANT = (
        "Interest rate swap agreements are described here. "
        + " ".join(["filler"] * 30)
        + " The notional amount appears in a later section."
    )

    def _spec(self) -> ChainSpec:
        left = OrderedJoin(
            (SlotRef("interest"), SlotRef("rate"), SlotRef("swap")), (1, 1)
        )
        right = OrderedJoin((SlotRef("notional"), SlotRef("amount")), (1,))
        return chain(
            NearJoin(left, right, 20),
            ("interest", "rate", "swap", "notional", "amount"),
        )

    def _sets(self, text: str) -> dict[str, frozenset]:
        return {
            name: spans_of(text, name)
            for name in ("interest", "rate", "swap", "notional", "amount")
        }

    def test_emission_fires_on_its_sentence(self) -> None:
        result = evaluate_chain(self._spec(), self._sets(self.SENTENCE))
        self.assertEqual(result.value, frozenset({(DOC, 1, 4)}))
        self.assertIsNone(result.refusal)

    def test_cross_over_refuses_unbound_chains(self) -> None:
        result = evaluate_chain(self._spec(), self._sets(self.DISTANT))
        self.assertEqual(result.value, frozenset())
        assert result.refusal is not None
        self.assertEqual(result.refusal.step, "root")


class CompoundBindingConvictTests(unittest.TestCase):
    """Inventory section 2: the convicted compounds. At
    document level the flat form credits them — that is the
    conviction — and the span-bound chain refuses them."""

    def test_dedesignation_flag_form(self) -> None:
        distant = (
            "The hedge was dedesignated in March. "
            + " ".join(["filler"] * 20)
            + " An interest rate swap remained outstanding."
        )
        docs = {
            "dedesignated": frozenset({DOC}),
            "swap": frozenset({DOC}),
        }
        flat = ChainSpec(
            target_state=TargetState.DEDESIGNATED,
            root=Intersect(SlotRef("dedesignated"), SlotRef("swap")),
            slot_sets=(
                SlotSet("dedesignated", SetKind.DOCUMENTS, Level.DOCUMENT),
                SlotSet("swap", SetKind.DOCUMENTS, Level.DOCUMENT),
            ),
        )
        self.assertEqual(evaluate_chain(flat, docs).value, frozenset({DOC}))

        bound = chain(
            NearJoin(SlotRef("dedesignated"), SlotRef("swap"), 8),
            ("dedesignated", "swap"),
            target=TargetState.DEDESIGNATED,
        )
        sets = {
            "dedesignated": spans_of(distant, "dedesignated"),
            "swap": spans_of(distant, "swap"),
        }
        self.assertEqual(evaluate_chain(bound, sets).value, frozenset())
        near = "The interest rate swap was dedesignated in March."
        sets = {
            "dedesignated": spans_of(near, "dedesignated"),
            "swap": spans_of(near, "swap"),
        }
        self.assertNotEqual(evaluate_chain(bound, sets).value, frozenset())

    def test_flat_and_list_bridge(self) -> None:
        body = "The portfolio holds swaps. It also holds options. Futures are traded."
        docs = {name: frozenset({DOC}) for name in ("swaps", "options", "futures")}
        flat = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Intersect(
                SlotRef("swaps"), Intersect(SlotRef("options"), SlotRef("futures"))
            ),
            slot_sets=tuple(
                SlotSet(name, SetKind.DOCUMENTS, Level.DOCUMENT)
                for name in ("swaps", "options", "futures")
            ),
        )
        self.assertEqual(evaluate_chain(flat, docs).value, frozenset({DOC}))

        partitions = build_partitions(DOC, body)
        joined = OrderedJoin(
            (SlotRef("swaps"), SlotRef("options"), SlotRef("futures")), (35, 35)
        )
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(joined, SlotRef("partition:sentences")),
            slot_sets=(
                word_set("swaps"),
                word_set("options"),
                word_set("futures"),
                SlotSet("partition:sentences", SetKind.SPANS, Level.SENTENCE),
            ),
        )
        sets = {
            "swaps": spans_of(body, "swaps"),
            "options": spans_of(body, "options"),
            "futures": spans_of(body, "futures"),
            "partition:sentences": partitions["partition:sentences"],
        }
        # Each leg stands in its own sentence: the joined span
        # is contained in no sentence, and the bridge refuses.
        self.assertEqual(evaluate_chain(spec, sets).value, frozenset())


class TokenPathTests(unittest.TestCase):
    """The plan's token-path ruling and inventory section 8:
    negation is a link IN the path; not + designate is the
    undesignated flag, never non-use (R-B6)."""

    ABSENCE = "The Company does not currently use interest rate derivatives"
    NO_NEGATION = "The Company does currently use interest rate derivatives"
    NOT_DESIGNATED = "The swaps are not designated as hedges"

    def _absence_spec(self) -> ChainSpec:
        path = OrderedJoin(
            (
                SlotRef("does"),
                SlotRef("not"),
                SlotRef("use"),
                SlotRef("interest"),
                SlotRef("rate"),
                SlotRef("derivatives"),
            ),
            (1, 2, 1, 1, 1),
        )
        return chain(
            path,
            ("does", "not", "use", "interest", "rate", "derivatives"),
            target=TargetState.NONUSE_DENIAL,
        )

    def _sets(self, text: str, names) -> dict[str, frozenset]:
        return {name: spans_of(text, name) for name in names}

    def test_absence_path_fires_on_the_nonuse_sentence(self) -> None:
        names = ("does", "not", "use", "interest", "rate", "derivatives")
        result = evaluate_chain(self._absence_spec(), self._sets(self.ABSENCE, names))
        self.assertNotEqual(result.value, frozenset())

    def test_absence_path_refuses_without_the_negation_link(self) -> None:
        names = ("does", "not", "use", "interest", "rate", "derivatives")
        result = evaluate_chain(
            self._absence_spec(), self._sets(self.NO_NEGATION, names)
        )
        self.assertEqual(result.value, frozenset())

    def test_not_designate_is_not_nonuse(self) -> None:
        names = ("does", "not", "use", "interest", "rate", "derivatives")
        result = evaluate_chain(
            self._absence_spec(), self._sets(self.NOT_DESIGNATED, names)
        )
        self.assertEqual(result.value, frozenset())
        flag = chain(
            OrderedJoin((SlotRef("not"), SlotRef("designated")), (1,)),
            ("not", "designated"),
            target=TargetState.NOT_DESIGNATED,
        )
        result = evaluate_chain(
            flag, self._sets(self.NOT_DESIGNATED, ("not", "designated"))
        )
        self.assertNotEqual(result.value, frozenset())


class PermissionFenceTests(unittest.TestCase):
    """R-B8: a permission/practice form is never ACTIVE
    evidence — the modal fence empties the position chain at
    the sentence step; the potential form, modal in the path,
    is the separate detector."""

    SENTENCE = "The Company may enter into interest rate swaps"

    def _sets(self) -> dict[str, frozenset]:
        names = ("may", "enter", "interest", "rate", "swaps")
        return {name: spans_of(self.SENTENCE, name) for name in names}

    def test_permission_form_empties_the_active_chain(self) -> None:
        position = OrderedJoin(
            (SlotRef("enter"), SlotRef("interest"), SlotRef("rate"), SlotRef("swaps")),
            (3, 1, 1),
        )
        active = chain(
            Difference(position, NearJoin(position, SlotRef("may"), 6)),
            ("may", "enter", "interest", "rate", "swaps"),
            target=TargetState.ACTIVE_YE,
        )
        result = evaluate_chain(active, self._sets())
        self.assertEqual(result.value, frozenset())
        self.assertIsNotNone(result.refusal)

    def test_potential_form_fires_as_potential(self) -> None:
        potential = chain(
            OrderedJoin(
                (
                    SlotRef("may"),
                    SlotRef("enter"),
                    SlotRef("interest"),
                    SlotRef("rate"),
                    SlotRef("swaps"),
                ),
                (1, 3, 1, 1),
            ),
            ("may", "enter", "interest", "rate", "swaps"),
            target=TargetState.NONUSE_POTENTIAL_ONLY,
        )
        result = evaluate_chain(potential, self._sets())
        self.assertNotEqual(result.value, frozenset())


class GovernedProductTests(unittest.TestCase):
    """Inventory section 6: the governed product over its
    targeted sentence (mined-templates-cr T8, quoted in the
    inventory) — fired through the hit cache's own evaluator,
    the product's counts home; a scrambled doc whose third
    leg stands out of width is not credited."""

    TARGETED = (
        "From time to time, we entered into certain derivative "
        "transactions with affiliated companies consisting primarily "
        "of interest rate, foreign exchange and credit default swaps."
    )
    SCRAMBLED = (
        "Derivative markets are broad and global in scope and reach "
        "across many regions and asset classes worldwide today. "
        "From time to time, we entered into certain transactions "
        "with affiliated companies consisting primarily of interest "
        "rate, foreign exchange and credit default swaps."
    )
    EXPRESSION = (
        "(interest NEAR(1) rate) AND (rate NEAR(6) swaps) "
        "AND (swaps NEAR(15) derivative)"
    )

    def test_product_credits_the_targeted_sentence_only(self) -> None:
        cache = HitCache()
        bodies = [(DOC, self.TARGETED), ("doc-2", self.SCRAMBLED)]
        for leaf, pattern in (
            ("interest", r"(?i)\binterest\b"),
            ("rate", r"(?i)\brate\b"),
            ("swaps", r"(?i)\bswaps\b"),
            ("derivative", r"(?i)\bderivative\b"),
        ):
            ingest_regex_leaf(
                cache, leaf, pattern, bodies, snapshot_id=SNAP, harvested_at=STAMP
            )
        result = hitcache_evaluate(
            cache, self.EXPRESSION, source="regex", snapshot_id=SNAP
        )
        self.assertEqual(result.documents, frozenset({DOC}))


class LevelSpecimenTests(unittest.TestCase):
    """The plan's named level specimens: cross-section
    co-occurrence, the cross-row table specimen, and the
    header-only hit, each refused at its level."""

    def test_cross_section_cooccurrence_refused(self) -> None:
        body = (
            "<p>Item 1. Business</p><p>The swap is held.</p>"
            "<p>Item 7A. Disclosures</p><p>Risk is discussed.</p>"
        )
        partitions = build_partitions(DOC, body)
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(SlotRef("swap"), SlotRef("partition:section:item-7a")),
            slot_sets=(
                word_set("swap"),
                SlotSet("partition:section:item-7a", SetKind.SPANS, Level.SECTION),
            ),
        )
        sets = {
            "swap": spans_of(html_to_text(body), "swap"),
            "partition:section:item-7a": partitions["partition:section:item-7a"],
        }
        self.assertEqual(evaluate_chain(spec, sets).value, frozenset())

    def test_cross_row_table_specimen_refused(self) -> None:
        same_row = (
            "<table><tr><td>swap</td><td>notional</td></tr>"
            "<tr><td>cap</td><td>200</td></tr></table>"
        )
        cross_row = "<table><tr><td>swap</td></tr><tr><td>notional</td></tr></table>"
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(
                OrderedJoin((SlotRef("swap"), SlotRef("notional")), (2,)),
                SlotRef("partition:table_rows"),
            ),
            slot_sets=(
                word_set("swap"),
                word_set("notional"),
                SlotSet("partition:table_rows", SetKind.SPANS, Level.PARAGRAPH_TABLE),
            ),
        )
        for body, fires in ((same_row, True), (cross_row, False)):
            partitions = build_partitions(DOC, body)
            sets = {
                "swap": spans_of(html_to_text(body), "swap"),
                "notional": spans_of(html_to_text(body), "notional"),
                "partition:table_rows": partitions["partition:table_rows"],
            }
            value = evaluate_chain(spec, sets).value
            self.assertEqual(bool(value), fires, body)

    def test_header_only_hit_refused(self) -> None:
        body = (
            "<p>Table of Contents</p>"
            "<p>Note 4. Derivative Instruments 22</p>"
            "<p>Item 1. Business</p>"
            "<p>Operations are described.</p>"
        )
        partitions = build_partitions(DOC, body)
        self.assertNotIn("partition:section:note-4", partitions)
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(SlotRef("derivative"), SlotRef("partition:sections")),
            slot_sets=(
                word_set("derivative"),
                SlotSet("partition:sections", SetKind.SPANS, Level.SECTION),
            ),
        )
        sets = {
            "derivative": spans_of(html_to_text(body), "derivative"),
            "partition:sections": partitions["partition:sections"],
        }
        # The only derivative occurrence stands in the
        # contents listing — furniture, inside no section.
        self.assertEqual(evaluate_chain(spec, sets).value, frozenset())


if __name__ == "__main__":
    unittest.main()
