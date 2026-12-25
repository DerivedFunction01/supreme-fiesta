#!/usr/bin/env python3
"""Factored Grammar-Chain EFTS Compiler (EFTS-only, Gate-7 compliant).
Compiles the 7-slot derivative disclosure grammar into overlapping
2-hop and 3-hop EFTS NEAR(w) sub-chains across tight, medium, and
wide distance tiers.
"""

import re
from dataclasses import dataclass

_COMMODIT_RE = re.compile(r"\bcommodit")


@dataclass
class GrammarChainSpec:
    chain_id: str
    family: str  # modal_may | year_tied | voice_order | exit_full | exit_partial | exit_amort | eq_rescue | eq_guard | fx_chain | cp_chain | cr_chain | ir_chain
    risk_class: str  # ir | fx | cp | eq | cr | shared
    role: str  # fp_guard | fn_rescue | exited_signal | partial_guard | active_signal
    tier: str  # tight | medium | wide | phrase | dynamic_year
    query: str  # Exact Gate-7-clean EFTS query (or {fy}/{fy_fut} template for dynamic_year)
    category: str = "positive"


# Multi-window generator: emits (tight, medium, wide) variants for each 2-hop / 3-hop skeleton
SKELETONS: list[
    tuple[str, str, str, str, tuple[str, ...], tuple[tuple[str, tuple[int, ...]], ...]]
] = [
    # --- 1. Active vs Passive Voice Ordering (IR / FX / Shared) ---
    (
        "gc_act_we_ent_swap",
        "voice_order",
        "shared",
        "active_signal",
        ("we", "entered", "swap"),
        (("tight", (2, 4)), ("medium", (3, 6)), ("wide", (4, 10))),
    ),
    (
        "gc_pas_swaps_ent",
        "voice_order",
        "shared",
        "active_signal",
        ("swaps", "were", "entered"),
        (
            ("tight", (2, 2)),
            ("medium", (3, 4)),
        ),
    ),
    (
        "gc_act_we_term_swap",
        "exit_full",
        "shared",
        "exited_signal",
        ("we", "terminated", "swap"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_pas_swaps_term",
        "exit_full",
        "shared",
        "exited_signal",
        ("swaps", "were", "terminated"),
        (
            ("tight", (2, 2)),
            ("medium", (3, 4)),
        ),
    ),
    (
        "gc_pas_swap_term",
        "exit_full",
        "shared",
        "exited_signal",
        ("swap", "was", "terminated"),
        (
            ("tight", (2, 2)),
            ("medium", (3, 4)),
        ),
    ),
    # --- 2. May (month) vs may (modal verb) Separation ---
    (
        "gc_mod_we_may_ent",
        "modal_may",
        "shared",
        "fp_guard",
        ("we", "may", "enter"),
        (
            ("tight", (1, 1)),
            ("medium", (2, 2)),
        ),
    ),
    (
        "gc_mod_co_may_util",
        "modal_may",
        "shared",
        "fp_guard",
        ("company", "may", "utilize"),
        (
            ("tight", (1, 1)),
            ("medium", (2, 2)),
        ),
    ),
    (
        "gc_mod_may_use_deriv",
        "modal_may",
        "shared",
        "fp_guard",
        ("may", "use", "derivatives"),
        (
            ("tight", (2, 3)),
            ("medium", (3, 5)),
        ),
    ),
    (
        "gc_cal_ended_may31",
        "modal_may",
        "shared",
        "active_signal",
        ("ended", "may", "31"),
        (("tight", (1, 1)),),
    ),
    # --- 3. Subject-Tied Full Exit vs Partial Exit vs Residual Amortization ---
    (
        "gc_ir_term_all_swaps",
        "exit_full",
        "ir",
        "exited_signal",
        ("terminated", "all", "swaps"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_ir_no_swaps_outst",
        "exit_full",
        "ir",
        "exited_signal",
        ("no", "swaps", "outstanding"),
        (
            ("tight", (3, 2)),
            ("medium", (5, 4)),
        ),
    ),
    (
        "gc_ir_swaps_matured",
        "exit_full",
        "ir",
        "exited_signal",
        ("swaps", "matured"),
        (
            ("tight", (2,)),
            ("medium", (4,)),
        ),
    ),
    (
        "gc_ir_term_cert_swaps",
        "exit_partial",
        "ir",
        "partial_guard",
        ("terminated", "certain", "swaps"),
        (
            ("tight", (2, 3)),
            ("medium", (3, 5)),
        ),
    ),
    (
        "gc_ir_term_port_swaps",
        "exit_partial",
        "ir",
        "partial_guard",
        ("terminated", "portion", "swaps"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_sh_rem_notional",
        "exit_partial",
        "shared",
        "partial_guard",
        ("remaining", "notional"),
        (
            ("tight", (2,)),
            ("medium", (4,)),
        ),
    ),
    (
        "gc_ir_unamort_swaps",
        "exit_amort",
        "ir",
        "fp_guard",
        ("unamortized", "swaps", "amortized"),
        (
            ("tight", (3, 4)),
            ("medium", (5, 8)),
        ),
    ),
    (
        "gc_ir_amort_aoci_swp",
        "exit_amort",
        "ir",
        "fp_guard",
        ("amortized", "comprehensive", "swaps"),
        (
            ("tight", (4, 5)),
            ("medium", (6, 8)),
        ),
    ),
    (
        "gc_sh_recl_aoci_term",
        "exit_amort",
        "shared",
        "fp_guard",
        ("reclassified", "comprehensive", "terminated"),
        (
            ("tight", (4, 5)),
            ("medium", (6, 8)),
        ),
    ),
    # --- 4. FX Subject-Tied Active & Exit Chains (Attacking 60 B2d FNs + 31 EX_FP!) ---
    (
        "gc_fx_all_fwd_sett",
        "exit_full",
        "fx",
        "exited_signal",
        ("all", "forward", "settled"),
        (
            ("tight", (3, 4)),
            ("medium", (5, 6)),
        ),
    ),
    (
        "gc_fx_no_curr_outst",
        "exit_full",
        "fx",
        "exited_signal",
        ("no", "currency", "outstanding"),
        (
            ("tight", (3, 4)),
            ("medium", (5, 6)),
        ),
    ),
    (
        "gc_fx_fwd_contr_sett",
        "exit_full",
        "fx",
        "exited_signal",
        ("forward", "contracts", "settled"),
        (
            ("tight", (2, 3)),
            ("medium", (3, 5)),
        ),
    ),
    (
        "gc_fx_ent_fx_contr",
        "fx_chain",
        "fx",
        "fn_rescue",
        ("entered", "foreign", "exchange"),
        (
            ("tight", (3, 2)),
            ("medium", (5, 3)),
        ),
    ),
    (
        "gc_fx_curr_fwd_contr",
        "fx_chain",
        "fx",
        "fn_rescue",
        ("currency", "forward", "contracts"),
        (
            ("tight", (2, 2)),
            ("medium", (4, 3)),
        ),
    ),
    (
        "gc_fx_curr_hedg_fair",
        "fx_chain",
        "fx",
        "fn_rescue",
        ("currency", "hedges", "fair"),
        (
            ("tight", (3, 5)),
            ("medium", (4, 8)),
        ),
    ),
    # --- 5. CP Derivative-vs-Supply & Exit Chains (ZERO bare 'commodity'!) ---
    (
        "gc_cp_no_open_deriv",
        "exit_full",
        "shared",
        "exited_signal",
        ("no", "open", "derivatives"),
        (
            ("tight", (2, 3)),
            ("medium", (3, 5)),
        ),
    ),
    (
        "gc_cp_held_no_deriv",
        "exit_full",
        "shared",
        "exited_signal",
        ("held", "no", "derivatives"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_cp_natgas_swap",
        "cp_chain",
        "cp",
        "fn_rescue",
        ("natural", "gas", "swap"),
        (
            ("tight", (2, 3)),
            ("medium", (2, 6)),
        ),
    ),
    (
        "gc_cp_crude_swap",
        "cp_chain",
        "cp",
        "fn_rescue",
        ("crude", "oil", "swap"),
        (
            ("tight", (2, 3)),
            ("medium", (2, 6)),
        ),
    ),
    (
        "gc_cp_fuel_swp_not",
        "cp_chain",
        "cp",
        "fn_rescue",
        ("fuel", "swap", "notional"),
        (
            ("tight", (3, 6)),
            ("medium", (5, 10)),
        ),
    ),
    # --- 6. EQ Active Rescues & Non-Derivative FP-Guards (Attacking 116 S0 FNs + 198 FPs!) ---
    (
        "gc_eq_emb_conv_bif",
        "eq_rescue",
        "shared",
        "fn_rescue",
        ("embedded", "conversion", "bifurcated"),
        (
            ("tight", (3, 4)),
            ("medium", (5, 6)),
        ),
    ),
    (
        "gc_eq_conv_feat_liab",
        "eq_rescue",
        "shared",
        "fn_rescue",
        ("conversion", "feature", "derivative", "liability"),
        (
            ("tight", (2, 4, 2)),
            ("medium", (3, 6, 3)),
        ),
    ),
    (
        "gc_eq_conv_note_opt",
        "eq_rescue",
        "shared",
        "fn_rescue",
        ("convertible", "notes", "conversion", "option"),
        (
            ("tight", (2, 4, 2)),
            ("medium", (3, 6, 3)),
        ),
    ),
    (
        "gc_eq_warr_not_idx",
        "eq_rescue",
        "eq",
        "fn_rescue",
        ("warrants", "not", "indexed", "stock"),
        (
            ("tight", (4, 2, 4)),
            ("medium", (6, 3, 5)),
        ),
    ),
    (
        "gc_eq_net_sett_warr",
        "eq_rescue",
        "eq",
        "fn_rescue",
        ("net", "settlement", "warrants", "derivative"),
        (
            ("tight", (2, 4, 4)),
            ("medium", (2, 6, 6)),
        ),
    ),
    (
        "gc_eq_warr_acct_liab",
        "eq_rescue",
        "eq",
        "fn_rescue",
        ("warrants", "accounted", "liabilities", "fair"),
        (
            ("tight", (4, 3, 3)),
            ("medium", (6, 4, 5)),
        ),
    ),
    (
        "gc_eq_put_fwd_opt",
        "eq_rescue",
        "shared",
        "fn_rescue",
        ("put", "option", "forward", "option"),
        (
            ("tight", (2, 5, 2)),
            ("medium", (2, 8, 2)),
        ),
    ),
    (
        "gc_eq_cov_call_hedg",
        "eq_rescue",
        "shared",
        "fn_rescue",
        ("covered", "calls", "hedging", "instruments"),
        (("tight", (2, 5, 3)),),
    ),
    (
        "gc_eq_deriv_liab_rev",
        "eq_rescue",
        "shared",
        "fn_rescue",
        ("derivative", "liability", "revalued", "reporting"),
        (
            ("tight", (2, 4, 4)),
            ("medium", (2, 6, 6)),
        ),
    ),
    (
        "gc_eq_warr_eq_class",
        "eq_guard",
        "eq",
        "fp_guard",
        ("warrants", "equity", "classified", "remeasurement"),
        (("tight", (4, 2, 6)),),
    ),
    (
        "gc_eq_fwd_sale_eq",
        "eq_guard",
        "shared",
        "fp_guard",
        ("forward", "sale", "classified", "equity"),
        (("tight", (2, 5, 3)),),
    ),
    (
        "gc_eq_conv_nolong_sep",
        "eq_guard",
        "shared",
        "fp_guard",
        ("embedded", "conversion", "longer", "separated"),
        (("tight", (2, 5, 3)),),
    ),
    (
        "gc_eq_fvo_not_bif",
        "eq_guard",
        "shared",
        "fp_guard",
        ("fair", "value", "option", "not", "bifurcated"),
        (("tight", (2, 2, 5, 2)),),
    ),
    (
        "gc_eq_warr_exp_ex",
        "eq_guard",
        "eq",
        "exited_signal",
        ("warrants", "exercised", "expired"),
        (
            ("tight", (4, 3)),
            ("medium", (6, 4)),
        ),
    ),
    (
        "gc_eq_warr_expired",
        "eq_guard",
        "eq",
        "exited_signal",
        ("warrants", "expired"),
        (
            ("tight", (2,)),
            ("medium", (4,)),
        ),
    ),
    (
        "gc_eq_warr_nolong_out",
        "eq_guard",
        "eq",
        "exited_signal",
        ("warrants", "longer", "outstanding"),
        (
            ("tight", (3, 2)),
            ("medium", (5, 3)),
        ),
    ),
    (
        "gc_eq_unw_port_warr",
        "exit_partial",
        "eq",
        "partial_guard",
        ("unwound", "portion", "warrant"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_eq_asr_treas_stk",
        "eq_guard",
        "shared",
        "fp_guard",
        ("accelerated", "share", "repurchase", "treasury"),
        (("tight", (2, 2, 6)),),
    ),
    # --- 7. CR Bank-vs-CDS Disambiguators & Exit Chains ---
    (
        "gc_cr_no_outst_cds",
        "exit_full",
        "cr",
        "exited_signal",
        ("no", "outstanding", "credit", "default"),
        (
            ("tight", (2, 3, 2)),
            ("medium", (4, 5, 2)),
        ),
    ),
    (
        "gc_cr_prot_sold_cr",
        "cr_chain",
        "cr",
        "fn_rescue",
        ("protection", "sold", "credit"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_cr_prot_purch_cr",
        "cr_chain",
        "cr",
        "fn_rescue",
        ("protection", "purchased", "credit"),
        (
            ("tight", (2, 4)),
            ("medium", (3, 6)),
        ),
    ),
    (
        "gc_cr_cds_not_tight",
        "cr_chain",
        "cr",
        "fn_rescue",
        ("credit", "default", "swaps", "notional"),
        (
            ("tight", (2, 2, 4)),
            ("medium", (2, 2, 8)),
        ),
    ),
]

PHRASE_CHAINS: list[GrammarChainSpec] = [
    GrammarChainSpec(
        "gc_phr_modal_may_v29",
        "modal_may",
        "shared",
        "fp_guard",
        "phrase",
        '"we may enter into" OR "we may utilize" OR "may from time to time"',
        "boil_burden",
    ),
    GrammarChainSpec(
        "gc_phr_month_may_v29",
        "modal_may",
        "shared",
        "active_signal",
        "phrase",
        '"effective may" OR "maturing in may" OR "as of may 31"',
        "positive",
    ),
    GrammarChainSpec(
        "gc_phr_part_term_v29",
        "exit_partial",
        "shared",
        "partial_guard",
        "phrase",
        '"entered into new swaps" OR "partial termination"',
        "positive",
    ),
    GrammarChainSpec(
        "gc_phr_cp_exc_trap_v29",
        "exit_partial",
        "shared",
        "partial_guard",
        "phrase",
        '"no commodity derivative contracts outstanding" AND "other than"',
        "positive",
    ),
    GrammarChainSpec(
        "gc_phr_eq_downrnd_v29",
        "eq_rescue",
        "shared",
        "fn_rescue",
        "phrase",
        '"down-round" AND "derivative liability" AND "ASC 815-40"',
        "positive",
    ),
    GrammarChainSpec(
        "gc_phr_eq_fix4fix_v29",
        "eq_rescue",
        "shared",
        "fn_rescue",
        "phrase",
        '"fixed-for-fixed" AND "ASC 815" AND "variable number of shares"',
        "positive",
    ),
]

# Year-tied dynamic templates (resolved per filing fiscal year t: {fy}, {fy_prev}, {fy_fut})
DYNAMIC_YEAR_CHAINS: list[
    tuple[str, str, str, str, tuple[str, ...], tuple[int, ...]]
] = [
    (
        "gc_yr_term_fy_swaps",
        "year_tied",
        "ir",
        "exited_signal",
        ("terminated", "{fy}", "swaps"),
        (2, 6),
    ),
    (
        "gc_yr_mat_fy_swap",
        "year_tied",
        "ir",
        "exited_signal",
        ("matured", "{fy}", "swap"),
        (2, 5),
    ),
    (
        "gc_yr_mat_thr_fut",
        "year_tied",
        "shared",
        "active_signal",
        ("maturing", "through", "{fy_fut}"),
        (2, 2),
    ),
    (
        "gc_yr_outst_dec_fy",
        "year_tied",
        "shared",
        "active_signal",
        ("outstanding", "december", "{fy}"),
        (5, 2),
    ),
    (
        "gc_yr_exp_fy_warr",
        "year_tied",
        "eq",
        "exited_signal",
        ("expired", "{fy}", "warrants"),
        (3, 6),
    ),
    (
        "gc_yr_may_fy_swaps",
        "modal_may",
        "ir",
        "active_signal",
        ("may", "{fy}", "swaps"),
        (1, 4),
    ),
]


def build_near_query(tokens: tuple[str, ...], wins: tuple[int, ...]) -> str:
    parts = [tokens[0]]
    for w, tok in zip(wins, tokens[1:]):
        parts.append(f"NEAR({w})")
        parts.append(tok)
    return " ".join(parts)


def compile_all_candidates() -> list[GrammarChainSpec]:
    out: list[GrammarChainSpec] = []
    for base_id, fam, rc, role, toks, tiers in SKELETONS:
        for tier_name, wins in tiers:
            q = build_near_query(toks, wins)
            cid = f"{base_id}_{tier_name[0]}_v29"
            cat = (
                "closing_exited"
                if role == "exited_signal"
                else ("boil_burden" if role == "fp_guard" else "positive")
            )
            out.append(GrammarChainSpec(cid, fam, rc, role, tier_name, q, cat))
    out.extend(PHRASE_CHAINS)
    for cid, fam, rc, role, toks, wins in DYNAMIC_YEAR_CHAINS:
        q = build_near_query(toks, wins)
        cat = "closing_exited" if role == "exited_signal" else "positive"
        out.append(
            GrammarChainSpec(f"{cid}_v29", fam, rc, role, "dynamic_year", q, cat)
        )
    return out


if __name__ == "__main__":
    cands = compile_all_candidates()
    # Gate-7 syntax audit on all compiled chains
    bad = 0
    for c in cands:
        if "'" in c.query or '"' in c.query and " NEAR(" in c.query:
            print("[BAD]", c.chain_id, c.query)
            bad += 1
        if c.risk_class == "cp" and _COMMODIT_RE.search(c.query.lower()):
            print("[BAD CP BARE]", c.chain_id, c.query)
            bad += 1
    assert bad == 0, f"{bad} Gate-7 violations!"
    print(
        f"[compile_grammar_chains] Compiled {len(cands)} Gate-7-clean candidate chains (0 violations):"
    )
    by_tier = {}
    for c in cands:
        by_tier[c.tier] = by_tier.get(c.tier, 0) + 1
    print("  by tier:", by_tier)
