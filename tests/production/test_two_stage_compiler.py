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
    assert yc12["sentences"][0][1]["2024"] == 0.0
    assert yc12["sentences"][0][1]["2023"] == 250.0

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

    # 15. v93: Subsequent-event & XBRL tag-dump exclusions + plural flow header + IR provenance
    from production.chainspec_ast_utils import (
        build_doc_token_index,
        compute_prior_year_only_sents,
    )
    from production.chainspec_ir import classify_ir_document, eval_doc_ir
    from production.table_stage_b import eval_table_blocks_for_class
    from production.two_stage_compiler import _TBL_FLOW_HDR_RE

    _, _, _, _, _, sm15 = build_doc_token_index(
        [
            "In January 2003, the Company entered into an interest rate swap.",
            "ForeignExchangeContract [Member] Fair Value $100",
        ],
        "t15",
    )
    pyo15 = compute_prior_year_only_sents(sm15, 2002, allow_next_fy=False)
    assert len(pyo15) == 2
    assert (
        _TBL_FLOW_HDR_RE.search("Gains (losses) on derivative instruments") is not None
    )
    _, ir_h15, _ = eval_doc_ir(
        {
            "doc_id": "t15_ir",
            "fy": 2024,
            "sents": [
                "Note 5. At December 31, 2024, we held interest rate swaps to hedge "
                "variable-rate debt."
            ],
        }
    )
    assert (
        ir_h15 and isinstance(ir_h15[0][5], dict) and ir_h15[0][5]["section"] == "NOTE"
    )

    # Condition 16: v94 dynamic table hdr_flow re-check + universal all-swap exit + none_at_anchor+perm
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

    kept_u = [
        ("ir_para_year_bind", "active_ye", 0, True, False, {}, "s0"),
        ("ir_concrete_verb_hedge", "active_ye", 1, True, False, {}, "s1"),
        ("ir_exited_termination", "exited_ye", 2, True, False, {}, "s2"),
    ]
    sents_u = [
        "Interest rate swaps were used in 2023.",
        "We entered into interest rate swaps in 2023.",
        "All of our interest rate swap agreements expired prior to December 31, 2023.",
    ]
    cls_u = classify_ir_document(kept_u, {"pos_nz": 0, "pos_z": 0}, sents_u, 2023)
    assert any(h[1] == "active_ye" for h in cls_u), (
        f"Expected no lone-ACTIVE/suppression veto, got {cls_u}"
    )

    kept_np = [
        ("ir_para_year_bind", "active_ye", 0, True, False, {}, "s0"),
        ("ir_none_at_anchor", "none_at_anchor", 0, True, False, {}, "s0"),
        ("ir_modal_permission_fence", "nonuse_permission", 1, True, False, {}, "s1"),
    ]
    cls_np = classify_ir_document(
        kept_np, {"pos_nz": 0, "pos_z": 0}, ["No swaps.", "We may use swaps."], 2023
    )
    assert any(h[1] == "active_ye" for h in cls_np), (
        f"Expected no lone-ACTIVE/suppression veto, got {cls_np}"
    )

    # Condition 17: v95 RE_COMMON_NEG_EXT / modal additions + FX/EQ provenance + FX none_at_anchor+perm
    from production.chainspec_ast_utils import (
        RE_COMMON_MODAL,
        RE_COMMON_NEG_EXT,
        RE_COMMON_POLICY_MODAL,
    )
    from production.chainspec_eq import eval_doc_eq
    from production.chainspec_fx_cp_cr import (
        classify_fx_cp_cr_document,
        eval_doc_fx_cp_cr,
    )

    assert (
        RE_COMMON_NEG_EXT.search(
            "Foreign currency forward contracts were not used in 2024."
        )
        is not None
    )
    assert (
        RE_COMMON_MODAL.search("We may from time-to-time enter into swaps.") is not None
    )
    assert (
        RE_COMMON_POLICY_MODAL.search(
            "The facility provides the ability to enter into forward contracts."
        )
        is not None
    )
    assert (
        RE_COMMON_POLICY_MODAL.search(
            "Swap agreements involve the use of notional amounts."
        )
        is not None
    )

    _, fxc17, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t17_fx",
            "fy": 2024,
            "sents": [
                "Item 1A. At December 31, 2024, we held foreign currency forward "
                "contracts to hedge exposure."
            ],
        }
    )
    assert fxc17["fx"] and isinstance(fxc17["fx"][0][5], dict)
    assert (
        fxc17["fx"][0][5]["section"] == "ITEM_1A"
        and fxc17["fx"][0][5]["burden_elevated"] is True
    )

    _, eq17, _ = eval_doc_eq(
        {
            "doc_id": "t17_eq",
            "fy": 2024,
            "sents": [
                "Note 8. At December 31, 2024, we held equity total return swaps to "
                "hedge stock price risk."
            ],
        }
    )
    assert eq17 and isinstance(eq17[0][5], dict) and eq17[0][5]["section"] == "NOTE"

    kept_fx17 = [
        (
            "fx_para_year_bind",
            "active_ye",
            0,
            True,
            False,
            {"section": "NOTE", "burden_elevated": False},
            "s0",
        ),
        (
            "fx_none_at_anchor",
            "none_at_anchor",
            0,
            True,
            False,
            {"section": "NOTE", "burden_elevated": False},
            "s0",
        ),
        (
            "fx_modal_permission_fence",
            "nonuse_permission",
            1,
            True,
            False,
            {"section": "NOTE", "burden_elevated": False},
            "s1",
        ),
    ]
    cls_fx17 = classify_fx_cp_cr_document(
        "fx", kept_fx17, {"pos_nz": 0, "pos_z": 0}, ["No fx.", "May use fx."], 2024
    )
    assert any(h[1] == "active_ye" for h in cls_fx17), (
        f"Expected no FX lone-ACTIVE/suppression veto, got {cls_fx17}"
    )

    # Condition 18: v96 RE_COMMON_NEG_EXT (for example / unconsolidated affiliates), FX FV flow exclusion, CP/CR/EQ recall forms
    assert (
        RE_COMMON_NEG_EXT.search(
            "For example, a 100 bps change in interest rates would impact swaps."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Interest rate swaps held by unconsolidated affiliates were $5M."
        )
        is not None
    )

    _, fxc18_fv, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t18_fx_fv",
            "fy": 2024,
            "sents": [
                "Note 5. For the year ended December 31, 2024, the change in fair "
                "value of foreign exchange forward contracts was $1.2 million."
            ],
        }
    )
    assert not any(
        h[0] == "fx_fair_value_position" and h[1] == "active_ye" for h in fxc18_fv["fx"]
    ), (
        f"Expected fx_fair_value_position excluded on change in fair value, got {fxc18_fv['fx']}"
    )

    _, fxc18_cp, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t18_cp",
            "fy": 2024,
            "sents": [
                "Note 6. At December 31, 2024, we held commodity forward and option "
                "contracts."
            ],
        }
    )
    assert any(
        h[0] == "cp_comm_fwd_opt_swap" and h[1] == "active_ye" for h in fxc18_cp["cp"]
    ), f"Expected cp_comm_fwd_opt_swap, got {fxc18_cp['cp']}"

    _, fxc18_cr, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t18_cr",
            "fy": 2024,
            "sents": ["Note 7. In 2024, the Company began using credit default swaps."],
        }
    )
    assert any(
        h[0] == "cr_cds_concrete" and h[1] == "active_ye" for h in fxc18_cr["cr"]
    ), f"Expected cr_cds_concrete, got {fxc18_cr['cr']}"

    _, eq18, _ = eval_doc_eq(
        {
            "doc_id": "t18_eq",
            "fy": 2024,
            "sents": [
                "Note 9. At December 31, 2024, we held equity swaps to hedge deferred "
                "compensation.",
                "Note 10. In 2024, the Company entered into a forward share repurchase "
                "agreement.",
            ],
        }
    )
    assert any(
        h[0] == "eq_equity_swap_concrete" and h[1] == "active_ye" for h in eq18
    ), f"Expected eq_equity_swap_concrete, got {eq18}"
    assert any(
        h[0] == "eq_forward_share_repurch" and h[1] == "active_ye" for h in eq18
    ), f"Expected eq_forward_share_repurch, got {eq18}"

    # Condition 19: v97 RE_COMMON_NEG_EXT additions, pension table scope fence, IR covered_by/other_than/swap_libor forms
    assert (
        RE_COMMON_NEG_EXT.search(
            "Interest rate caps under its prior senior secured term loan credit "
            "facility."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Non-deliverable forward FX transactions executed on Cboe SEF."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Our calculation of MFFO excludes unrealized gains on swaps."
        )
        is not None
    )

    from production.table_stage_b import eval_table_blocks_for_class

    tbl19 = eval_table_blocks_for_class(
        [
            {
                "hdr_txt": "Gross Notional Exposure Pension Plans Post-Retirement Benefit Plans 2024",
                "text": "Interest rate swaps 579 556",
                "cells": ["Interest rate swaps", "579", "556"],
            }
        ],
        "t19_tbl",
        2024,
        "ir",
    )
    assert tbl19["pos_nz"] == 0, f"Expected pension plan table suppressed, got {tbl19}"

    _, ir19, _ = eval_doc_ir(
        {
            "doc_id": "t19_ir",
            "fy": 2024,
            "sents": [
                "Note 1. At December 31, 2024, $50 million of debt was covered by an "
                "interest rate swap.",
                "Note 2. At December 31, 2024, neither the Company nor its "
                "subsidiaries had derivatives other than the interest rate swap.",
                "Note 3. In 2024, the Company entered into a swap agreement linked to "
                "3-month LIBOR.",
            ],
        }
    )
    fids19 = {h[0] for h in ir19 if h[1] == "active_ye"}
    assert "ir_covered_by_yr" in fids19, f"Expected ir_covered_by_yr in {fids19}"
    assert "ir_other_than_swap_yr" in fids19, (
        f"Expected ir_other_than_swap_yr in {fids19}"
    )
    assert "ir_swap_libor_yr" in fids19, f"Expected ir_swap_libor_yr in {fids19}"

    # Condition 20: v98 CR FGIC/CVA, FX counterfactual, CP facility-permission, EQ Level-3/warrant-zero fences
    assert (
        RE_COMMON_NEG_EXT.search(
            "Sensitivity would have resulted in a $0.1 million loss on FX forwards."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "These loan facilities provided facilities for commodities derivatives."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "When credit enhancement is provided in credit default swap form by FGIC "
            "Credit Products."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "The credit valuation adjustment gains on cross currency derivatives in "
            "2010."
        )
        is not None
    )

    _, eq20, _ = eval_doc_eq(
        {
            "doc_id": "t20_eq",
            "fy": 2022,
            "sents": [
                "Investments measured at fair value for which the Company has utilized "
                "Level 3 inputs in 2022.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in eq20), (
        f"Expected EQ v98 fences to suppress, got {eq20}"
    )

    # Condition 21: v99 CR writes_cds, EQ ret_embedded, and zero-TP-loss FP fences
    assert (
        RE_COMMON_NEG_EXT.search(
            "The credit valuation adjustment gains or losses on our derivative in 2010."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Measurement of credit risk using credit default swap valuation model."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Using the following significant inputs: the contractual terms of the swap."
        )
        is not None
    )

    _, cr21, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t21_cr",
            "fy": 2005,
            "sents": [
                "The Company writes credit default swap obligations in its financial "
                "guaranty business.",
            ],
        }
    )
    assert any(
        h[0] == "cr_cds_writes_active" and h[1] == "active_ye" for h in cr21["cr"]
    ), f"Expected cr_cds_writes_active, got {cr21['cr']}"

    _, eq21, _ = eval_doc_eq(
        {
            "doc_id": "t21_eq",
            "fy": 2007,
            "sents": [
                "For accounting purposes, the equity return component of an FIA is "
                "considered an embedded derivative.",
                "We use total return swaps to hedge deferred compensation liabilities "
                "in 2023.",
            ],
        }
    )
    eq21_fids = {h[0] for h in eq21 if h[1] == "active_ye"}
    assert "eq_ret_embedded" in eq21_fids, f"Expected eq_ret_embedded in {eq21_fids}"
    assert "eq_total_return_swap_ctx" not in eq21_fids, (
        f"Expected deferred compensation liabilities fenced, got {eq21}"
    )

    # Condition 22: v100 may_also_enter modal, Fair Value Gains (Losses) table fence, cr_trs_entered_active, ITEM_7A offsetting weak gate
    assert (
        RE_COMMON_MODAL.search(
            "The Company may also enter into interest rate swaps to manage risk."
        )
        is not None
    )

    tbl22 = eval_table_blocks_for_class(
        [
            {
                "hdr_txt": "Fair Value Gains (Losses) 2009 2008",
                "text": "Interest rate swaps 30.8 51.8",
                "cells": ["Interest rate swaps", "30.8", "51.8"],
            }
        ],
        "t22_tbl",
        2009,
        "ir",
    )
    assert tbl22["pos_nz"] == 0, (
        f"Expected Fair Value Gains (Losses) table suppressed, got {tbl22}"
    )

    _, cr22, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t22_cr",
            "fy": 2012,
            "sents": [
                "Note 6. Total Return Swap On December 17, 2012, the Company entered "
                "into a TRS with Citibank.",
            ],
        }
    )
    assert any(
        h[0] == "cr_trs_entered_active" and h[1] == "active_ye" for h in cr22["cr"]
    ), f"Expected cr_trs_entered_active, got {cr22['cr']}"

    _, ir22, _ = eval_doc_ir(
        {
            "doc_id": "t22_ir",
            "fy": 2017,
            "era": "offsetting_asu",
            "sents": [
                "Item 7A. Quantitative and Qualitative Disclosures About Market Risk.",
                "Interest rate swaps are used for risk management purposes in 2017.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in ir22), (
        f"Expected no IR ITEM_7A suppression veto, got {ir22}"
    )

    # Condition 23: v101 eq_indexed_annuity_hedge, fx_opt_swap_yr_verb, RE_EQ_FP_FENCE non-cash gain/loss
    _, eq23, _ = eval_doc_eq(
        {
            "doc_id": "t23_eq",
            "fy": 2003,
            "sents": [
                "The Company purchases call options to hedge its equity-indexed "
                "annuity obligations.",
                "The Company did not record a non-cash gain or loss on warrant "
                "liabilities in 2011.",
            ],
        }
    )
    assert any(
        h[0] == "eq_indexed_annuity_hedge" and h[1] == "active_ye" for h in eq23
    ), f"Expected eq_indexed_annuity_hedge, got {eq23}"
    assert not any(h[2] == 1 and h[1] == "active_ye" for h in eq23), (
        f"Expected non-cash gain/loss fenced, got {eq23}"
    )

    _, fx23, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t23_fx",
            "fy": 2014,
            "sents": [
                "As of December 31, 2014, the Company held foreign currency option "
                "contracts.",
            ],
        }
    )
    assert any(
        h[0] == "fx_opt_swap_yr_verb" and h[1] == "active_ye" for h in fx23["fx"]
    ), f"Expected fx_opt_swap_yr_verb, got {fx23['fx']}"

    # Condition 24: v102 Difference AST fixes (cp_core_verb_commodity_hedge, designated_hedge), Amount of (Gain)/Loss table fence, RE_COMMON_NEG_EXT, index-linked annuity
    assert (
        RE_COMMON_NEG_EXT.search(
            "Sensitivity would have resulted in a $0.1 million loss."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search("Pursuant to a registration rights agreement in 2013.")
        is not None
    )

    tbl24 = eval_table_blocks_for_class(
        [
            {
                "hdr_txt": "Amount of (Gain)/Loss Recognized Location of (Gain)/Loss Reclassified",
                "text": "Commodity forward derivatives $ 328 $ 1,161",
                "cells": ["Commodity forward derivatives", "$ 328", "$ 1,161"],
            }
        ],
        "t24_tbl",
        2015,
        "cp",
    )
    assert tbl24["pos_nz"] == 0, (
        f"Expected Amount of (Gain)/Loss table suppressed, got {tbl24}"
    )

    _, fxc24, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t24_fxc",
            "fy": 2005,
            "sents": [
                "We have entered into interest rate swaps to hedge our interest rate "
                "risk from our floating-rate debt used to purchase our LNG carriers.",
                "The foreign currency forward contracts were not designated as hedges "
                "for accounting purposes.",
            ],
        }
    )
    assert not any(
        h[0] == "fx_designated_hedge" and h[1] == "active_ye" for h in fxc24["fx"]
    ), f"Expected fx_designated_hedge suppressed, got {fxc24['fx']}"

    _, eq24, _ = eval_doc_eq(
        {
            "doc_id": "t24_eq",
            "fy": 2004,
            "sents": [
                "The Company uses equity swaps to hedge its index-linked annuity "
                "liabilities.",
            ],
        }
    )
    assert any(
        h[0] == "eq_indexed_annuity_hedge" and h[1] == "active_ye" for h in eq24
    ), f"Expected eq_indexed_annuity_hedge for index-linked annuity, got {eq24}"

    # Condition 25: v103 eq_trs_vie_yr positive & excluding/statement negative
    _, eq25, _ = eval_doc_eq(
        {
            "doc_id": "t25_eq",
            "fy": 2006,
            "sents": [
                "In 2006, the Company entered into total return swaps with the VIEs to "
                "transfer asset returns.",
                "Carrying value at December 31, 2006, excluding credit default swaps "
                "and total return swaps with equity counterparties.",
            ],
        }
    )
    assert any(
        h[0] == "eq_trs_vie_yr" and h[1] == "active_ye" and h[2] == 0 for h in eq25
    ), f"Expected eq_trs_vie_yr on sent 0, got {eq25}"
    assert not any(
        h[0] == "eq_trs_vie_yr" and h[1] == "active_ye" and h[2] == 1 for h in eq25
    ), f"Expected excluding fenced on sent 1, got {eq25}"

    # Condition 26: v104 cp_comm_fut_to_hedge, CP ITEM_7A offsetting weak gate, RE_COMMON_NEG_EXT table lead-in
    assert (
        RE_COMMON_NEG_EXT.search(
            "The following table summarizes our hedging instruments as of December 31, "
            "2023."
        )
        is not None
    )

    _, cp26_pos, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t26_cp_pos",
            "fy": 1997,
            "sents": [
                "Idaho Power uses financial instruments such as commodity futures, "
                "options and swaps to hedge against exposure to commodity price risk "
                "in the electricity and natural gas market.",
            ],
        }
    )
    assert any(
        h[0] == "cp_comm_fut_to_hedge" and h[1] == "active_ye" for h in cp26_pos["cp"]
    ), f"Expected cp_comm_fut_to_hedge, got {cp26_pos['cp']}"

    _, cp26_neg, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t26_cp_neg",
            "fy": 2020,
            "era": "offsetting_asu",
            "sents": [
                "Item 7A. Quantitative and Qualitative Disclosures About Market Risk.",
                "Commodity swap contracts are used to hedge commodity price "
                "fluctuations in 2020.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in cp26_neg["cp"]), (
        f"Expected no CP ITEM_7A suppression veto, got {cp26_neg['cp']}"
    )

    # Condition 27: v105 eq_prepaid_fwd_eq, RE_EQ_FP_FENCE extensions, RE_COMMON_NEG_EXT, ir_tbl_leadin_sent
    from production.chainspec_eq import RE_EQ_FP_FENCE

    assert (
        RE_EQ_FP_FENCE.search(
            "The Company had freestanding warrants to purchase its convertible "
            "preferred stock."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "No later than 90 days after closing we must execute a Rate Management "
            "Agreement."
        )
        is not None
    )

    _, eq27_pos, _ = eval_doc_eq(
        {
            "doc_id": "t27_eq_pos",
            "fy": 2000,
            "sents": [
                "All of the Company's Adelphia stock holdings had been monetized "
                "through the execution of prepaid forward contracts.",
            ],
        }
    )
    assert any(h[0] == "eq_prepaid_fwd_eq" and h[1] == "active_ye" for h in eq27_pos), (
        f"Expected eq_prepaid_fwd_eq, got {eq27_pos}"
    )

    _, eq27_comm, _ = eval_doc_eq(
        {
            "doc_id": "t27_eq_comm",
            "fy": 2000,
            "sents": [
                "Our equity in proven gold reserves included ounces committed under "
                "prepaid forward contracts.",
            ],
        }
    )
    assert not any(
        h[0] == "eq_prepaid_fwd_eq" and h[1] == "active_ye" for h in eq27_comm
    ), f"Expected gold prepaid forward fenced, got {eq27_comm}"

    _, ir27_neg, _ = eval_doc_ir(
        {
            "doc_id": "t27_ir_neg",
            "fy": 2024,
            "sents": [
                "The following table summarizes our hedging instruments, all of which "
                "hedge variable rate debt, as of December 31, 2023, and are recorded "
                "in our financial statements for interest rate swaps with notional "
                "amount of $10 million.",
            ],
        }
    )
    assert not any(
        h[0] == "ir_list_bridge_notional" and h[1] == "active_ye" for h in ir27_neg
    ), f"Expected ir_list_bridge_notional fenced by ir_tbl_leadin_sent, got {ir27_neg}"

    # Condition 28: v106 fx_notional_pm2_yr (+/-2 sent year_anchor) + RE_COMMON_NEG_EXT FX phrases
    assert (
        RE_COMMON_NEG_EXT.search(
            "A 10% weakening would have resulted in an immaterial mark-to-market loss."
        )
        is not None
    )

    _, fx28_pos, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t28_fx_pos",
            "fy": 2023,
            "sents": [
                "Note 8. Derivative Financial Instruments as of December 31, 2023.",
                "The Company enters into derivative instruments to manage certain "
                "exposures.",
                "The notional amount of foreign currency forward contracts was $25 "
                "million.",
            ],
        }
    )
    assert any(
        h[0] == "fx_notional_pm2_yr" and h[1] == "active_ye" for h in fx28_pos["fx"]
    ), f"Expected fx_notional_pm2_yr, got {fx28_pos['fx']}"

    # Condition 29: v107 zero-TP-loss FP fences (RE_COMMON_NEG_EXT, CR TRS, EQ RMBS, Table Stage B)
    from production.chainspec_ast_utils import RE_COMMON_POLICY_MODAL

    assert (
        RE_COMMON_POLICY_MODAL.search(
            "For the year ended December 31, 2007, the change in fair value of foreign "
            "exchange forward contracts was not material."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Interest rate swap agreements involve the periodic exchange of payments, "
            "without the exchange of the normal principal amount."
        )
        is not None
    )
    assert (
        RE_COMMON_NEG_EXT.search(
            "Certain investments may be subject to an interest rate floor."
        )
        is not None
    )

    _, cr29_neg, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t29_cr_neg",
            "fy": 2020,
            "sents": [
                "On March 20, 2020, we entered into a total return swap for the "
                "purpose of economically hedging our unfunded non-qualified "
                "supplemental retirement plan.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in cr29_neg["cr"]), (
        f"Expected CR supplemental retirement TRS fenced, got {cr29_neg['cr']}"
    )

    _, eq29_neg, _ = eval_doc_eq(
        {
            "doc_id": "t29_eq_neg",
            "fy": 2010,
            "sents": [
                "Total Short Mortgage Related Derivatives and CDS on Individual RMBS "
                "and CMBS with total return swaps in 2010.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in eq29_neg), (
        f"Expected EQ RMBS/CMBS TRS fenced, got {eq29_neg}"
    )

    from production.table_stage_b import eval_table_blocks_for_class
    from production.two_stage_compiler import _TBL_FLOW_HDR_RE

    assert (
        _TBL_FLOW_HDR_RE.search(
            "DerivativesDesignated Gain or (Loss)Recognized in OCIon "
            "Derivatives(Effective Portion) Reclassified FromAccumulated OCI"
        )
        is not None
    )
    cp29_tbl = eval_table_blocks_for_class(
        [
            {
                "hdr_txt": "December 31, 2009 United States Treasury Obligations (Level 1) $ 380,983,900",
                "text": "Commodity Futures Contracts (Level 1) $ 4,122,143",
                "cells": ["Commodity Futures Contracts (Level 1)", "$", "4,122,143"],
                "col_year_map": {2: "2009"},
            }
        ],
        "t29_cp_tbl",
        2009,
        "cp",
    )
    assert cp29_tbl["pos_nz"] == 0, (
        f"Expected Treasury Obligations table filtered, got {cp29_tbl}"
    )

    # Condition 30: v108 was_not_material modal bypass, sent_modal_fence, EQ/FX fences, and _TBL_FLOW_HDR_RE refinement
    _, fx30_neg, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t30_fx_neg",
            "fy": 2007,
            "sents": [
                "For the year ended December 31, 2007, the change in fair value of "
                "foreign exchange forward contracts was not material to the Company's "
                "consolidated financial statements.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in fx30_neg["fx"]), (
        f"Expected was not material to suppress 1364742-style FX, got {fx30_neg['fx']}"
    )

    _, ir30_neg, _ = eval_doc_ir(
        {
            "doc_id": "t30_ir_neg",
            "fy": 2011,
            "sents": [
                "From time to time, the Company manages the interest rate risk "
                "associated with the fair value of its fixed rate borrowings using "
                "fixed-to-floating interest rate swaps.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in ir30_neg), (
        f"Expected sent_modal_fence to suppress from time to time, got {ir30_neg}"
    )

    _, eq30_pos, _ = eval_doc_eq(
        {
            "doc_id": "t30_eq_pos",
            "fy": 2012,
            "sents": [
                "The Company estimates the fair value of the derivative warrant "
                "liabilities at December 31, 2012, and recognized a change in fair "
                "value of $1.2 million.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in eq30_pos), (
        f"Expected EQ change in fair value TP restored, got {eq30_pos}"
    )

    assert _TBL_FLOW_HDR_RE.search("Effective Portion") is None

    # Condition 31: v109 symmetric eq_warrant_is_deriv_strict, FX sent_modal_fence on para_year/concrete_verb, comparative zero, and policy/EQ fences
    _, fx31_neg, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t31_fx_neg",
            "fy": 2014,
            "sents": [
                "From time to time, the Company is exposed to foreign currency "
                "exchange risk and attempts to reduce this risk by entering into "
                "forward exchange contracts.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in fx31_neg["fx"]), (
        f"Expected sent_modal_fence to suppress fx_para_year_bind/concrete_verb, got {fx31_neg['fx']}"
    )

    _, eq31_pos, _ = eval_doc_eq(
        {
            "doc_id": "t31_eq_pos",
            "fy": 2011,
            "sents": [
                "At December 31, 2011, the derivative liability consists of warrants "
                "that were originally issued in private placements.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in eq31_pos), (
        f"Expected symmetric eq_warrant_is_deriv_strict TP, got {eq31_pos}"
    )

    _, eq31_neg, _ = eval_doc_eq(
        {
            "doc_id": "t31_eq_neg",
            "fy": 2021,
            "sents": [
                "As of March 31, 2021, we entered into warrant agreements to purchase "
                "crypto assets and embedded derivative liabilities.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in eq31_neg), (
        f"Expected RE_EQ_FP_FENCE to suppress crypto assets, got {eq31_neg}"
    )

    # Condition 32: v110 sentinel gap, fut_yr exit override, pm2_yr forms, and eq_capped_call_active
    from production.chainspec_ast_utils import build_doc_token_index

    doc_txt, _, _, s_starts, _, s_meta = build_doc_token_index(
        ["First sentence end.", "Start second sentence."], "t32_gap"
    )
    assert "\x01" in doc_txt and s_meta[0][1][2] + 1 == s_meta[1][1][1], (
        f"Expected 1-token sentinel gap, got {s_meta}"
    )

    _, ir32_pos, _ = eval_doc_ir(
        {
            "doc_id": "t32_ir_exit_fut",
            "fy": 1999,
            "sents": [
                "At September 30, 1999, the notional principal amounts of the interest "
                "rate swap agreements were $100 million, expiring in 2007.",
            ],
        }
    )
    assert not any(h[1] == "exited_ye" for h in ir32_pos), (
        f"Expected fut_yr exit override on expiring in 2007, got {ir32_pos}"
    )

    _, fx32_pos, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t32_fx_pm2",
            "fy": 1993,
            "sents": [
                "Derivative financial instruments were held during 1993.",
                "These financial instruments included foreign currency forward "
                "contracts of $372 million outstanding at year-end.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in fx32_pos["fx"]), (
        f"Expected fx_scale_outst_pm2 TP, got {fx32_pos['fx']}"
    )

    _, eq32_cc, _ = eval_doc_eq(
        {
            "doc_id": "t32_eq_cc",
            "fy": 2021,
            "sents": [
                "As of December 31, 2021, the capped call transactions are accounted "
                "for as derivative assets measured at fair value.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in eq32_cc), (
        f"Expected eq_capped_call_active TP, got {eq32_cc}"
    )

    # Condition 33: v111 bzero_nonzero_cell isolation, RE_USE_PRES verb-only, mature_exit-only fut_yr override, fx_cont/cp_comm_cont/cr_cds_pm2
    _, ir33_use_neg, _ = eval_doc_ir(
        {
            "doc_id": "t33_ir_use_neg",
            "fy": 2004,
            "sents": [
                "The company manages interest rate risk with the use of variable rate "
                "borrowings and interest rate swaps to hedge debt.",
            ],
        }
    )
    assert not any(h[0] == "ir_use_pm2" for h in ir33_use_neg), (
        f"Expected RE_USE_PRES to skip noun 'the use of', got {ir33_use_neg}"
    )

    _, ir33_settle_neg, _ = eval_doc_ir(
        {
            "doc_id": "t33_ir_settle_neg",
            "fy": 2020,
            "sents": [
                "In September 2019, Evergy issued $800.0 million of Senior Notes "
                "maturing in 2029 and paid $69.8 million to settle an interest rate "
                "swap agreement.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in ir33_settle_neg), (
        f"Expected settle not overridden by fut_yr 2029, got {ir33_settle_neg}"
    )

    _, cr33_neg, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t33_cr_nz_neg",
            "fy": 2007,
            "sents": [
                "Year Ended December 31, 2007 Mark-to-market credit derivatives "
                "1,937,160 1,336 167.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in cr33_neg["cr"]), (
        f"Expected nonzero_cell isolation on cr_year_anchor_position, got {cr33_neg['cr']}"
    )

    _, fx33_cont, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t33_fx_cont",
            "fy": 1993,
            "sents": [
                "These financial instruments included foreign exchange contracts of "
                "$372 million outstanding as of December 31, 1993.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in fx33_cont["fx"]), (
        f"Expected fx_cont_scale_outst TP, got {fx33_cont['fx']}"
    )

    # Condition 34: v112 ir_pay_rec_leg, ir_conv_rate_pm2, cp_util_purpose_pm2, para_year_bind fences, eq_deriv_trading_rev/warrant FP fences
    _, ir34_pr, _ = eval_doc_ir(
        {
            "doc_id": "t34_ir_pr",
            "fy": 1996,
            "sents": [
                "Pursuant to an interest rate swap agreement, the Company pays "
                "interest at a fixed rate and receives a variable rate of interest in "
                "return.",
            ],
        }
    )
    assert any(h[0] == "ir_pay_rec_leg" and h[1] == "active_ye" for h in ir34_pr), (
        f"Expected ir_pay_rec_leg TP, got {ir34_pr}"
    )

    _, ir34_pyb_neg, _ = eval_doc_ir(
        {
            "doc_id": "t34_ir_pyb_neg",
            "fy": 2019,
            "sents": [
                "For the year ended December 31, 2019.",
                "Our calculation of MFFO will exclude gains or losses on interest rate "
                "swaps entered into by the Company.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in ir34_pyb_neg), (
        f"Expected ir_para_year_bind fenced by MFFO neg_fence, got {ir34_pyb_neg}"
    )

    _, cp34_util, _ = eval_doc_fx_cp_cr(
        {
            "doc_id": "t34_cp_util",
            "fy": 2000,
            "sents": [
                "As of December 31, 2000, the Company enters into metal commodity "
                "contracts for copper and aluminum as hedges of gross margins.",
            ],
        }
    )
    assert any(h[1] == "active_ye" for h in cp34_util["cp"]), (
        f"Expected cp_util_purpose_pm2 TP, got {cp34_util['cp']}"
    )

    _, eq34_trd_neg, _ = eval_doc_eq(
        {
            "doc_id": "t34_eq_trd_neg",
            "fy": 2017,
            "sents": [
                "Our Market Services segment includes our Equity Derivative Trading "
                "and Clearing business.",
            ],
        }
    )
    assert not any(h[1] == "active_ye" for h in eq34_trd_neg), (
        f"Expected eq_deriv_trading_rev fenced, got {eq34_trd_neg}"
    )

    print("[PASS] All 34 Two-Stage Query Compiler conditions verified cleanly!")


if __name__ == "__main__":
    run_all_14_conditions()
