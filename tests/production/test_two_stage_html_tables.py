import unittest

from derivative_user.engine.families.chainspec import (
    ChainSpec,
    Intersect,
    NearJoin,
    SlotRef,
    TargetState,
    evaluate_chain,
)
from production.chainspec_ast_utils import (
    RE_CARVEOUT,
    RE_COMMON_EXIT,
    RE_COMMON_MODAL,
    RE_COMMON_NEG,
    RE_MATURE_EXIT,
    TOKEN_RE,
    build_fenced_sentence_root,
    dedup_slot_sets,
    match_tok_spans,
    phrase_slot,
    word_slot,
)
from production.table_stage_b import eval_table_blocks_for_class, extract_table_blocks
from production.two_stage_compiler import (
    parse_comparative_year_chain,
    split_sections_and_blocks,
)


class TestHTMLTableAndChainSpecAST(unittest.TestCase):
    def test_html_table_colspan_and_col_years(self):
        html_doc = """
        <html><body>
        <p>Note 7 - Derivative Instruments (in thousands)</p>
        <table>
          <tr><th>Instrument</th><th colspan="2">December 31, 2023</th><th colspan="2">December 31, 2022</th></tr>
          <tr><td>Interest rate swaps</td><td>$</td><td>12,500</td><td>$</td><td>0</td></tr>
          <tr><td>Foreign currency forwards</td><td>$</td><td>-</td><td>$</td><td>4,200</td></tr>
        </table>
        </body></html>
        """
        blocks = split_sections_and_blocks(html_doc)
        tbl_rows = [b for b in blocks if b["kind"] == "table_row"]
        self.assertGreaterEqual(len(tbl_rows), 2)
        self.assertEqual(tbl_rows[0]["scale"], 1000.0)
        self.assertIn("2023", tbl_rows[0]["col_years"])
        self.assertIn("2022", tbl_rows[0]["col_years"])

        ir_res = eval_table_blocks_for_class(
            extract_table_blocks(html_doc), "doc1", 2023, "ir"
        )
        self.assertEqual(ir_res["pos_nz"], 1)
        self.assertEqual(ir_res["tz"], 0)

        fx_res = eval_table_blocks_for_class(
            extract_table_blocks(html_doc), "doc1", 2023, "fx"
        )
        self.assertEqual(fx_res["pos_nz"], 0)
        self.assertEqual(fx_res["pos_z"], 1)
        self.assertEqual(fx_res["tz"], 1)

    def test_html_flow_table_fenced_out(self):
        html_doc = """
        <p>Consolidated Statements of Operations (in millions)</p>
        <table>
          <tr><th></th><th>Year Ended December 31, 2023</th></tr>
          <tr><td>Realized loss on interest rate swaps</td><td>45.0</td></tr>
        </table>
        """
        ir_res = eval_table_blocks_for_class(
            extract_table_blocks(html_doc), "doc2", 2023, "ir"
        )
        self.assertEqual(ir_res["pos_nz"], 0)
        self.assertGreaterEqual(ir_res["flow_nz"], 1)

    def test_comparative_year_chain_html(self):
        html_doc = """
        <p>Derivative Fair Values (in millions)</p>
        <table>
          <tr><th>Contract</th><th>2024</th><th>2023</th></tr>
          <tr><td>Warrant liabilities</td><td>18.5</td><td>0.0</td></tr>
        </table>
        """
        yc = parse_comparative_year_chain(html_doc)
        self.assertEqual(len(yc["tables"]), 1)
        self.assertEqual(yc["tables"][0][0], "Warrant liabilities")
        self.assertAlmostEqual(yc["tables"][0][1]["2024"], 18.5e6)
        self.assertEqual(yc["tables"][0][1]["2023"], 0.0)

    def test_chainspec_ast_fences(self):
        base = Intersect(
            NearJoin(SlotRef("ap_interest_rate_swap"), SlotRef("core_swap"), 15),
            NearJoin(SlotRef("ap_interest_rate_swap"), SlotRef("verb_use"), 16),
        )
        root, fence_sets = build_fenced_sentence_root(base)
        spec = ChainSpec(
            target_state=TargetState.ACTIVE_YE,
            slot_sets=dedup_slot_sets(
                [
                    phrase_slot("ap_interest_rate_swap"),
                    word_slot("core_swap"),
                    word_slot("verb_use"),
                ]
                + list(fence_sets)
            ),
            root=root,
        )

        def eval_sent(s: str) -> bool:
            tb = [(m.start(), m.end()) for m in TOKEN_RE.finditer(s)]
            sp = ("d1", 0, len(tb))
            sets = {
                "sentences": frozenset([sp]),
                "ap_interest_rate_swap": match_tok_spans(
                    __import__("re").compile(
                        r"\binterest\s+rate\s+swaps?\b", __import__("re").I
                    ),
                    s,
                    tb,
                    "d1",
                ),
                "core_swap": match_tok_spans(
                    __import__("re").compile(r"\bswaps?\b", __import__("re").I),
                    s,
                    tb,
                    "d1",
                ),
                "verb_use": match_tok_spans(
                    __import__("re").compile(
                        r"\b(?:use|entered|matured)\b", __import__("re").I
                    ),
                    s,
                    tb,
                    "d1",
                ),
                "neg_fence": match_tok_spans(RE_COMMON_NEG, s, tb, "d1"),
                "modal_fence": match_tok_spans(RE_COMMON_MODAL, s, tb, "d1"),
                "exit_fence": match_tok_spans(RE_COMMON_EXIT, s, tb, "d1"),
                "mature_exit": match_tok_spans(RE_MATURE_EXIT, s, tb, "d1"),
                "carveout": match_tok_spans(RE_CARVEOUT, s, tb, "d1"),
                "fut_yr": match_tok_spans(
                    __import__("re").compile(r"\b2025\b"), s, tb, "d1"
                ),
                "prior_year_only": frozenset(),
            }
            return bool(evaluate_chain(spec, sets).value)

        self.assertTrue(eval_sent("We use interest rate swaps to manage debt."))
        self.assertFalse(eval_sent("We did not use interest rate swaps."))
        self.assertFalse(eval_sent("We may use interest rate swaps in the future."))
        self.assertFalse(eval_sent("We terminated and use interest rate swaps."))
        # Carveout rescues negation; future year rescues exit
        self.assertTrue(
            eval_sent("Other than no swaps elsewhere, we use interest rate swaps.")
        )
        self.assertTrue(eval_sent("We use interest rate swaps maturing in 2025."))

    def test_html_maturity_table_and_section_header_inheritance(self):
        html_doc = """
        <html><body>
        <table>
          <tr><th>Expected Maturity Dates</th><th>2024</th><th>2025</th><th>2026</th></tr>
          <tr><td>Commodity contracts</td><td></td><td></td><td></td></tr>
          <tr><td>Natural gas swaps</td><td>-</td><td>450</td><td>320</td></tr>
          <tr><td>Termination of interest rate swap</td><td>20,405</td><td>-</td><td>-</td></tr>
        </table>
        </body></html>
        """
        blks = extract_table_blocks(html_doc)
        cp_res = eval_table_blocks_for_class(blks, "doc3", 2024, "cp")
        self.assertGreaterEqual(cp_res["pos_nz"], 1)
        ir_res = eval_table_blocks_for_class(blks, "doc3", 2024, "ir")
        self.assertEqual(ir_res["pos_nz"], 0)

    def test_html_table_rowspan_support(self):
        html_doc = """
        <html><body>
        <p>Note 5 (in millions)</p>
        <table>
          <tr><th rowspan="2">Instrument</th><th colspan="2">December 31,</th></tr>
          <tr><th>2024</th><th>2023</th></tr>
          <tr><td rowspan="2">Interest rate swaps</td><td>12.5</td><td>0.0</td></tr>
          <tr><td>8.0</td><td>4.0</td></tr>
        </table>
        </body></html>
        """
        blks = extract_table_blocks(html_doc)
        ir_res = eval_table_blocks_for_class(blks, "doc_rowspan", 2024, "ir")
        self.assertEqual(ir_res["pos_nz"], 2)

    def test_html_table_more_than_five_header_rows(self):
        html_doc = """
        <html><body>
        <table>
          <tr><th colspan="3">Summary of Derivatives</th></tr>
          <tr><th colspan="3">Fair Value Disclosures</th></tr>
          <tr><th colspan="3">(in thousands)</th></tr>
          <tr><th colspan="3">Balance Sheet Location</th></tr>
          <tr><th colspan="3">As of December 31,</th></tr>
          <tr><th>Instrument</th><th>2024</th><th>2023</th></tr>
          <tr><td>Interest rate swaps</td><td>5,000</td><td>0</td></tr>
        </table>
        </body></html>
        """
        blks = extract_table_blocks(html_doc)
        ir_res = eval_table_blocks_for_class(blks, "doc_6hdr", 2024, "ir")
        self.assertEqual(ir_res["pos_nz"], 1)


if __name__ == "__main__":
    unittest.main()
