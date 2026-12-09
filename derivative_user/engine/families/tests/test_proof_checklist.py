"""The 14-condition specimen checklist, executed entire: one
class per condition of the adopted evaluation, each pinning the
machinery behavior its verdict in the step record cites. Where
an owner ruling supersedes the evaluation's form (condition 4),
the test pins the ruled form that stands in its place.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from derivative_user.engine.families import proof, proofchains, proofplan
from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Level,
    OrderedJoin,
    SetKind,
    SlotRef,
    SlotSet,
    TargetState,
    Within,
    evaluate_chain,
)
from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    LeafRefusedError,
    NearLeg,
    PhraseLeg,
    SyntaxFact,
    TokenLeg,
    validate_leaf,
)
from derivative_user.engine.families.stagea import canonical_key
from derivative_user.engine.families.stageb import run_chain
from derivative_user.engine.families.twostage import (
    NodeKind,
    TemplateNode,
    YearRelation,
)

COMPILED_PATH = Path(__file__).resolve().parents[4] / "census" / "stage-a-compiled.json"


def para(*sentences: str) -> str:
    return "<p>" + " ".join(sentences) + "</p>"


def fires(chain, body: str) -> bool:
    compiled = proofplan.load_compiled(COMPILED_PATH)
    store = proof.build_batch([("doc-1", body)], proof.all_slot_patterns(compiled))
    try:
        return "doc-1" in run_chain(chain, store.provider()).documents
    finally:
        store.close()


def word_set(name: str) -> SlotSet:
    return SlotSet(name, SetKind.SPANS, Level.WORD)


def spans_of(text: str, phrase: str, doc: str = "doc-1") -> frozenset:
    tokens = [t.strip(".,;:").lower() for t in text.split()]
    words = [w.strip(".,;:").lower() for w in phrase.split()]
    out = set()
    for start in range(len(tokens) - len(words) + 1):
        if tokens[start : start + len(words)] == words:
            out.add((doc, start, start + len(words)))
    return frozenset(out)


class Condition01IntentSeparation(unittest.TestCase):
    """Actual vs modal vs negated intent read as different
    states: the modal form fires the potential chain and no
    ACTIVE chain; the negated form fires the nonuse chain."""

    def test_modal_is_not_active(self) -> None:
        body = para("The company may enter into interest rate swaps.")
        self.assertFalse(fires(proofchains.mc1_ir(), body))
        self.assertTrue(fires(proofchains.nu_potential(), body))

    def test_negated_is_nonuse_not_active(self) -> None:
        body = para("The company did not hold swaps during the year.")
        compiled = proofplan.load_compiled(COMPILED_PATH)
        self.assertTrue(fires(proofchains.nu_absence_chain(compiled), body))
        self.assertFalse(fires(proofchains.mc1_ir(), body))


class Condition02LocalNegation(unittest.TestCase):
    """Negation is a sentence-local fence, never a document-level
    NOT: a body carrying both a negation sentence and a genuine
    position sentence verdicts both, each from its own sentence."""

    BODY = para("The company did not hold credit default swaps at year end.") + para(
        "The swap agreements had an aggregate notional amount and "
        "were designated as cash flow hedges."
    )

    def test_both_states_verdict(self) -> None:
        compiled = proofplan.load_compiled(COMPILED_PATH)
        self.assertTrue(fires(proofchains.nu_absence_chain(compiled), self.BODY))
        self.assertTrue(fires(proofchains.mc1_ir(), self.BODY))


class Condition03TemporalAnchors(unittest.TestCase):
    """The year obligation is a node form: a YEAR_COMPARE over a
    year element under a stated relation, the bound-anchor floor
    or a literal year operand."""

    def test_year_compare_forms(self) -> None:
        node = TemplateNode.year_compare(
            TemplateNode.term("2024", "2025"), YearRelation.AT_LEAST
        )
        self.assertEqual(node.kind, NodeKind.YEAR_COMPARE)
        self.assertIsNone(node.year)
        literal = TemplateNode.year_compare(
            TemplateNode.term("2001"), YearRelation.AT_LEAST, year=2001
        )
        self.assertEqual(literal.year, 2001)


class Condition04SpanCapSuperseded(unittest.TestCase):
    """No global span cap stands in the algebra: widths are
    per-hop and priced, so a binding at distance 18 — beyond the
    evaluation's global 14 — evaluates under its priced width.
    The per-hop discipline is the ruled form that supersedes the
    global cap."""

    def test_binding_beyond_14_tokens_evaluates(self) -> None:
        filler = " ".join(["filler"] * 12)
        body = para(f"The swap {filler} carried a notional amount.")
        # swap ... notional at gap 14: inside the priced width 20;
        # one anchor alone still refuses the >=2-distinct verdict.
        self.assertFalse(fires(proofchains.mc1_ir(), body))
        body2 = para(
            f"The swap {filler} carried a notional amount and was "
            "designated at year end."
        )
        # The designated anchor stands at gap 18 from the swap —
        # beyond the evaluation's global 14 — and evaluates under
        # its per-hop priced width.
        self.assertTrue(fires(proofchains.mc1_ir(), body2))


class Condition05NakedGenericSuffix(unittest.TestCase):
    """A leaf whose only term is the generic 'contracts' carries
    no anchor and is refused at validation."""

    def test_contracts_alone_refused(self) -> None:
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(EFTSLeafIR(legs=(TokenLeg("contracts"),)))
        self.assertEqual(caught.exception.fact, SyntaxFact.ANCHOR_MISSING)


class Condition06TableRowIsolation(unittest.TestCase):
    """Table rows are partition sets: a join scoped to table rows
    does not bleed across rows."""

    def _chain(self) -> ChainSpec:
        # The row-isolation form of record: an OrderedJoin's
        # projected span is the joined span, so a join crossing
        # a row boundary is contained in no row span.
        return ChainSpec(
            target_state=TargetState.HOLDING,
            root=Within(
                OrderedJoin((SlotRef("inst:swap"), SlotRef("verb:terminated")), (10,)),
                SlotRef("partition:table_rows"),
            ),
            slot_sets=(
                word_set("inst:swap"),
                word_set("verb:terminated"),
                SlotSet("partition:table_rows", SetKind.SPANS, Level.PARAGRAPH_TABLE),
            ),
        )

    def test_cross_row_refused_same_row_fires(self) -> None:
        cross = (
            "<table><tr><td>The swap</td><td>was held</td></tr>"
            "<tr><td>Other items</td><td>terminated</td></tr></table>"
        )
        same = "<table><tr><td>The swap was terminated</td></tr></table>"
        self.assertFalse(fires(self._chain(), cross))
        self.assertTrue(fires(self._chain(), same))


class Condition07CrossParagraphLinking(unittest.TestCase):
    """Evidence links across paragraphs at the section scope:
    the same join scoped to paragraphs refuses, scoped to the
    section fires."""

    BODY = (
        "<p>Item 7A. Market Risk</p>"
        "<p>The interest rate swap is described here.</p>"
        "<p>It was terminated during the year.</p>"
    )

    def _chain(self, partition: str, level: Level) -> ChainSpec:
        return ChainSpec(
            target_state=TargetState.EXITED_YE,
            root=Within(
                OrderedJoin((SlotRef("inst:swap"), SlotRef("verb:terminated")), (60,)),
                SlotRef(partition),
            ),
            slot_sets=(
                word_set("inst:swap"),
                word_set("verb:terminated"),
                SlotSet(partition, SetKind.SPANS, level),
            ),
        )

    def test_section_scope_links_paragraphs(self) -> None:
        self.assertTrue(
            fires(self._chain("partition:sections", Level.SECTION), self.BODY)
        )
        self.assertFalse(
            fires(
                self._chain("partition:paragraphs", Level.PARAGRAPH_TABLE),
                self.BODY,
            )
        )


class Condition08MonotonicOrder(unittest.TestCase):
    """An OrderedJoin reads written order only: the reversed
    specimen evaluates empty."""

    def test_reversed_order_refused(self) -> None:
        spec = ChainSpec(
            target_state=TargetState.HOLDING,
            root=OrderedJoin(
                (SlotRef("entered"), SlotRef("into"), SlotRef("swap")),
                (4, 4),
            ),
            slot_sets=(word_set("entered"), word_set("into"), word_set("swap")),
        )
        forward = "The company entered into swap agreements."
        sets = {name: spans_of(forward, name) for name in ("entered", "into", "swap")}
        self.assertTrue(evaluate_chain(spec, sets).value)
        reversed_text = "The swap into entered agreements."
        sets = {
            name: spans_of(reversed_text, name) for name in ("entered", "into", "swap")
        }
        self.assertFalse(evaluate_chain(spec, sets).value)


class Condition09NearCseSuperset(unittest.TestCase):
    """NEAR operands canonicalize (operand order is not a
    distinction) so common subexpressions share one key, and the
    distinct-count form counts each probe once."""

    def test_operand_order_shares_a_canonical_key(self) -> None:
        left = EFTSLeafIR(legs=(NearLeg("swap", "notional", 20),))
        right = EFTSLeafIR(legs=(NearLeg("notional", "swap", 20),))
        kwargs = dict(provenance="ir.x", cls="ir", eras=("fas133",))
        self.assertEqual(canonical_key(left, **kwargs), canonical_key(right, **kwargs))


class Condition10TokenizationEdges(unittest.TestCase):
    """Apostrophes in phrases and split-hyphen tokens are named
    refusals at the leaf validator."""

    def test_apostrophe_phrase_refused(self) -> None:
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(EFTSLeafIR(legs=(PhraseLeg("company's swaps"),)))
        self.assertEqual(caught.exception.fact, SyntaxFact.PHRASE_APOSTROPHE)

    def test_hyphen_token_refused(self) -> None:
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(EFTSLeafIR(legs=(TokenLeg("interest-rate"),)))
        self.assertEqual(caught.exception.fact, SyntaxFact.TOKEN_SPLIT_HYPHEN)


class Condition11ZeroSemantics(unittest.TestCase):
    """A stated zero is a nonuse form only: the B-zero shape
    (zero operand bound to a value form) carries the nonuse
    role requirement — under any other role it refuses
    NONUSE_ROLE_REQUIRED. Under the nonuse role the role
    requirement is met and the shape meets the anchoring rule,
    which it fails: neither operand is an anchor token, and the
    B-zero family stands in the compiled artifact as fence
    material, its leaves refused anchor-missing at lowering
    (gen.zero_not_* in the artifact's refusals). The condition
    prices the role requirement, not leaf validity."""

    def test_zero_value_shape_requires_nonuse_role(self) -> None:
        leaf = EFTSLeafIR(legs=(NearLeg("0", "value", 10),))
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(leaf)
        self.assertEqual(caught.exception.fact, SyntaxFact.NONUSE_ROLE_REQUIRED)
        with self.assertRaises(LeafRefusedError) as caught:
            validate_leaf(EFTSLeafIR(legs=(NearLeg("0", "value", 10),), role="nonuse"))
        self.assertEqual(caught.exception.fact, SyntaxFact.ANCHOR_MISSING)


class Condition12ComparativeYearChains(unittest.TestCase):
    """The comparative-disappearance form: an instrument bound
    to a none-word and a year token in one sentence fires the
    s3 chain; the same sentence without the none-word refuses."""

    def test_s3_form(self) -> None:
        body = para(
            "The company held swaps at December 31, 2023 and none at December 31, 2024."
        )
        self.assertTrue(fires(proofchains.termination_s3(), body))
        plain = para("The company held swaps at December 31, 2024.")
        self.assertFalse(fires(proofchains.termination_s3(), plain))


class Condition13ClassDisambiguation(unittest.TestCase):
    """The class traps at chain level: CTA language is not an
    AOCI-live reclassification, and a translation-adjustment
    sentence fires no IR active chain."""

    def test_cta_is_not_aoci_live(self) -> None:
        body = para(
            "The cumulative translation adjustment is reported in "
            "accumulated other comprehensive income."
        )
        self.assertFalse(fires(proofchains.aoci_live(), body))
        self.assertFalse(fires(proofchains.mc1_ir(), body))


class Condition14MultiParagraphComposition(unittest.TestCase):
    """Past exit, later negation, current active — each state
    verdicts from its own paragraph; no document-level NOT
    carries across them."""

    BODY = (
        para("In 2022 the company terminated its interest rate swap.")
        + para("In 2023 the company did not hold swaps.")
        + para(
            "At December 31, 2024 the swap agreements had an aggregate "
            "notional amount and were designated as cash flow hedges."
        )
    )

    def test_each_state_from_its_own_paragraph(self) -> None:
        compiled = proofplan.load_compiled(COMPILED_PATH)
        self.assertTrue(fires(proofchains.termination_combination(), self.BODY))
        self.assertTrue(fires(proofchains.nu_absence_chain(compiled), self.BODY))
        self.assertTrue(fires(proofchains.mc1_ir(), self.BODY))

    def test_no_active_without_the_active_paragraph(self) -> None:
        body = para("In 2022 the company terminated its interest rate swap.") + para(
            "In 2023 the company did not hold swaps."
        )
        self.assertFalse(fires(proofchains.mc1_ir(), body))


if __name__ == "__main__":
    unittest.main()
