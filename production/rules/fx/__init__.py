"""Aggregates FX rules from instrument-family and era modules in canonical order."""

from production.rules.fx.core import RULES as _CORE_RULES
from production.rules.fx.forwards import RULES as _FORWARDS_RULES
from production.rules.fx.legacy_era import RULES as _LEGACY_ERA_RULES
from production.rules.fx.swaps_options import RULES as _SWAPS_OPTIONS_RULES

_ALL_BY_ID = {}
_MODULE_ORDER = (
    _FORWARDS_RULES,
    _SWAPS_OPTIONS_RULES,
    _LEGACY_ERA_RULES,
    _CORE_RULES,
)
for _group in _MODULE_ORDER:
    for _rule in _group:
        if _rule.rule_id in _ALL_BY_ID:
            raise ValueError(f"Duplicate FX rule_id: {_rule.rule_id}")
        _ALL_BY_ID[_rule.rule_id] = _rule

# Canonical v342 ordering preserved for bit-for-bit behavioral parity;
# any newly added rules not listed below are appended deterministically.
_CANONICAL_ORDER = (
    "fx_v111_ctr_val_loss_a",
    "fx_v109_cur_hedg_fwd_a",
    "fx_v109_cur_hedg_fwd_b",
    "fx_v107_exch_fair_trans",
    "fx_v107_exch_hedge_trans",
    "fx_v106_fwd_unrl_contr",
    "fx_v106_exch_denom_not",
    "fx_v106_curr_fut_exch",
    "fx_v105_curr_agree_swap_a",
    "fx_v101_exch_contr_fv_mh2",
    "fx_v101_fgn_contr_not_mh2",
    "fx_v100_curr_contr_unrl_04a",
    "fx_v224_ctr_curs_cur_der_c4",
    "fx_o_currency_notional_n8",
    "fx_m_forward_exchange_fy8_c2",
    "fx_fxc_not_fy8",
    "fx_d_foreign_forward_p04_c3",
    "fx_v126_fx_fwd_mat_fy",
    "fx_foreign_currency_hed_assets_n8",
    "fx_foreign_currency_der_outstanding_n8_c2",
    "fx_m_currency_forward_pre04_c3",
    "fx_v225_sp_15_hedges_currency_c2",
    "fx_m_foreign_currency_forward_notional",
    "fx_v129_fe_fwds_fy8_c4",
    "fx_foreign_exchange_der_assets_n8",
    "fx_m_foreign_currency_forward_fy_c4",
    "fx_forward_foreign_exch_fair_n8_c2",
    "fx_m_foreign_currency_hedges_fy_c3",
    "fx_currency_derivatives_million_n8",
    "fx_v123_cur_swaps_agree",
    "fx_v225_m6_fy_n8q_deno_hedg_fair_c2",
    "fx_d_foreign_swap_all_c3",
    "fx_d_currency_swaps_p04_c2",
    "fx_m_foreign_currency_hedges_hedge",
    "fx_currency_derivatives_unrealized_n8_c2",
    "fx_m_forward_exchange_notional",
    "fx_m_forward_exchange_hedging_c3",
    "fx_currency_swaps_settlement_n8",
    "fx_v157_exch_fwds_not_sfy2_c4",
    "fx_p04_currency_derivatives_6_c2",
    "fx_v157_curr_fwds_rate_sfy2_c3",
    "fx_v180_10_flow_hedges_currency_exchang_c4",
    "fx_v225_c24_50_exposures_fy_c4",
    "fx_d_foreign_swaps_all_c4",
    "fx_p04_fwd_exch_fy_c2",
    "fx_v182_03_currencies_contracts_futures",
    "fx_v180_08_derivatives_we_enter_currenc",
    "fx_d_curr_fwds_euro",
    "fx_m16_fx_derivs_sfas133_c1",
    "fx_v20_foreign_options_not_c2",
    "fx_v20_exchange_hedging_da_c2",
    "fx_v20_exchange_swaps_sfas133_c2",
    "fx_v86_exch_fwd_cad_m2",
    "fx_v89_had_fwd_ctr_m2",
    "fx_v93_pre04_exch_fluct_fwd",
    "fx_v93_pre04_for_curr_hedges",
    "fx_v121_fwd_exch_ctr_mat_pre04",
    "fx_v153_hedge_curr_pre08",
    "fx_v155_for_hedg_ctr_pre08",
    "fx_v164_curr_fwd_ctr",
    "fx_v161_for_vol_pre08",
    "fx_v171_exch_term_assets_fyp1",
    "fx_v177_curr_fwd_purp",
    "fx_v172_exch_rights_assoc",
    "fx_v179_curr_rates_deriv_pre08",
    "fx_v180_for_exch_ctr_fyp1_pre08",
    "fx_v189_hedge_exchange_agreement_fy_p1",
    "fx_v200_curr_collar_mh2",
    "fx_v201_deal_cont_mh2",
    "fx_v201_ndf_mh2",
    "fx_v205_curr_fwd_cf_mh2",
    "fx_v207_fe_sw2_mh2",
    "fx_v266_fx_ctr_not_pre01_m5",
    "fx_v267_fe_swap_hedris_p01",
    "fx_v277_canadian_csw_all_m2",
    "fx_v277_brazilian_csw_all_m2",
    "fx_v279_european_fcons_2000_m2",
    "fx_v279_german_excons_2000_m2",
    "fx_v279_asian_fcons_2000_m3",
    "fx_v279_brazilian_excons_2000_m2",
    "fx_v213_curr_fut_ord",
    "fx_v219_won_comp_fv_ord",
    "fx_v251_fx_swaps_not_hedge_pre01",
    "fx_v302_fx_swap_mtm_m2",
    "fx_v303_cross_curr_ineff_m2",
    "fx_v304_fc_ctr_swap_ags_m2",
    "fx_v305_fx_fwd_deriv_ast_m2",
    "fx_v305_fwd_exch_fair_val_h_m2",
    "fx_v306_fx_swap_off_bal_m2",
    "fx_v307_fx_fwd_net_asset_m2",
    "fx_v320_nr_eur_swap_mtm_m2",
    "fx_v331_curr_fwds_rate_fyp1",
    "fx_v335_for_exch_ctr_fyp1_cmp",
    "fx_v340_curr_deriv_unrl_cmp",
    "fx_v340_exch_contr_fv_cmp",
    "fx_v340_flow_hdg_ccy_cmp",
    "fx_v340_pre04_for_curr_cmp",
    "fx_v342_carry_val_ccy_swap",
)

_SEEN = set()
FX_RULES = []
for _rid in _CANONICAL_ORDER:
    if _rid in _ALL_BY_ID:
        FX_RULES.append(_ALL_BY_ID[_rid])
        _SEEN.add(_rid)
for _group in _MODULE_ORDER:
    for _rule in _group:
        if _rule.rule_id not in _SEEN:
            FX_RULES.append(_rule)
            _SEEN.add(_rule.rule_id)

__all__ = ["FX_RULES"]
