# v2.9 delta surgical guard fixes — priced on the body-read record (lane 14, 2026-12-04)

The supreme-fiesta v2.9 delta's three surgical S0/S1 fixes
(`production/feature_matrix.py`, the v2.9 block at lines 622–637 of the
delta's copy at `~/workspace/fiesta_delta_v29/`), each priced per leg
against this programme's body-read record. The delta's weights,
thresholds and corpus rates do not transfer — its corpus is N=4,378
filings against this register's 7,030 decided keys (catch-up 1526 face);
its measured rates are quoted below as the delta's record only, local
evidence governing. Data companion: `pricing/v29-guard-fixes-20261204.json`
(coded triggers, per-leg prices, and the leg-3 A2 population in full).

**The fixes as coded** (read from the implementation, not the audit's
summary — the audit calls the demoted rows "weak", but no
strength/weakness condition exists in the code beyond branch/leaf
presence):

- `v29_ir_s1_demote`: `rc==ir` ∧ `S1_LOCK` ∧ (`branch_id==B1b` ∨
  `gc_ir_no_swaps_outst_{m,t}_v29` ∨ `ir_clos_swap_exp_v26` fires) →
  S3_RESID. B1b (branch assignment, lines 413–419) = combined-form
  leaves fire, class-anchored (`sh_comb_rc`), without first-person
  position voice (`rc_fp`).
- `v29_cp_s1_demote`: `rc==cp` ∧ `S1_LOCK` ∧ (`rule_reason ∈
  {cp_k9_band_lock, cp_4to8_csa_nopo_lock}` ∨ (`cp_t2_beacon_lock` ∧
  `cp_fp_utility_power_mktg_v28` fires)) → S3_RESID.
- `v29_cp_s0_rescue`: `rc==cp` ∧ `S0_ELIM` ∧ (`rule_reason ==
  cp_4to8_mod09_era_po_unmet` ∨ `gc_cp_crude_swap_m_v29` ∨
  `gc_cp_natgas_swap_m_v29` fires) → S3_RESID. The leaf leg fires on
  **any** cp S0_ELIM row, whatever elim rule seated it — broader than
  the audit's wording.

**Frame and method.** Register heads from `register/knowns.csv` (latest
row per cik/fiscal_year/risk_class in file order, the bodyfiring.py
convention): 35,800 class rows; ir heads 7,160 (ACTIVE_YE 1,867 /
EXITED_YE 175 / INACTIVE 4,995 / UNRESOLVED 123), cp heads 7,160
(ACTIVE_YE 954 / EXITED_YE 60 / INACTIVE 6,022 / UNRESOLVED 124). This
is the all-years frame (register heads entire, incl. pre-2001), wider
than the v27 fragments' 2001–2025 frame. Each leg is priced on an
evidence-text census over the class row's own evidence
(`features[<class>]` + location): the local analog population of the
coded trigger form. These are form prices, not the delta leaves' hit-set
prices — the `_v29` leaves' own local pricing is leg 1's deliverable.
Body evaluation governs throughout (guard scorecard standing finding:
199 false / 15 sustained of 214 — a guard's claim prices on bodies, not
on the guard's own say-so).

## Verdicts

### Fix 1 — `v29_ir_s1_demote`: split (one leg adopted, two rejected)

- **Leg A, the `gc_ir_no_swaps_outst_{m,t}_v29` chains — ADOPT.**
  Local form census (ir evidence carries a no-swaps-outstanding /
  no-interest-rate-swaps form): n=1,202, decided 1,193 — **INACTIVE
  1,096 (91.9%), EXITED_YE 39, ACTIVE_YE 58**. The form's decided
  population is 91.9% body-priced non-use, and the EXITED 39 carry the
  statement truly (in-year use, none outstanding at the anchor — a lock
  asserting ACTIVE_YE on them is wrong on state). A hard seat that
  co-fires an express no-swaps-outstanding statement is locking a
  non-use row at ~19:1. Misfire mode recorded on the face: the 58
  ACTIVE specimens carry a *swap-specific* absence statement while the
  class stands on other ir legs — caps/floors (350698_2000 expressly:
  "no interest rate swaps were outstanding … so the class rests on the
  caps and floors"), the IRLC / loans-held-for-sale pipeline
  (1098151_2017), embedded caps (707604_2009) — 4.9% of the form's
  decided population. The demote is to S3_RESID, where the row stays
  model-visible; at the local price that trade is correct. The two gc
  leaves' own hit-set price lands with leg 1 and supersedes this
  form-level price if it moves.
- **Leg B, `ir_clos_swap_exp_v26` extended to all ir locks — REJECT.**
  The v2.8 pass already demotes the t1 seat on this co-fire
  (`v28_ir_guard_t1`); v2.9 extends it to every ir lock. Local form
  census (ir evidence carries a swap closure/expiry form): n=722,
  decided 720 — **ACTIVE_YE 498 (69.2%), EXITED_YE 77, INACTIVE 145;
  usage-bearing 79.9%**. Expiry vocabulary in ir evidence is
  predominantly the live-book maturity form ("one swap agreement
  outstanding at the anchor expiring January 2020", 100122_2014). The
  FP subset the extension targets — prior-year closures priced INACTIVE
  under R-B5 (1064728_2011: swaps "de-designated and terminated in
  FY2010 … the exit belongs to FY2010"; 1109354_2013: swap "matured as
  of December 31, 2012") — is a fifth of the form, and body reads
  already separate it. Extending the demote past the t1 seat strips
  hard seats from usage-bearing rows at ~4:1 against.
- **Leg C, the B1b branch-wide leg — REJECT as coded.** The coded leg
  carries no impurity condition at all: every ir S1_LOCK in a
  combined-form, non-first-person filing demotes. Local census (ir
  evidence carries combined-form markers — combined financial
  statements / combined 10-K): n=25 — **ACTIVE_YE 13, EXITED_YE 2,
  INACTIVE 10; usage-bearing 60.0%**. The delta's own B1b forensic row
  agrees in shape (S3_RESID|B1b|branch_B1b: n=49, tp=29, fp=10 — the
  branch carries more true than false positives even in the delta's
  accounting). Measurement limit named: the local n is thin (25) and
  the B1a/B1b first-person split is not separable in register evidence;
  the verdict rests on the usage-majority price and on the leg's
  missing trigger condition, not on the thin n alone.

### Fix 2 — `v29_cp_s1_demote`: two legs held on named gaps, one rejected

- **`cp_k9_band_lock` leg — HOLD-BY-GAP.** Gap: `k_rc>=9` is a count
  over the delta's own leaf set; the local register carries no
  per-filing delta-leaf vectors, so the lock's population has **no
  local specimens** and cannot be priced from the body record. The
  delta's record, quoted only: its s1 forensics seat the lock at
  S1_LOCK|B1a|cp_k9_band_lock n=17, tp=13, fp=4 (76.5% true on its
  corpus) — a mostly-true seat on the delta's own accounting, which
  sits oddly with a demote; the demote's stated basis is its
  nested-CV, which does not transfer. The leg prices when a local
  leaf-vector record exists (the leg-1 firing machinery is the route).
- **`cp_4to8_csa_nopo_lock` leg — HOLD-BY-GAP.** Gap: **no local
  specimens of the lock's population** (ISDA-documented cp book ∧
  class anchor ∧ no physical offtake). The local ISDA-form census (cp
  evidence carries ISDA / credit-support-annex forms): n=20 — ACTIVE
  16, INACTIVE 4 — but the matches are dominated by absence-prose
  sweep lines ("ISDA 0"), and every affirmative-ISDA specimen fails
  the lock's no-physical-offtake condition: 1396633_2014 (an ISDA 2002
  Master Agreement with Power Annex documenting a physical
  requirements purchase agreement, priced INACTIVE), 89089_1993 and
  723603_1995 (ISDA definitions exhibits as contract boilerplate, no
  commodity book). The lock's population is locally empty; the delta's
  record (seat row n=35, tp=29, fp=6) is quoted as its record only.
- **`cp_t2_beacon_lock` ∧ utility-marketing leg — REJECT.** Local
  census (cp evidence carries utility / power / energy-marketing
  forms): n=44 — **ACTIVE_YE 27 (61.4%), INACTIVE 17**. The ACTIVE
  specimens are registrants' own energy-marketing books with live
  derivative positions (20290_2000 "Energy Marketing and Trading";
  1130464_2011 Energy Marketing net derivative assets $18,731K); the
  INACTIVE specimens are attribution forms — the marketing book
  belongs to a parent/sibling (AYP Energy, EPMC) and is priced away
  under R-B13 at the registrant's scope. Demoting t2 locks on this
  co-fire strips seats from own-book marketers at ~3:2 against.
  **Reconciliation with the v2.8 demotion of the same lock:** v2.8
  demoted `cp_t2_beacon_lock` conditioned on `sh_tbl_loc_bs_v27`
  (tabular-location co-fire; the delta's record 69.2% ACT — fiesta
  extraction line F-28-8, carried in
  `pricing/checklist-extraction-fiesta-lane14-20261204.md`). The two
  demotions condition on different co-fires and therefore price
  different subpopulations; the v2.9 leg's subpopulation prices
  usage-majority locally, so the v2.8 record does not carry the v2.9
  leg. The lock itself was never the unit of either verdict — the
  co-fire is.

### Fix 3 — `v29_cp_s0_rescue`: REJECT (both legs)

- **Crude/natgas grammar-chain leg — REJECT.** Local census (cp
  evidence carries crude-oil / natural-gas swap forms): n=159, decided
  158 — **ACTIVE_YE 146 (92.5%), EXITED_YE 3, INACTIVE 10**. The forms
  land on live books at 94.3% of decided firings. The
  eliminated-analog population — the 10 INACTIVE specimens — was read
  in full, and none is an eliminated row carrying in-year usage:
  attribution-away ×3 (106170_2000 and 23426_2000, sibling
  subsidiaries' NYMEX/master gas swap books inside a combined filing;
  1505413_2011, sponsor VOC Brazos's own crude swaps, the trust not a
  party — R-B13); prior-year books ×4 (861459_2016, diesel/gas swaps
  settled October 2015, prior-year relative to FY2016, R-B5;
  887396_2025; 1691303_2019; 1368265_2007, the book assumed away
  2006-12-28 with express "did not have any derivative instruments
  during the year ended December 31, 2007" statements); the Entergy
  consolidated book attributed to the marketing business at
  registrant scope (7323_1999); an express no-transaction statement
  (49938_2001); looked-and-absent prose (203248_1996). The rescue
  would re-admit attribution and prior-period forms into S3_RESID —
  the FP shapes the elimination exists to hold out.
- **`cp_4to8_mod09_era_po_unmet` seat leg — REJECT.** The seat's local
  analog (cp INACTIVE, FY>=2009, carrying physical-offtake vocabulary)
  counts 249 rows, but the eyeballed specimens are reader absence
  prose ("no NPNS election or physical-delivery contract appears") —
  the analog is not separately enumerable from absence prose at
  evidence-text precision, and, load-bearing, **no local specimen
  attests an in-year commodity position the body read eliminated**:
  the rescue's premise fails in its strongest habitat (the crude/
  natgas census above) and has no specimen here. The delta's record
  for the seat (forensics: S0_ELIM|B2c|cp_4to8_mod09_era_po_unmet
  n=16, tp=0, fp=0, fn=4 — a 4-of-16 FN mass on its corpus) is quoted
  as its record; against a local zero it does not transfer.

## Leg 3 — the s1 trigger-combo forensics, folded into the A2 population

Source: `research/v29_s1_trigger_combo_forensics.json`, read entire.
The file is aggregate — per class it records the s0/s1 pass totals and
four ranked lists; there are no filing-level rows. The specimens
folded into the A2 re-audit population are therefore the **155 named
combos** (42 seat rows, 27 single-leaf FP entries, 36 conjunctive FP
entries, 50 FN entries), each carried in the data companion
(`a2_population.entries`) with its recorded numbers, the delta's
forensic finding, and the local test below. Field semantics derived
from the recorded arithmetic: `top_single_fp` / `top_combo_fp` entries
are `[fp_share, fp, tp, combo]` with fp_share = fp/(fp+tp);
`top_combo_fn` entries are `[fn_count, combo]`; `top_sbr` entries are
seat rows with explicit n/tp/fp/ex_fp/fn.

Class totals on the delta's corpus (the population the combos are
drawn from): ir n=4,376, fp=198 (ex_fp=51), fn=197 · fx n=4,377,
fp=179 (31), fn=151 · cp n=4,376, fp=106 (20), fn=104 · eq n=4,377,
fp=198 (32), fn=190 · cr n=4,376, fp=34 (4), fn=35.

**The local test, by entry kind** (stated once, carried per entry in
the companion):

- **FP entries (single-fp, combo-fp):** re-price the form/combo on
  current register heads when its leaves' returns land from the
  re-test queue; the FP share must reproduce at or above the delta's
  recorded share for the form to keep any guard/demote standing, per
  the standing exact-precision re-audit (plan A2).
- **FN entries (combo-fn):** among local decided rows carrying the
  combo's forms in the named seat, measure the body-priced usage
  share; the delta's FN mass transfers only if local rows in that
  seat are body-priced usage-bearing at comparable mass — body
  evaluation governs.
- **Seat rows (top_sbr):** re-derive the seat's local error mass from
  register heads plus the re-test queue's leaf returns; the seat keeps
  its disposition only if its local fp/fn mass reproduces the recorded
  split.

Two cross-references the A2 pass should not re-derive: the single-FP
list's ir head is `ir_clos_swap_exp_v26` itself (fp_share 0.4348,
fp=10, tp=13) — the same leaf priced at leg B above, where its *form*
population prices 79.9% usage-bearing locally; the forensic share and
the form price measure different populations (the leaf's
positive-decided firings vs every evidence mention), and the A2 test
for that entry is the leaf-level re-price, not the form census. And
the FN lists are headed in every class by boilerplate-carrying combos
(`sh_boil_cap_ftt_v27` in ir/cp/eq/cr seats, fn 58/22/95/16) — the
boilerplate form this programme has already priced as a presence
marker, not a state carrier (beacon family); the A2 test on those
entries is whether the FN mass is boilerplate-carriage or usage.

### A2 population — the 155 combos as recorded

#### ir — class totals (delta's corpus): n=4376, fp=198 (ex_fp=51), fn=197, s0 P/R 0.8289/0.8296

| kind | combo | recorded |
|---|---|---|
| seat | `S3_RESID|B2c|branch_B2c` | n=588, tp=247, fp=84, ex_fp=24, fn=66 |
| seat | `S3_RESID|B2d|branch_B2d` | n=238, tp=6, fp=5, ex_fp=1, fn=53 |
| seat | `S0_ELIM|B2d|p_abs_rc` | n=2398, tp=0, fp=0, ex_fp=0, fn=44 |
| seat | `S1_LOCK|B2c|ir_t1_beacon_lock` | n=270, tp=246, fp=21, ex_fp=5, fn=1 |
| seat | `S1_LOCK|B2c|ir_t2_beacon_lock` | n=153, tp=133, fp=16, ex_fp=4, fn=2 |
| seat | `S3_RESID|B1b|branch_B1b` | n=49, tp=29, fp=10, ex_fp=0, fn=3 |
| seat | `S3_RESID|B2c|v28_ir_guard_t1` | n=36, tp=17, fp=8, ex_fp=6, fn=3 |
| seat | `S1_LOCK|B2c|ir_3plus_inst_not_lock` | n=101, tp=89, fp=11, ex_fp=1, fn=0 |
| seat | `S3_RESID|B2a|branch_B2a` | n=42, tp=26, fp=5, ex_fp=3, fn=3 |
| seat | `S0_ELIM|B2d|ir_4to8_mod09_era_req_unmet` | n=166, tp=0, fp=0, ex_fp=0, fn=6 |
| single-fp | `ir_clos_swap_exp_v26` | fp_share=0.4348, fp=10, tp=13 |
| single-fp | `sh_comb_pack0` | fp_share=0.2982, fp=17, tp=40 |
| single-fp | `sh_spec_pack0` | fp_share=0.2453, fp=39, tp=120 |
| single-fp | `sh_exit_term_swap_v28` | fp_share=0.2348, fp=31, tp=101 |
| single-fp | `ir_exit_term` | fp_share=0.2273, fp=30, tp=102 |
| single-fp | `sh_negd_pack0` | fp_share=0.2247, fp=20, tp=69 |
| combo-fp | `B1b AND ir_ch_cpcr` | fp_share=0.4091, fp=9, tp=13 |
| combo-fp | `B1b AND ir_fn_swap_pay_fix_v28` | fp_share=0.4, fp=10, tp=15 |
| combo-fp | `B1b AND ir_inst_swap` | fp_share=0.3333, fp=15, tp=30 |
| combo-fp | `B1b AND ir_ch_notional` | fp_share=0.3333, fp=8, tp=16 |
| combo-fp | `ir_inst_cswap AND sh_spec_pack0` | fp_share=0.3143, fp=11, tp=24 |
| combo-fp | `B1b AND sh_notional` | fp_share=0.3095, fp=13, tp=29 |
| combo-fp | `B1b AND sh_boil_cap_ftt_v27` | fp_share=0.3091, fp=17, tp=38 |
| combo-fp | `B1b AND sh_po_pack0` | fp_share=0.303, fp=10, tp=23 |
| combo-fp | `sh_bs_pack0 AND sh_spec_pack0` | fp_share=0.2927, fp=12, tp=29 |
| combo-fp | `B1b AND sh_act_entered_swap_v28` | fp_share=0.2903, fp=9, tp=22 |
| combo-fp | `sh_po_pack0 AND sh_spec_pack0` | fp_share=0.2838, fp=21, tp=53 |
| combo-fp | `B1b AND sh_immat` | fp_share=0.2812, fp=9, tp=23 |
| combo-fn | `S3_RESID|B2c AND sh_boil_cap_ftt_v27` | fn=58 |
| combo-fn | `S3_RESID|B2c AND sh_notional` | fn=52 |
| combo-fn | `S3_RESID|B2c AND sh_immat` | fn=48 |
| combo-fn | `S3_RESID|B2c AND ir_inst_swap` | fn=45 |
| combo-fn | `S0_ELIM|B2d AND sh_boil_cap_ftt_v27` | fn=33 |
| combo-fn | `S3_RESID|B2d AND sh_boil_cap_ftt_v27` | fn=31 |
| combo-fn | `S3_RESID|B2c AND ir_fn_offbs_deriv_ir_v28` | fn=29 |
| combo-fn | `S3_RESID|B2c AND sh_po_pack0` | fn=28 |
| combo-fn | `S3_RESID|B2d AND ir_inst_cswap` | fn=22 |
| combo-fn | `S3_RESID|B2c AND sh_hypo_ir` | fn=22 |

#### fx — class totals (delta's corpus): n=4377, fp=179 (ex_fp=31), fn=151, s0 P/R 0.825/0.8482

| kind | combo | recorded |
|---|---|---|
| seat | `S3_RESID|B2c|branch_B2c` | n=251, tp=95, fp=49, ex_fp=5, fn=30 |
| seat | `S3_RESID|B2d|branch_B2d` | n=723, tp=55, fp=11, ex_fp=1, fn=60 |
| seat | `S0_ELIM|B2d|p_abs_rc` | n=2298, tp=1, fp=0, ex_fp=0, fn=26 |
| seat | `S3_RESID|B2c|v28_fx_demote_t2_nonpure` | n=91, tp=51, fp=20, ex_fp=6, fn=4 |
| seat | `S1_LOCK|B2c|fx_3way_inst_lock` | n=172, tp=148, fp=21, ex_fp=4, fn=0 |
| seat | `S1_LOCK|B2c|fx_v26_b2c_star_lock` | n=99, tp=81, fp=14, ex_fp=4, fn=3 |
| seat | `S3_RESID|B2c|v28_fx_demote_k4` | n=81, tp=56, fp=12, ex_fp=2, fn=4 |
| seat | `S1_LOCK|B2c|fx_t1_beacon_lock` | n=139, tp=128, fp=9, ex_fp=2, fn=1 |
| seat | `S1_LOCK|B2c|fx_t2_beacon_lock` | n=123, tp=114, fp=8, ex_fp=2, fn=1 |
| seat | `S3_RESID|B2a|branch_B2a` | n=9, tp=0, fp=3, ex_fp=0, fn=5 |
| single-fp | `sh_dr_not_hold_derivs_v27` | fp_share=0.5, fp=9, tp=9 |
| single-fp | `sh_dr_cov_warr_conv_v27` | fp_share=0.2979, fp=14, tp=33 |
| single-fp | `fx_ch_settle` | fp_share=0.283, fp=15, tp=38 |
| single-fp | `fx_clos_fwd_sett_v26` | fp_share=0.2771, fp=23, tp=60 |
| single-fp | `sh_exch_cm` | fp_share=0.2727, fp=9, tp=24 |
| single-fp | `sh_exit_term_swap_v28` | fp_share=0.2619, fp=22, tp=62 |
| combo-fp | `B2d AND fx_ylock_loose1` | fp_share=0.2727, fp=9, tp=24 |
| combo-fp | `B2d AND sh_boil_cap_ftt_v27` | fp_share=0.2703, fp=10, tp=27 |
| combo-fn | `S3_RESID|B2d AND fx_inst_broad_pack0` | fn=45 |
| combo-fn | `S3_RESID|B2d AND sh_boil_cap_ftt_v27` | fn=44 |
| combo-fn | `S3_RESID|B2c AND sh_boil_cap_ftt_v27` | fn=38 |
| combo-fn | `S3_RESID|B2d AND fx_ylock_loose1` | fn=34 |
| combo-fn | `S3_RESID|B2c AND fx_inst_broad_pack0` | fn=31 |
| combo-fn | `S3_RESID|B2d AND sh_immat` | fn=30 |
| combo-fn | `S3_RESID|B2c AND sh_immat` | fn=28 |
| combo-fn | `S3_RESID|B2c AND sh_notional` | fn=26 |
| combo-fn | `S3_RESID|B2c AND sh_po_pack0` | fn=23 |
| combo-fn | `S0_ELIM|B2d AND sh_boil_cap_ftt_v27` | fn=23 |

#### cp — class totals (delta's corpus): n=4376, fp=106 (ex_fp=20), fn=104, s0 P/R 0.8434/0.8459

| kind | combo | recorded |
|---|---|---|
| seat | `S3_RESID|B2c|branch_B2c` | n=434, tp=161, fp=45, ex_fp=9, fn=27 |
| seat | `S0_ELIM|B2d|p_abs_rc` | n=3175, tp=2, fp=0, ex_fp=0, fn=30 |
| seat | `S3_RESID|B2a|branch_B2a` | n=133, tp=72, fp=19, ex_fp=3, fn=7 |
| seat | `S3_RESID|B2d|branch_B2d` | n=75, tp=10, fp=2, ex_fp=2, fn=11 |
| seat | `S1_LOCK|B2c|cp_4to8_csa_nopo_lock` | n=35, tp=29, fp=6, ex_fp=1, fn=0 |
| seat | `S3_RESID|B1a|branch_B1a` | n=36, tp=12, fp=2, ex_fp=0, fn=4 |
| seat | `S1_LOCK|B2c|cp_t2_beacon_lock` | n=39, tp=34, fp=5, ex_fp=1, fn=0 |
| seat | `S1_LOCK|B1a|cp_k9_band_lock` | n=17, tp=13, fp=4, ex_fp=0, fn=0 |
| seat | `S0_ELIM|B2c|cp_4to8_mod09_era_po_unmet` | n=16, tp=0, fp=0, ex_fp=0, fn=4 |
| single-fp | `sh_act_entered_fx_v28` | fp_share=0.45, fp=9, tp=11 |
| single-fp | `sh_nu1_no_deriv_v27` | fp_share=0.2143, fp=15, tp=55 |
| single-fp | `sh_spec_pack0` | fp_share=0.2115, fp=11, tp=41 |
| single-fp | `cp_near15_gold_fut_v26` | fp_share=0.2105, fp=8, tp=30 |
| single-fp | `cp_fp_utility_power_mktg_v28` | fp_share=0.2099, fp=17, tp=64 |
| combo-fp | `sh_act_entered_swap_v28 AND cp_fp_utility_power_mktg_v28` | fp_share=0.3462, fp=9, tp=17 |
| combo-fp | `B2c AND sh_pnl_nonqual_v28` | fp_share=0.2857, fp=10, tp=25 |
| combo-fp | `cp_mat_gold_fwd AND cp_fp_utility_power_mktg_v28` | fp_share=0.275, fp=11, tp=29 |
| combo-fp | `sh_act_entered_swap_v28 AND sh_nu1_no_deriv_v27` | fp_share=0.2727, fp=9, tp=24 |
| combo-fp | `sh_hedge_desig_trio_v28 AND sh_aoci_reclass_deriv_v28` | fp_share=0.2586, fp=15, tp=43 |
| combo-fp | `B2c AND sh_nu1_no_deriv_v27` | fp_share=0.2545, fp=14, tp=41 |
| combo-fp | `B2c AND sh_econ_pack0` | fp_share=0.2464, fp=17, tp=52 |
| combo-fp | `B2c AND sh_cfh_eff_oci_v28` | fp_share=0.2375, fp=19, tp=61 |
| combo-fn | `S3_RESID|B2c AND sh_boil_cap_ftt_v27` | fn=22 |
| combo-fn | `S0_ELIM|B2d AND sh_boil_cap_ftt_v27` | fn=21 |
| combo-fn | `S3_RESID|B2c AND sh_notional` | fn=19 |
| combo-fn | `S0_ELIM|B2d AND sh_immat` | fn=15 |
| combo-fn | `S3_RESID|B2c AND sh_immat` | fn=14 |
| combo-fn | `S3_RESID|B2d AND sh_boil_cap_ftt_v27` | fn=12 |
| combo-fn | `S3_RESID|B2c AND cp_inst_pack0` | fn=12 |
| combo-fn | `S3_RESID|B2c AND cp_ch_comm_hedge` | fn=12 |
| combo-fn | `S0_ELIM|B2d AND sh_notional` | fn=12 |
| combo-fn | `S3_RESID|B2c AND sh_po_pack0` | fn=10 |

#### eq — class totals (delta's corpus): n=4377, fp=198 (ex_fp=32), fn=190, s0 P/R 0.6514/0.6607

| kind | combo | recorded |
|---|---|---|
| seat | `S0_ELIM|B2d|p_abs_rc` | n=3338, tp=0, fp=0, ex_fp=0, fn=116 |
| seat | `S3_RESID|B2c|v28_eq_demote_warr_post2012` | n=194, tp=96, fp=59, ex_fp=12, fn=9 |
| seat | `S3_RESID|B2c|branch_B2c` | n=234, tp=83, fp=56, ex_fp=8, fn=7 |
| seat | `S3_RESID|B2d|branch_B2d` | n=227, tp=21, fp=18, ex_fp=0, fn=32 |
| seat | `S1_LOCK|B2c|eq_v22_liab_or_trs_lock` | n=139, tp=115, fp=24, ex_fp=5, fn=0 |
| seat | `S3_RESID|B2c|v28_eq_demote_eq_corp_notional_lock` | n=72, tp=11, fp=14, ex_fp=1, fn=8 |
| seat | `S3_RESID|B2c|v27_wj_eq_beacon_guard` | n=46, tp=25, fp=15, ex_fp=4, fn=2 |
| seat | `S3_RESID|B2d|v28_eq_s0_rescue` | n=46, tp=2, fp=2, ex_fp=0, fn=7 |
| seat | `S3_RESID|B2d|v28_eq_demote_rc_neg_refuse` | n=13, tp=1, fp=3, ex_fp=1, fn=5 |
| single-fp | `sh_spec_pack0` | fp_share=0.7097, fp=22, tp=9 |
| single-fp | `eq_conv_note_hedge_v26` | fp_share=0.6, fp=9, tp=6 |
| single-fp | `eq_fn_emb_deriv_conv_v28` | fp_share=0.5667, fp=17, tp=13 |
| single-fp | `sh_negd_pack0` | fp_share=0.5, fp=14, tp=14 |
| single-fp | `eq_fp_asr_apic_v28` | fp_share=0.5, fp=9, tp=9 |
| single-fp | `sh_prerev` | fp_share=0.4828, fp=14, tp=15 |
| single-fp | `sh_nu1_no_hedge_v27` | fp_share=0.4688, fp=15, tp=17 |
| single-fp | `sh_pnl_nonqual_v28` | fp_share=0.45, fp=18, tp=22 |
| single-fp | `eq_fp_warr_expired_v28` | fp_share=0.4494, fp=40, tp=49 |
| single-fp | `sh_tbl_loc_bs_v27` | fp_share=0.4333, fp=13, tp=17 |
| combo-fp | `B2c AND sh_spec_pack0` | fp_share=0.6897, fp=20, tp=9 |
| combo-fp | `B2d AND eq_embed_conv` | fp_share=0.6667, fp=10, tp=5 |
| combo-fp | `B2d AND eq_conv_emb_feat_v28` | fp_share=0.6, fp=9, tp=6 |
| combo-fp | `B2d AND sh_dr_cov_warr_conv_v27` | fp_share=0.5833, fp=14, tp=10 |
| combo-fp | `eq_fv_deriv_liab_v28 AND eq_fp_warr_expired_v28` | fp_share=0.56, fp=14, tp=11 |
| combo-fp | `eq_fp_warr_expired_v28 AND eq_linked_v23` | fp_share=0.55, fp=11, tp=9 |
| combo-fp | `B2d AND eq_fn_chg_fv_deriv_v28` | fp_share=0.5455, fp=12, tp=10 |
| combo-fp | `B2d AND eq_warr_deriv_v22` | fp_share=0.5116, fp=22, tp=21 |
| combo-fp | `B2d AND eq_near15_warrant_fair_v26` | fp_share=0.5, fp=10, tp=10 |
| combo-fp | `eq_fp_warr_expired_v28 AND eq_fn_chg_fv_deriv_v28` | fp_share=0.4737, fp=9, tp=10 |
| combo-fp | `eq_warr_liab_v22 AND sh_po_pack0` | fp_share=0.4571, fp=16, tp=19 |
| combo-fp | `eq_warr_liab AND sh_po_pack0` | fp_share=0.4571, fp=16, tp=19 |
| combo-fn | `S0_ELIM|B2d AND sh_boil_cap_ftt_v27` | fn=95 |
| combo-fn | `S0_ELIM|B2d AND sh_immat` | fn=56 |
| combo-fn | `S0_ELIM|B2d AND sh_notional` | fn=46 |
| combo-fn | `S3_RESID|B2d AND sh_boil_cap_ftt_v27` | fn=41 |
| combo-fn | `S0_ELIM|B2d AND sh_po_pack0` | fn=28 |
| combo-fn | `S3_RESID|B2c AND sh_boil_cap_ftt_v27` | fn=23 |
| combo-fn | `S3_RESID|B2d AND sh_immat` | fn=22 |
| combo-fn | `S0_ELIM|B2d AND sh_act_entered_swap_v28` | fn=21 |
| combo-fn | `S3_RESID|B2d AND sh_bs_pack0` | fn=20 |
| combo-fn | `S3_RESID|B2c AND sh_immat` | fn=20 |

#### cr — class totals (delta's corpus): n=4376, fp=34 (ex_fp=4), fn=35, s0 P/R 0.8211/0.8168

| kind | combo | recorded |
|---|---|---|
| seat | `S1_LOCK|B2c|cr_t1_beacon_lock` | n=137, tp=110, fp=15, ex_fp=3, fn=6 |
| seat | `S0_ELIM|B2d|p_abs_rc` | n=4054, tp=0, fp=0, ex_fp=0, fn=16 |
| seat | `S3_RESID|B2c|v28_cr_demote_t2` | n=44, tp=7, fp=5, ex_fp=0, fn=3 |
| seat | `S3_RESID|B2c|v28_cr_guard_t1_tbl_dodd` | n=12, tp=1, fp=1, ex_fp=0, fn=3 |
| combo-fp | `sh_bs_pack0 AND sh_bank_fdic` | fp_share=0.3214, fp=9, tp=19 |
| combo-fp | `sh_bs_pack0 AND sh_asu17_pack0` | fp_share=0.2857, fp=8, tp=20 |
| combo-fn | `S0_ELIM|B2d AND sh_boil_cap_ftt_v27` | fn=16 |
| combo-fn | `S0_ELIM|B2d AND sh_notional` | fn=10 |
| combo-fn | `S0_ELIM|B2d AND sh_immat` | fn=9 |
| combo-fn | `S3_RESID|B2c AND sh_boil_cap_ftt_v27` | fn=8 |
| combo-fn | `S0_ELIM|B2d AND sh_bs_pack0` | fn=8 |
| combo-fn | `S3_RESID|B2c AND sh_immat` | fn=6 |
| combo-fn | `S0_ELIM|B2d AND sh_po_pack0` | fn=6 |
| combo-fn | `S0_ELIM|B2d AND sh_hypo_ir` | fn=6 |
| combo-fn | `S3_RESID|B2c AND sh_notional` | fn=5 |
| combo-fn | `S3_RESID|B2c AND sh_bs_pack0` | fn=5 |
## Checklist lines (for lane 13, extraction form)

- V29-1 | adopted (leg) | `v29_ir_s1_demote`, `gc_ir_no_swaps_outst_{m,t}_v29` leg — demote ir S1_LOCK rows co-firing a no-swaps-outstanding chain to S3_RESID | local form price: n=1,202 decided 1,193, INACTIVE 91.9% / EXITED 39 / ACTIVE 58 (misfire mode: swap-specific absence over caps/IRLC/embedded ACTIVE legs, 4.9%) | basis: register heads 7,030 decided keys (catch-up 1526); form census, leaf price lands with leg 1 | intent: non-use attestation | era: all | src: feature_matrix.py v2.9 block; this fragment
- V29-2 | rejected (leg) | `v29_ir_s1_demote`, `ir_clos_swap_exp_v26` extension to all ir locks (v2.8's `v28_ir_guard_t1` t1-only demote stands untouched) | local form price: n=722 decided 720, usage-bearing 79.9% (ACTIVE 498 / EXITED 77 / INACTIVE 145 — prior-year closures under R-B5) | basis: register heads, catch-up 1526 | intent: state transition | era: all | src: feature_matrix.py v2.9 block; this fragment
- V29-3 | rejected (leg) | `v29_ir_s1_demote`, B1b branch-wide leg — no impurity condition in code | local price: combined-form ir population n=25, usage-bearing 60.0% (ACTIVE 13 / EXITED 2 / INACTIVE 10); delta's own B1b row tp=29 / fp=10 of n=49 | basis: register heads, catch-up 1526; local n thin, named on the line | intent: usage realization | era: all | src: feature_matrix.py lines 413–419, 622–627; this fragment
- V29-4 | hold-by-gap | `v29_cp_s1_demote`, `cp_k9_band_lock` leg | gap: k_rc is a count over the delta's leaf set; no local per-filing delta-leaf vectors, the lock's population has no local specimens | delta's record: seat n=17, tp=13, fp=4 | basis: — | intent: usage realization | era: all | src: feature_matrix.py v2.9 block; v29_s1_trigger_combo_forensics.json
- V29-5 | hold-by-gap | `v29_cp_s1_demote`, `cp_4to8_csa_nopo_lock` leg | gap: the lock's population (ISDA book ∧ anchor ∧ no physical offtake) is locally empty — local ISDA census n=20 is absence-prose-dominated and every affirmative-ISDA specimen carries physical-supply documentation (1396633_2014; 89089_1993; 723603_1995) | delta's record: seat n=35, tp=29, fp=6 | basis: register heads, catch-up 1526 | intent: usage realization | era: all | src: feature_matrix.py v2.9 block; this fragment
- V29-6 | rejected (leg) | `v29_cp_s1_demote`, `cp_t2_beacon_lock` ∧ `cp_fp_utility_power_mktg_v28` leg | local price: utility/power-marketing form n=44, ACTIVE 61.4% / INACTIVE 38.6% (INACTIVE = R-B13 attribution forms) | reconciliation: v2.8's demotion of the same lock conditioned on `sh_tbl_loc_bs_v27` (F-28-8) prices a different subpopulation and stands as the delta's record; it does not carry this leg | basis: register heads, catch-up 1526 | intent: usage realization | era: all | src: feature_matrix.py v2.9 block; this fragment
- V29-7 | rejected | `v29_cp_s0_rescue`, both legs (crude/natgas grammar chains on any cp S0_ELIM row; `cp_4to8_mod09_era_po_unmet` seat) | local price: crude/natgas swap forms n=159 decided 158, usage 94.3%; the 10 INACTIVE specimens read in full — attribution-away ×3, prior-year ×4, consolidated-book attribution ×1, express no-transaction ×1, absence prose ×1; zero eliminated-true-usage specimens | delta's record: the elim seat carried fn=4 of n=16 on its corpus | basis: register heads, catch-up 1526 | intent: usage realization | era: all (seat leg: fas161+) | src: feature_matrix.py v2.9 block; this fragment
- V29-8 | folded into A2 population | s1 trigger-combo forensics entire — 155 combos (42 seat rows, 27 single-fp, 36 combo-fp, 50 combo-fn) with recorded numbers and per-kind local tests; class totals ir fp=198/fn=197, fx 179/151, cp 106/104, eq 198/190, cr 34/35 on the delta's N=4,378 corpus | the A2 first pass consumes them after the stale-price re-test queue's returns; two cross-references carried (the `ir_clos_swap_exp_v26` single-fp head vs leg B's form price; the `sh_boil_cap_ftt_v27` FN heads vs the beacon family's boilerplate price) | basis: delta's corpus, quoted as its record | intent: guard-fence | era: all | src: v29_s1_trigger_combo_forensics.json; this fragment + companion JSON `a2_population`
