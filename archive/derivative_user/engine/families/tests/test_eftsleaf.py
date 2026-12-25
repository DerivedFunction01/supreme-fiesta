"""EFTSLeafIR + syntax validator contract tests: the validator
accepts the recorded valid forms and refuses each named invalid
form with the violated fact named."""

from __future__ import annotations

import unittest

from generator2.cooccurrence import WIDTHS as GENERATOR_NEAR_WIDTHS

from derivative_user.engine.families.eftsleaf import (
    PRICED_WIDTHS,
    EFTSLeafIR,
    LeafRefusedError,
    LockBasis,
    LockState,
    NearLeg,
    PhraseLeg,
    PhraseLock,
    SyntaxFact,
    TokenLeg,
    leaf_anchor,
    validate_leaf,
)


class ValidFormTests(unittest.TestCase):
    def test_priced_widths_match_generator_home(self) -> None:
        self.assertEqual(frozenset(PRICED_WIDTHS), GENERATOR_NEAR_WIDTHS)

    def test_bare_near_accepted_at_every_priced_width(self) -> None:
        for width in PRICED_WIDTHS:
            leaf = EFTSLeafIR(legs=(NearLeg("swap", "designated", width),))
            validate_leaf(leaf)

    def test_phrase_leaf_accepted(self) -> None:
        validate_leaf(EFTSLeafIR(legs=(PhraseLeg("credit default swap"),)))

    def test_ordinary_phrase_text_accepted(self) -> None:
        validate_leaf(
            EFTSLeafIR(legs=(PhraseLeg("derivative contracts ended december 31"),))
        )

    def test_flat_or_series_accepted(self) -> None:
        validate_leaf(EFTSLeafIR(or_series=("swap", "swaps")))
        validate_leaf(
            EFTSLeafIR(or_series=("credit default swap", "credit default swaps"))
        )

    def test_top_level_and_of_legs_accepted(self) -> None:
        leaf = EFTSLeafIR(
            legs=(
                PhraseLeg("credit default swap"),
                NearLeg("entered", "swap", 20),
                TokenLeg("designated"),
            )
        )
        validate_leaf(leaf)

    def test_unpriced_width_with_a_mining_basis_accepted(self) -> None:
        leaf = EFTSLeafIR(legs=(NearLeg("swap", "designated", 25),))
        validate_leaf(leaf, width_basis={25: "mining/query-shapes.md"})


class RefusalTests(unittest.TestCase):
    def assert_refused(self, leaf: EFTSLeafIR, fact: SyntaxFact) -> None:
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(leaf)
        self.assertEqual(caught.exception.fact, fact)

    def test_quoted_phrase_operand_refused(self) -> None:
        # The mechanism population: 118 battery leaves of this
        # shape counted exactly zero on the API.
        self.assert_refused(
            EFTSLeafIR(legs=(NearLeg("credit default swap", "entered", 20),)),
            SyntaxFact.NEAR_OPERAND_NOT_BARE_TOKEN,
        )
        self.assert_refused(
            EFTSLeafIR(legs=(NearLeg("swap", "fair value", 20),)),
            SyntaxFact.NEAR_OPERAND_NOT_BARE_TOKEN,
        )

    def test_or_group_inside_near_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(legs=(NearLeg("(swap OR swaps)", "designated", 20),)),
            SyntaxFact.NEAR_OPERAND_NOT_BARE_TOKEN,
        )
        self.assert_refused(
            EFTSLeafIR(legs=(NearLeg("swap or swaps", "designated", 20),)),
            SyntaxFact.NEAR_OPERAND_NOT_BARE_TOKEN,
        )

    def test_unpriced_width_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(legs=(NearLeg("swap", "designated", 25),)),
            SyntaxFact.NEAR_WIDTH_UNPRICED,
        )

    def test_nested_parentheses_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(legs=(PhraseLeg("(interest rate) swap"),)),
            SyntaxFact.NESTED_PARENTHESES,
        )

    def test_apostrophe_in_phrase_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(legs=(PhraseLeg("the company's swaps"),)),
            SyntaxFact.PHRASE_APOSTROPHE,
        )
        self.assert_refused(
            EFTSLeafIR(legs=(PhraseLeg("the borrowers' swaps"),)),
            SyntaxFact.PHRASE_APOSTROPHE,
        )

    def test_non_ascii_phrase_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(legs=(PhraseLeg("swap — designated"),)),
            SyntaxFact.PHRASE_NON_ASCII,
        )

    def test_brace_placeholder_in_phrase_refused(self) -> None:
        # The v551 repro form: a placeholder inside anchored
        # phrase text expands nowhere and matches nothing.
        self.assert_refused(
            EFTSLeafIR(legs=(PhraseLeg("derivative contracts ended {fy_m1}"),)),
            SyntaxFact.PHRASE_BRACE_PLACEHOLDER,
        )
        self.assert_refused(
            EFTSLeafIR(legs=(PhraseLeg("derivative contracts ended fy_m1}"),)),
            SyntaxFact.PHRASE_BRACE_PLACEHOLDER,
        )

    def test_brace_placeholder_in_or_series_phrase_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(or_series=("derivative contracts ended {fy_m1}",)),
            SyntaxFact.PHRASE_BRACE_PLACEHOLDER,
        )

    def test_hyphen_and_slash_split_tokens_refused(self) -> None:
        self.assert_refused(
            EFTSLeafIR(legs=(TokenLeg("mark-to-market"),)),
            SyntaxFact.TOKEN_SPLIT_HYPHEN,
        )
        self.assert_refused(
            EFTSLeafIR(legs=(TokenLeg("and/or"),)),
            SyntaxFact.TOKEN_SPLIT_SLASH,
        )

    def test_empty_leaf_refused(self) -> None:
        self.assert_refused(EFTSLeafIR(), SyntaxFact.EMPTY_LEAF)


class PhraseLockTests(unittest.TestCase):
    def test_locked_leaf_is_cascade_with_basis_named(self) -> None:
        lock = PhraseLock(LockState.LOCKED, LockBasis.FILING_YEAR_IN_DATE_POSITION)
        self.assertTrue(lock.cascade)
        lock = PhraseLock(LockState.LOCKED, LockBasis.PRESENT_USAGE_WORD)
        self.assertTrue(lock.cascade)

    def test_unlocked_leaf_is_population(self) -> None:
        leaf = EFTSLeafIR(legs=(PhraseLeg("interest rate swap"),))
        self.assertFalse(leaf.lock.cascade)

    def test_locked_without_basis_does_not_construct(self) -> None:
        with self.assertRaises(LeafRefusedError):
            PhraseLock(LockState.LOCKED)

    def test_unlocked_with_basis_does_not_construct(self) -> None:
        with self.assertRaises(LeafRefusedError):
            PhraseLock(LockState.UNLOCKED, LockBasis.PRESENT_USAGE_WORD)


class AnchorRuleTests(unittest.TestCase):
    """The anchoring rule (owner ruling): every emitted leaf
    carries an anchor leg; a stance-only leaf refuses, named."""

    def assert_refused_unanchored(self, leaf: EFTSLeafIR) -> None:
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(leaf)
        self.assertEqual(caught.exception.fact, SyntaxFact.ANCHOR_MISSING)

    def test_owner_example_bare_negation_refused(self) -> None:
        # "do not enter into" with no anchor harvests every
        # negation in the corpus.
        self.assert_refused_unanchored(
            EFTSLeafIR(legs=(PhraseLeg("do not enter into"),))
        )

    def test_modal_leg_alone_refused(self) -> None:
        self.assert_refused_unanchored(EFTSLeafIR(legs=(PhraseLeg("may enter into"),)))

    def test_year_anchor_alone_refused(self) -> None:
        self.assert_refused_unanchored(EFTSLeafIR(legs=(TokenLeg("2020"),)))
        self.assert_refused_unanchored(
            EFTSLeafIR(legs=(PhraseLeg("as of december 31"),))
        )

    def test_unanchored_or_series_refused(self) -> None:
        self.assert_refused_unanchored(EFTSLeafIR(or_series=("may", "might")))

    def test_negation_with_anchor_passes(self) -> None:
        leaf = EFTSLeafIR(
            legs=(
                PhraseLeg("do not enter into"),
                NearLeg("swap", "outstanding", 20),
            )
        )
        validate_leaf(leaf)
        leaf = EFTSLeafIR(
            legs=(PhraseLeg("does not hold"), PhraseLeg("interest rate swaps"))
        )
        validate_leaf(leaf)

    def test_class_leg_only_passes_per_class(self) -> None:
        for leaf in (
            EFTSLeafIR(legs=(TokenLeg("swap"),)),  # IR
            EFTSLeafIR(legs=(PhraseLeg("foreign currency"),)),  # FX
            EFTSLeafIR(legs=(TokenLeg("commodity"),)),  # CP
            EFTSLeafIR(legs=(PhraseLeg("credit default swap"),)),  # CR
            EFTSLeafIR(legs=(TokenLeg("warrant"),)),  # EQ
        ):
            validate_leaf(leaf)

    def test_derivative_core_only_passes(self) -> None:
        validate_leaf(EFTSLeafIR(legs=(TokenLeg("derivative"),)))
        validate_leaf(EFTSLeafIR(legs=(PhraseLeg("derivative instruments"),)))
        validate_leaf(EFTSLeafIR(legs=(NearLeg("hedged", "positions", 15),)))

    def test_loose_anchor_near_shapes_refused(self) -> None:
        # The owner's banned shapes, one specimen each; a priced
        # width keeps syntax green, isolating the anchoring rule.
        for leaf in (
            # swap NEAR rate — the ir.near_ir_swap form: a class
            # token against a phrase fragment.
            EFTSLeafIR(legs=(NearLeg("swap", "rate", 20),)),
            # rate NEAR value — the interest/rate NEAR value form:
            # no anchor token on either side.
            EFTSLeafIR(legs=(NearLeg("rate", "value", 20),)),
            # swap NEAR value — the ir.near_swap_fv form: a class
            # token against a value token.
            EFTSLeafIR(legs=(NearLeg("swap", "value", 20),)),
            # swap NEAR a second derivative core — two generic
            # cores chained, no content operand.
            EFTSLeafIR(legs=(NearLeg("swap", "hedge", 20),)),
            EFTSLeafIR(legs=(NearLeg("forward", "options", 15),)),
            # The bare-year specimen moved to the dedicated
            # year-operand test (ANCHOR_YEAR_OPERAND).
        ):
            self.assert_refused_unanchored(leaf)

    def test_generic_operand_chains_refused(self) -> None:
        # Lane 14's loose-anchor census form (iii): an anchor
        # token against a generic core is the loose class.
        for leaf in (
            EFTSLeafIR(legs=(NearLeg("swap", "agreement", 20),)),
            EFTSLeafIR(legs=(NearLeg("swap", "credit", 20),)),
            EFTSLeafIR(legs=(NearLeg("swap", "interest", 20),)),
        ):
            self.assert_refused_unanchored(leaf)

    def test_year_operand_near_refuses_the_leaf(self) -> None:
        # Lane 14's form (i): a bare year as any NEAR operand
        # refuses the leaf at authoring time.
        leaf = EFTSLeafIR(
            legs=(
                PhraseLeg("interest rate swaps"),
                NearLeg("swap", "2024", 20),
            )
        )
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(leaf)
        self.assertEqual(caught.exception.fact, SyntaxFact.ANCHOR_YEAR_OPERAND)

    def test_near_with_content_operand_still_anchors(self) -> None:
        # The ban is on the chain's second operand, not on NEAR
        # itself: an anchor token against genuine content anchors.
        for leaf in (
            EFTSLeafIR(legs=(NearLeg("swap", "designated", 20),)),
            EFTSLeafIR(legs=(NearLeg("swap", "outstanding", 20),)),
            EFTSLeafIR(legs=(NearLeg("hedged", "positions", 15),)),
            # The carve-back pair's leg: notional is derivative-
            # specific content, so swap anchors against it.
            EFTSLeafIR(legs=(NearLeg("swap", "notional", 20),)),
        ):
            validate_leaf(leaf)

    def test_notional_is_content_never_an_anchor(self) -> None:
        # Notional contents an anchored leg; it is not itself
        # an anchor term, so notional x value carries no anchor.
        self.assert_refused_unanchored(
            EFTSLeafIR(legs=(NearLeg("notional", "value", 20),))
        )

    def test_b_zero_shape_requires_the_nonuse_role(self) -> None:
        # Lane 14's third form: a zero/none NEAR operand with a
        # value form refuses as evidence; re-roled, it validates.
        legs = (
            NearLeg("swap", "designated", 20),
            NearLeg("zero", "value", 20),
        )
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(EFTSLeafIR(legs=legs))
        self.assertEqual(caught.exception.fact, SyntaxFact.NONUSE_ROLE_REQUIRED)
        validate_leaf(EFTSLeafIR(legs=legs, role="nonuse"))
        for zero_form in (NearLeg("none", "fv", 20), NearLeg("0", "fair", 20)):
            leaf = EFTSLeafIR(legs=(NearLeg("swap", "designated", 20), zero_form))
            with self.assertRaises(LeafRefusedError) as caught:
                validate_leaf(leaf)
            self.assertEqual(caught.exception.fact, SyntaxFact.NONUSE_ROLE_REQUIRED)

    def test_leaf_anchor_names_the_carried_term(self) -> None:
        self.assertEqual(
            leaf_anchor(EFTSLeafIR(legs=(PhraseLeg("credit default swap"),))),
            "credit default swap",
        )
        self.assertEqual(
            leaf_anchor(EFTSLeafIR(legs=(NearLeg("entered", "swap", 20),))),
            "swap",
        )
        self.assertIsNone(
            leaf_anchor(EFTSLeafIR(legs=(PhraseLeg("do not enter into"),)))
        )


if __name__ == "__main__":
    unittest.main()
