"""Aggregates IR rules from instrument-family and era modules in canonical order."""

from production.rules.ir.core import RULES as _CORE_RULES
from production.rules.ir.legacy_era import RULES as _LEGACY_ERA_RULES
from production.rules.ir.options_caps import RULES as _OPTIONS_CAPS_RULES
from production.rules.ir.swaps import RULES as _SWAPS_RULES

_ALL_BY_ID = {}
_MODULE_ORDER = (
    _SWAPS_RULES,
    _OPTIONS_CAPS_RULES,
    _LEGACY_ERA_RULES,
    _CORE_RULES,
)
for _group in _MODULE_ORDER:
    for _rule in _group:
        if _rule.rule_id in _ALL_BY_ID:
            raise ValueError(f"Duplicate IR rule_id: {_rule.rule_id}")
        _ALL_BY_ID[_rule.rule_id] = _rule

# Canonical v342 ordering preserved for bit-for-bit behavioral parity;
# any newly added rules not listed below are appended deterministically.
_CANONICAL_ORDER = (
    "ir_v107_int_mat_unrl",
    "ir_v113_treas_not_deriv",
    "ir_v114_treas_hedg_fix_mh2",
    "ir_v111_rate_cap_fixed_a",
    "ir_v111_swaps_cap_fixed_b",
    "ir_v111_pre05_swaps_deriv",
    "ir_v111_pre05_agr_fixed_flt",
    "ir_v105_fut_fair_unrl_a",
    "ir_v105_fut_fair_unrl_b",
    "ir_v104_fut_unrl_mh2",
    "ir_v98_floor_comm_fc_mh1",
    "ir_v97_swap_fluct_fy2",
    "ir_g81_mort_loan_comm_deriv",
    "ir_g78_rate_risk_swap_fut",
    "ir_g77_rate_swap_reduce_pre00",
    "ir_g77_rate_caps_float_pre00",
    "ir_v72_not_bal_swaps_std",
    "ir_v72_irs_fix_flt_m2",
    "ir_c_irs_fix_n8",
    "ir_swap_fair_n8_c2",
    "ir_swap_million_n8_c2",
    "ir_e_rt_cap_fy",
    "ir_phr_use_interest_rate_swap",
    "ir_m_interest_rate_swaps_fair_c2",
    "ir_interest_rate_swap_fy8_c3",
    "ir_v225_eb18_16_fy",
    "ir_2p__rate_caps_notional",
    "ir_m_interest_rate_swap_hedge_c2",
    "ir_v180_06_rate_risk_rate_cap_c4",
    "ir_m_interest_rate_swaps_fy_c4",
    "ir_m_interest_rate_hedge_fy_c3",
    "ir_m_interest_rate_hedges_fair_c2",
    "ir_swap_convert_n8",
    "ir_e_rt_swp_ast_fy_c2",
    "ir_m_interest_rate_contracts_notional",
    "ir_phr_rate_lock_commitments_c2",
    "ir_v142_ir_movements_fwd_c3",
    "ir_v184_04_interest_rate__c4",
    "ir_v225_n8q_debt_hedg_bala_c3",
    "ir_v146_fwd_commit_hfs_sfy2_c3",
    "ir_swap_counterparty_n8_c3",
    "ir_swap_libor_n8",
    "ir_m_interest_rate_swaps_hedge_c3",
    "ir_m_interest_rate_collar_notional",
    "ir_phr_rate_swap_agreement_to_c2",
    "ir_c_tls_des_n8",
    "ir_v168_fx_swaps_hedge_sp_c4",
    "ir_v180_01_swaps_as_well_interest",
    "ir_p04_swaps_fair_c2",
    "ir_v180_07_rate_futures_swaps",
    "ir_p_tls_notamts_fy",
    "ir_p_irs_recfix_fy",
    "ir_ir_swaps_maturities_n8",
    "ir_v160_rate_swap_bal_sfy2",
    "ir_swaps_pay_n8",
    "ir_tail_fra_not",
    "ir_m16_pay_fixed_sofr_c2",
    "ir_tail_swaption_fv",
    "ir_v86_tlock_std_m2",
    "ir_v87_tlock_mtm_m2",
    "ir_v87_treas_fut_mtm_m2",
    "ir_v87_treas_fut_dur_m2",
    "ir_v87_cap_letter_agr_m2",
    "ir_v87_cap_sr_cred_m2",
    "ir_v87_ir_caps_ineff_m2",
    "ir_v91_fut_rate_comm_fwd",
    "ir_v91_rate_lock_fv",
    "ir_v93_fair_fut_deriv_open",
    "ir_v93_pre04_comm_int_133",
    "ir_v95_uses_deriv_ccy",
    "ir_v129_ir_hedges_mil_fy",
    "ir_v147_rates_contracts_rate_swap",
    "ir_v149_swaps_deriv_comm_fy",
    "ir_v151_rates_hedge_pre08",
    "ir_v152_interest_hedge_debt_pre00",
    "ir_v166_net_lower_int_pre08",
    "ir_v163_fut_ctr_fyp1",
    "ir_v161_rate_prob_pre00",
    "ir_v159_int_fair_auc",
    "ir_v168_rate_swap_price_fair_pre00",
    "ir_v169_rate_hedge_swaps_pre00",
    "ir_v172_rate_ben_chg",
    "ir_v189_gains_loss_options_fy_m1",
    "ir_v200_ir_collar_mh2",
    "ir_v204_prime_fra_mh2",
    "ir_v267_ir_swap_notlib_p01",
    "ir_v268_florat_not6",
    "ir_v268_notamo_5",
    "ir_v268_sw_var_5",
    "ir_v278_fixed_rsw_2000_m4",
    "ir_v278_weighted_rsw_2000_m4",
    "ir_v278_revolving_rlock_all_m3",
    "ir_v279_borrowings_rsws_2007_m5",
    "ir_v279_cap_rsws_2007_m5",
    "ir_v282_libor_margin_rsw_2000_m3",
    "ir_v284_rlock_flt_2004_m2",
    "ir_v287_futures_interest_w6_2000_m3",
    "ir_v210_floors_not_ord",
    "ir_v213_max_cap_ord",
    "ir_v216_caps_reset_tok_ord",
    "ir_v306_ir_derivs_hedged_i_m2",
    "ir_v307_ir_swaps_gross_fv_m2",
    "ir_v313_ir_swaps_accr_liab_m2",
    "ir_v314_rate_lock_bifurc_m2",
    "ir_v314_rate_lock_otc_m2",
    "ir_v315_nr_swap_notl_deriv_liab_m2",
    "ir_v315_nr_cross_curr_fas_133_m2",
    "ir_v315_nr_rate_floor_cap_agr_m2",
    "ir_v329_basis_swap_m3",
    "ir_v336_rate_fut_swaps_cmp",
    "ir_v339_fut_fair_unrl_cmp",
    "ir_v339_uses_deriv_ccy_cmp",
    "ir_v340_swap_fluct_cmp",
    "ir_v340_rate_lock_c2_cmp",
    "ir_v340_swaps_pay_cmp",
    "ir_v340_cap_rsws_07_cmp",
    "ir_v341_cap_letter_agr_cmp",
    "ir_v341_cross_curr_margin_cmp",
)

_SEEN = set()
IR_RULES = []
for _rid in _CANONICAL_ORDER:
    if _rid in _ALL_BY_ID:
        IR_RULES.append(_ALL_BY_ID[_rid])
        _SEEN.add(_rid)
for _group in _MODULE_ORDER:
    for _rule in _group:
        if _rule.rule_id not in _SEEN:
            IR_RULES.append(_rule)
            _SEEN.add(_rule.rule_id)

__all__ = ["IR_RULES"]
