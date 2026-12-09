"""TemplateIR contract tests: the recorded template forms express
without loss; the IR's vocabularies are pinned in full here, and
the generator-side specimens construct against the greenfield
generator's landed homes (never imported by the IR itself).
"""

from __future__ import annotations

import unittest

from derivative_user.engine.families.twostage import (
    ATOM_KINDS,
    FORM_SLOTS,
    AnchorKind,
    NodeKind,
    ParadigmRef,
    Slot,
    SlotRole,
    StructureForm,
    StructureTemplate,
    SubjectClass,
    TemplateError,
    TemplateNode,
    YearComponent,
    YearRelation,
    substitute,
)
from generator2.contracts import RiskClass
from generator2.cooccurrence import (
    AndExpr,
    CooccurrenceSpec,
    LegExpr,
    NearPair,
    NotExpr,
)
from generator2.stock.paradigms import ParadigmForm, ParadigmRecord


class VocabularyStandingTests(unittest.TestCase):
    """The two vocabularies' former alignment homes were the revival
    generator's atoms/paradigms modules, disowned with that build.
    The greenfield generator carries neither set (its paradigm stock
    attests base/third_singular/past plus the negation pairs'
    present/plural; its slot taxonomy is the fill-mechanism axis),
    so both stand compiler-owned and are pinned in full here: any
    change to either is a deliberate, visible act."""

    def test_atom_kinds_pinned_in_full(self) -> None:
        self.assertEqual(
            ATOM_KINDS,
            frozenset(
                {
                    "subject",
                    "entity",
                    "counterparty",
                    "verb",
                    "time",
                    "instrument",
                    "amount",
                    "location",
                    "purpose",
                    "designation",
                    "standard",
                    "metric",
                    "clause",
                    "list",
                }
            ),
        )

    def test_form_slots_pinned_in_full(self) -> None:
        self.assertEqual(
            FORM_SLOTS,
            (
                "base",
                "third_singular",
                "past",
                "past_participle",
                "present_participle",
            ),
        )


class QueryTreeNodeTests(unittest.TestCase):
    def test_every_query_tree_kind_constructs(self) -> None:
        leaf = TemplateNode.term("swap", "swaps")
        tree = TemplateNode.and_(
            TemplateNode.near(leaf, TemplateNode.term("designated"), 20),
            TemplateNode.not_(TemplateNode.phrase("not designated")),
            TemplateNode.or_(
                TemplateNode.term("notional"), TemplateNode.term("outstanding")
            ),
        )
        self.assertEqual(tree.kind, NodeKind.AND)
        counted = TemplateNode.count_at_least(tree, 5)
        self.assertEqual(counted.threshold, 5)
        relative = TemplateNode.rel_at_least(tree, 25.0)
        self.assertEqual(relative.percent, 25.0)

    def test_count_threshold_below_one_refused(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode.count_at_least(TemplateNode.term("swap"), 0)

    def test_near_needs_two_operands_and_a_width(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode(
                kind=NodeKind.NEAR, children=(TemplateNode.term("swap"),), width=20
            )
        with self.assertRaises(TemplateError):
            TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term("x"), 0)


class SlotFormTests(unittest.TestCase):
    def test_old2_slot_array_is_one_sequence(self) -> None:
        sequence = TemplateNode.sequence(
            Slot("time_prefix", "time", SlotRole.TIME, required=False),
            Slot("year_anchor", "time", SlotRole.ANCHOR),
            Slot("subject", "subject", SlotRole.SUBJECT),
            Slot("optional_aux_neg", "verb", SlotRole.AUX_NEG, required=False),
            Slot("verb", "verb", SlotRole.VERB),
            Slot("optional_adj", "clause", SlotRole.MODIFIER, required=False),
            Slot("glue_words", "clause", SlotRole.GLUE, required=False),
            Slot("instrument_prefix", "instrument", SlotRole.INSTRUMENT),
            Slot("derivative_core", "instrument", SlotRole.INSTRUMENT),
        )
        self.assertEqual(sequence.kind, NodeKind.SEQUENCE)
        self.assertEqual(len(sequence.children), 9)

    def test_slot_kind_outside_vocabulary_refused(self) -> None:
        with self.assertRaises(TemplateError):
            Slot("x", "not-a-kind", SlotRole.SUBJECT)

    def test_subject_prefixed_verb_template(self) -> None:
        paradigm = ParadigmRecord(
            lexeme="enter",
            roles=(),
            forms={
                "base": ParadigmForm("enter", "held fixture corpus"),
                "third_singular": ParadigmForm("enters", "held fixture corpus"),
                "past": ParadigmForm("entered", "held fixture corpus"),
                "past_participle": ParadigmForm("entered", "held fixture corpus"),
                "present_participle": ParadigmForm(
                    "entering", "held fixture corpus"
                ),
            },
        )
        prefixed = TemplateNode.sequence(
            Slot("subject", "subject", SlotRole.SUBJECT),
            Slot(
                "verb",
                "verb",
                SlotRole.VERB,
                paradigm=ParadigmRef(
                    lexeme=paradigm.lexeme,
                    form_slot="past",
                    surface=paradigm.form("past").text,
                    attestation=paradigm.form("past").attestation,
                ),
            ),
        )
        # The recorded form: the prefixed phrase as one NEAR
        # operand against the instrument token at width 35.
        probe = TemplateNode.near(prefixed, TemplateNode.term("swap", "swaps"), 35)
        self.assertEqual(probe.width, 35)
        verb_slot = prefixed.children[1].slot
        assert verb_slot is not None and verb_slot.paradigm is not None
        self.assertEqual(verb_slot.paradigm.surface, "entered")

    def test_paradigm_ref_names_a_real_form_slot(self) -> None:
        with self.assertRaises(TemplateError):
            ParadigmRef(
                lexeme="enter",
                form_slot="future_perfect",
                surface="will have entered",
                attestation="held fixture corpus",
            )

    def test_paradigm_on_a_non_verb_slot_refused(self) -> None:
        with self.assertRaises(TemplateError):
            Slot(
                "subject",
                "subject",
                SlotRole.SUBJECT,
                paradigm=ParadigmRef(
                    lexeme="enter",
                    form_slot="base",
                    surface="enter",
                    attestation="held fixture corpus",
                ),
            )


class AnchorSetTests(unittest.TestCase):
    def _anchor_set(self) -> TemplateNode:
        instrument = TemplateNode.slot_node(
            Slot("instrument", "instrument", SlotRole.INSTRUMENT, binds="instrument")
        )
        return TemplateNode.and_(
            TemplateNode.near(instrument, TemplateNode.term("notional"), 20),
            TemplateNode.near(instrument, TemplateNode.term("designated"), 20),
            TemplateNode.near(instrument, TemplateNode.term("outstanding"), 35),
        )

    def test_substitution_slot_expands_and_anchors_ride(self) -> None:
        expanded = substitute(
            self._anchor_set(), {"instrument": TemplateNode.phrase("callable swap")}
        )
        for child in expanded.children:
            self.assertEqual(child.children[0].kind, NodeKind.PHRASE)
            self.assertEqual(child.children[0].text, "callable swap")
        anchors = [child.children[1].terms for child in expanded.children]
        self.assertEqual(anchors, [("notional",), ("designated",), ("outstanding",)])

    def test_unbound_slots_pass_through(self) -> None:
        original = self._anchor_set()
        self.assertEqual(substitute(original, {}), original)


class CpMatrixCellTests(unittest.TestCase):
    def test_single_token_specific_bare_near_cell(self) -> None:
        cell = TemplateNode.near(
            TemplateNode.term("commodity"), TemplateNode.term("futures"), 15
        )
        self.assertEqual(cell.width, 15)
        self.assertEqual(cell.children[0].terms, ("commodity",))


class StructureTemplateTests(unittest.TestCase):
    def test_direct_form_as_year(self) -> None:
        template = StructureTemplate(
            tag="AS_YEAR",
            subject_class=SubjectClass.STRICT,
            anchor_kind=AnchorKind.DATE_STATE,
            year=YearComponent.RELEVANT,
            form=StructureForm.DIRECT,
            probe=TemplateNode.near(
                TemplateNode.term("swap", "swaps"),
                TemplateNode.term("outstanding"),
                20,
            ),
        )
        self.assertEqual(template.form, StructureForm.DIRECT)

    def test_composite_three_ended_form_mat_fut_nv(self) -> None:
        instrument = TemplateNode.term("swap", "swaps")
        template = StructureTemplate(
            tag="MAT_FUT_NV",
            subject_class=SubjectClass.STRICT,
            anchor_kind=AnchorKind.MATURITY,
            year=YearComponent.FUTURE,
            form=StructureForm.COMPOSITE,
            probe=TemplateNode.and_(
                TemplateNode.near(
                    instrument, TemplateNode.term("matures", "maturity"), 20
                ),
                TemplateNode.near(instrument, TemplateNode.term("notional"), 20),
            ),
        )
        assert template.probe is not None
        self.assertEqual(template.probe.kind, NodeKind.AND)

    def test_contingent_only_table_carries_reason_and_no_probe(self) -> None:
        template = StructureTemplate(
            tag="TABLE",
            subject_class=SubjectClass.ANY,
            anchor_kind=None,
            year=None,
            form=StructureForm.CONTINGENT,
            contingent_reason=(
                "fires off a structural token in linearized table "
                "text; EFTS cannot see table structure or the token"
            ),
        )
        self.assertIsNone(template.probe)
        with self.assertRaises(TemplateError):
            StructureTemplate(
                tag="TABLE",
                subject_class=SubjectClass.ANY,
                anchor_kind=None,
                year=None,
                form=StructureForm.CONTINGENT,
                probe=TemplateNode.term("swap"),
                contingent_reason="a probe would invent its form",
            )

    def test_paragraph_view_is_a_rollup_node(self) -> None:
        fvy = TemplateNode.near(
            TemplateNode.term("swap"), TemplateNode.term("value"), 20
        )
        view = StructureTemplate(
            tag="POSDQ",
            subject_class=SubjectClass.ANY,
            anchor_kind=None,
            year=None,
            form=StructureForm.VIEW,
            probe=TemplateNode.or_(fvy, fvy),
        )
        assert view.probe is not None
        self.assertEqual(view.probe.kind, NodeKind.OR)
        with self.assertRaises(TemplateError):
            StructureTemplate(
                tag="POSDQ",
                subject_class=SubjectClass.ANY,
                anchor_kind=None,
                year=None,
                form=StructureForm.VIEW,
                probe=TemplateNode.term("swap"),
            )


class CooccurrenceMirrorTests(unittest.TestCase):
    """A generator2 CooccurrenceSpec mirrors as a query form:
    position legs are class leaves under AND, an absent leg is a
    NOT over its class leaf, a mention leg contributes no node,
    and a NearPair is a NEAR node whose operands are leaves."""

    def test_spec_mirrors_without_loss(self) -> None:
        spec = CooccurrenceSpec(
            root=AndExpr(
                (
                    LegExpr(RiskClass.IR, "position"),
                    LegExpr(RiskClass.FX, "position"),
                    LegExpr(RiskClass.CP, "mention"),
                    NotExpr(LegExpr(RiskClass.CR, "position")),
                )
            ),
            near_pairs=(NearPair("ir", "fx", 20),),
        )
        classes = (RiskClass.IR, RiskClass.FX, RiskClass.CP, RiskClass.CR)
        class_leaf = {cls: TemplateNode.term(cls.value) for cls in classes}
        parts: list[TemplateNode] = []
        assert isinstance(spec.root, AndExpr)
        for child in spec.root.children:
            if isinstance(child, LegExpr) and child.presence == "position":
                parts.append(class_leaf[child.risk_class])
            elif isinstance(child, NotExpr):
                assert isinstance(child.child, LegExpr)
                parts.append(TemplateNode.not_(class_leaf[child.child.risk_class]))
            # A mention leg names its class without positioning it:
            # it contributes no node to the mirror.
        parts += [
            TemplateNode.near(
                TemplateNode.term(pair.a), TemplateNode.term(pair.b), pair.width
            )
            for pair in spec.near_pairs
        ]
        mirror = TemplateNode.and_(*parts)
        self.assertEqual(mirror.kind, NodeKind.AND)
        near_nodes = [c for c in mirror.children if c.kind is NodeKind.NEAR]
        self.assertEqual(len(near_nodes), 1)
        self.assertEqual(near_nodes[0].width, 20)


class YearCompareTests(unittest.TestCase):
    """F1: the year obligation lives inside the node tree."""

    def test_floor_against_the_bound_year_anchor(self) -> None:
        # The structures' priced form: the statement's year
        # element at or after the bound year anchor (no literal
        # operand — the anchor supplies the year at evaluation).
        node = TemplateNode.year_compare(
            TemplateNode.term("2024", "2025"), YearRelation.AT_LEAST
        )
        self.assertEqual(node.kind, NodeKind.YEAR_COMPARE)
        self.assertIsNone(node.year)
        self.assertEqual(node.relation, YearRelation.AT_LEAST)

    def test_literal_year_operand(self) -> None:
        # The era-bound form: designated prices from 2001 — the
        # statement's year element at or after the literal 2001.
        node = TemplateNode.year_compare(
            TemplateNode.slot_node(
                Slot("year_anchor", "time", SlotRole.ANCHOR, binds="year")
            ),
            YearRelation.AT_LEAST,
            year=2001,
        )
        self.assertEqual(node.year, 2001)

    def test_relation_is_required(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode(
                kind=NodeKind.YEAR_COMPARE,
                children=(TemplateNode.term("2024"),),
            )

    def test_exactly_one_element_child(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode.year_compare(
                TemplateNode.and_(TemplateNode.term("2024"), TemplateNode.term("2025")),
                YearRelation.AT_LEAST,
            )
        with self.assertRaises(TemplateError):
            TemplateNode(
                kind=NodeKind.YEAR_COMPARE,
                children=(),
                relation=YearRelation.AT_LEAST,
            )

    def test_year_operand_is_a_year(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode.year_compare(
                TemplateNode.term("2024"), YearRelation.AT_LEAST, year=24
            )

    def test_substitute_carries_the_comparison(self) -> None:
        node = TemplateNode.year_compare(
            TemplateNode.slot_node(
                Slot("year_anchor", "time", SlotRole.ANCHOR, binds="year")
            ),
            YearRelation.AT_LEAST,
        )
        expanded = substitute(node, {"year": TemplateNode.term("2001")})
        self.assertEqual(expanded.kind, NodeKind.YEAR_COMPARE)
        self.assertEqual(expanded.relation, YearRelation.AT_LEAST)
        self.assertEqual(expanded.children[0].terms, ("2001",))


class DistinctCountTests(unittest.TestCase):
    """F2: COUNT in its distinct form — the >=2-distinct-anchor
    tier as a node, its distinctness pinned at construction."""

    def _probes(self) -> tuple[TemplateNode, ...]:
        return (
            TemplateNode.near(
                TemplateNode.term("swap"), TemplateNode.term("notional"), 20
            ),
            TemplateNode.near(
                TemplateNode.term("swap"), TemplateNode.term("designated"), 20
            ),
            TemplateNode.near(
                TemplateNode.term("swap"), TemplateNode.term("outstanding"), 20
            ),
        )

    def test_two_distinct_anchors_construct(self) -> None:
        node = TemplateNode.count_distinct(self._probes(), 2)
        self.assertEqual(node.kind, NodeKind.COUNT)
        self.assertTrue(node.distinct)
        self.assertEqual(node.threshold, 2)
        self.assertEqual(len(node.children), 3)

    def test_one_child_is_not_the_distinct_form(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode.count_distinct(self._probes()[:1], 1)

    def test_threshold_one_is_a_union_not_a_count(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode.count_distinct(self._probes(), 1)

    def test_threshold_above_children_unsatisfiable(self) -> None:
        with self.assertRaises(TemplateError):
            TemplateNode.count_distinct(self._probes()[:2], 3)

    def test_same_anchor_twice_is_the_double_count_refused(self) -> None:
        probes = self._probes()
        with self.assertRaises(TemplateError):
            TemplateNode.count_distinct((probes[0], probes[0], probes[1]), 2)

    def test_plain_count_keeps_its_single_child_shape(self) -> None:
        node = TemplateNode.count_at_least(TemplateNode.term("swap"), 5)
        self.assertFalse(node.distinct)
        with self.assertRaises(TemplateError):
            TemplateNode(
                kind=NodeKind.COUNT,
                children=self._probes()[:2],
                threshold=2,
            )


if __name__ == "__main__":
    unittest.main()
