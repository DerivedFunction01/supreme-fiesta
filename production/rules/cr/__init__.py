"""Aggregates CR rules from instrument-family and era modules in canonical order."""

from production.rules.cr.cds_trs import RULES as _CDS_TRS_RULES
from production.rules.cr.core import RULES as _CORE_RULES
from production.rules.cr.legacy_era import RULES as _LEGACY_ERA_RULES

_ALL_BY_ID = {}
_MODULE_ORDER = (
    _CDS_TRS_RULES,
    _LEGACY_ERA_RULES,
    _CORE_RULES,
)
for _group in _MODULE_ORDER:
    for _rule in _group:
        if _rule.rule_id in _ALL_BY_ID:
            raise ValueError(f"Duplicate CR rule_id: {_rule.rule_id}")
        _ALL_BY_ID[_rule.rule_id] = _rule

# Canonical v342 ordering preserved for bit-for-bit behavioral parity;
# any newly added rules not listed below are appended deterministically.
_CANONICAL_ORDER = (
    "cr_v142_trs_pot_swap",
    "cr_v110_notional_risk_swap",
    "cr_v74_rpa_m2_std",
    "cr_v71_rpa_guarantor_s1",
    "cr_m_credit_derivatives_pre04",
    "cr_p_cp_notamt_fy",
    "cr_m_credit_default_swaps_pre04",
    "cr_v123_adj_tr_notional",
    "cr_v131_cdss_written_fy",
    "cr_v160_cl_deriv_sfy2_c3",
    "cr_v180_10_credit_exposures_otc_derivat",
    "cr_c_cds2_mil_n8",
    "cr_b_default_derivs_not_c2",
    "cr_w8_default_derivs_c3",
    "cr_w8_prot_derivs_not_c2",
    "cr_cred_deri_sfas133_c5",
    "cr_defa_swap_sfas133_c2",
    "cr_defa_swap_bif_c2",
    "cr_retu_swap_bif_c3",
    "cr_m_trs_sg_refg_c3",
    "cr_g_cd_pl_crev_c3",
    "cr_g_cp_sg_not_c4",
    "cr_g_cd_pl_bif_c5",
    "cr_g_cp_sg_cds_c3",
    "cr_m_credit_default_swaps_fair_c3",
    "cr_g_cd_sg_bif_c3",
    "cr_3z_trs_sg_trs_spr_c2",
    "cr_3z_trs_pl_emb_spr_c3",
    "cr_3z_cd_sw_crev_purch_c2",
    "cr_v180_01_credit_event_credit_derivati",
    "cr_sprd_lk_hedg",
    "cr_d2_swap_creating",
    "cr_g_trs_sg_sfas133_c1",
    "cr_trs_prot",
    "cr_m16_cdss_crev_c2",
    "cr_v26_trs_thou_deriv",
    "cr_v26_ref_obl_swap",
    "cr_v27_cd_indices_cds",
    "cr_c_cd_not_fy8",
    "cr_e_default_notional_fy",
    "cr_v180_06_swaps_and_total_credit",
    "cr_v134_cr_purch_emb_fy",
    "cr_v167_deriv_inv_pre08",
    "cr_v172_deriv_debt_time_pre04",
    "cr_v181_trs_risk_val_fym1_pre08",
    "cr_v189_fair_notes_hedging_fy_pre08",
    "cr_v201_cds_fv_mh2",
    "cr_v202_risk_part_mh2",
    "cr_v202_cderiv_fv_mh2",
    "cr_v204_cds_protection_mh2",
    "cr_v205_freest_cr_mh2",
    "cr_v205_open_fwd_mh2",
    "cr_v271_cds_not_07_mh4",
    "cr_v214_cds_prod_gen2_ord",
    "cr_v241_fin45_cr_derivs_not_pre08",
    "cr_v241_mitig_cd_notional_pre08",
    "cr_v246_unfunded_cds_not_pre08_mh3",
    "cr_v247_syn_fin45_not_pre08_mh3",
    "cr_v305_cred_linked_margin_m2",
    "cr_v306_cdss_fas133_m2",
    "cr_v306_cdss_sfas161_m2",
    "cr_v316_nr_cds_notl_level_3_m2",
    "cr_v325_fin_guar_notl_m2",
    "cr_v327_prot_purch_notl_m2",
    "cr_v334_rpa_not_ord_cmp",
    "cr_v339_cds_not_07_cmp",
)

_SEEN = set()
CR_RULES = []
for _rid in _CANONICAL_ORDER:
    if _rid in _ALL_BY_ID:
        CR_RULES.append(_ALL_BY_ID[_rid])
        _SEEN.add(_rid)
for _group in _MODULE_ORDER:
    for _rule in _group:
        if _rule.rule_id not in _SEEN:
            CR_RULES.append(_rule)
            _SEEN.add(_rule.rule_id)

__all__ = ["CR_RULES"]
