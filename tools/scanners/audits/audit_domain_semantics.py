"""Domain-semantic guard scanning actual query ASTs (r.pos.legs / or_series) and rule IDs.
Uses a frozen legacy allowlist from v401 so all new/modified rules are checked unconditionally.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    REPO = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    REPO = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from production.efts_pure_rules import RULES_BY_CLASS

COMMODITY_NOUNS = {
    "rubbr",
    "rubber",
    "lith",
    "lithium",
    "cocoa",
    "ironr",
    "iron",
    "ore",
    "coff",
    "coffee",
    "urea",
    "ammon",
    "ammonia",
    "wheat",
    "lng",
    "coblt",
    "cobalt",
    "barly",
    "barley",
    "oats",
    "canla",
    "canola",
    "palmo",
    "palm",
    "timbr",
    "timber",
    "bauxt",
    "bauxite",
    "alumn",
    "alumina",
    "mangn",
    "manganese",
    "tungst",
    "tungsten",
    "uranm",
    "uranium",
    "graph",
    "graphite",
    "silcn",
    "silicon",
    "methnl",
    "methanol",
    "ethyl",
    "ethylene",
    "propl",
    "propylene",
    "benzn",
    "benzene",
    "styrn",
    "styrene",
    "resin",
    "cattl",
    "cattle",
    "hogs",
    "dairy",
    "milk",
    "frght",
    "freight",
    "bunkr",
    "bunker",
    "chart",
    "charter",
    "lumbr",
    "lumber",
    "pulp",
    "prop",
    "propane",
    "jetfl",
    "jet",
    "fuel",
    "emiss",
    "emissions",
    "corn",
    "soy",
    "soybean",
    "alum",
    "aluminum",
    "copper",
    "gold",
    "silver",
    "nickel",
    "zinc",
    "steel",
    "coal",
    "tar",
    "asphl",
    "asphalt",
    "bitum",
    "bitumen",
    "coke",
    "petck",
    "biods",
    "ethnl",
    "smelt",
    "smelter",
    "beef",
    "pork",
    "buttr",
    "butter",
    "chees",
    "cheese",
    "whey",
    "biogs",
    "biogas",
    "bioms",
    "biomass",
    "geoth",
    "geothermal",
    "wind",
    "solar",
    "hydro",
    "hurrc",
    "hurricane",
    "temp",
    "temperature",
    "rainf",
    "wethr",
    "indm",
    "indium",
    "basel",
    "baseload",
    "congs",
    "congestion",
    "nodal",
    "zonal",
    "ppa",
    "rec",
    "rin",
    "takpy",
    "take",
    "tolln",
    "offtk",
    "peakg",
    "crssp",
    "crksp",
    "spksp",
    "drksp",
    "soya",
    "rapes",
    "sunfl",
    "sorgh",
    "rice",
    "orang",
    "potsh",
    "phosp",
    "soda",
    "chlor",
    "caust",
    "titan",
    "vanad",
    "molyb",
    "chrom",
    "magns",
    "antim",
    "bismt",
    "gallm",
    "rhodm",
    "iridm",
}
CROSS_EQ_TOKENS = {"eqswp", "acsh", "cbhdg", "capcl", "wrtrn", "antidilutive"}
CROSS_CR_TOKENS = {"knin", "knout", "lng", "smelt"}

# Frozen legacy v401 allowlist (pre-existing rules before AST-wide enforcement)
LEGACY_ALLOWLIST = frozenset(
    [
        "CROSS_COMM:ir:ir_v354_rec_fix_discont",
        "MH1:cp:cp_c_cc_fut_fv",
        "MH1:cp:cp_comm_coll_cf",
        "MH1:cp:cp_d2_ag_fwd_fv",
        "MH1:cp:cp_d_cctr_hdg",
        "MH1:cp:cp_d_copper_hedge_all",
        "MH1:cp:cp_d_metals_options_p04",
        "MH1:cp:cp_e_crude_forward_fy",
        "MH1:cp:cp_e_oil_hedging_fy8",
        "MH1:cp:cp_g78_fut_merch_comm_hedg",
        "MH1:cp:cp_m_commodity_contracts_collar",
        "MH1:cp:cp_m_crude_oil_collar",
        "MH1:cp:cp_n_diesel_forward_unr_c1",
        "MH1:cp:cp_o_commodity_fair_n8",
        "MH1:cp:cp_o_commodity_unrealized_n8",
        "MH1:cp:cp_o_energy_hedging_n8",
        "MH1:cp:cp_v109_comm_opt_deriv_a",
        "MH1:cp:cp_v109_comm_opt_swaps_b",
        "MH1:cp:cp_v123_comm_rel_deriv",
        "MH1:cp:cp_v133_comm_fwds_hedge_fy",
        "MH1:cp:cp_v155_wheat_fut_sfy2",
        "MH1:cp:cp_v21_comm_fwd_hdg_dec_c1",
        "MH1:cp:cp_v29_commodities_swap_fy",
        "MH1:cp:cp_v43_comm_ctr8_mtm2_hdg",
        "MH1:cp:cp_v91_basis_opt_swap",
        "MH1:cp:cp_v91_comm_hedg_basis_swap",
        "MH1:cp:cp_v91_comm_hedg_opt_swap",
        "MH1:cp:cp_v91_comm_nat_fut",
        "MH1:cp:cp_z2_energy_derivatives_fv_c2",
        "MH1:cr:cr_g_trs_sg_sfas133_c1",
        "MH1:cr:cr_m_credit_default_swaps_pre04",
        "MH1:cr:cr_m_credit_derivatives_pre04",
        "MH1:cr:cr_p_cp_notamt_fy",
        "MH1:cr:cr_sprd_lk_hedg",
        "MH1:cr:cr_v110_notional_risk_swap",
        "MH1:cr:cr_v123_adj_tr_notional",
        "MH1:cr:cr_v131_cdss_written_fy",
        "MH1:cr:cr_v134_cr_purch_emb_fy",
        "MH1:cr:cr_v142_trs_pot_swap",
        "MH1:cr:cr_v172_deriv_debt_time_pre04",
        "MH1:cr:cr_v180_01_credit_event_credit_derivati",
        "MH1:cr:cr_v180_06_swaps_and_total_credit",
        "MH1:cr:cr_v180_10_credit_exposures_otc_derivat",
        "MH1:cr:cr_v181_trs_risk_val_fym1_pre08",
        "MH1:cr:cr_v189_fair_notes_hedging_fy_pre08",
        "MH1:cr:cr_v241_fin45_cr_derivs_not_pre08",
        "MH1:cr:cr_v241_mitig_cd_notional_pre08",
        "MH1:cr:cr_v26_ref_obl_swap",
        "MH1:cr:cr_v26_trs_thou_deriv",
        "MH1:cr:cr_v71_rpa_guarantor_s1",
        "MH1:eq:eq_3z_deriv_warrs_not_l3_c1",
        "MH1:eq:eq_3z_eq_fwd_sfas133_emb_c1",
        "MH1:eq:eq_3z_eq_link_sfas133_deriv_c1",
        "MH1:eq:eq_3z_eq_swaps_bif_bifn_c1",
        "MH1:eq:eq_3z_prep_fwd_bs_emb_c1",
        "MH1:eq:eq_3z_warrs_liab_bin_conv_c1",
        "MH1:eq:eq_c_eqc_hed_n8",
        "MH1:eq:eq_d_warr_gain_fy",
        "MH1:eq:eq_derivative_warrant_fair_n8",
        "MH1:eq:eq_equity_swaps_hedge_n8",
        "MH1:eq:eq_g77_conv_feat_note_sens",
        "MH1:eq:eq_v107_conv_opt_warr",
        "MH1:eq:eq_v108_deriv_mark_notes",
        "MH1:eq:eq_v112_liab_repurch_notes",
        "MH1:eq:eq_v116_call_put_prom",
        "MH1:eq:eq_v116_conv_dil_pref",
        "MH1:eq:eq_v116_liab_bs_prom",
        "MH1:eq:eq_v118_liab_opt_redemp",
        "MH1:eq:eq_v119_conv_dil_scholes_pref",
        "MH1:eq:eq_v126_eq_idx_deriv_fy",
        "MH1:eq:eq_v126_prep_fwd_ctr_fy",
        "MH1:eq:eq_v126_warr_bin_lat",
        "MH1:eq:eq_v132_deriv_used_fwd_fut",
        "MH1:eq:eq_v132_deriv_used_opt",
        "MH1:eq:eq_v142_grant_val_emp_warr",
        "MH1:eq:eq_v149_equity_indexed",
        "MH1:eq:eq_v155_sh_opt_not_pre00",
        "MH1:eq:eq_v160_to_hedge_eq_sfy2",
        "MH1:eq:eq_v165_warr_opt_conv",
        "MH1:eq:eq_v171_warr_cap_curr",
        "MH1:eq:eq_v172_warr_opt_inv",
        "MH1:eq:eq_v174_warr_bus_purch",
        "MH1:eq:eq_v176_opt_bus_chg",
        "MH1:eq:eq_v183_ex_warr_held_fyp1_pre08",
        "MH1:eq:eq_v187_auth_deriv_ensure",
        "MH1:eq:eq_v190_derivatives_embedded_total_fy",
        "MH1:eq:eq_v196_warr_ex_ord_fy",
        "MH1:eq:eq_v198_open_fwd_fair_fut",
        "MH1:eq:eq_v22_convpref_asc480_bs_c1",
        "MH1:eq:eq_v234_swap_notional_ord",
        "MH1:eq:eq_v239_cftc_stock_indices_opt_pre00",
        "MH1:eq:eq_v43_idx_ann4_crediting",
        "MH1:eq:eq_v48_annuity_emb_fy",
        "MH1:eq:eq_v49_mand_conv_remeas",
        "MH1:eq:eq_v52_warrs_liab6_asc_815_preferred",
        "MH1:eq:eq_v56_deriv_warrs_liab_own_stock",
        "MH1:eq:eq_v56_pref_warrs_gl_reset",
        "MH1:eq:eq_v56_pref_warrs_mezz_pik",
        "MH1:eq:eq_v58_promissory_gl_liab",
        "MH1:eq:eq_v59_trss_mc",
        "MH1:eq:eq_v59_warrs_deriv_133_matur",
        "MH1:eq:eq_v60_put_opt_unr_warrs_p04",
        "MH1:eq:eq_v60_stk_fut_mtm",
        "MH1:eq:eq_v60p_eq_swaps_reprice_exercised_nb",
        "MH1:eq:eq_v60p_note_hedge_instrument",
        "MH1:eq:eq_v62_cashless_ex_eitf_prom",
        "MH1:eq:eq_v62_eq_swaps_lvl3_warrs",
        "MH1:eq:eq_v91_fwd_stk_conv_opt",
        "MH1:eq:eq_v95_emb_conv_bonds",
        "MH1:eq:eq_v95_warr_ent_conv",
        "MH1:eq:eq_v96_warr_liab_mtm_fy2",
        "MH1:eq:eq_v97_eq_idx_fut_fy2",
        "MH1:eq:eq_v99_eq_fut_not_mh1",
        "MH1:fx:fx_currency_swaps_settlement_n8",
        "MH1:fx:fx_d_curr_fwds_euro",
        "MH1:fx:fx_foreign_currency_der_outstanding_n8_c2",
        "MH1:fx:fx_foreign_currency_hed_assets_n8",
        "MH1:fx:fx_forward_foreign_exch_fair_n8_c2",
        "MH1:fx:fx_fxc_not_fy8",
        "MH1:fx:fx_m_foreign_currency_forward_notional",
        "MH1:fx:fx_m_foreign_currency_hedges_hedge",
        "MH1:fx:fx_m_forward_exchange_notional",
        "MH1:fx:fx_o_currency_notional_n8",
        "MH1:fx:fx_v100_curr_contr_unrl_04a",
        "MH1:fx:fx_v105_curr_agree_swap_a",
        "MH1:fx:fx_v106_curr_fut_exch",
        "MH1:fx:fx_v106_exch_denom_not",
        "MH1:fx:fx_v106_fwd_unrl_contr",
        "MH1:fx:fx_v107_exch_fair_trans",
        "MH1:fx:fx_v107_exch_hedge_trans",
        "MH1:fx:fx_v109_cur_hedg_fwd_a",
        "MH1:fx:fx_v109_cur_hedg_fwd_b",
        "MH1:fx:fx_v111_ctr_val_loss_a",
        "MH1:fx:fx_v121_fwd_exch_ctr_mat_pre04",
        "MH1:fx:fx_v126_fx_fwd_mat_fy",
        "MH1:fx:fx_v129_fe_fwds_fy8_c4",
        "MH1:fx:fx_v153_hedge_curr_pre08",
        "MH1:fx:fx_v155_for_hedg_ctr_pre08",
        "MH1:fx:fx_v161_for_vol_pre08",
        "MH1:fx:fx_v171_exch_term_assets_fyp1",
        "MH1:fx:fx_v172_exch_rights_assoc",
        "MH1:fx:fx_v177_curr_fwd_purp",
        "MH1:fx:fx_v179_curr_rates_deriv_pre08",
        "MH1:fx:fx_v180_for_exch_ctr_fyp1_pre08",
        "MH1:fx:fx_v189_hedge_exchange_agreement_fy_p1",
        "MH1:fx:fx_v89_had_fwd_ctr_m2",
        "MH1:fx:fx_v93_pre04_for_curr_hedges",
        "MH1:ir:ir_2p__rate_caps_notional",
        "MH1:ir:ir_c_irs_fix_n8",
        "MH1:ir:ir_c_tls_des_n8",
        "MH1:ir:ir_e_rt_swp_ast_fy_c2",
        "MH1:ir:ir_g77_rate_caps_float_pre00",
        "MH1:ir:ir_g77_rate_swap_reduce_pre00",
        "MH1:ir:ir_g78_rate_risk_swap_fut",
        "MH1:ir:ir_g81_mort_loan_comm_deriv",
        "MH1:ir:ir_ir_swaps_maturities_n8",
        "MH1:ir:ir_m_interest_rate_collar_notional",
        "MH1:ir:ir_m_interest_rate_contracts_notional",
        "MH1:ir:ir_m_interest_rate_hedges_fair_c2",
        "MH1:ir:ir_p_irs_recfix_fy",
        "MH1:ir:ir_p_tls_notamts_fy",
        "MH1:ir:ir_phr_rate_swap_agreement_to_c2",
        "MH1:ir:ir_phr_use_interest_rate_swap",
        "MH1:ir:ir_swap_convert_n8",
        "MH1:ir:ir_swap_fair_n8_c2",
        "MH1:ir:ir_swap_libor_n8",
        "MH1:ir:ir_swaps_pay_n8",
        "MH1:ir:ir_tail_fra_not",
        "MH1:ir:ir_v105_fut_fair_unrl_a",
        "MH1:ir:ir_v105_fut_fair_unrl_b",
        "MH1:ir:ir_v107_int_mat_unrl",
        "MH1:ir:ir_v111_pre05_agr_fixed_flt",
        "MH1:ir:ir_v111_pre05_swaps_deriv",
        "MH1:ir:ir_v111_rate_cap_fixed_a",
        "MH1:ir:ir_v111_swaps_cap_fixed_b",
        "MH1:ir:ir_v113_treas_not_deriv",
        "MH1:ir:ir_v147_rates_contracts_rate_swap",
        "MH1:ir:ir_v149_swaps_deriv_comm_fy",
        "MH1:ir:ir_v152_interest_hedge_debt_pre00",
        "MH1:ir:ir_v159_int_fair_auc",
        "MH1:ir:ir_v160_rate_swap_bal_sfy2",
        "MH1:ir:ir_v161_rate_prob_pre00",
        "MH1:ir:ir_v166_net_lower_int_pre08",
        "MH1:ir:ir_v168_rate_swap_price_fair_pre00",
        "MH1:ir:ir_v169_rate_hedge_swaps_pre00",
        "MH1:ir:ir_v172_rate_ben_chg",
        "MH1:ir:ir_v189_gains_loss_options_fy_m1",
        "MH1:ir:ir_v225_eb18_16_fy",
        "MH1:ir:ir_v72_not_bal_swaps_std",
        "MH1:ir:ir_v91_fut_rate_comm_fwd",
        "MH1:ir:ir_v91_rate_lock_fv",
        "MH1:ir:ir_v93_fair_fut_deriv_open",
        "MH1:ir:ir_v95_uses_deriv_ccy",
        "MH1:ir:ir_v98_floor_comm_fc_mh1",
    ]
)


# Explicit user-approved post-v358 min_hits=1 exceptions (LEGACY_ALLOWLIST remains frozen at 194)
APPROVED_MH1_EXCEPTIONS = {
    "MH1:fx:fx_v615_rmbs_aud_curr_swap": (
        "User-approved v615 narrow exception: verified genuine cross-currency swap "
        "disclosure "
        "in 2003-2006 Australian RMBS trusts (15 FX FNs / 0 TNs across 13 CIKs), "
        "occurring once "
        "per filing; SHARED_NEG_01 kills 0."
    ),
}


def _extract_ast_tokens(rule) -> set[str]:
    toks = set(rule.rule_id.lower().split("_"))
    for s in rule.pos.or_series or ():
        toks.update(s.lower().split())
    for leg in rule.pos.legs or ():
        for attr in ("token", "text", "left", "right"):
            val = getattr(leg, attr, None)
            if isinstance(val, str):
                toks.update(val.lower().split())
    return toks


def main() -> int:
    violations = []
    for rc in ("ir", "fx", "cp", "cr", "eq"):
        for r in RULES_BY_CLASS[rc]:
            rid = r.rule_id
            toks = _extract_ast_tokens(r)
            m_ver = re.search(r"_v(\d+)", rid)
            is_post_v358 = bool(m_ver and int(m_ver.group(1)) > 358)
            if r.min_hits < 2:
                key = f"MH1:{rc}:{rid}"
                if key in APPROVED_MH1_EXCEPTIONS:
                    pass
                elif is_post_v358:
                    violations.append(f"POST_V358_{key}")
                elif key not in LEGACY_ALLOWLIST:
                    violations.append(key)
            if rc in ("ir", "fx", "cr", "eq") and (toks & COMMODITY_NOUNS):
                key = f"CROSS_COMM:{rc}:{rid}"
                if key not in LEGACY_ALLOWLIST:
                    violations.append(f"{key}:{sorted(toks & COMMODITY_NOUNS)}")
            if rc in ("cp", "fx", "ir", "cr") and (toks & CROSS_EQ_TOKENS):
                key = f"CROSS_EQ:{rc}:{rid}"
                if key not in LEGACY_ALLOWLIST:
                    violations.append(f"{key}:{sorted(toks & CROSS_EQ_TOKENS)}")
            if rc == "cr" and (toks & CROSS_CR_TOKENS):
                key = f"CROSS_CR:{rc}:{rid}"
                if key not in LEGACY_ALLOWLIST:
                    violations.append(f"{key}:{sorted(toks & CROSS_CR_TOKENS)}")
    print(
        f"Domain-Semantic Guard (AST-wide, frozen allowlist={len(LEGACY_ALLOWLIST)}, approved_mh1_exceptions={len(APPROVED_MH1_EXCEPTIONS)}): {len(violations)} violations"
    )
    for v in violations:
        print("  VIOLATION:", v)
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
