# v3.0 Candidate Intake — Lane 14, Item 1 S0/S1 Re-audit

**Findings first.** The v3.0 delta (`fiesta_delta_v30/`, audit `DELTA_AUDIT_v2_9_to_v3_0.md`) contributes **27 new `_v30` leaves** and **7 asserted S0/S1-side decisions** to the Item 1 re-audit. Everything below enters as a **claim to re-price on the full register**; nothing is adopted from the delta. Headline exposures:

- **D1 `v30_s1_closure_nb_demote` is ADOPTED in v3.0 on the contested 91.9% figure** — the same no-swaps-outstanding census this seat filed as prose only (c4b06ca4, un-auditable) and whose trigger use this seat's grammar-chain pricing **rejected** (2486e272). Cross-reference X1.
- **The 7 shared closure/exited leaves price against standing EXITED-detector convictions** at this seat (X2): `sh_lc_no_longer_prob` rejected as an EXITED detector at pooled P(EXITED) .022.
- **The EQ ASC 815-40 split in D6 is the R-B2 freestanding exception itself** (X3): liability-classified warrants in, APIC equity-classified warrants out.
- **`v30_soft_*` names no leaves anywhere in the delta** — its leaf set is unrecoverable from the bundle as delivered (D3).

## Census — 27 leaves

| Audit §3 group | Leaves | Σ est. hits (10-yr) |
|---|---|---|
| EQ / ASC 815-40 | 13 | 11,504 |
| IR / FX / CP | 7 | 3,566 |
| Shared Closure / Exited | 7 | 3,970 |
| **Total** | **27** | **19,040** |

- Register-carried form (all 27): `slice_id` S2_BRANCH, `era_scope` all, `year_lock_scope` static, `partition_granularity` decade. Roles: positive 18, closing_exited 7, boil_burden 2.
- **Grouping divergence, named:** the audit groups 13 leaves as "EQ / ASC 815-40", but 8 of those 13 carry register `risk_class` **shared** (`v30_eq_warr_der_fv_v30`, `v30_eq_warr_bs_mod_v30`, `v30_eq_warr_lvl3_fv_v30`, `v30_eq_warr_apic_v30`, `v30p2_eq_warrs_liabs_v30`, `v30p2_eq_warrs_deriv_v30`, `v30p2_eq_trs_v30`, `v30p2_eq_swp_defcomp_v30`). Register risk classes across the 27: shared 15, eq 5, ir 4, cp 2, fx 1. Both censuses are recorded per leaf in the companion JSON; the register field is the delta's own carried form.
- **Counts check:** audit §3 hit counts equal register `est_hits_10yr` for all 27 leaves, verified leaf-for-leaf, zero mismatches.
- **Query hygiene:** zero quoted-operand-inside-NEAR violations. None of the 27 expressions contains a double-quote character at all; every NEAR operand is a bare token.

## Asserted decisions (claims, with bases as the audit states them)

**D1 — `v30_s1_closure_nb_demote` — ADOPTED** (audit §2.3). Basis as stated: "Adopted `v30_s1_closure_nb_demote` (including `no-swaps-outstanding`, 91.9% `INACTIVE`)". The 91.9% INACTIVE figure is the only leaf-level figure the decision carries; **no population or basis for it is stated in the audit or in any research file in the delta** (it recurs only in `feature_matrix.py`'s comment, "91.9% INACT"). The audit's global certification basis is Clean Gold-Only N = 4,378 filings (21,882 decided class-rows, 0 Campbell oracle rows). Coded form (`feature_matrix.py`, precondition S1_LOCK → S3_RESID, hard_state None):
- Leg A (ir): any of `gc_ir_no_swaps_outst_m_v29`, `gc_ir_no_swaps_outst_t_v29`, `v30p2_ex_no_swp_out_v30`.
- Leg B (ir/fx/cp): any of `v30_ex_no_deriv_out_v30`, `v30p2_ex_no_fwd_out_v30`, and not `sh_dedes_rc`.
- Leg C (eq): `v30_ex_no_warr_out_v30` present, and none of `eq_trs_v22`, `eq_trs_v25`, `v30p2_eq_trs_v30`.

**D2 — `v30_cp_s1_demote` — ADOPTED** (audit §2.3, named adopted in the same sentence as D1; the audit states no legs and no figures). Coded form (`feature_matrix.py`): rc = cp and S1_LOCK, and (rule_reason ∈ {`cp_k9_band_lock`, `cp_4to8_csa_nopo_lock`} or (rule_reason = `cp_t2_beacon_lock` and `cp_fp_utility_power_mktg_v28` fired)) → S3_RESID, hard_state None. No new `_v30` leaf is a leg. Delta-internal corroboration (not the audit basis): `v30_root_cause_miss_diagnosis.json` CP section lists `S3_RESID|v30_cp_s1_demote` among FP top reasons with count 11.

**D3 — `v30_soft_*` — ROLLED BACK** (audit §2.3). Basis as stated: "Empirically ablated `v30_soft_*` demotion of `0.70–0.85` precision locks and **rolled it back** after it regressed FX (`-0.0318`), EQ (`-0.0536`), and IR (`-0.0142`) by stripping `S1_LOCK` from `Smat`." **Leaves named: none** — the identifier appears nowhere else in the delta (no code, no research file); the covered lock set is not recoverable from the bundle. Only the band (0.70–0.85), the mechanism, and the three regression figures are stated.

**D4 — expiry / B1b extensions — REJECTED** (audit §2.3: "and rejected expiry/`B1b` extensions"). No legs or figures stated.

**D5 — `v29_cp_s0_rescue` — DROPPED** (audit §2.2: "Dropped `v29_cp_s0_rescue` (94.3% false-live rate) and S3/causation body detectors"). See X4.

**D6 — `v30_eq_asc815_s0_rescue` — IMPLEMENTED** (audit §2.4). Basis as stated: implemented with bare `asr` (`eq_inst_asr`) "using live-verified ASC 815-40 liability-warrant leaves (`v30p2_eq_warrs_liabs_v30`, `v30_eq_warr_der_fv_v30`, `v30p2_eq_trs_v30`, `v30p2_eq_conv_deriv_v30`) while excluding APIC equity-classified warrants (`v30_eq_warr_apic_v30`) per primary SEC disclosures" (three SEC filings cited in the audit). Coded form (`feature_matrix.py`): rc = eq and S0_ELIM; inclusion any of {`v30p2_eq_warrs_liabs_v30`, `v30_eq_warr_der_fv_v30`, `v30p2_eq_trs_v30`, `v30p2_eq_conv_deriv_v30`, `gc3_eq_stk_idx_fut_v29`, `eq_inst_asr`}; exclusion none of {`v30_eq_warr_apic_v30`, `eq_warr_equity_excl_v25`}; effect → S3_RESID, hard_state None — a rescue out of S0_ELIM into the residual side, **not** a hard ACTIVE_YE lock. The coded form adds `gc3_eq_stk_idx_fut_v29` (inclusion) and `eq_warr_equity_excl_v25` (exclusion) beyond the audit's named lists. Note: `v30p2_eq_warr_liab_v30` (singular, 1,268 hits) is **not** among the rescue's legs as coded, despite sitting in the EQ group.

**D7 — state-semantics retentions — RETAINED** (audit §2.2, extracted for completeness): "retained `DEDESIGNATED` as `ACTIVE_YE` and AOCI-only residue as `historical_only` per FASB ASU 2017-12 (Topic 815)". State-semantics claims, not leaf decisions.

## Cross-references (named on the face, not resolved)

- **X1 — D1 rests on the contested figure.** D1 leg A fires on the v29 grammar-chain pair `gc_ir_no_swaps_outst_t_v29` (`no NEAR(3) swaps NEAR(2) outstanding`, 53 est. hits) and `gc_ir_no_swaps_outst_m_v29` (`no NEAR(5) swaps NEAR(4) outstanding`, 70), plus the new width variant `v30p2_ex_no_swp_out_v30` (`no NEAR(4) swaps NEAR(4) outstanding`, 68). The no-swaps-outstanding form is the same leaf family as v29 leg A in this seat's fragment **c4b06ca4** (`pricing/v29-guard-fixes-20261204.md`), whose deciding census was filed as prose only (n=1,202, INACTIVE .919) and is un-auditable as filed. Grammar-chain pricing **2486e272** (`pricing/v29-grammar-chain-scoring-20261204.md`) **rejected** the pair as the `v29_ir_s1_demote` trigger — hit-set prices ir P(nonuse) .600/.640 against the census's INACTIVE .919 — holding the pair only as EXITED-enriched strata. V3.0's adopted D1 carries the same 91.9%. The re-audit re-prices the form on the full register.
- **X2 — closure/exited family vs EXITED-detector convictions.** The 7 `closing_exited` leaves price against this seat's standing convictions: `sh_lc_no_longer_prob` **REJECTED** as EXITED detector (pooled P(EXITED) .022) and `sh_dr_7a_no_enter` **REJECT** as lock-guard, both fragment **7b86a012** (`pricing/v27-scoring-shard-a-gap-closure-20261204.md`).
- **X3 — EQ ASC 815-40 vs R-B2.** The warrant-liability-vs-APIC split in D6 is exactly the distinction this seat's **R-B2 freestanding exception** turns on: freestanding liability-classified own-share warrants ground eq; equity-classified (APIC) warrants do not. The 13 EQ-group leaves price against this seat's R-B2 freestanding-exception read evidence.
- **X4 — D5 converges with this seat's rejection.** D5 drops `v29_cp_s0_rescue` on a 94.3% false-live rate; c4b06ca4 rejected the same rescue on both legs (94.3% of decided firings on live books). Same figure, two seats.

## Fire specification

Counts + hits for each of the 27 leaves on the **standing 50-cell grid** (10-K + 10-Q × fiscal years 2001–2025): **27 leaves × 50 cells = 1,350 cells**. Expectation per leaf is the register `est_hits_10yr` (= audit §3 count), **total 19,040 hits**; note `est_hits_10yr` is a 10-year expectation as carried by the delta while the grid spans 25 years. The delta's own harvest ran on decade partitions (`partition_granularity` decade, `year_lock_scope` static, all 27) and does not substitute for the standing-grid fire.

## The 27 leaves (expressions verbatim from `query_register.json`)

### EQ / ASC 815-40 (audit §3) — 13 leaves, 11,504 hits

| Leaf | Reg. class | Role | Hits | Query (verbatim) |
|---|---|---|---|---|
| `v30_eq_warr_der_fv_v30` | shared | positive | 1,082 | `warrants NEAR(4) derivative NEAR(4) fair NEAR(2) value` |
| `v30_eq_warr_bs_mod_v30` | shared | positive | 2,141 | `warrants NEAR(6) black NEAR(2) scholes` |
| `v30_eq_warr_lvl3_fv_v30` | shared | positive | 511 | `warrants NEAR(6) level NEAR(2) 3 NEAR(4) fair` |
| `v30_eq_conv_bif_der_v30` | eq | positive | 73 | `conversion NEAR(2) option NEAR(5) bifurcated NEAR(5) derivative` |
| `v30_eq_warr_apic_v30` | shared | boil_burden | 2,046 | `warrants NEAR(3) additional NEAR(3) paid NEAR(3) capital` |
| `v30p2_eq_warr_liab_v30` | eq | positive | 1,268 | `warrant NEAR(2) liability` |
| `v30p2_eq_warrs_liabs_v30` | shared | positive | 1,291 | `warrants NEAR(4) liabilities` |
| `v30p2_eq_warr_mark_v30` | eq | positive | 77 | `warrant NEAR(4) mark` |
| `v30p2_eq_warrs_deriv_v30` | shared | positive | 1,438 | `warrants NEAR(4) derivative` |
| `v30p2_eq_conv_deriv_v30` | eq | positive | 715 | `conversion NEAR(3) derivative` |
| `v30p2_eq_trs_v30` | shared | positive | 55 | `total NEAR(2) return NEAR(2) swap` |
| `v30p2_eq_swp_defcomp_v30` | shared | positive | 121 | `swap NEAR(5) deferred NEAR(2) compensation` |
| `v30p2_eq_fwd_eq_v30` | eq | boil_burden | 686 | `forward NEAR(4) equity` |

Per-leaf asserted dispositions (only where the delta states one): D6 names `v30p2_eq_warrs_liabs_v30`, `v30_eq_warr_der_fv_v30`, `v30p2_eq_trs_v30`, `v30p2_eq_conv_deriv_v30` as its liability-warrant leaves and `v30_eq_warr_apic_v30` as its exclusion; `v30p2_eq_trs_v30` additionally guards D1 leg C. All other EQ-group leaves carry no per-leaf disposition in the audit beyond register role.

### IR / FX / CP (audit §3) — 7 leaves, 3,566 hits

| Leaf | Reg. class | Role | Hits | Query (verbatim) |
|---|---|---|---|---|
| `v30_ir_cap_swp_v30` | ir | positive | 274 | `cap NEAR(3) agreements NEAR(4) swap` |
| `v30_ir_cap_col_swp_v30` | ir | positive | 82 | `cap NEAR(3) collar NEAR(4) swap` |
| `v30_ir_fwd_ir_swp_v30` | ir | positive | 591 | `forward NEAR(3) interest NEAR(2) rate NEAR(2) swap` |
| `v30_ir_fix_by_swp_v30` | ir | positive | 2,132 | `fixed NEAR(4) interest NEAR(2) rate NEAR(2) swap` |
| `v30_fx_curr_opts_v30` | fx | positive | 352 | `foreign NEAR(2) currency NEAR(2) options` |
| `v30p2_cp_gold_v30` | cp | positive | 85 | `gold NEAR(4) forward` |
| `v30p2_cp_corn_v30` | cp | positive | 50 | `corn NEAR(4) futures` |

No per-leaf disposition is asserted for any of these seven beyond register role positive.

### Shared Closure / Exited (audit §3) — 7 leaves, 3,970 hits

| Leaf | Reg. class | Role | Hits | Query (verbatim) |
|---|---|---|---|---|
| `v30_ex_no_deriv_out_v30` | shared | closing_exited | 279 | `no NEAR(4) derivative NEAR(2) contracts NEAR(3) outstanding` |
| `v30_ex_no_warr_out_v30` | shared | closing_exited | 2,923 | `no NEAR(3) warrants NEAR(3) outstanding` |
| `v30p2_ex_no_swp_out_v30` | shared | closing_exited | 68 | `no NEAR(4) swaps NEAR(4) outstanding` |
| `v30p2_ex_swp_term2_v30` | shared | closing_exited | 143 | `swaps NEAR(2) terminated` |
| `v30p2_ex_no_fwd_out_v30` | shared | closing_exited | 250 | `no NEAR(3) forward NEAR(4) outstanding` |
| `v30p2_ex_der_sett_v30` | shared | closing_exited | 220 | `derivative NEAR(3) settled` |
| `v30p2_ex_hdg_term_v30` | shared | closing_exited | 87 | `hedges NEAR(3) terminated` |

D1 legs among these: `v30p2_ex_no_swp_out_v30` (leg A), `v30_ex_no_deriv_out_v30` and `v30p2_ex_no_fwd_out_v30` (leg B), `v30_ex_no_warr_out_v30` (leg C). The remaining three (`v30p2_ex_swp_term2_v30`, `v30p2_ex_der_sett_v30`, `v30p2_ex_hdg_term_v30`) are legs of no S0/S1 decision the audit asserts; they carry register role closing_exited only.

## Sources

- Audit: `~/workspace/fiesta_delta_v30/extracted/production/DELTA_AUDIT_v2_9_to_v3_0.md` (sha256 970e93b0…)
- Query register: `~/workspace/fiesta_delta_v30/extracted/production/query_register.json` (sha256 bb3f79af…; 514 entries, 27 `_v30`)
- Coded decision forms: `~/workspace/fiesta_delta_v30/extracted/production/feature_matrix.py` (sha256 3e64af82…)
- Companion machine form: `pricing/v30-candidate-intake-20261204.json`
