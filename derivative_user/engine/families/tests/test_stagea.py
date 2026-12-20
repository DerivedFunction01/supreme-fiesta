"""Stage A lowering: pinning tests. The derivations, the refusal
specimens, the CSE canonical key, the governed product's gate,
the firing plan's ordering, and the population reconciliation."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    NearLeg,
    PhraseLeg,
    TokenLeg,
)
from derivative_user.engine.families.stagea import (
    LoweringError,
    canonical_key,
    chain_legs,
    leg_key,
    lower_battery,
    parse_query,
    parsed_to_leaf,
    refusal_facts,
    register_pattern_legs,
)
from derivative_user.engine.families.stagea_nodes import (
    build_firing_plan,
    governed_product,
    lower_node,
    lower_structure,
)
from derivative_user.engine.families.twostage import (
    AnchorKind,
    Slot,
    SlotRole,
    StructureForm,
    StructureTemplate,
    SubjectClass,
    TemplateNode,
    YearComponent,
    YearRelation,
)

SNAPSHOT = Path(__file__).resolve().parent / "stage-a-population.json"


def _snapshot() -> dict:
    return json.loads(SNAPSHOT.read_text())


class ParserTests(unittest.TestCase):
    def test_flat_forms_parse(self):
        parsed = parse_query('"fair value" AND swap NEAR(20) value')
        self.assertEqual(len(parsed.parts), 2)
        parsed = parse_query("derivative OR derivatives")
        self.assertEqual(parsed.or_series, ("derivative", "derivatives"))

    def test_quoted_near_operand_never_assembles(self):
        parsed = parse_query('"interest rate" NEAR(6) swap')
        with self.assertRaises(LoweringError) as caught:
            parsed_to_leaf(parsed)
        self.assertEqual(caught.exception.fact, "near-operand-not-bare-token")

    def test_non_flat_part_refuses(self):
        with self.assertRaises(LoweringError) as caught:
            parse_query("swap NEAR(20) (fair value)")
        self.assertEqual(caught.exception.fact, "not-a-flat-form")


class DerivationTests(unittest.TestCase):
    def test_section4_worked_specimen(self):
        parsed = parse_query('"interest rate swap" NEAR(6) "notional amount"')
        part = parsed.parts[0]
        self.assertEqual(
            [leg_key(leg) for leg in chain_legs(part)],
            [
                "near(interest,rate,1)",
                "near(rate,swap,1)",
                "near(amount,notional,1)",
                "near(notional,swap,6)",
            ],
        )

    def test_register_pattern_form(self):
        parsed = parse_query('"interest rate" NEAR(6) swap')
        legs = register_pattern_legs(parsed.parts[0])
        self.assertEqual(
            [leg_key(leg) for leg in legs],
            ["phrase(interest rate)", "near(rate,swap,6)"],
        )

    def test_both_operands_quoted_refuses(self):
        parsed = parse_query('"interest rate swap" NEAR(30) "notional amount"')
        with self.assertRaises(LoweringError) as caught:
            register_pattern_legs(parsed.parts[0])
        self.assertEqual(caught.exception.fact, "both-operands-quoted")

    def test_function_word_head_refuses(self):
        parsed = parse_query('"entered into" NEAR(35) swap')
        with self.assertRaises(LoweringError) as caught:
            register_pattern_legs(parsed.parts[0])
        self.assertEqual(caught.exception.fact, "phrase-head-is-a-function-word")


class CanonicalKeyTests(unittest.TestCase):
    def _leaf(self) -> EFTSLeafIR:
        return EFTSLeafIR(
            legs=(NearLeg("swap", "notional", 20), PhraseLeg("interest rate"))
        )

    def test_leg_and_operand_order_do_not_change_the_key(self):
        leaf = self._leaf()
        shuffled = EFTSLeafIR(
            legs=(PhraseLeg("interest rate"), NearLeg("notional", "swap", 20))
        )
        eras = ("fas133", "fas161", "offsetting_asu", "pre2001")
        self.assertEqual(
            canonical_key(leaf, provenance="x", cls="ir", eras=eras),
            canonical_key(shuffled, provenance="x", cls="ir", eras=eras),
        )

    def test_provenance_class_and_era_change_the_key(self):
        leaf = self._leaf()
        base = canonical_key(leaf, provenance="x", cls="ir", eras=("pre2001",))
        self.assertNotEqual(
            base, canonical_key(leaf, provenance="y", cls="ir", eras=("pre2001",))
        )
        self.assertNotEqual(
            base, canonical_key(leaf, provenance="x", cls="fx", eras=("pre2001",))
        )
        self.assertNotEqual(
            base,
            canonical_key(leaf, provenance="x", cls="ir", eras=("fas133",)),
        )


class NodeLoweringTests(unittest.TestCase):
    def test_product_form_refuses(self):
        node = TemplateNode.near(
            TemplateNode.or_(TemplateNode.term("swap"), TemplateNode.term("forward")),
            TemplateNode.term("notional"),
            20,
        )
        result = lower_node(node, name="specimen", cls="ir")
        self.assertEqual(result.refusals[0].facts, ("product-form",))

    def test_temporal_leg_alone_refuses_subset_bound(self):
        node = TemplateNode.year_compare(
            TemplateNode.term("year"), YearRelation.AT_LEAST
        )
        result = lower_node(node, name="specimen", cls="ir")
        self.assertEqual(result.refusals[0].facts, ("temporal-subset-bound",))

    def test_year_compare_rides_its_compound(self):
        node = TemplateNode.and_(
            TemplateNode.near(
                TemplateNode.term("swap"), TemplateNode.term("notional"), 20
            ),
            TemplateNode.year_compare(TemplateNode.term("year"), YearRelation.AT_LEAST),
        )
        result = lower_node(node, name="specimen", cls="ir")
        self.assertEqual(len(result.compositions), 1)
        obligations = " ".join(result.compositions[0].obligations)
        self.assertIn("terminal hop", obligations)
        self.assertIn("all three", obligations)

    def test_distinct_count_composition(self):
        probes = [
            TemplateNode.near(TemplateNode.term("swap"), TemplateNode.term(anchor), 20)
            for anchor in ("notional", "designated", "outstanding")
        ]
        result = lower_node(
            TemplateNode.count_distinct(probes, 2), name="gate", cls="ir"
        )
        self.assertEqual(result.compositions[0].kind, "count-distinct")
        self.assertEqual(result.compositions[0].threshold, 2)
        self.assertEqual(len(result.leaves), 3)

    def test_unanchored_phrase_refuses(self):
        result = lower_node(
            TemplateNode.phrase("accelerated share repurchase"),
            name="specimen",
            cls="eq",
        )
        self.assertEqual(result.refusals[0].facts, ("anchor-missing",))

    def test_brace_placeholder_phrase_refuses(self):
        result = lower_node(
            TemplateNode.phrase("derivative contracts ended {fy_m1}"),
            name="specimen",
            cls="gen",
        )
        self.assertEqual(result.leaves, ())
        self.assertEqual(result.refusals[0].facts, ("phrase-brace-placeholder",))

    def test_nd3l_sequence_is_one_path(self):
        node = TemplateNode.sequence(
            Slot("negation", "clause", SlotRole.AUX_NEG),
            Slot("instrument", "instrument", SlotRole.INSTRUMENT),
            Slot("designation", "designation", SlotRole.ANCHOR),
        )
        result = lower_node(node, name="nd3l", cls="gen")
        self.assertEqual(len(result.compositions), 1)
        composition = result.compositions[0]
        self.assertEqual(composition.kind, "path")
        self.assertEqual(composition.members, ("negation", "instrument", "designation"))
        self.assertIn("never distributed", " ".join(composition.obligations))

    def test_callable_cms_draw_leaf_for_leaf(self):
        node = TemplateNode.near(
            TemplateNode.phrase("constant maturity swap"),
            TemplateNode.term("notional"),
            20,
        )
        result = lower_node(node, name="cms", cls="ir")
        self.assertEqual(len(result.leaves), 1)
        self.assertEqual(
            [leg_key(leg) for leg in result.leaves[0].leaf.legs],
            ["phrase(constant maturity swap)", "near(notional,swap,20)"],
        )

    def test_participating_forward_compound(self):
        node = TemplateNode.and_(
            TemplateNode.phrase("participating forward"),
            TemplateNode.near(
                TemplateNode.term("forward"), TemplateNode.term("notional"), 20
            ),
        )
        result = lower_node(node, name="pf", cls="gen")
        self.assertEqual(len(result.leaves), 2)
        self.assertEqual(result.compositions[0].kind, "and")


class GovernedProductTests(unittest.TestCase):
    def _legs(self, core: str):
        return (
            NearLeg("interest", "rate", 1),
            NearLeg("rate", core, 6),
            NearLeg(core, "derivative", 15),
        )

    def test_strict_core_cell_lowers(self):
        cells, refusals = governed_product(
            ("swap",), self._legs, cls="ir", provenance="t8"
        )
        self.assertEqual(len(cells), 1)
        self.assertEqual(refusals, ())
        self.assertEqual(cells[0].kind, "product-cell")
        self.assertEqual(
            list(cells[0].members),
            [
                "near(interest,rate,1)",
                "near(rate,swap,6)",
                "near(derivative,swap,15)",
            ],
        )

    def test_loose_and_unmeasured_cores_refuse(self):
        cells, refusals = governed_product(
            ("option", "swaption"), self._legs, cls="ir", provenance="t8"
        )
        self.assertEqual(cells, ())
        self.assertEqual(
            [r.facts for r in refusals],
            [("product-loose-core",), ("product-unmeasured-core",)],
        )


class FiringPlanTests(unittest.TestCase):
    def test_shared_legs_fire_first_and_cap_splits_price(self):
        from derivative_user.engine.families.stagea import CompiledLeaf

        def leaf(source: str, legs) -> CompiledLeaf:
            ir = EFTSLeafIR(legs=legs)
            return CompiledLeaf(
                leaf=ir,
                key=canonical_key(ir, provenance=source, cls="ir", eras=("pre2001",)),
                provenance=source,
                source_id=source,
                cls="ir",
                eras=("pre2001",),
                disposition="lowers-clean",
            )

        shared = NearLeg("swap", "notional", 20)
        leaves = (
            leaf("a", (shared, TokenLeg("swap"))),
            leaf("b", (shared,)),
            leaf("c", (NearLeg("swap", "outstanding", 20),)),
        )
        counts = {
            "a": {"total": 5, "capped": False},
            "b": {"total": 7, "capped": True},
            "c": {"total": 3, "capped": False},
        }
        plan = build_firing_plan(leaves, (), (), counts)
        first = plan["entries"][0]
        self.assertEqual(first["leg"], "near(notional,swap,20)")
        self.assertTrue(first["shared"])
        self.assertIn("cap_split", first)
        self.assertEqual(plan["distinct_legs"], 3)


class BZeroComplementTests(unittest.TestCase):
    def test_bzero_shape_validates_only_under_the_nonuse_role(self):
        legs = (PhraseLeg("fair value"), NearLeg("none", "value", 10))
        evidence = EFTSLeafIR(legs=legs, role="evidence")
        nonuse = EFTSLeafIR(legs=legs, role="nonuse")
        self.assertIn("nonuse-role-required", refusal_facts(evidence))
        self.assertNotIn("nonuse-role-required", refusal_facts(nonuse))
        self.assertIn("anchor-missing", refusal_facts(nonuse))


class StructureLoweringTests(unittest.TestCase):
    def test_year_probe_carries_its_obligation_off_the_node(self):
        template = StructureTemplate(
            tag="NVY",
            subject_class=SubjectClass.ANY,
            anchor_kind=AnchorKind.VALUE_NOTIONAL,
            year=YearComponent.RELEVANT,
            form=StructureForm.DIRECT,
            probe=TemplateNode.and_(
                TemplateNode.near(
                    TemplateNode.term("swap"), TemplateNode.term("notional"), 35
                ),
                TemplateNode.year_compare(
                    TemplateNode.term("year"), YearRelation.AT_LEAST
                ),
            ),
        )
        result = lower_structure(template)
        obligations = " ".join(result.compositions[0].obligations)
        self.assertIn("terminal hop", obligations)

    def test_contingent_refuses_with_its_fact(self):
        template = StructureTemplate(
            tag="TABLE",
            subject_class=SubjectClass.ANY,
            anchor_kind=None,
            year=None,
            form=StructureForm.CONTINGENT,
            contingent_reason="table structure is invisible to EFTS",
        )
        result = lower_structure(template)
        self.assertEqual(
            result.refusals[0].facts, ("syntax:table-structure-invisible",)
        )


class PopulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = lower_battery(_snapshot())

    def test_battery_reconciles_to_478(self):
        result = self.result
        battery_ids = {entry["id"] for entry in _snapshot()["battery"]}
        emitted = {leaf.source_id for leaf in result.leaves}
        composed = {comp.name for comp in result.compositions}
        refused = {refusal.source_id for refusal in result.refusals}
        material = {named.name for named in result.sets} & battery_ids
        accounted = emitted | composed | refused | material | set(result.withdrawn)
        self.assertEqual(accounted, battery_ids)
        self.assertEqual(len(result.leaves), 298)
        self.assertEqual(len(result.refusals), 104)
        self.assertEqual(len(result.withdrawn), 21)

    def test_successors_emit_but_the_two_cr_pairs(self):
        emitted = {leaf.source_id for leaf in self.result.leaves}
        refused = {refusal.source_id for refusal in self.result.refusals}
        successors = {row["supersedes"] for row in _snapshot()["successors"]}
        self.assertEqual(
            successors - emitted, {"cr.near_ref_entity", "cr.near_ref_obligation"}
        )
        self.assertTrue({"cr.near_ref_entity", "cr.near_ref_obligation"} <= refused)

    def test_the_five_new_reexpressions(self):
        by_source = {leaf.source_id: leaf for leaf in self.result.leaves}
        self.assertEqual(
            [leg_key(leg) for leg in by_source["ir.near_ir_swap"].leaf.legs],
            ["phrase(interest rate)", "near(rate,swap,6)"],
        )
        self.assertEqual(
            [leg_key(leg) for leg in by_source["fx.near_fx_notional"].leaf.legs],
            ["phrase(foreign exchange)", "near(exchange,notional,20)"],
        )
        composed = {comp.name for comp in self.result.compositions}
        self.assertTrue(
            {"ir.near_swap_fv", "cp.near_comm_fv", "ir.nd_swap_near35_fv"} <= composed
        )

    def test_width_basis_leaf_emits(self):
        emitted = {leaf.source_id for leaf in self.result.leaves}
        self.assertIn("ir.nu_nil_swaps_last", emitted)

    def test_zero_fv_family_is_withdrawn_marker_material(self):
        self.assertTrue(
            {"gen.zero_fv_none", "gen.zero_fv_nil", "gen.zero_fv_0"}
            <= set(self.result.withdrawn)
        )
        kinds = {named.name: named.kind for named in self.result.sets}
        self.assertEqual(kinds["gen.zero_fv_none"], "nonuse-marker")


if __name__ == "__main__":
    unittest.main()
