# S0/S1 re-audit — population assembly (lane 14, Item 1)

Findings first. The re-audit population is **133 leaves** — every leaf
standing at the s0 and s1 tiers of the production cascade, recovered
leaf-exact from the register's own records. **Only 6 of the 133 carry a
local document-level verdict and a banked hit set; the other 127 have
never been fired or priced locally at document level** — the delta
priced them on its own corpus (N = 4,378) and its hit sets are not
banked in this programme. The re-audit's evidence therefore begins
with a **127-leaf fire specification** (below), and its load-bearing
stratum is small and named: the 6 priced leaves, the 8 guard-fix leg
verdicts (3 coded triggers), and the ir/cp S1_LOCK seats those
triggers act on. The 155 forensic combos ride as their own stratum
with lane 11's per-kind tests attached. **No leaf in the census is a
QUERY-TEXT-GAP** — all 133 queries are machine-extracted from the
v2.9 query register; the query-text gaps stand at rule level instead
(V29-1 leg A's prose-only census; the two cp demote locks), named in
§6. This pass prices nothing; it builds the census the pricing
passes run on. Leaf-exact records: the companion JSON
(`pricing/s01-reaudit-population-20261204.json`).

## 1. Frame statement (verified at assembly)

- Gold extract: `scratch/lane13-gold-extract-20261204-1631.csv`,
  sha256 `4e7eedf6314c204f2b2b18b266a760fc9cd7ffa2a0748e119e7c5bb9ffa2bd4e`
  (verified), 20,685 rows in lane 13's five-kind form:
  decided_key 7,570 / decided_accession 7,432 / gold_firm 5,312 /
  unresolved_key 186 / unresolved_accession 185. Regenerated from
  live heads 2026-12-04 16:31 EST; the earlier 7,389-decided
  hunt-draw extract is superseded for pricing.
- Register view of record: `register/knowns.csv`, sha256
  `b17e2909b92c16dae19d4e5d4daf54aa92ec74c1951c6c4d1a998a5d2f6c7da7`
  (verified), 45,535 lines. Register faces at the same measure:
  decided 7,570 / registered 7,756 / events 45,534.
- Join discipline for the pricing passes: accession-exact with dash
  normalization on BOTH sides; dedupe on (leaf, accession:document)
  hit identity.

## 2. The leaf census — 133 leaves

Source: `fiesta_delta_v29/production/query_register.json`, slices
S0_ELIM (tier s0), S1_LOCK and S1_REFUSE (tier s1). **Identity
check: the s0/s1 set is identical between the v2.7 and v2.9 query
registers — same 133 leaf ids, same slice assignment, same query
text, leaf for leaf (verified programmatically).** The v2.9 delta
grew only S2_BRANCH; nothing in the re-audit population changed
between delta versions.

| tier | slice | class | leaves |
|---|---|---|---|
| s0 | S0_ELIM | cp | 3 |
| s0 | S0_ELIM | cr | 1 |
| s0 | S0_ELIM | eq | 5 |
| s0 | S0_ELIM | fx | 5 |
| s0 | S0_ELIM | ir | 5 |
| s0 | S0_ELIM | shared | 6 |
| s1 | S1_LOCK | cp | 20 |
| s1 | S1_LOCK | cr | 12 |
| s1 | S1_LOCK | eq | 16 |
| s1 | S1_LOCK | fx | 13 |
| s1 | S1_LOCK | gen | 4 |
| s1 | S1_LOCK | ir | 19 |
| s1 | S1_LOCK | shared | 2 |
| s1 | S1_REFUSE | cp | 3 |
| s1 | S1_REFUSE | fx | 3 |
| s1 | S1_REFUSE | ir | 7 |
| s1 | S1_REFUSE | shared | 9 |

Era scope as the register carries it: all 109 / fas133 15 /
fas161 6 / offsetting 3. Era is a pricing tag, not a fire-grid
restriction (§5). Per leaf, the JSON carries: leaf id, tier, slice,
risk class and class scope (shared leaves scope all five classes),
role, era_scope, year_lock_scope, pack_group, the verbatim EFTS
query, the register's est_hits_10yr, current disposition with its
source, evidence status, and — where they exist — lineage notes and
forensic cross-references.

**Dispositions.** 127 leaves stand at their cascade tier seat with
no local document-level verdict — that is their disposition as the
register carries it, and it is precisely what the re-audit replaces
with document-level prices. Eight of the 127 carry lineage notes
from the fiesta extraction (8425b58f): `sh_agency_cust` (adopted
refusal component, F-21-4), `sh_hypo_ir` / `ir_dnm_tight` /
`fx_dnm_tight` (adopted tightened replacements, F-21-5),
`cp_nh_fueladj` / `cp_nh_ltsup` (cure adopted, F-21-11),
`cr_dodd_clear_v25` / `sh_exch_cm` (named co-firing leaves in the
demoted cr_t1_beacon_lock combos, F-28-9 — the leaves stand, the
lock combo was demoted). Eight leaves are cross-referenced by the
forensic combos (§4): ir_ch_cpcr, sh_hypo_ir (×2 combos),
sh_exch_cm, sh_prerev, eq_linked_v23, eq_warr_deriv_v22,
eq_warr_liab_v22, sh_bank_fdic.

**The 6 locally-verdicted leaves** (all S1_LOCK; verdicts stand on
slim-era frames and re-price first, §5 stratum A):

| leaf | local verdict | source |
|---|---|---|
| cp_fuel_swap_near20_v27 | HOLD (P(ACTIVE) .684, thin n=38) | v27 shard A (725e5412) |
| fx_curr_not_near20_v27 | ADOPT as stratum (.878); REJECT as lock leg | v27 shard A (725e5412) |
| cp_natgas_swap_v27 | ADOPT as stratum (.917 / usage .972, n=72) | v27 completion (cdf65c17) |
| cp_jet_diesel_v27 | ADOPT as cp stratum (thin, P 1.000, R .017) | v27 pull closure (b7fabf94) |
| sh_not_caps_near10_v27 | REJECT as S1_LOCK leg; HOLD as stratum | pull + gap closures (b7fabf94, 7b86a012) |
| sh_not_floors_near10_v27 | REJECT as S1_LOCK leg; HOLD as stratum (thin) | pull closure (b7fabf94) |

## 3. Rule-level strata the census must carry alongside the leaves

**Guard-fix legs** (`pricing/v29-guard-fixes-20261204.md`, c4b06ca4;
CHECKLIST V29-1…V29-8; heads basis 7,030 — slim; every leg
re-prices): three coded triggers (v29_ir_s1_demote,
v29_cp_s1_demote, v29_cp_s0_rescue) and eight leg verdicts —
no-swaps-outstanding leg ADOPT (V29-1, under supersession below);
closure/expiry leg REJECT (V29-2); B1b branch-wide leg REJECT as
coded (V29-3); cp_k9_band_lock leg HOLD-BY-GAP (V29-4);
cp_4to8_csa_nopo_lock leg HOLD-BY-GAP (V29-5); utility-marketing
leg REJECT (V29-6); s0_rescue REJECT entire, both legs (V29-7);
the forensics folded as stratum (V29-8). **Supersession on the
face:** the grammar-chain pricing (2486e272, V29-11) REJECTED the
no_swaps_outst pair as the V29-1 trigger — the chains price ir
P(nonuse) .600/.640 on hit sets against the form census's INACTIVE
.919 — so V29-1's leaf-price basis does not stand; the leg
re-prices in this re-audit as a rule, on hit sets, not on the form
census.

**Lane 11's demoted generator locks — a namespace finding.** The 11
hard seats demoted at v2.8's precision audit (cr_t2_beacon_lock
46.2% ACT; eq_corp_notional_lock 35.3%; fx_3plus_k4_lock 63.7%;
fx_t2_beacon_lock 80.5%, 66–69% closing rows; eq_v22_liab_or_trs
48–59% post-2012; ir_t1_beacon_lock 47.6%; ir_t2_beacon_lock 50.0%
fas161; cp_t2_beacon_lock 69.2%; cr_t1 combos 33–63%) and the two
leaky refusals (exch_bd_excl; rc_neg_refuse 57.1% eq) are
**generator rule names, not query-register leaves** — no census
leaf carries these names. They enter the re-audit as a rule-level
stratum (recorded in the JSON with ACTIVE shares and era bindings),
with the assigned cause: a lock whose ACTIVE share sits at a third
to four-fifths is a population feature wearing a lock's name.
Revival only via this re-audit clearing the certified-seat bar.
The demote chains (v29_ir_s1_demote / v29_cp_s1_demote) stand in
lane 11's generator-legs account (34e5b9408) as unpriced candidates
for chain pricing — the same triggers as the guard-fix legs above,
in chain form.

## 4. Forensic stratum — the 155 combos

Source: `~/workspace/fiesta_delta_v29/research/v29_s1_trigger_combo_forensics.json`,
folded into the A2 population in c4b06ca4's companion JSON (carried
entire in the companion JSON here): 42 seat rows (top_sbr) /
27 single-fp / 36 combo-fp / 50 combo-fn, with recorded fp/tp/fn
counts and shares per entry and the delta-corpus class totals
(ir n=4,376 fp 198 fn 197; fx n=4,377 fp 179 fn 151; cp n=4,376
fp 106 fn 104; eq n=4,377 fp 198 fn 190; cr n=4,376 fp 34 fn 35).
**Limit, stated as lane 11 states it: the forensics are aggregate —
no filing-level specimen file exists behind them.** The specimen
layer (which firings were eyeballed, filing by filing) is
re-derived by this re-audit's document-level pricing; that is the
re-audit's design, not a wait on a phantom file. Per-kind tests
attached per entry in the JSON: FP entries re-price on current
heads; FN entries transfer only on body-priced usage at comparable
mass in the named seat; seat rows keep disposition only if local
fp/fn mass reproduces the recorded split. Nine entries name census
leaves in combination (cross-references carried on those leaves in
the JSON); the stratum's headline cross-reference,
ir_clos_swap_exp_v26 heading the single-FP list (fp_share .4348,
fp 10 / tp 13) against its form population's 79.9% local usage
price, names an S2_BRANCH leaf — outside this census, carried in
the guard-fix legs (V29-2).

## 5. Evidence availability and the fire specification

**BANKED — 6 leaves** (the locally-verdicted six; stores verified on
disk at assembly, line counts as banked):

- cp_fuel_swap_near20_v27, fx_curr_not_near20_v27 —
  `derivative-efts-counts-v27-a-rd2-20261203T195408Z/hits.jsonl`
  (805,636 lines over 25 leaves; both leaves walked 50/50 cells).
- cp_natgas_swap_v27 —
  `derivative-efts-counts-v27-b-rd4-20261204T035617Z/hits.jsonl`
  (354,742 lines; the shard-B completed walk).
- cp_jet_diesel_v27, sh_not_caps_near10_v27, sh_not_floors_near10_v27 —
  `derivative-efts-counts-v27-a-rd3-20261204T011227Z/hits.jsonl`
  (1,109,998 lines; the rd3 increment banked by the pull closure;
  each leaf 50/50 cells, rows equal counts on every cell:
  876 / 7,160 / 1,637 raw rows).

**FIRE-NEEDED — 127 leaves.** No local counts are banked for any of
them (counts-only evidence would not price them anyway — the
classification is for hits); the expectation riding on each fire is
the register's own est_hits_10yr, stated per leaf in the JSON. The
delta bundle carries no hit files — its pricing cannot be re-joined
locally, which is the re-audit's founding fact.

**Fire form (standing):** per leaf, the verbatim query from the
register, grid **10-K + 10-Q × 2001–2025 (50 cells)**, era_scope
riding as the pricing-era tag. Query hygiene verified at assembly:
phrase operands double-quoted; NEAR operands are bare tokens —
**zero quoted operands inside NEAR across all 133 census queries**
(the standing census rule). Shards (tier × slice × class), leaf ids
in the JSON's fire_specification:

- **s0 / S0_ELIM / cp — 3:** cp_nh_fueladj, cp_nh_ltsup, cp_nh_surchg
- **s0 / S0_ELIM / cr — 1:** cr_dodd_clear_v25
- **s0 / S0_ELIM / eq — 5:** eq_asr_final_v25, eq_issuer_asr_v22, eq_issuer_cap_v22, eq_issuer_idx_v22, eq_warr_equity_excl_v25
- **s0 / S0_ELIM / fx — 5:** fx_dodd_exempt_v25, fx_nh_neg_pack0, fx_no_eng_curr_v25, fx_no_hedge_tx_v25, fx_no_open_fwd_v25
- **s0 / S0_ELIM / ir — 5:** ir_had_no_swp_v25, ir_nh_neg_pack0, ir_no_rem_swp_v25, ir_ref_notent_v24, ir_zero_nohold
- **s0 / S0_ELIM / shared — 6:** sh_bank_fdic, sh_prerev, sh_reit, sh_spac_acq, sh_spac_blank, sh_src_305e
- **s1 / S1_LOCK / cp — 17:** cp_ag_fut_v25, cp_ch_cpcr, cp_ch_desig, cp_ch_hier, cp_ch_ineff, cp_coffee_opt_v25, cp_cu_fut, cp_elec_fwd_v25, cp_elec_near_swp, cp_en_fut_v25, cp_fuel_swp_v25, cp_gold_fut_v25, cp_grain_fut_v25, cp_met_ag_v25, cp_metal_fwd_v25, cp_natgas_fut_v25, cp_natgas_opt_v25
- **s1 / S1_LOCK / cr — 12:** cr_cds_maxexp_v25, cr_cds_not, cr_cln_v25, cr_credit_deriv_v26, cr_credit_swap_v26, cr_deriv_not, cr_embed_cd_v25, cr_fwd_v22, cr_rpa_der_v23, cr_rpa_notional_v25, cr_rpa_swp_v23, cr_rpa_v22
- **s1 / S1_LOCK / eq — 16:** eq_collar_v25, eq_contracts_v23, eq_derivs_v23, eq_fwd_v24, eq_idx_opt_v22, eq_linked_v23, eq_stk_idx_fut_v25, eq_swap_v23, eq_swaps_v23, eq_swp_opt_v25, eq_trs_v22, eq_trs_v25, eq_warr_deriv_v22, eq_warr_liab_v22, eq_warr_liabs_v22, eq_writ_put_v25
- **s1 / S1_LOCK / fx — 12:** fx_ccirs_v25, fx_ch_aoci, fx_ch_cpcr, fx_ch_hier, fx_ch_ineff, fx_ch_netting, fx_ch_recurr, fx_curr_fut_v25, fx_fwd_agree_v25, fx_inst_fwdexch_v24, fx_lock_netinv, fx_near_desig
- **s1 / S1_LOCK / gen — 4:** gen_deriv_not_v22, gen_hedge_acct_v22, gen_isda_v22, gen_netting_v22
- **s1 / S1_LOCK / ir — 19:** ir_b2b_swp, ir_ch_aoci, ir_ch_cpcr, ir_ch_hier, ir_ch_ineff, ir_ch_netting, ir_ch_recurr, ir_fin_mix, ir_fwdstart_v25, ir_irlc_v25, ir_lock_dlc, ir_lock_irlc, ir_lock_tlock, ir_near_collat, ir_near_desig, ir_payfix_swp_v25, ir_rate_fut_v25, ir_swaption_v25, ir_tsy_fut_v25
- **s1 / S1_REFUSE / cp — 3:** cp_ref_noopen, cp_ref_nothold, cp_ref_npns
- **s1 / S1_REFUSE / fx — 3:** fx_dnm_tight, fx_ref_noopen, fx_ref_nothold
- **s1 / S1_REFUSE / ir — 7:** ir_b2b_swap, ir_cust_swap, ir_dnm_tight, ir_ref_covdef, ir_ref_f2f_ccirs, ir_ref_optno, ir_ref_pack0
- **s1 / S1_REFUSE / shared — 9:** sh_agency_cust, sh_exch_cm, sh_exch_ml, sh_exch_pool_pack0, sh_hypo_deriv, sh_hypo_ir, sh_mc_list_1, sh_mc_list_2, sh_nh_pack0

## 6. Pricing order

- **Stratum A — load-bearing first:** the 6 locally-verdicted leaves
  (re-price on the current frame from their banked stores); the
  guard-fix legs as rules (3 coded triggers, 8 leg verdicts, V29-1
  under its V29-11 supersession — priced on hit sets, not the form
  census); the ir/cp S1_LOCK seats the demote triggers act on
  (19 ir + 20 cp census leaves, fire shards above).
- **Stratum B — forensic:** the 155 combos, per-kind tests attached,
  priced against the leaves' fresh hit sets from stratum A/C fires.
- **Stratum C — remainder by tier × class shard (91 leaves):** s0
  entire (25), then the s1-lock remainder (eq 16 / cr 12 / fx 12 /
  gen 4 = 44), then s1-refuse entire (22).

## 7. What the census could not establish

- **QUERY-TEXT-GAP, rule level — V29-1 leg A:** the leg's ADOPT
  stands on a form census (n = 1,202, INACTIVE .919) filed as prose
  only in c4b06ca4, with no pattern or query recorded — the A2
  first pass's one un-auditable adoption (9ed88cba). The gc leaves'
  queries exist; the missing object is leg A's census definition.
  Cure: re-derive the census from the register at re-audit, or
  strike the leg's basis.
- **QUERY-TEXT-GAP, rule level — V29-4 / V29-5 locks:**
  cp_k9_band_lock and cp_4to8_csa_nopo_lock are generator
  rule_reason names with no query-register leaf and no EFTS query
  text in any record; k_rc counts the delta's own leaf set and no
  local per-filing leaf vectors exist. Pricing them needs the
  per-filing leaf vectors first — the §5 fires' returns supply
  them.
- **Namespace gap:** lane 11's demoted locks are not census leaves
  (§3); any leaf-level revival test prices the register leaves the
  lock conditions on, named per lock where the records name them
  (ir_clos_swap_exp_v26, sh_tbl_loc_bs_v27 — both S2_BRANCH,
  outside this census).
- **No other gap:** tier, class scope, era scope and query text
  recover for all 133 leaves from the register itself; no leaf the
  records name at s0/s1 was left unplaced.
