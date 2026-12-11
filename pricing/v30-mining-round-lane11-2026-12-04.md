# v3.0 delta-mining round — conviction + census legs (lane 11, 2026-12-04)

The 422 vocab leaves the v3.0 supplement censused as novel to
the register of record, run through the old2 plausibility
control over the existing 390 full-run documents (no
regeneration, no EFTS). Instrument: `pricing/old2_control.py`
(chained-NEAR extension of supplement part 2). Driver:
`pricing/old2-control-docs/run_v30_mining.py`. Raw output:
`pricing/old2-control-docs/v30-mining-round.json`. Arms as in
the supplements: A pure 60 + A policy 60 (the no-position
control), B 120, M 60, C 40, P 50 (10 per instrument category
IR/FX/CP/EQ/GEN). Adoption pricing is lane 14's and is not
attempted here; fire-shaped legs are HELD (below).

**Standing discipline:** every chained-NEAR result below is a
chain evaluated as written and carries the **LINK REALIZATION**
standing on its face — a conviction or clearance of the chain
as a link realization, not of its operand set under any weaker
composition.

## Findings

1. **16 of the 422 are convicted — every one on the policy
   variant of arm A, none on pure.** No leaf of the 422 fires
   on arm A pure at all (0/60 for every leaf); the policy
   variant's per-category policy prose enumerates instrument
   types with no position behind them, and the convicted set
   is the enumeration-shaped leaves that fire on exactly that
   prose. The convictions are therefore policy-frame existence
   material, in the same shape as the demotion list's
   convictions in the main control run. Split: 13 of the 16
   fire predominantly with instrument leg; two are prose-only
   exceptions (`fx_lock_netinv` 4 prose-only / 0 instrument,
   `sh_lc_no_longer_prob_v27` 2/0) and one is mixed
   (`ir_inst_broad_pack0` 1/1). Spot-check verified by hand:
   a-policy-67 carries "swaption" in a policy enumeration
   sentence and `ir_inst_tail_pack0` fires on it with
   instrument leg.
2. **All 422 port; 0 are unevaluated.** Under the extended
   grammar the novel set has no non-porting remainder (part 1
   left 16 of 27 unported under the pre-extension grammar).
   Chained-NEAR is the largest single form: 162 of 422 (38%).
   Of those 162 chains, 2 are convicted and 1 is near-noclass;
   159 are silent on arm A — clearances of chains as written,
   LINK REALIZATION standing attached.
3. **The near set is small and fx-heavy: 6 own-class near +
   7 near-noclass.** Criterion, stated once and applied
   uniformly: near = silent on arm A and firing on ≥1 arm-P
   document of the leaf's own class (ir→IR, fx→FX, cp→CP,
   eq→EQ — the part-1 differential sense). Classes with no
   own-class P arm (cr — no CR positive arm exists; shared —
   no single class) cannot meet that clause; leaves of those
   classes silent on A but firing on ≥1 P document of any
   category are reported separately as **near-noclass** (7,
   all shared), never merged into the near count. The
   strongest P response of the round is a near leaf:
   `eq_linked_v23` fires on 6/10 EQ positive documents while
   silent on all 120 arm-A documents.
4. **cp and cr contribute nothing to either list.** All 68 cp
   leaves and all 29 cr leaves are silent-other — the novel
   cp/cr material is neither convicted nor P-responsive in
   the control's terms. Arm C (non-financial) is fired on by
   0 of the 422; arm B fires 94 leaves, M 19, P 20 — context
   arms behaving as the control expects.
5. **The s10–s18 research files carry exactly one
   expression-bearing source: s17.** Its `v30_leaf_audit`
   names the same 27 `_v30` leaves the dissection already
   staffed — all 27 are inside the 422 with byte-identical
   queries, so the fold-in adds **0 new expressions**; the 27
   ride this run as a flagged subset (their part-1/part-2
   verdicts stand: 0 convicted there, consistent with this
   run, where all 27 are silent-other). The other six files
   are aggregates-only and unrecoverable as candidate
   sources, named per file below. No s11 or s12 file exists
   in the extraction.

## Census — the 422 by class × form × outcome

Form by stated precedence over the parsed AST: chained-NEAR
if a NEARCHAIN node is present; else AND/OR composite if an
AND/OR node is present; else single-NEAR; else term
(single-token phrase); else phrase. (No term-form leaves
occur in the 422.)

| class | form | convicted | near | near-noclass | silent-other | total |
|---|---|---|---|---|---|---|
| cp | chained-NEAR | 0 | 0 | 0 | 17 | 17 |
| cp | single-NEAR | 0 | 0 | 0 | 28 | 28 |
| cp | AND/OR composite | 0 | 0 | 0 | 22 | 22 |
| cp | phrase | 0 | 0 | 0 | 1 | 1 |
| cr | chained-NEAR | 0 | 0 | 0 | 4 | 4 |
| cr | single-NEAR | 0 | 0 | 0 | 3 | 3 |
| cr | AND/OR composite | 0 | 0 | 0 | 21 | 21 |
| cr | phrase | 0 | 0 | 0 | 1 | 1 |
| eq | chained-NEAR | 0 | 0 | 0 | 10 | 10 |
| eq | single-NEAR | 0 | 0 | 0 | 7 | 7 |
| eq | AND/OR composite | 3 | 1 | 0 | 21 | 25 |
| eq | phrase | 0 | 0 | 0 | 2 | 2 |
| fx | chained-NEAR | 0 | 0 | 0 | 41 | 41 |
| fx | single-NEAR | 1 | 3 | 0 | 5 | 9 |
| fx | AND/OR composite | 3 | 2 | 0 | 13 | 18 |
| fx | phrase | 1 | 0 | 0 | 1 | 2 |
| ir | chained-NEAR | 1 | 0 | 0 | 40 | 41 |
| ir | single-NEAR | 0 | 0 | 0 | 10 | 10 |
| ir | AND/OR composite | 5 | 0 | 0 | 29 | 34 |
| ir | phrase | 0 | 0 | 0 | 3 | 3 |
| shared | chained-NEAR | 1 | 0 | 1 | 47 | 49 |
| shared | single-NEAR | 0 | 0 | 2 | 12 | 14 |
| shared | AND/OR composite | 1 | 0 | 4 | 52 | 57 |
| shared | phrase | 0 | 0 | 0 | 3 | 3 |
| **all** | **all** | **16** | **6** | **7** | **393** | **422** |

By form overall: chained-NEAR 162, AND/OR composite 177,
single-NEAR 71, phrase 12, term 0. By class: ir 88, fx 70,
cp 68, eq 44, cr 29, shared 123.

## Convicted — the 16 (existence leaves in the control's terms)

Arm A rates are pure / policy of 60 each; split is
(prose-only / with-instrument-leg) on arm A combined.
B/M/C/P fired counts for context.

| leaf | class | form | query | A pure | A policy | split | B | M | C | P |
|---|---|---|---|---|---|---|---|---|---|---|
| `ir_inst_tail_pack0` | ir | composite | "interest rate cap" OR … OR "forward rate agreement" (7-way pack) | 0 | 10 | 0/10 | 45 | 14 | 0 | 5 |
| `ir_ac_tail_pack0` | ir | composite | "interest rate floor" OR "basis swap" OR … (5-way pack) | 0 | 4 | 0/4 | 22 | 9 | 0 | 1 |
| `fx_inst_zcollar` | fx | single-NEAR | currency NEAR(5) collar | 0 | 4 | 0/4 | 9 | 1 | 0 | 0 |
| `fx_lock_netinv` | fx | composite | "net investment hedge" AND "currency" | 0 | 4 | 4/0 | 7 | 0 | 0 | 0 |
| `eq_act_eq_collar_v28` | eq | composite | "equity collar" OR "equity forward" … (4-way) | 0 | 2 | 0/2 | 8 | 4 | 0 | 2 |
| `eq_collar_v25` | eq | composite | "equity collar" OR "equity collar arrangement" … | 0 | 2 | 0/2 | 5 | 1 | 0 | 2 |
| `eq_swap_deriv_v27` | eq | composite | "equity swap" OR "equity contracts" OR "equity derivatives" … | 0 | 2 | 0/2 | 14 | 1 | 0 | 1 |
| `fx_inst_tail_pack0` | fx | composite | "foreign exchange forward" OR "cross-currency swap" OR "foreign currency option" | 0 | 2 | 0/2 | 12 | 3 | 0 | 0 |
| `ir_inst_broad_pack0` | ir | composite | "interest rate derivative" OR "interest rate contract" OR "interest rate hedge" | 0 | 2 | 1/1 | 11 | 4 | 0 | 0 |
| `sh_lc_no_longer_prob_v27` | shared | composite | "no longer probable" AND "hedge" | 0 | 2 | 2/0 | 5 | 0 | 0 | 0 |
| `fx_fwd_agree_v25` | fx | composite | "foreign exchange forward agreements" OR … (3-way) | 0 | 1 | 0/1 | 0 | 0 | 0 | 0 |
| `fx_inst_fwd` | fx | phrase | "foreign currency forward" | 0 | 1 | 0/1 | 3 | 0 | 0 | 0 |
| `ir_dr_fv_hedge_swap_v27` | ir | **chained-NEAR — LINK REALIZATION** | fair NEAR(2) value NEAR(12) swap | 0 | 1 | 0/1 | 4 | 0 | 0 | 0 |
| `ir_fn_swaption_v28` | ir | composite | "interest rate swaption" OR "payer swaptions" … | 0 | 1 | 0/1 | 6 | 2 | 0 | 0 |
| `ir_swaption_v25` | ir | composite | "interest rate swaptions" OR "receiver swaptions" … | 0 | 1 | 0/1 | 6 | 2 | 0 | 0 |
| `sh_dr_hedg_contr_fair_v27` | shared | **chained-NEAR — LINK REALIZATION** | hedging NEAR(3) contracts NEAR(12) fair | 0 | 1 | 0/1 | 0 | 0 | 0 | 0 |

The two chained-NEAR convictions rest on chains as written —
wide second hops (NEAR(12)) over value/fair-value vocabulary —
and are convictions of the link realizations only, LINK
REALIZATION standing attached.

## Near set — the 13 (discriminator candidates)

Silent on all 120 arm-A documents. Own-class P fired / 10
unless marked near-noclass (any-category P, of 50).

| leaf | class | form | query | own-P | B | M |
|---|---|---|---|---|---|---|
| `eq_linked_v23` | eq | composite | "equity-linked" AND "derivative" | EQ 6 | 39 | 8 |
| `fx_ylock_loose1` | fx | composite | "foreign operations" AND "foreign currency" | FX 3 | 27 | 0 |
| `fx_curr_not` | fx | single-NEAR | currency NEAR(6) notional | FX 2 | 35 | 0 |
| `fx_curr_not_near20_v27` | fx | single-NEAR | currency NEAR(20) notional | FX 2 | 62 | 0 |
| `fx_near15_curr_notional_v26` | fx | single-NEAR | currency NEAR(15) notional | FX 2 | 56 | 0 |
| `fx_inst_broad_pack0` | fx | composite | "foreign currency derivative" OR "foreign exchange contract" … | FX 1 | 1 | 0 |
| `sh_hedge_desig_trio_v28` | shared | composite | "designated as cash flow hedges" OR … (3-way) | any 6 — near-noclass | 58 | 0 |
| `sh_boil_trans133_v27` | shared | composite | "transition adjustment" OR "adoption of SFAS 133" … | any 4 — near-noclass | 2 | 6 |
| `sh_dr_deriv_inst_not_v27` | shared | **chained-NEAR — LINK REALIZATION** | derivative NEAR(3) instruments NEAR(12) notional | any 3 — near-noclass | 22 | 0 |
| `sh_agg_notional_v27` | shared | single-NEAR | aggregate NEAR(8) notional | any 2 — near-noclass | 55 | 0 |
| `gc_sh_rem_notional_m_v29` | shared | single-NEAR | remaining NEAR(4) notional | any 1 — near-noclass | 24 | 0 |
| `sh_boil_cap_ftt_v27` | shared | composite | "from time to time" AND "derivative" | any 1 — near-noclass | 50 | 14 |
| `sh_era_asu2017_12_v27` | shared | composite | "ASU 2017-12" OR "Targeted Improvements to Accounting for Hedging" | any 1 — near-noclass | 1 | 1 |

## LEG 3 — the s10–s18 research files, inventoried

Directory `extracted/research/` holds seven s-numbered
files; no s11 or s12 file exists in the extraction. (Two
adjacent non-s files, `v30_root_cause_miss_diagnosis.json`
and `v30_effort_gate_state.json`, carry no query expressions
either — grep for `NEAR(` returns 0 in both — and are outside
the commissioned set in any case.)

| file | expressions? | disposition |
|---|---|---|
| `v30_s10_a6_vs_perclass.json` | none — per-class model metrics (J/P/R, McNemar) only | unrecoverable as a candidate source: aggregates only, no leaf ids, no queries |
| `v30_s13_live_panel_audit.json` | none — panel state counts per class + reproducibility hash | unrecoverable: aggregates only |
| `v30_s14_full_certification_suite.json` | none — per-class certification metrics, era breakdowns, CIs | unrecoverable: aggregates only |
| `v30_s15_root_cause_fixes_ablation.json` | none — ablation rows keyed by variant name (`v30_base`, …) with metric deltas; the names are model variants, not leaf candidates, and carry no expressions | unrecoverable: variant names without queries |
| `v30_s16_synced_knowns_oos_audit.json` | none — per-class OOS metrics over synced-knowns rows | unrecoverable: aggregates only |
| `v30_s17_parity_and_leaf_audit.json` | **yes — `v30_leaf_audit`: 27 leaves with leaf_id, risk_class, query** | folded in: all 27 already inside the 422 (ids and queries byte-identical to the supplement census), so 0 new expressions; flagged per leaf in the raw output as `in_s17_leaf_audit` |
| `v30_s18_temporal_holdout_cert.json` | none — per-class temporal-holdout metrics | unrecoverable: aggregates only |

No expression was invented for any file: where a file names
nothing with a query, it is recorded unrecoverable with its
reason, and the mining round prices nothing from it.

## Candidate legs — assembled from the convicted + near sets

In the delta form: legs named, composition stated, control
basis marked on each. Convicted legs are existence /
population-class material — the control's verdict on them is
complete and they are **not** adoption candidates; they enter
the register as population/context material and as named
exclusions from any usage cascade. Near legs are
discriminator candidates; every near leg is fire-shaped (its
adoption price needs EFTS hit counts lane 14 prices from) and
is **HELD pending the venue saturation return**, per the
commission.

### Convicted legs (population-class; control-complete)

- **L-C1 — ir instrument-enumeration pack leg.**
  `ir_inst_tail_pack0`, `ir_ac_tail_pack0`,
  `ir_inst_broad_pack0`. OR-packs of bare instrument names;
  fire on the policy variant's instrument enumerations
  (policy 10 / 4 / 2, all with instrument leg but one mixed
  firing). Existence material for ir.
- **L-C2 — ir swaption phrase leg.** `ir_fn_swaption_v28`,
  `ir_swaption_v25`. Near-duplicate swaption phrase packs,
  policy 1 each. Existence material; the pair is one
  construction in two catalog entries.
- **L-C3 — fx forward-enumeration leg.** `fx_inst_fwd`,
  `fx_inst_tail_pack0`, `fx_fwd_agree_v25`. Forward-agreement
  phrases firing on policy prose (policy 1 / 2 / 1).
  Existence material for fx.
- **L-C4 — fx collar / net-investment leg.**
  `fx_inst_zcollar` (single-NEAR, policy 4, instrument leg),
  `fx_lock_netinv` (AND composite, policy 4, **prose-only** —
  one of the round's two prose-only convictions: the
  conjunction's operands carry no instrument term, so the
  split records the firing as prose-frame).
- **L-C5 — eq collar/swap enumeration leg.**
  `eq_act_eq_collar_v28`, `eq_collar_v25`,
  `eq_swap_deriv_v27` (policy 2 each, instrument leg).
  Existence material for eq.
- **L-C6 — value-proximity chain leg (LINK REALIZATION).**
  `ir_dr_fv_hedge_swap_v27`, `sh_dr_hedg_contr_fair_v27`.
  Chained-NEAR with a wide second hop (NEAR(12)) over
  fair-value vocabulary; convicted as link realizations
  only, LINK REALIZATION standing attached. Population-class
  material in chain form.
- **L-C7 — dedesignation-probability leg.**
  `sh_lc_no_longer_prob_v27` ("no longer probable" AND
  "hedge"; policy 2, prose-only). Existence material in the
  dedesignation frame.

### Near legs (discriminator candidates — HELD)

- **L-N1 — fx currency-notional width family.**
  `fx_curr_not` (NEAR(6)), `fx_near15_curr_notional_v26`
  (NEAR(15)), `fx_curr_not_near20_v27` (NEAR(20)). One
  operand pair at three widths, each silent on arm A and
  firing on 2/10 FX positive documents — the part-1
  discriminator shape at three widths; the width that prices
  is lane 14's question, on EFTS hits. **HELD.**
- **L-N2 — fx broad instrument pack.** `fx_inst_broad_pack0`.
  Silent on A, P-responsive (FX 1/10), near-silent on B
  (1/120) — the round's tightest discriminator candidate.
  Its ir sibling `ir_inst_broad_pack0` is **convicted**
  (L-C1): the same construction carries opposite control
  verdicts by class, which is itself the finding the leg
  records. **HELD.**
- **L-N3 — fx year-lock loose pair.** `fx_ylock_loose1`
  ("foreign operations" AND "foreign currency"; FX 3/10).
  **HELD.**
- **L-N4 — eq equity-linked leg.** `eq_linked_v23`
  ("equity-linked" AND "derivative"; EQ 6/10, the round's
  strongest positive-arm response, against 0/120 on arm A).
  **HELD.**
- **L-N5 — shared notional-proximity leg (near-noclass).**
  `sh_agg_notional_v27` (NEAR(8)), `gc_sh_rem_notional_m_v29`
  (NEAR(4)). Silent on A; P-responsive only in the
  any-category sense (no shared-class P arm exists), so the
  leg carries the near-noclass caveat into lane 14's queue.
  **HELD.**
- **L-N6 — shared boilerplate / designation leg
  (near-noclass).** `sh_boil_cap_ftt_v27`,
  `sh_boil_trans133_v27`, `sh_era_asu2017_12_v27`,
  `sh_hedge_desig_trio_v28`, with the chain member
  `sh_dr_deriv_inst_not_v27` (chained-NEAR — LINK
  REALIZATION standing). Era/designation/boilerplate forms
  that generated no-position prose does not satisfy but
  positive prose does; any-category P basis, near-noclass
  caveat attached. **HELD.**

## Checklist lines (for the coordinator's return)

- v3.0 mining round, conviction leg — 422 novel vocab leaves
  over the 390-doc control: **16 convicted** (all on arm A
  policy, 0 on pure), **6 near + 7 near-noclass**, 393
  silent-other, **0 unevaluated**. Source: this account +
  `v30-mining-round.json`.
- Convictions are enumeration-shaped: OR-packs and phrases of
  bare instrument names firing on policy-variant instrument
  enumerations — population-class material (legs L-C1..L-C7),
  not adoption candidates.
- Chained-NEAR: 162 of the 422; 2 convicted, 1 near-noclass,
  159 silent on arm A — all chain verdicts carry the LINK
  REALIZATION standing.
- Near legs L-N1..L-N6 are discriminator candidates and are
  **HELD** pending the venue saturation return; adoption
  pricing is lane 14's, on EFTS hit prices, in its queue's
  order.
- s10–s18: s17's 27-leaf audit folds in with 0 new
  expressions (subset of the 422, verdicts consistent);
  s10/s13/s14/s15/s16/s18 are aggregates-only and
  unrecoverable as candidate sources; no s11/s12 file
  exists.
- cp (68) and cr (29) novel sets: entirely silent-other —
  no convicted, no near, in the control's terms.

## Files

- This account: `pricing/v30-mining-round-lane11-2026-12-04.md`
- Raw per-leaf output (rates per arm and variant, three-way
  split on arm A, per-category P counts, form and
  contains-flags, s17 flag): `pricing/old2-control-docs/v30-mining-round.json`
- Driver: `pricing/old2-control-docs/run_v30_mining.py`
- Inputs: `pricing/old2-control-docs/v30-supplement.json`
  (check1 adds — the 422 of record), `full.jsonl` + `texts/`;
  `~/workspace/fiesta_delta_v30/extracted/production/query_register.json`
  (classes); `~/workspace/fiesta_delta_v30/extracted/research/v30_s*.json`
  (LEG 3 inventory).
