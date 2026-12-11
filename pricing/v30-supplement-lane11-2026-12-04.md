# v3.0 delta dissection — lane 11 supplement (2026-12-04)

Two checks against the old2 plausibility control's record: (1) the v3.0 leaf-vocab census against the query register of record (harvest/query-register.csv, 609 standing leaves), including the audit's `gen_*` assertion; (2) the 27 new `_v30` leaves run as a named supplement through the control's evaluator over the existing full-run documents (390 docs, no regeneration). Raw output: `pricing/old2-control-docs/v30-supplement.json`.

## Findings

1. **The audit's assertion is TRUE on the file:** `leaf_vocab.json` (454 ids) contains **0 ids with the `gen_` prefix**. The only id containing the substring "gen" at all is `sh_agency_cust` ("a**gen**cy") — not a `gen_*` leaf. The register of record's entire `gen.*` class (102 standing leaves) is absent from the v3.0 vocab (listed under Drops).
2. **The v3.0 vocab is a near-disjoint leaf system from the register of record.** Id namespaces share **0 ids** (vocab: compact underscore ids; register of record: dotted ids), so the census is query-keyed. Of 443 vocab leaves carrying a single query expression, **21 match a standing register leaf's query exactly** (canonical-AST comparison; a loose string-normalized comparison gives 20 — the difference is one quoting-only variant) and **422 are adds**. Of the 609 standing register leaves, only 20 distinct leaves have a query counterpart in the vocab; **589 are drops**.
3. **None of the 27 new `_v30` leaves is convicted by the control — and 16 of the 27 cannot be evaluated by it at all.** 11 of the 27 port directly to the evaluator's grammar; **all 11 are silent on arm A** (0/60 pure, 0/60 policy) and on arms C and P. The remaining **16 are chained-NEAR expressions** (three or more operands joined by successive `NEAR(n)` operators), which the evaluator's grammar does not admit; they are named below as not porting, not approximated, and therefore **unevaluated — neither convicted nor cleared**. No `_v30` leaf appears on the demotion list, by id or by query expression.
4. Two ported `_v30` leaves fire only where the control expects firing: `v30p2_eq_fwd_eq_v30` on arm B (4/120, all with instrument leg) and arm M (3/60, all with instrument leg), and `v30p2_eq_warrs_deriv_v30` on arm B (2/120, all with instrument leg). Arms B and M carry generator-stated positions/exposures; neither is the no-position control.

## Check 1 — leaf-vocab census

Method: vocab ids from `extracted/production/artifacts/v3.0/leaf_vocab.json` (454 ids, plain list, no query text). Queries for vocab ids taken from the delta's own `extracted/production/query_register.json` (442 ids) plus `build_leaves.py` LeafSpec entries (e.g. `ir_inst_ratelock`). 11 vocab ids carry no single query expression of their own in either delta source and are excluded from query matching: `cp_inst`, `ir_pos_tail2_pack0`, `sh_asu17_pack0`, `sh_bs_pack0`, `sh_comb_pack0`, `sh_econ_pack0`, `sh_isda_pack0`, `sh_negd_pack0`, `sh_po_pack0`, `sh_spec_pack0`, `sh_zero_pack0` (pack/union ids; `cp_inst`'s members, for example, are the separate `cp_inst_swap` / `cp_inst_fwd` / `cp_inst_opt` / `cp_inst_collar` / `cp_inst_deriv` LeafSpecs in `build_leaves.py`). Query comparison canonicalizes both sides through the control evaluator's own parser (quoted and bare multiword operands normalize to the same phrase), falling back to normalized-string comparison where a delta query uses operators outside that grammar (162 vocab queries, mostly chained NEAR and NOT-forms).

| measure | count |
|---|---|
| v3.0 vocab size | 454 |
| ids with `gen_` prefix | **0** (assertion verified) |
| ids containing substring "gen" | 1 (`sh_agency_cust`) |
| vocab ids matching a register-of-record leaf_id exactly | 0 |
| vocab leaves with a single query expression | 443 |
| matched (query = a standing register leaf's query) | 21 leaves → 20 distinct register leaves |
| adds (query absent from the standing register) | 422 |
| adds that match a non-standing register row instead | 0 |
| drops (standing register leaves with no vocab query counterpart) | 589 of 609 |

### Renames — same query, different id (21)

Every query match is a rename in the strict sense: the id namespaces are disjoint, so each matched pair carries the same expression under a different id. "Same id, changed query" is vacuous — there are no shared ids to change. One register leaf is matched twice: `eq_warr_liab` and `eq_warr_liab_v22` share the identical query "warrant liability" inside the vocab itself (the vocab's one duplicate query).

| v3.0 vocab id | register-of-record leaf_id |
|---|---|
| `cp_elec_near_swp` | `cp.electricity_near_swaps` |
| `cp_near15_alum_fut_v26` | `cp.aluminum_near_futures` |
| `cp_near15_copper_fut_v26` | `cp.copper_near_futures` |
| `cp_near15_corn_fut_v26` | `cp.corn_near_futures` |
| `cp_near15_gold_fut_v26` | `cp.gold_near_futures` |
| `eq_bifurc_conv` | `eq.gq_bifurcated_conv_option` |
| `eq_conv_liab` | `eq.gq_conv_option_liab` |
| `eq_derivs_v23` | `eq.equity_derivatives` |
| `eq_embed_conv` | `eq.gq_embedded_conv` |
| `eq_fwd_v24` | `eq.equity_forward` |
| `eq_swap_v23` | `eq.equity_swap` |
| `eq_swaps_v23` | `eq.equity_swaps` |
| `eq_warr_liab` | `eq.warrant_liability` |
| `eq_warr_liab_v22` | `eq.warrant_liability` |
| `eq_warr_liabs_v22` | `eq.warrant_liabilities` |
| `ir_inst_cswap` | `fx.currency_swap` |
| `ir_inst_ratelock` | `ir.rate_lock` |
| `ir_inst_swap` | `ir.irs` |
| `ir_lc_unwound_v27` | `term.t1.ir_swap_unwound` |
| `ir_lock_irlc` | `ir.interest_rate_lock_commitments` |
| `sh_notional` | `gen.notional` |

### Drops — summary by category (589 of 609 standing)

By class: cp 122, cr 94, crypto 16, eq 69, fx 54, gen 103, ir 131.
By track: precision 379, recall 210.

| family_source | drops |
|---|---|
| vocab-intake-1130 | 90 |
| mined | 70 |
| near-reexpression-lane14 | 57 |
| spec7-near-draw-ir | 36 |
| lane13-ask | 33 |
| lane15-eq-queue | 33 |
| owner-tail-search | 32 |
| spec7-near-draw | 30 |
| spec7-specific | 28 |
| table-near-lane08 | 27 |
| lane15-eq-near-tranche1 | 18 |
| owner-exotic-check | 18 |
| lane04-ir-candidate-tranche1 | 16 |
| battery-core | 15 |
| lane11-near-t1 | 14 |
| lane10-term-near-tranche1 | 13 |
| generator | 8 |
| structures | 8 |
| worked-shape | 8 |
| lane11-near-t3 | 7 |
| lane11-near-t2 | 5 |
| glue | 4 |
| tag-template | 4 |
| disambiguation | 3 |
| pass1-ir | 3 |
| pass1-cp | 2 |
| old | 2 |
| pass1-cr | 2 |
| tree-pass-treasury-locks | 2 |
| spec7-near-draw-ir-verbs-probe | 1 |

### Drops — the `gen.*` class, entire (102)

The vocab's zero-`gen_*` property is achieved by dropping the register's whole generic class; no `gen.*` leaf's query survives in the vocab under any id:

`gen.accum_oci`, `gen.amounts_reclassed_aoci`, `gen.cash_flow_hedge`, `gen.cash_flow_hedges`, `gen.dedesignated`, `gen.dedesignation`, `gen.deriv_assets`, `gen.deriv_contracts`, `gen.deriv_fin_instruments`, `gen.deriv_instruments`, `gen.deriv_liabilities`, `gen.derivative`, `gen.derivatives_and_hedging`, `gen.designated`, `gen.designated_hedging_instr`, `gen.discontinued_hedge_acct`, `gen.forward`, `gen.forward_freight`, `gen.futures`, `gen.hedge`, `gen.hedge_accounting`, `gen.hedging`, `gen.hedging_instruments`, `gen.nd_deriv_act_near20_fv`, `gen.nd_deriv_act_near20_notional`, `gen.nd_deriv_act_near8_fv`, `gen.nd_deriv_act_near8_notional`, `gen.nd_futures_act_near20_fv`, `gen.nd_futures_act_near20_notional`, `gen.nd_futures_act_near8_fv`, `gen.nd_futures_act_near8_notional`, `gen.nd_swap_act_near20_fv`, `gen.nd_swap_act_near20_notional`, `gen.nd_swap_act_near8_fv`, `gen.nd_swap_act_near8_notional`, `gen.near_dedesig_hedge`, `gen.near_reclass_aoci`, `gen.no_longer_designated`, `gen.not_designated_hedging_instr`, `gen.nu_deferred_hedging`, `gen.nu_hedging_activities`, `gen.nu_immaterial_derivatives`, `gen.nu_invest_derivatives`, `gen.nu_invest_hedging`, `gen.nu_never_derivatives`, `gen.nu_nil_derivatives`, `gen.nu_nil_notional_first`, `gen.nu_nil_notional_last`, `gen.nu_not_derivatives`, `gen.nu_respectively_notional`, `gen.nu_zero_notional_first`, `gen.nu_zero_notional_last`, `gen.option`, `gen.reclass_adjustment`, `gen.reclass_adjustments`, `gen.reclass_out_of_aoci`, `gen.reclassed_out_of_aoci`, `gen.risk_management`, `gen.tail_cfd_term`, `gen.tail_contract_for_difference`, `gen.tail_contracts_for_difference`, `gen.tail_core_option`, `gen.tail_core_option_near`, `gen.tail_costless_collar`, `gen.tail_costless_collars`, `gen.tail_deferred_near_forward`, `gen.tail_derivative_activities`, `gen.tail_futures_activities`, `gen.tail_special_futures`, `gen.tail_special_futures_near`, `gen.tail_special_spread`, `gen.tail_special_spread_near`, `gen.tail_special_swap`, `gen.tail_special_swap_near`, `gen.tail_spot_deferred_forward`, `gen.tail_swap_activities`, `gen.tail_trading_collar`, `gen.tail_trading_collar_near`, `gen.tail_trading_option`, `gen.tail_trading_option_near`, `gen.weather_derivatives`, `gen.x_asian_near`, `gen.x_asian_option`, `gen.x_asian_options`, `gen.x_barrier_near`, `gen.x_barrier_option`, `gen.x_barrier_options`, `gen.x_binary_option`, `gen.x_binary_options`, `gen.x_digital_option`, `gen.x_digital_options`, `gen.x_knockin_option`, `gen.x_knockout_option`, `gen.x_lookback_near`, `gen.x_lookback_option`, `gen.x_lookback_options`, `gen.x_strike_near`, `gen.x_strike_price`, `gen.x_strike_prices`, `gen.zero_not_0`, `gen.zero_not_nil`, `gen.zero_not_none`

### Adds — all 422 vocab ids whose query has no standing-register counterpart

`cp_act_fuel_hedge_v28`, `cp_act_oil_collar_v28`, `cp_ag_fut_v25`, `cp_ch_barrels`, `cp_ch_collar`, `cp_ch_comm_fair`, `cp_ch_comm_hedge`, `cp_ch_comm_not`, `cp_ch_cpcr`, `cp_ch_desig`, `cp_ch_fuel_hedge`, `cp_ch_gas_deriv`, `cp_ch_gas_swap`, `cp_ch_hier`, `cp_ch_ineff`, `cp_ch_mmbtu`, `cp_ch_oil_deriv`, `cp_ch_oil_swap`, `cp_coffee_opt_v25`, `cp_cu_fut`, `cp_elec_fwd_v25`, `cp_en_fut_v25`, `cp_exit_exp`, `cp_fn_ag_grain_futures_v28`, `cp_fn_ep_basis_swap_v28`, `cp_fn_fut_contr_not_v28`, `cp_fn_gas_swp_not_v28`, `cp_fn_metals_lme_swap_v28`, `cp_fn_nymex_gas_fut_v28`, `cp_fn_take_or_pay_deriv_v28`, `cp_fp_natgas_supply_v28`, `cp_fp_pack0`, `cp_fp_phys_deliv_v28`, `cp_fp_phys_supp_v28`, `cp_fp_utility_power_mktg_v28`, `cp_fuel_swap_near20_v27`, `cp_fuel_swp_v25`, `cp_gold_fut_v25`, `cp_grain_fut_v25`, `cp_inst_pack0`, `cp_inst_v21_pack0`, `cp_jet_diesel_v27`, `cp_mat_crude_fut`, `cp_mat_gold_fwd`, `cp_met_ag_v25`, `cp_metal_fwd_v25`, `cp_natgas_fut_v25`, `cp_natgas_opt_v25`, `cp_natgas_swap_v27`, `cp_near15_crude_notional_v26`, `cp_near15_elec_swap_v26`, `cp_near15_ethanol_fut_v26`, `cp_near15_fuel_swap_v26`, `cp_near15_fuel_swaps_v26`, `cp_near15_gas_hedged_v26`, `cp_near15_gas_notional_v26`, `cp_near15_gas_swap_v26`, `cp_near15_gas_swaps_v26`, `cp_near15_oil_hedged_v26`, `cp_near15_oil_swap_v26`, `cp_near15_oil_swaps_v26`, `cp_nh_fueladj`, `cp_nh_ltsup`, `cp_nh_surchg`, `cp_ref_noopen`, `cp_ref_nothold`, `cp_ref_npns`, `cp_unit_bbl`, `cp_unit_mmbtu`, `cp_venue_nymex`, `cr_asu2010_11_v28`, `cr_basel_excl_v28`, `cr_cds_bought_sold_v27`, `cr_cds_maxexp_v25`, `cr_cds_not`, `cr_cds_not_near8_v27`, `cr_cds_portf_v28`, `cr_cln_v25`, `cr_credit_deriv_v26`, `cr_credit_swap_v26`, `cr_cva_cds_mkt_v28`, `cr_def_cds_is_v27`, `cr_deriv_not`, `cr_dodd_clear_v25`, `cr_embed_cd_v25`, `cr_fn_def_swap_fair_v28`, `cr_fn_prot_notional_v28`, `cr_fn_trs_credit_v28`, `cr_fwd_v22`, `cr_linked_v27`, `cr_near15_def_notional_v26`, `cr_near15_prot_notional_v26`, `cr_part_guar_v27`, `cr_prot_sell`, `cr_rpa_der_v23`, `cr_rpa_notional_v25`, `cr_rpa_swp_v23`, `cr_rpa_v22`, `cr_tail_pack0`, `cr_trs_ref_obl_v28`, `eq_act_eq_collar_v28`, `eq_asr_final_v25`, `eq_collar_v25`, `eq_contracts_v23`, `eq_conv_deriv_liab_v28`, `eq_conv_emb_feat_v28`, `eq_conv_note_hedge_v26`, `eq_corp_pack0`, `eq_def_warr_is_v27`, `eq_fn_bifurc_emb_v28`, `eq_fn_call_opt_deriv_v28`, `eq_fn_call_opt_shares_v28`, `eq_fn_chg_fv_deriv_v28`, `eq_fn_chg_fv_warr_v28`, `eq_fn_covered_call_v28`, `eq_fn_deriv_liab_conv_v28`, `eq_fn_emb_deriv_conv_v28`, `eq_fn_put_opt_deriv_v28`, `eq_fn_put_opt_shares_v28`, `eq_fp_asr_apic_v28`, `eq_fp_own_stock_warr_v28`, `eq_fp_warr_expired_v28`, `eq_fv_deriv_liab_v28`, `eq_gl_warr_asc815_v27`, `eq_idx_opt_v22`, `eq_idx_opt_v25`, `eq_index_fut_v27`, `eq_issuer_asr_v22`, `eq_issuer_cap_v22`, `eq_linked_v23`, `eq_near15_warrant_deriv_v26`, `eq_near15_warrant_fair_v26`, `eq_prefixed_use_v27`, `eq_put_opt_v25`, `eq_stk_idx_fut_v25`, `eq_swap_deriv_v27`, `eq_swp_opt_v25`, `eq_trs_phrase_v26`, `eq_trs_v22`, `eq_trs_v25`, `eq_warr_deriv_v22`, `eq_warr_equity_excl_v25`, `eq_warr_liab_v27`, `eq_warrs_deriv_liabs_v28`, `eq_writ_put_v25`, `fx_ccirs_v25`, `fx_ch_aoci`, `fx_ch_cpcr`, `fx_ch_fair`, `fx_ch_hier`, `fx_ch_ineff`, `fx_ch_mat`, `fx_ch_netting`, `fx_ch_notional`, `fx_ch_recurr`, `fx_ch_settle`, `fx_ch_swap_not`, `fx_clos_fwd_exp_v26`, `fx_clos_fwd_sett_v26`, `fx_curr_euro`, `fx_curr_fut_v25`, `fx_curr_gbp`, `fx_curr_not`, `fx_curr_not_near20_v27`, `fx_curr_yen`, `fx_def_curr_is_v27`, `fx_dnm_tight`, `fx_dodd_exempt_v25`, `fx_dr_all_fwd_settled_v27`, `fx_dr_sens_7a_fwd_v27`, `fx_exit_settled`, `fx_fn_curr_hedg_not_v28`, `fx_fn_curr_swap_used_v28`, `fx_fn_enter_fx_fwd_v28`, `fx_fn_fwd_exch_fair_v28`, `fx_fn_fwd_exch_not_v28`, `fx_fn_fx_contr_fair_v28`, `fx_fn_fx_contr_not_v28`, `fx_fn_had_fx_outst_v28`, `fx_fp_cftc_exempt_v28`, `fx_fp_no_transl_v28`, `fx_fp_pack0`, `fx_fwd_agree_v25`, `fx_inst_broad_pack0`, `fx_inst_fwd`, `fx_inst_fwdexch_v24`, `fx_inst_tail_pack0`, `fx_inst_v21_pack0`, `fx_inst_zcollar`, `fx_lock_netinv`, `fx_near15_curr_fair_v26`, `fx_near15_curr_maturing_v26`, `fx_near15_curr_notional_v26`, `fx_near15_curr_outstanding_v26`, `fx_near15_fwds_notional_v26`, `fx_near_desig`, `fx_near_expiring`, `fx_near_reclass`, `fx_nh_neg_pack0`, `fx_no_eng_curr_v25`, `fx_no_hedge_tx_v25`, `fx_no_open_fwd_v25`, `fx_nu1_no_fx_v27`, `fx_ref_noopen`, `fx_ref_nothold`, `fx_ylock_loose1`, `gc2_eq_emb_conv_bif_v29`, `gc2_eq_nolong_recl_eq_v29`, `gc2_fx_emb_deriv_fx_v29`, `gc2_fx_fwd_econ_hdg_v29`, `gc2_ir_fwd_start_ir_v29`, `gc2_sh_not_hold_deriv_v29`, `gc3_eq_deriv_liab_fv_v29`, `gc3_eq_stk_idx_fut_v29`, `gc3_eq_warr_fv_chg_v29`, `gc3_eq_warr_fv_liab_v29`, `gc_act_we_ent_swap_m_v29`, `gc_act_we_ent_swap_t_v29`, `gc_cp_crude_swap_m_v29`, `gc_cp_crude_swap_t_v29`, `gc_cp_natgas_swap_m_v29`, `gc_cp_natgas_swap_t_v29`, `gc_eq_warr_acct_liab_m_v29`, `gc_eq_warr_not_idx_m_v29`, `gc_fx_curr_fwd_contr_m_v29`, `gc_fx_curr_fwd_contr_t_v29`, `gc_fx_curr_hedg_fair_m_v29`, `gc_fx_curr_hedg_fair_t_v29`, `gc_fx_fwd_contr_sett_m_v29`, `gc_fx_fwd_contr_sett_t_v29`, `gc_ir_no_swaps_outst_m_v29`, `gc_ir_no_swaps_outst_t_v29`, `gc_pas_swaps_term_m_v29`, `gc_pas_swaps_term_t_v29`, `gc_phr_eq_downrnd_v29`, `gc_sh_rem_notional_m_v29`, `ir_ac_euribor_sw`, `ir_ac_libor_sw`, `ir_ac_tail_pack0`, `ir_b2b_swap`, `ir_b2b_swp`, `ir_ch_aoci`, `ir_ch_cpcr`, `ir_ch_fair`, `ir_ch_hier`, `ir_ch_ineff`, `ir_ch_mat`, `ir_ch_netting`, `ir_ch_notional`, `ir_ch_recurr`, `ir_ch_sofr`, `ir_clos_swap_exp_v26`, `ir_clos_swap_term_v26`, `ir_clos_swaps_exp_v26`, `ir_clos_swaps_term_v26`, `ir_def_swap_agree_v27`, `ir_dnm_tight`, `ir_dr_bps_7a_swap_v27`, `ir_dr_cf_hedge_swap_v27`, `ir_dr_fv_hedge_swap_v27`, `ir_exit_mat`, `ir_exit_term`, `ir_fin_mix`, `ir_fn_entered_irs_v28`, `ir_fn_fixed_by_irs_v28`, `ir_fn_mort_bank_v28`, `ir_fn_mortgage_irlc_v28`, `ir_fn_notional_ir_risk_v28`, `ir_fn_offbs_deriv_ir_v28`, `ir_fn_swap_pay_fix_v28`, `ir_fn_swaption_v28`, `ir_fn_swaptions_v28`, `ir_fp_hist_policy_v28`, `ir_fp_no_swp_outst_v28`, `ir_fp_pack0`, `ir_fp_swap_def_v28`, `ir_fwdstart_v25`, `ir_gl_no_irs_agrmt_or_v27`, `ir_had_no_swp_v25`, `ir_inst_broad_pack0`, `ir_inst_tail_pack0`, `ir_irlc_v25`, `ir_lattus_efffix`, `ir_lattus_recvar`, `ir_lc_liq_v27`, `ir_leg_payfix`, `ir_leg_recflt`, `ir_leg_wapr`, `ir_lock_dlc`, `ir_lock_tlock`, `ir_near15_collar_notional_v26`, `ir_near15_swap_liability_v26`, `ir_near15_swap_table_v26`, `ir_near15_swaps_fair_v26`, `ir_near15_swaps_liability_v26`, `ir_near_collat`, `ir_near_desig`, `ir_near_maturing`, `ir_near_reclass`, `ir_nh_neg_pack0`, `ir_no_rem_swp_v25`, `ir_nu1_no_irs_v27`, `ir_payfix_swp_v25`, `ir_pnl_reclass`, `ir_pre133_agree_v27`, `ir_rate_fut_v25`, `ir_ref_covdef`, `ir_ref_f2f_ccirs`, `ir_ref_notent_v24`, `ir_ref_optno`, `ir_ref_pack0`, `ir_s0_pre133_sfas119_v28`, `ir_sec_debt_swap_v27`, `ir_swaption_v25`, `ir_tsy_fut_v25`, `ir_v22_term_ir`, `ir_v22_term_mat`, `ir_zero_nohold`, `sh_act_entered_fx_v28`, `sh_act_entered_swap_v28`, `sh_act_utilizes_deriv_v28`, `sh_agency_cust`, `sh_agg_notional_v27`, `sh_aoci_reclass_deriv_v28`, `sh_bank_fdic`, `sh_boil_cap_ftt_v27`, `sh_boil_legal_deriv_v27`, `sh_boil_trans133_v27`, `sh_cf_fin_deriv_v28`, `sh_cf_net_settle_v28`, `sh_cfh_eff_oci_v28`, `sh_dedes_pack0`, `sh_def_deriv_glossary_v27`, `sh_def_non_deriv_v27`, `sh_def_notional_is_v27`, `sh_def_notional_rep_v28`, `sh_def_scope_v27`, `sh_dr_7a_no_enter_v27`, `sh_dr_cov_warr_conv_v27`, `sh_dr_curr_no_deriv_v27`, `sh_dr_def_incl_swaps_v27`, `sh_dr_deriv_contr_fair_v27`, `sh_dr_deriv_inst_not_v27`, `sh_dr_econ_hedge_deriv_v27`, `sh_dr_fwd_opt_not_v27`, `sh_dr_hedg_contr_fair_v27`, `sh_dr_hedg_inst_not_v27`, `sh_dr_ineff_aoci_phr_v27`, `sh_dr_no_open_deriv_v27`, `sh_dr_nonuse_exact_v27`, `sh_dr_not_hold_derivs_v27`, `sh_dr_opt_grant_stk_v27`, `sh_dr_swaps_opt_not_v27`, `sh_dr_var_7a_deriv_v27`, `sh_era_asu2017_12_v27`, `sh_era_sfas119_v27`, `sh_exch_cm`, `sh_exit_term_swap_v28`, `sh_exit_unwound_ir_v28`, `sh_exit_zero_ye_v28`, `sh_fn_comm_swap_contr_v28`, `sh_gl_not_curr_have_or_v27`, `sh_hedge_desig_trio_v28`, `sh_hedge_excl_deriv_v28`, `sh_hypo_deriv`, `sh_hypo_ir`, `sh_immat`, `sh_lc_no_longer_prob_v27`, `sh_mc_list_1`, `sh_mc_list_2`, `sh_mod_may_enter_v28`, `sh_neg_did_not_enter_v28`, `sh_neg_not_enter_v28`, `sh_neg_not_party_v28`, `sh_nh_pack0`, `sh_not_caps_near10_v27`, `sh_not_floors_near10_v27`, `sh_nu1_no_deriv_v27`, `sh_nu1_no_hedge_v27`, `sh_pnl_mtm_fv_v28`, `sh_pnl_nonqual_v28`, `sh_prerev`, `sh_reit`, `sh_spac_acq`, `sh_spac_blank`, `sh_src_305e`, `sh_std_asu2022_01_v28`, `sh_tbl_fv_al_v27`, `sh_tbl_gross_net_v27`, `sh_tbl_loc_bs_v27`, `sh_zb_no_open_fwd_v26`, `sh_zb_no_open_swap_v26`, `sh_zb_no_outst_swaps_v26`, `sh_zb_zero_notional_v26`, `sh_zone_7a_nonuse_v27`, `v30_eq_conv_bif_der_v30`, `v30_eq_warr_apic_v30`, `v30_eq_warr_bs_mod_v30`, `v30_eq_warr_der_fv_v30`, `v30_eq_warr_lvl3_fv_v30`, `v30_ex_no_deriv_out_v30`, `v30_ex_no_warr_out_v30`, `v30_fx_curr_opts_v30`, `v30_ir_cap_col_swp_v30`, `v30_ir_cap_swp_v30`, `v30_ir_fix_by_swp_v30`, `v30_ir_fwd_ir_swp_v30`, `v30p2_cp_corn_v30`, `v30p2_cp_gold_v30`, `v30p2_eq_conv_deriv_v30`, `v30p2_eq_fwd_eq_v30`, `v30p2_eq_swp_defcomp_v30`, `v30p2_eq_trs_v30`, `v30p2_eq_warr_liab_v30`, `v30p2_eq_warr_mark_v30`, `v30p2_eq_warrs_deriv_v30`, `v30p2_eq_warrs_liabs_v30`, `v30p2_ex_der_sett_v30`, `v30p2_ex_hdg_term_v30`, `v30p2_ex_no_fwd_out_v30`, `v30p2_ex_no_swp_out_v30`, `v30p2_ex_swp_term2_v30`

## Check 2 — the 27 new `_v30` leaves against the control

Identification: the vocab marks new leaves by the `v30` token in the id — 12 ids of the form `v30_<class>_..._v30` and 15 of the form `v30p2_<class>_..._v30`; exactly 27, all present with queries and risk classes in the delta's `query_register.json`. The supplement ran them through the unchanged evaluator (`pricing/old2_control.py`: `lex_query` / `Parser` / `evaluate`) over the full run's existing texts (`full.jsonl`, 390 docs: arm A 60 pure + 60 policy, B 120, M 60, C 40, P 50). Split (a)/(b) is the evaluator's own: (a) fired with no instrument-bearing operand participating, (b) fired with an instrument leg. Demotion check: against `pricing/old2-control-docs/demotion-list.md` (52 leaves) by id and by canonical query expression (plus a normalized-string cross-check) — **no match for any of the 27**.

| leaf_id | class | ports | A pure (a/b) | A policy (a/b) | B | M | C | P | on demotion list |
|---|---|---|---|---|---|---|---|---|---|
| `v30_eq_conv_bif_der_v30` | eq | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_eq_warr_apic_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_eq_warr_bs_mod_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_eq_warr_der_fv_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_eq_warr_lvl3_fv_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_ex_no_deriv_out_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_ex_no_warr_out_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_fx_curr_opts_v30` | fx | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_ir_cap_col_swp_v30` | ir | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_ir_cap_swp_v30` | ir | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_ir_fix_by_swp_v30` | ir | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30_ir_fwd_ir_swp_v30` | ir | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30p2_cp_corn_v30` | cp | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_cp_gold_v30` | cp | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_eq_conv_deriv_v30` | eq | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_eq_fwd_eq_v30` | eq | y | 0/60 (0/0) | 0/60 (0/0) | 4/120 | 3/60 | 0/40 | 0/50 | n |
| `v30p2_eq_swp_defcomp_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30p2_eq_trs_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30p2_eq_warr_liab_v30` | eq | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_eq_warr_mark_v30` | eq | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_eq_warrs_deriv_v30` | shared | y | 0/60 (0/0) | 0/60 (0/0) | 2/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_eq_warrs_liabs_v30` | shared | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_ex_der_sett_v30` | shared | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_ex_hdg_term_v30` | shared | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |
| `v30p2_ex_no_fwd_out_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30p2_ex_no_swp_out_v30` | shared | **n — chained NEAR** | — | — | — | — | — | — | n |
| `v30p2_ex_swp_term2_v30` | shared | y | 0/60 (0/0) | 0/60 (0/0) | 0/120 | 0/60 | 0/40 | 0/50 | n |

### What does not port, and why (16 leaves)

All 16 are **chained-NEAR** expressions — three or more operands joined by successive `NEAR(n)` operators, e.g. `v30_ir_cap_swp_v30` = `cap NEAR(3) agreements NEAR(4) swap`. The control evaluator's grammar (`Parser.parse_near`) admits exactly one NEAR per near-level, so these expressions do not port directly. Per the supplement's terms they were **not approximated** (no pairwise-NEAR or AND-substitution was run in their place): their control status is **unevaluated**, which is neither a conviction nor a clearance. The 16:

- `v30_eq_conv_bif_der_v30` (eq): `conversion NEAR(2) option NEAR(5) bifurcated NEAR(5) derivative`
- `v30_eq_warr_apic_v30` (shared): `warrants NEAR(3) additional NEAR(3) paid NEAR(3) capital`
- `v30_eq_warr_bs_mod_v30` (shared): `warrants NEAR(6) black NEAR(2) scholes`
- `v30_eq_warr_der_fv_v30` (shared): `warrants NEAR(4) derivative NEAR(4) fair NEAR(2) value`
- `v30_eq_warr_lvl3_fv_v30` (shared): `warrants NEAR(6) level NEAR(2) 3 NEAR(4) fair`
- `v30_ex_no_deriv_out_v30` (shared): `no NEAR(4) derivative NEAR(2) contracts NEAR(3) outstanding`
- `v30_ex_no_warr_out_v30` (shared): `no NEAR(3) warrants NEAR(3) outstanding`
- `v30_fx_curr_opts_v30` (fx): `foreign NEAR(2) currency NEAR(2) options`
- `v30_ir_cap_col_swp_v30` (ir): `cap NEAR(3) collar NEAR(4) swap`
- `v30_ir_cap_swp_v30` (ir): `cap NEAR(3) agreements NEAR(4) swap`
- `v30_ir_fix_by_swp_v30` (ir): `fixed NEAR(4) interest NEAR(2) rate NEAR(2) swap`
- `v30_ir_fwd_ir_swp_v30` (ir): `forward NEAR(3) interest NEAR(2) rate NEAR(2) swap`
- `v30p2_eq_swp_defcomp_v30` (shared): `swap NEAR(5) deferred NEAR(2) compensation`
- `v30p2_eq_trs_v30` (shared): `total NEAR(2) return NEAR(2) swap`
- `v30p2_ex_no_fwd_out_v30` (shared): `no NEAR(3) forward NEAR(4) outstanding`
- `v30p2_ex_no_swp_out_v30` (shared): `no NEAR(4) swaps NEAR(4) outstanding`

### Conviction statement

**0 of the 27 `_v30` leaves fire on no-position prose in the control's terms.** Of the 11 that port, every one is silent on arm A in both variants (0/60 pure, 0/60 policy; 0 prose-only and 0 with-instrument-leg firings), so none is an existence leaf by the control's test and none joins the demotion list. The other 16 stand unevaluated for the grammar reason above; any claim about them — convicting or clearing — would require a chained-NEAR evaluator the control does not have, and this supplement does not manufacture one by approximation.

## Files

- This account: `pricing/v30-supplement-lane11-2026-12-04.md`
- Raw per-leaf firing output: `pricing/old2-control-docs/v30-supplement.json` (check1 census detail + check2 per-arm fired/prose-only/instrument-leg counts and fired doc lists)
- Inputs: `~/workspace/fiesta_delta_v30/extracted/production/artifacts/v3.0/leaf_vocab.json`, `~/workspace/fiesta_delta_v30/extracted/production/query_register.json`, `~/workspace/fiesta_delta_v30/extracted/production/build_leaves.py`; `harvest/query-register.csv`; `pricing/old2-control-docs/full.jsonl` + `texts/`; `pricing/old2-control-docs/demotion-list.md`.
