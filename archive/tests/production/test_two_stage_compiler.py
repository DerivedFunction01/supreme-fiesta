#!/usr/bin/env python3
"""
14-Condition Financial Test Suite for `production/two_stage_compiler.py`
(verifying every condition in Section 8.1 of the Two-Stage Query Compiler Spec
directly on financial/SEC-style disclosures).
"""

import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    REPO_ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    REPO_ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
sys.path.insert(0, str(REPO_ROOT))

from production.two_stage_compiler import (
    EFTSLeafIR,
    LeafRegistry,
    compile_old2_template,
    disambiguate_class_text,
    evaluate_document_stage_b,
    parse_comparative_year_chain,
    validate_efts_leaf,
)


def run_all_14_conditions():
    reg = LeafRegistry()

    # 1. Intent Separation: Actual (gap=0) vs Modal ("may") vs Negated ("did not")
    _, sp_act = compile_old2_template(
        "t_act",
        "ir",
        ["", "", "we", "", "enter", "", "into", "interest rate", "swaps"],
        intent="ACTIVE",
        registry=reg,
    )
    _, sp_mod = compile_old2_template(
        "t_mod",
        "ir",
        ["", "", "we", "may", "enter", "", "into", "interest rate", "swaps"],
        intent="HYPOTHETICAL_POLICY",
        registry=reg,
    )
    _, sp_neg = compile_old2_template(
        "t_neg",
        "ir",
        ["", "", "we", "did not", "enter", "", "into", "interest rate", "swaps"],
        intent="EXPRESS_NON_USE",
        registry=reg,
    )

    assert (
        len(evaluate_document_stage_b("We enter into interest rate swaps.", [sp_act]))
        == 1
    )
    assert (
        len(
            evaluate_document_stage_b(
                "We may enter into interest rate swaps.", [sp_act]
            )
        )
        == 0
    )
    assert (
        len(
            evaluate_document_stage_b(
                "We may enter into interest rate swaps.", [sp_mod]
            )
        )
        == 1
    )
    assert (
        len(
            evaluate_document_stage_b(
                "We did not enter into interest rate swaps.", [sp_act]
            )
        )
        == 0
    )
    assert (
        len(
            evaluate_document_stage_b(
                "We did not enter into interest rate swaps.", [sp_neg]
            )
        )
        == 1
    )

    # 2. Local Sentence Negation without Document-Level NOT
    doc2 = "In prior periods we did not enter into interest rate swaps.\n\nAt year-end we enter into interest rate swaps."
    assert len(evaluate_document_stage_b(doc2, [sp_act])) == 1
    assert len(evaluate_document_stage_b(doc2, [sp_neg])) == 1

    # 3. Temporal & Tense Anchors (past-exited vs current year-end)
    _, sp_ye = compile_old2_template(
        "t_ye",
        "ir",
        ["", "2024", "we", "", "held", "", "", "interest rate", "swaps"],
        intent="ACTIVE",
        require_year_bind=True,
        registry=reg,
    )
    assert (
        len(
            evaluate_document_stage_b(
                "Last autumn we terminated and settled interest rate swaps in 2023.",
                [sp_ye],
                target_year="2024",
            )
        )
        == 0
    )
    assert (
        len(
            evaluate_document_stage_b(
                "At December 31, 2024 we held interest rate swaps.",
                [sp_ye],
                target_year="2024",
            )
        )
        == 1
    )

    # 4. Global Span Cap (max_total_span = 14)
    loose_doc = "We enter into various commercial credit facilities and long-term lease financing arrangements and interest rate swaps."
    assert len(evaluate_document_stage_b(loose_doc, [sp_act])) == 0

    # 5. Naked Generic Suffix Ban
    try:
        compile_old2_template(
            "t_bad_naked",
            "ir",
            ["", "", "we", "", "hold", "", "", "", "contracts"],
            registry=reg,
        )
        raise AssertionError("Should have rejected naked generic suffix")
    except ValueError:
        pass

    # 6. Table-Row Isolation (no cross-row bleeding)
    _, sp_row = compile_old2_template(
        "t_row",
        "fx",
        ["", "", "", "", "", "", "", "currency", "forwards"],
        boundary="table_row",
        registry=reg,
    )
    tbl = "| Instrument | Notional |\n| --- | --- |\n| Currency | 0.00 |\n| Forwards | 150.0 |"
    assert len(evaluate_document_stage_b(tbl, [sp_row])) == 0
    tbl_ok = "| Instrument | Notional |\n| --- | --- |\n| Currency forwards | 150.0 |"
    assert len(evaluate_document_stage_b(tbl_ok, [sp_row])) == 1

    # 7. Cross-Paragraph Evidence Linking
    _, sp_xp = compile_old2_template(
        "t_xp",
        "eq",
        ["", "", "", "", "warrants", "", "", "affiliate", "equity"],
        boundary="section_cross_para",
        registry=reg,
    )
    doc7 = "The Company holds warrants in a nonconsolidated affiliate.\n\nThose affiliate equity positions are remeasured at fair value."
    assert len(evaluate_document_stage_b(doc7, [sp_xp])) == 1

    # 8. Monotonic Word Order (reject reversed order)
    assert (
        len(
            evaluate_document_stage_b("Swaps of interest rate we enter into.", [sp_act])
        )
        == 0
    )

    # 9. Local NEAR(N) Tightening + Superset-First Fetching + CSE
    l_sup = EFTSLeafIR(
        "ir_sup15",
        "sup15",
        "swaps NEAR(15) fixed",
        near_pairs=[("swaps", "fixed", 15)],
        max_near_d=15,
    )
    reg.register(l_sup)
    reg.store_hits("sup15", {"doc1", "doc2"}, postings={"doc1": [10], "doc2": [50]})
    assert reg.find_superset_for("swaps", "fixed", 6) == "sup15"
    # Gate 2/7 check rejects document-level NOT
    assert "document_level_not_disallowed_for_local_negation" in validate_efts_leaf(
        EFTSLeafIR(
            "bad_not",
            "bn",
            'swaps NOT "did not"',
            and_terms=["swaps"],
            not_terms=["did not"],
        )
    )

    # 10. Tokenization Edge Cases (apostrophes, hyphens)
    doc10 = "The Company's fixed-for-floating interest rate swaps don't qualify; we enter into interest rate swaps."
    assert len(evaluate_document_stage_b(doc10, [sp_act])) == 1

    # 11. Amounts, Floats, Zeroes & Scale Inheritance
    doc11 = "Note 8 (in thousands)\n| Instrument | 2024 | 2023 |\n| --- | --- | --- |\n| Interest rate swaps | $1,450.50 | 0.00 |"
    yc = parse_comparative_year_chain(doc11)
    assert yc["tables"][0][0] == "Interest rate swaps"
    assert abs(yc["tables"][0][1]["2024"] - 1450500.0) < 1e-3
    assert yc["tables"][0][1]["2023"] == 0.0

    # 12. Comparative Year-Chains (sentence order)
    doc12 = "Notional amounts of interest rate swaps totaled nil and $250.0 million at December 31, 2024 and 2023, respectively."
    yc12 = parse_comparative_year_chain(doc12)
    assert yc12["paragraphs"][0][1]["2024"] == 0.0
    assert yc12["paragraphs"][0][1]["2023"] == 250.0

    # 13. Class-Specific Disambiguation Rules (IR R-D2, FX CTA, CP NPNS, EQ 815-40)
    assert (
        disambiguate_class_text(
            "ir", "Settled swaps amortized from accumulated other comprehensive income."
        )["ir_rd2_settled_aoci"]
        is True
    )
    assert (
        disambiguate_class_text(
            "fx", "Foreign currency translation adjustment reduced equity."
        )["fx_cta_only"]
        is True
    )
    assert (
        disambiguate_class_text(
            "cp", "Normal purchases and normal sales election for physical power."
        )["cp_npns_or_tariff"]
        is True
    )
    assert (
        disambiguate_class_text(
            "eq", "Warrants classified in stockholders equity under ASC 815-40."
        )["eq_scopeout_equity_or_718"]
        is True
    )

    # 14. Multi-Paragraph Negation/Past-Exit Before Active Case
    doc14 = (
        "In 2022 we sold off and settled all commodity positions.\n\n"
        "In 2023 we did not enter into interest rate swaps and no longer have any.\n\n"
        "In 2024 we enter into interest rate swaps."
    )
    assert len(evaluate_document_stage_b(doc14, [sp_act])) == 1

    # 15. Table Stage B dynamic hdr_flow re-check (v94); the former
    # evaluator-family conditions retire with that family (11.R10).
    from production.table_stage_b import eval_table_blocks_for_class

    cached_blk = {
        "kind": "table_row",
        "is_exhibit": False,
        "hdr_txt": "Fair value gains (losses) on derivatives",
        "hdr_flow": False,
        "hdr_pos": False,
        "col_year_map": {1: "2024"},
        "cells": ["Interest rate swaps", "125"],
        "text": "Interest rate swaps 125",
    }
    res_t = eval_table_blocks_for_class([cached_blk], "t_v94", 2024, "ir")
    assert res_t["pos_nz"] == 0 and res_t["flow_nz"] >= 1, (
        f"Expected dynamic hdr_flow catch, got {res_t}"
    )

    print("[PASS] All Two-Stage Query Compiler conditions verified cleanly!")


if __name__ == "__main__":
    run_all_14_conditions()
