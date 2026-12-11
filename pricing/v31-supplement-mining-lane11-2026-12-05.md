# v3.1 delta dissection — lane 11 supplement + mining round (2026-12-05)

Part 1 (supplement): the v3.1 leaf vocab
(`fiesta_delta_v31/x/production/artifacts/v3.1/leaf_vocab.json`)
censused against the register of record
(`harvest/query-register.csv`, 609 standing leaves), both
directions, in the v3.0 supplement's form; the v3.0→v3.1 audit's
assertions verified or refuted on the files. Part 2 (mining
round): the 32 novel `_v31` leaves run through the old2
plausibility control over the existing full-run documents
(390 docs, no regeneration, no EFTS), in the v3.0 round's form,
with two research fold-in sets priced alongside. Instrument:
`pricing/old2_control.py` (chained-NEAR extension of supplement
part 2). Driver: `pricing/old2-control-docs/run_v31_supplement_mining.py`.
Raw output: `pricing/old2-control-docs/v31-supplement-mining.json`.

**Standing discipline:** every chained-NEAR result below is a
chain evaluated as written and carries the **LINK REALIZATION**
standing on its face — a conviction or clearance of the chain
as a link realization, not of its operand set under any weaker
composition. (One leaf of the 32 is a chain; it is silent.)

## Findings

1. **The claimed 546 is the query register's size, not the
   vocab's — the vocab file holds 649 ids.** Verified on the
   files: `query_register.json` (v3.1) has exactly 546 entries
   = the v3.0 register's 514 + exactly the 32 `_v31` leaves
   (register delta: +32, 0 removed, 0 queries changed), so the
   audit's "514 v3.0 + 32" arithmetic is exact — as register
   arithmetic. `leaf_vocab.json` holds **649** ids (649
   unique), and the delta's own s10 record agrees
   (`leaf_vocab_count: 649`). The "514 v3.0" vs the v3.0
   supplement's "454" discrepancy is the same artifact
   confusion one level down: 514 was v3.0's *query register*
   size; 454 was v3.0's *leaf_vocab* size. The v3.1 vocab's
   composition: 525 register-backed ids + 12 vocab-only
   non-fixture ids (11 pack/union + `ir_inst_ratelock`) +
   **112 `fix__*` fixture ids**. Vocab delta v3.0→v3.1: +195,
   0 dropped = 32 `_v31` + 112 `fix__` + 51 register-carried
   ids (in the v3.0 register, absent from the v3.0 vocab, now
   admitted to the vocab).
2. **The `gen_*` quarantine is real, prefix-shaped, and has a
   fixture-shaped hole the audit does not name.** What the
   vocab and code actually do: the 7 `gen_*` leaves are
   *defined* in `build_leaves.py` (LeafSpecs, roles
   `gen_ctx`/`evid`/`manner`) and *live* in
   `query_register.json` (all 7), and the leaf simulator still
   detects them on text — but they are absent from
   `leaf_vocab.json` (0 of 649; all 7 sit in the 21
   register-ids-not-in-vocab), stripped again at inference
   load (`infer_panel.py:111`, a `startswith("gen_")` filter),
   and excluded from the GBDT training feature vocabulary
   (`train_era_models.py:826`, the same prefix filter). The
   quarantine is prefix-based exclusion from vocab, training
   features, and inference — not a flag or a scoring rule on
   the leaves. The `max_abs_diff = 0.000000` is the s10
   live-panel reproduction's record
   (`gen_quarantine_max_abs_diff: 0.0`,
   `gen_quarantine_state_diffs: 0`,
   `gen_vocab_violations: 0` in
   `research/v31_s10_live_panel_repro.json`, whose panel
   SHA-256 equals the audit's stated panel SHA): the panel
   regenerated under the quarantine reproduces the shipped
   panel with zero numeric and zero state difference. **The
   hole:** 21 `gen.*` register-of-record leaves re-enter the
   vocab as cached fixture leaves under `fix__fix_gen.*`
   names (12 of them standing leaves) — the prefix filters do
   not catch `fix__` ids, `feature_matrix.py` attaches `fix__*`
   leaves to filing leaf sets from the EFTS cache, and the
   training code adds fixture leaves to training rows and
   explicitly keeps them in per-class GBDT feature scopes
   (`train_era_models.py:780, 913–919`). The quarantine holds
   for the `gen_*` id namespace; `gen.*` content is present
   and feature-eligible under the fixture namespace.
3. **Census vs the 609 standing: 582 drops, 497 adds, 29
   vocab leaves matching 27 distinct register leaves.** The
   match count rose from v3.0's 20 distinct leaves to 27: the
   51 register-carried vocab admissions contribute 6 new
   renames (`cp_mat_corn_fut`, `cp_mat_cotton_fut`,
   `cp_mat_wheat_fut`, and — notable — `sh_deriv_bs_a` /
   `sh_deriv_bs_l` / `sh_not_desig`, whose queries are the
   register's `gen.deriv_assets`, `gen.deriv_liabilities`,
   `gen.not_designated_hedging_instr`: three `gen.*` queries
   survive in the live vocab under `sh_` ids), and 2 of the
   32 `_v31` leaves are themselves renames of standing leaves
   (`v31_sb_eq_asr_ex_v31` = `eq.gq_asr`;
   `v31_sb_eq_capped_call_v31` = `eq.gq_capped_call`), so
   only 30 of the 32 are novel expressions. `gen.*` drops
   fall 102 → 99 on those three renames. In the fixture
   stratum, all 112 `fix__` ids embed a register-of-record
   leaf id (98 standing, 9 withdrawn, 3 composition-only,
   2 struck), and all 98 standing namesakes are among the
   582 drops — the fixture namespace is the only form in
   which those 98 leaves appear in the v3.1 vocab.
4. **Mining round — 3 of the 32 are convicted, all P&L/OCI
   surface, all on the policy variant of arm A only**
   (`v31_pnl_hedge_ineff_v31` policy 6/60 prose-only;
   `v31_pnl_oci_deriv_v31` policy 1/60 instrument leg;
   `v31_pnl_unreal_deriv_v31` policy 1/60 instrument leg).
   1 near (`v31_mod_may_near_fwd_v31`, fx), 2 near-noclass
   (both modal), 26 silent-other, **0 unevaluated**. The
   shard-B and termination surfaces are silent entire.
5. **The modal seven are NOT convicted — the conviction the
   commission priced for lives in the modal expressions the
   delta did not ship.** All 7 `v31_mod_*` leaves are silent
   on arm A in both variants (0/60 pure, 0/60 policy),
   including `v31_mod_policy_near_hedge_v31` — hand-verified:
   across all 60 policy documents the minimum token gap
   between "policy" and the bare token "hedge" is 13, so its
   NEAR(5) cannot fire on this prose. Three of the seven are
   P-responsive instead (1 near, 2 near-noclass):
   discriminator-shaped, not existence-shaped. But the
   fold-in sets convict the looser modal forms: s3's rejected
   `v31_mod_may_enter_deriv_v31` ("may enter into" AND
   "derivative"; pure 2, policy 4, all instrument leg) and
   s2's bare probe `"may enter into"` (pure 5, policy 6,
   prose-only) fire on no-position prose in both variants —
   while the shipped `"could enter into" AND "derivative"`
   is silent everywhere: a may/could asymmetry in the
   generated prose. The shipped modal family avoids the
   conviction by its narrower forms, not because modal
   framing is safe in the control's terms.
6. **Research inventory: s3 and s2 are expression-bearing;
   s6/s7/s8/s11 are aggregates-only; s10 is a verification
   record.** s3's `passed` list is exactly the 32 (queries
   byte-identical to the register's); its `rejected` list
   carries 20 further candidates *with queries* — folded in
   as the named s3-rejected set (1 convicted, 2 near-noclass,
   17 silent-other). s2's `surface_triage` carries 125 probe
   rows = 52 distinct expressions; 21 duplicate the 32 or the
   s3-rejected set, 31 fold in new (4 convicted, 8
   near-noclass, 19 silent-other). s2's `s0_s1_audit` section
   is seat aggregates without queries. No expression was
   invented for any file.

## Part 1 — census detail

Method as in the v3.0 supplement: vocab queries from the
delta's own `query_register.json` (546 entries) plus
`build_leaves.py` LeafSpec queries for vocab ids the register
does not carry (`ir_inst_ratelock`); 11 vocab ids carry no
single query expression and are excluded from query matching
(the pack/union ids: `cp_inst`, `ir_pos_tail2_pack0`,
`sh_asu17_pack0`, `sh_bs_pack0`, `sh_comb_pack0`,
`sh_econ_pack0`, `sh_isda_pack0`, `sh_negd_pack0`,
`sh_po_pack0`, `sh_spec_pack0`, `sh_zero_pack0`). The 112
`fix__` ids are censused separately, by embedded leaf id
(finding 3). Query comparison canonicalizes both sides
through the control evaluator's parser, with normalized-string
fallback outside its grammar.

| measure | count |
|---|---|
| v3.1 vocab size (file) | **649** (claimed 546 — refuted as a vocab count) |
| v3.1 query register size | 546 = 514 (v3.0 register) + 32 `_v31`, delta exact |
| v3.0 vocab size (for reference) | 454 |
| vocab delta v3.0→v3.1 | +195, 0 dropped (32 `_v31` + 112 `fix__` + 51 register-carried) |
| ids with `gen_` prefix in vocab | **0** |
| `gen_*` ids in query register | 7 (all absent from the vocab) |
| `fix__` fixture ids in vocab | 112 (audit's fixture count verified) |
| vocab leaves with a single query expression | 526 |
| matched (query = a standing register leaf's query) | 29 leaves → 27 distinct register leaves |
| adds (query absent from the standing register) | 497 |
| adds that match a non-standing register row instead | 0 |
| drops (standing register leaves, no live-vocab query counterpart) | 582 of 609 |
| drops with a `fix__` fixture namesake in the vocab | 98 (all standing fixture namesakes) |

### Renames — same query, different id (29)

The 21 renames of the v3.0 supplement stand unchanged. The 8
new ones:

| v3.1 vocab id | register-of-record leaf_id |
|---|---|
| `cp_mat_corn_fut` | `cp.corn_near_futures` |
| `cp_mat_cotton_fut` | `cp.cotton_near_futures` |
| `cp_mat_wheat_fut` | `cp.wheat_near_futures` |
| `sh_deriv_bs_a` | `gen.deriv_assets` |
| `sh_deriv_bs_l` | `gen.deriv_liabilities` |
| `sh_not_desig` | `gen.not_designated_hedging_instr` |
| `v31_sb_eq_asr_ex_v31` | `eq.gq_asr` |
| `v31_sb_eq_capped_call_v31` | `eq.gq_capped_call` |

"Same id, changed query" remains vacuous (disjoint id
namespaces). The vocab now carries three internal duplicate
queries: "warrant liability" (`eq_warr_liab` /
`eq_warr_liab_v22`, as in v3.0), `corn NEAR(15) futures`
(`cp_mat_corn_fut` / `cp_near15_corn_fut_v26`), and
`electricity NEAR(15) swap` (`cp_mat_elec_sw` /
`cp_near15_elec_swap_v26`).

### Drops — summary (582 of 609 standing)

By class: ir 131, cp 120, gen 100, cr 94, eq 67, fx 54,
crypto 16. By track: precision 377, recall 205. By
family_source (largest): vocab-intake-1130 88, mined 67,
near-reexpression-lane14 57, spec7-near-draw-ir 36,
lane13-ask 33, owner-tail-search 32, lane15-eq-queue 31,
spec7-near-draw 30, spec7-specific 28, table-near-lane08 27.

### Drops — the `gen.*` class (99 of 102)

Three `gen.*` leaves leave the drop list via the `sh_`
renames above (`gen.deriv_assets`, `gen.deriv_liabilities`,
`gen.not_designated_hedging_instr`). The remaining 99 are the
v3.0 supplement's 102 minus those three, listed in full in
the raw output (`part1_census.census_vs_609_standing.
gen_drops_entire`). Separately, 21 `gen.*` leaves — 12 of
them standing — are present in the vocab as `fix__fix_gen.*`
fixture namesakes (finding 2): the class is absent as live
leaves, partially present as fixtures.

## Part 1 — audit assertions, verdicts on the files

| # | assertion (DELTA_AUDIT_v3_0_to_v3_1.md) | verdict | file evidence |
|---|---|---|---|
| 1 | Query register 546/546 = 514 v3.0 + 32 `_v31` | **verified** | `query_register.json` v3.0 = 514 entries, v3.1 = 546; set delta is exactly the 32 `_v31` ids, 0 removed, 0 queries changed |
| 2 | Leaf vocab of 546 (the count as posed for the vocab) | **refuted** | `leaf_vocab.json` = 649 ids; the delta's own s10 record states `leaf_vocab_count: 649`. 546 is the register's count |
| 3 | Wave 8 budget: 32 leaves = 14 P&L/OCI + 8 shard-B + 7 modal + 3 termination | **verified** | the audit's lists, s3's `passed` list, the register and the vocab agree id-for-id; s3 passed queries are byte-identical to the register's |
| 4 | 112 cached fixture leaves (`fix__*`) supplied into `feature_matrix.load_efts_store()` | **verified** | exactly 112 `fix__` ids in the vocab; `feature_matrix.py:236–256` attaches `fix__{leaf_id}` from `efts_cache.sqlite` for cache queries with `source_tag != 'prod'` |
| 5 | `gen_*` quarantine, `max_abs_diff = 0.000000`, 0 state diffs | **verified as recorded; mechanism verified in code; fixture exception named** | s10 record carries all three values and its panel SHA equals the audit's; mechanism = prefix exclusion at vocab construction (0/649), inference load (`infer_panel.py:111`) and GBDT feature vocab (`train_era_models.py:826`). The harness that computed the diff is not itself shipped. Exception: 21 `gen.*` fixture namesakes under `fix__` escape every prefix filter (finding 2) |
| 6 | 100% pure-NumPy inference, 0 sklearn imports at runtime | **verified** for the inference path | `sklearn` imports occur only inside training/serialization functions (`gbdt_numpy.py:267`, `train_era_models.py:878`); `infer_panel.py` and `feature_matrix.py` import none; s10 records `sklearn_ast_violations: 0` |
| 7 | `bad_ft = 0`, 0 Gate 2 / Gate 7 violations on the 546 | **unverifiable from the shipped files** | `validate_release.py` defines the gates but no v3.1 gate-output artifact is shipped; s3's rejected list shows gate2_or_gate7_fail applied to 9 candidates in triage — consistent with the gates running, not a verification of the register's clean face |
| 8 | Live panel 460,415 rows, SHA-256 `02383039…` | **unverifiable from the shipped files** | `panel_v3_1.csv` is not in the drop; s10 records the identical SHA |

## Part 1 — research inventory (s2/s3/s6/s7/s8/s10/s11)

| file | expressions? | disposition |
|---|---|---|
| `v31_s2_surface_triage.json` | **yes — `surface_triage` probes: 125 rows, 52 distinct queries** | folded in as the s2-probe set: 21 expressions duplicate the 32 or the s3-rejected set; **31 new expressions priced in Part 2**. Its `s0_s1_audit` section is per-seat aggregates (n/act/ex/inact) with no queries — unrecoverable as a candidate source |
| `v31_s3_multisurface_candidates.json` | **yes — `passed` (32) + `rejected` (20), all with queries** | `passed` = exactly the 32 `_v31` leaves (byte-identical to the register); `rejected` folded in as the named s3-rejected set and priced in Part 2 |
| `v31_s6_multisurface_and_s0_rescue.json` | none — per-class model-variant rows (name + J/P/R/FP/FN aggregates) | unrecoverable: variant names without queries |
| `v31_s7_n7610_opt.json` | none — per-class optimization aggregates | unrecoverable: aggregates only |
| `v31_s8_a6_pooled_vs_perclass_n7610.json` | none — per-class A6-vs-v3.1 aggregates | unrecoverable: aggregates only |
| `v31_s10_live_panel_repro.json` | none — the panel-reproduction verification record | not a candidate file; it is the record behind assertion 5 above |
| `v31_s11_nest30_certification_n7610.json` | none — per-class certification aggregates (matches the audit's §3 table) | unrecoverable: aggregates only |

## Part 2 — mining round over the 32 `_v31` leaves

Arms as in the v3.0 round: A pure 60 + A policy 60 (the
no-position control), B 120, M 60, C 40, P 50 (10 per
instrument category). Outcomes as before: convicted = fires
on arm A; near = silent on A, fires on ≥1 own-class P doc;
near-noclass = silent on A, no own-class P arm (shared),
fires on ≥1 P doc of any category; silent-other = none of
the above. All 32 port; 0 unevaluated. Arm C is fired on by
0 of the 32. Arm A rates are pure / policy of 60 each; split
is (prose-only / with-instrument-leg) on arm A combined.

| leaf | class | surface | form | query | A pure | A policy | split | B | M | C | P | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `v31_pnl_hedge_ineff_v31` | shared | pnl_oci | phrase | "hedge ineffectiveness" | 0 | **6** | 6/0 | 22 | 8 | 0 | 3 | **convicted** |
| `v31_pnl_oci_deriv_v31` | shared | pnl_oci | composite | "other comprehensive income" AND "derivative" | 0 | **1** | 0/1 | 77 | 1 | 0 | 6 | **convicted** |
| `v31_pnl_unreal_deriv_v31` | shared | pnl_oci | single-NEAR | unrealized NEAR(6) derivative | 0 | **1** | 0/1 | 1 | 0 | 0 | 0 | **convicted** |
| `v31_mod_may_near_fwd_v31` | fx | potential_modal | single-NEAR | may NEAR(4) forward | 0 | 0 | 0/0 | 23 | 24 | 0 | 2 (FX 1) | **near** |
| `v31_mod_may_near_hedge_v31` | shared | potential_modal | single-NEAR | may NEAR(4) hedge | 0 | 0 | 0/0 | 8 | 3 | 0 | 2 (any) | **near-noclass** |
| `v31_mod_future_near_deriv_v31` | shared | potential_modal | single-NEAR | future NEAR(5) derivative | 0 | 0 | 0/0 | 4 | 3 | 0 | 1 (any) | **near-noclass** |
| `v31_mod_could_enter_deriv_v31` | shared | potential_modal | composite | "could enter into" AND "derivative" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_mod_hypo_deriv_v31` | shared | potential_modal | single-NEAR | hypothetical NEAR(6) derivative | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_mod_may_near_swap_v31` | ir | potential_modal | single-NEAR | may NEAR(4) swap | 0 | 0 | 0/0 | 6 | 5 | 0 | 0 | silent-other |
| `v31_mod_policy_near_hedge_v31` | shared | potential_modal | single-NEAR | policy NEAR(5) hedge | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_deriv_gain_v31` | shared | pnl_oci | composite | "gain on derivative" OR "gains on derivative" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_deriv_loss_v31` | shared | pnl_oci | composite | "loss on derivative" OR "losses on derivative" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_fv_chg_deriv_v31` | shared | pnl_oci | composite | "change in fair value of derivative" OR … | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_gain_swap_v31` | ir | pnl_oci | single-NEAR | gain NEAR(5) swap | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_gain_warr_v31` | eq | pnl_oci | single-NEAR | gain NEAR(5) warrant | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_loss_fwd_v31` | fx | pnl_oci | single-NEAR | loss NEAR(5) forward | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_loss_swap_v31` | ir | pnl_oci | single-NEAR | loss NEAR(5) swap | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_loss_warr_v31` | eq | pnl_oci | single-NEAR | loss NEAR(5) warrant | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_mtm_deriv_v31` | shared | pnl_oci | composite | "mark-to-market" AND "derivative" | 0 | 0 | 0/0 | 15 | 0 | 0 | 0 | silent-other |
| `v31_pnl_real_deriv_v31` | shared | pnl_oci | single-NEAR | realized NEAR(6) derivative | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_pnl_recog_earn_deriv_v31` | shared | pnl_oci | **chained-NEAR — LINK REALIZATION** | recognized NEAR(5) earnings NEAR(8) derivative | 0 | 0 | 0/0 | 1 | 0 | 0 | 0 | silent-other |
| `v31_sb_cp_fuel_hedge_v31` | cp | shard_b_bs | composite | "fuel hedge" OR "fuel hedges" OR "fuel hedging" | 0 | 0 | 0/0 | 1 | 0 | 0 | 0 | silent-other |
| `v31_sb_eq_asr_ex_v31` | eq | shard_b_bs | phrase | "accelerated share repurchase" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_sb_eq_capped_call_v31` | eq | shard_b_bs | phrase | "capped call" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_sb_eq_warr_liab_ex_v31` | eq | shard_b_bs | composite | "warrant liability" OR "warrant liabilities" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_sb_fx_enters_curr_v31` | fx | shard_b_bs | phrase | "enters into foreign currency" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_sb_fx_fwd_contr_v31` | fx | shard_b_bs | composite | "foreign currency forward contracts" OR … | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_sb_ir_entered_swap_v31` | ir | shard_b_bs | composite | "entered into an interest rate swap" OR … | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_sb_ir_enters_swap_v31` | ir | shard_b_bs | phrase | "enters into interest rate" | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_tm_swap_exp_v31` | ir | termination | single-NEAR | swap NEAR(5) expired | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_tm_swap_term_v31` | ir | termination | single-NEAR | swap NEAR(5) terminated | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |
| `v31_tm_warr_exp_v31` | eq | termination | single-NEAR | warrant NEAR(5) expired | 0 | 0 | 0/0 | 0 | 0 | 0 | 0 | silent-other |

By surface: pnl_oci 14 → 3 convicted, 11 silent-other;
shard_b_bs 8 → 8 silent-other; potential_modal 7 → 1 near,
2 near-noclass, 4 silent-other; termination 3 → 3
silent-other. By class: shared 14 (3 convicted, 2
near-noclass), ir 7, fx 4 (1 near), eq 6, cp 1.

### The modal seven, with the policy arm in view

The commission's expectation was that hypothetical/modal
forms firing on policy prose are the known conviction shape.
**For the seven shipped modal leaves, that shape does not
occur: every one is silent on arm A pure AND arm A policy
(0/60 + 0/60).** Per leaf:

- `v31_mod_policy_near_hedge_v31` (policy NEAR(5) hedge) —
  silent on the policy arm by construction of the prose, not
  by near-miss: hand-check over all 60 policy documents
  finds the token "policy" in only 9, and its minimum gap
  to the bare token "hedge" is 13 tokens — the leaf's width
  cannot reach the collocation this generator writes
  ("hedging policy" forms put a different token in the slot).
  As shipped it is inert on generated prose of either
  variant; its class (shared, potential/negative role)
  stands unconvicted and also unproven as a discriminator
  (P 0/50).
- `v31_mod_could_enter_deriv_v31` ("could enter into" AND
  "derivative") — silent on every arm (0/390). The "could"
  variant of the enter-into frame does not occur in the
  generated prose at all.
- `v31_mod_may_near_swap_v31` (may NEAR(4) swap) — silent on
  A and P (B 6, M 5: fires only where positions are
  generator-stated or exposures present).
- `v31_mod_hypo_deriv_v31` (hypothetical NEAR(6)
  derivative) — silent on every arm; the bare probe
  `"hypothetical"` (s2 fold-in) is near-noclass (P 2), so
  the hypothetical *frame* is P-responsive while this
  leaf's NEAR conjunction is not.
- `v31_mod_may_near_fwd_v31` (fx, may NEAR(4) forward) —
  the family's one own-class near: silent on A, fires on
  1/10 FX positive documents (and 1 IR). Discriminator
  candidate.
- `v31_mod_may_near_hedge_v31` (shared, may NEAR(4) hedge)
  and `v31_mod_future_near_deriv_v31` (shared, future
  NEAR(5) derivative) — near-noclass (any-category P 2 and
  1): P-responsive, no own-class arm to price against.

What this means for their class: in the control's terms the
shipped modal leaves are **not existence leaves** — no
demotion attaches to any of the seven. The modal conviction
shape is real but sits one looseness step away, in the
expressions the delta triaged out (Part 2 fold-ins, legs
L-F1/L-F3): the bare `"may enter into"` frame and its
conjunction with "derivative" fire on no-position prose in
*both* variants. Any future modal leaf built on the
may-enter frame inherits that conviction; the shipped
family's narrower NEAR/phrase forms are what keep it out.

## Part 2 — fold-in sets, priced

### s3-rejected set (20 candidates the delta rejected, with queries)

1 convicted, 2 near-noclass, 17 silent-other, 0 unevaluated.

| leaf | rejection reason (s3) | query | A pure | A policy | split | outcome |
|---|---|---|---|---|---|---|
| `v31_mod_may_enter_deriv_v31` | live_efts_fail | "may enter into" AND "derivative" | **2** | **4** | 0/6 | **convicted** |
| `v31_mod_time_to_time_deriv_v31` | duplicate_canonical_query | "from time to time" AND "derivative" | 0 | 0 | 0/0 | near-noclass (P 1) |
| `v31_bs_lvl2_deriv_v31` | too_sparse_local(0) | "level 2" AND "derivative" | 0 | 0 | 0/0 | near-noclass (P 4) |
| remaining 17 | (per-leaf in raw output) | — | 0 | 0 | 0/0 | silent-other |

The convicted rejected candidate is the modal family's
missing member (finding 5): s3 rejected it on a live-EFTS
failure, and the control convicts it — both records agree
it does not belong in a usage cascade, for different
reasons. `v31_mod_time_to_time_deriv_v31`'s rejection as a
duplicate is corroborated in form: its query is the
register's boilerplate construction (cf. `sh_boil_cap_ftt_v27`
in the v3.0 round, itself near-noclass there).

### s2-probe set (31 new expressions folded in; 21 duplicates excluded)

4 convicted, 8 near-noclass, 19 silent-other, 0 unevaluated.
Probe ids are `s2probe_<probe>`; s2 assigns no risk class
(the classes listed are those the probe was run under).

| probe | query | probed under | A pure | A policy | split | outcome |
|---|---|---|---|---|---|---|
| `s2probe_mod_may_enter` | "may enter into" | cr, fx | **5** | **6** | 11/0 | **convicted** |
| `s2probe_mod_speculative_trad` | "trading or speculative" OR "speculative or trading" | eq, ir | **5** | **4** | 9/0 | **convicted** |
| `s2probe_mod_may_use_deriv` | may NEAR(5) derivative | cr, eq, ir | 0 | **1** | 0/1 | **convicted** |
| `s2probe_pnl_unrealized_deriv` | unrealized NEAR(8) derivative | cp, cr, eq, fx | 0 | **1** | 0/1 | **convicted** |
| `s2probe_bs_notional_amt` | "notional amount" OR "notional amounts" | cp, cr, fx, ir | 0 | 0 | 0/0 | near-noclass (P 3) |
| `s2probe_pnl_fv_change_deriv` | "change in fair value" AND derivative | cr, eq | 0 | 0 | 0/0 | near-noclass (P 3) |
| `s2probe_mod_hypothetical` | "hypothetical" | cp, fx, ir | 0 | 0 | 0/0 | near-noclass (P 2) |
| `s2probe_mod_may_near_fwd` | may NEAR(5) forward | cp, eq | 0 | 0 | 0/0 | near-noclass (P 2) |
| `s2probe_mod_may_near_hedge` | may NEAR(5) hedge | cr, eq, fx | 0 | 0 | 0/0 | near-noclass (P 2) |
| `s2probe_pnl_fv_change_warr` | "change in fair value" AND warrant | eq | 0 | 0 | 0/0 | near-noclass (P 1) |
| `s2probe_pnl_other_inc_deriv` | "other income" AND derivative | cp, fx, ir | 0 | 0 | 0/0 | near-noclass (P 1) |
| remaining 19 | — | — | 0 | 0 | 0/0 | silent-other |

Note the width pair: the probe `unrealized NEAR(8)
derivative` and the shipped leaf `unrealized NEAR(6)
derivative` are both convicted on the same single policy
document class of prose — the conviction is in the operand
pair, not the width.

## Candidate legs — assembled from the convicted + near sets

In the delta form: legs named, composition stated, control
basis marked on each. Convicted legs are existence /
population-class material — control-complete, **not**
adoption candidates; they enter as named exclusions from any
usage cascade. Near legs are discriminator candidates; every
near leg is fire-shaped (its adoption price needs EFTS hit
counts lane 14 prices from) and is **HELD pending the venue
saturation return**, per the standing commission form. No
adoption pricing is attempted here.

### Convicted legs (population-class; control-complete)

- **L-C1 — pnl/oci boilerplate leg (the 32).**
  `v31_pnl_hedge_ineff_v31` ("hedge ineffectiveness";
  policy 6, prose-only — the policy variant's boilerplate
  carries the term with no position behind it),
  `v31_pnl_oci_deriv_v31` ("other comprehensive income" AND
  "derivative"; policy 1, instrument leg),
  `v31_pnl_unreal_deriv_v31` (unrealized NEAR(6)
  derivative; policy 1, instrument leg). All three
  convictions are policy-only: the pnl_oci surface's
  accounting-frame vocabulary is present in generated
  policy prose, so these leaves cannot distinguish a
  position's P&L from a policy's description of one.
  Existence material for the shared class.
- **L-F1 — may-enter modal leg (fold-in).**
  `v31_mod_may_enter_deriv_v31` (s3-rejected; pure 2 /
  policy 4, instrument leg) and its bare frame
  `s2probe_mod_may_enter` ("may enter into"; pure 5 /
  policy 6, prose-only). The modal conviction the shipped
  family avoids: the may-enter frame occurs in generated
  no-position prose of both variants (11 arm-A documents
  carry the phrase; hand-verified). Existence material;
  any may-enter-based leaf inherits it.
- **L-F2 — speculative-phrase leg (fold-in).**
  `s2probe_mod_speculative_trad` ("trading or speculative"
  OR "speculative or trading"; pure 5 / policy 4,
  prose-only). Policy-frame vocabulary again — the
  speculative-purpose disclaimer is standard no-position
  prose. Existence material.
- **L-F3 — loose modal/pnl NEAR leg (fold-in).**
  `s2probe_mod_may_use_deriv` (may NEAR(5) derivative;
  policy 1, instrument leg), `s2probe_pnl_unrealized_deriv`
  (unrealized NEAR(8) derivative; policy 1, instrument
  leg — the width sibling of L-C1's convicted leaf).
  Existence material.

### Near legs (discriminator candidates — HELD)

- **L-N1 — modal may-forward leg (the 32).**
  `v31_mod_may_near_fwd_v31` (fx; silent on A, FX-positive
  1/10). The modal family's one own-class discriminator
  candidate. **HELD.**
- **L-N2 — modal shared pair (the 32, near-noclass).**
  `v31_mod_may_near_hedge_v31` (any-P 2),
  `v31_mod_future_near_deriv_v31` (any-P 1). Silent on A,
  P-responsive only in the any-category sense (shared class
  has no own-class P arm); the near-noclass caveat rides
  into lane 14's queue with the leg. **HELD.**
- **L-F4 — fold-in near-noclass set (HELD).**
  `v31_bs_lvl2_deriv_v31` (s3-rejected as too sparse
  locally; the fold-ins' strongest P response, 4/50),
  `v31_mod_time_to_time_deriv_v31` (s3-rejected as a
  duplicate; P 1), `s2probe_bs_notional_amt` (P 3),
  `s2probe_pnl_fv_change_deriv` (P 3),
  `s2probe_mod_hypothetical` (P 2),
  `s2probe_mod_may_near_fwd` (P 2),
  `s2probe_mod_may_near_hedge` (P 2),
  `s2probe_pnl_fv_change_warr` (P 1),
  `s2probe_pnl_other_inc_deriv` (P 1). All silent on arm A;
  all classless in their source files, so all carry the
  near-noclass caveat. **HELD.**

## Checklist lines (for the coordinator's return)

- v3.1 supplement — vocab claimed at 546, **649 on the
  file**: 546 is the query register's exact size (514 + 32,
  delta verified); the vocab = 525 register-backed + 12
  vocab-only + 112 `fix__`. Census vs the 609 standing:
  **497 adds, 582 drops, 29 renames onto 27 distinct
  register leaves**; `gen.*` drops 99 (3 survive as `sh_`
  renames); 98 standing drops carry `fix__` fixture
  namesakes.
- `gen_*` quarantine: **verified as recorded**
  (`max_abs_diff 0.0`, 0 state diffs, s10) and mechanized as
  prefix exclusion in vocab + `infer_panel.py:111` +
  `train_era_models.py:826` — with the named exception that
  21 `gen.*` leaves (12 standing) are present and
  feature-eligible as `fix__fix_gen.*` fixtures, which no
  prefix filter catches.
- v3.1 mining round — the 32: **3 convicted** (all pnl_oci,
  all policy-only), **1 near, 2 near-noclass, 26
  silent-other, 0 unevaluated**; the modal seven are
  **0 convicted** — the modal conviction shape sits in the
  fold-ins (L-F1/L-F3), not in the shipped family.
- Fold-ins priced: s3-rejected 20 (1 convicted, 2
  near-noclass, 17 silent-other); s2 probes 31 new (4
  convicted, 8 near-noclass, 19 silent-other). s6/s7/s8/s11
  aggregates-only, unrecoverable; s10 is the quarantine
  verification record.
- Near legs L-N1/L-N2 (the 32) and L-F4 (fold-ins) are
  discriminator candidates and are **HELD** pending the
  venue saturation return; adoption pricing is lane 14's.
- Two of the 32 are renames of standing register leaves
  (`eq.gq_asr`, `eq.gq_capped_call`) — novel as ids, not as
  expressions; both are silent-other in the control.

## Files

- This account: `pricing/v31-supplement-mining-lane11-2026-12-05.md`
- Raw output (census detail incl. full adds/drops/renames and
  the fixture map; per-leaf rates per arm and variant,
  three-way split on arm A, per-category P counts, form and
  contains-flags for all three priced sets):
  `pricing/old2-control-docs/v31-supplement-mining.json`
- Driver: `pricing/old2-control-docs/run_v31_supplement_mining.py`
- Inputs: `~/workspace/fiesta_delta_v31/x/production/artifacts/v3.1/leaf_vocab.json`,
  `~/workspace/fiesta_delta_v31/x/production/query_register.json`,
  `~/workspace/fiesta_delta_v31/x/production/build_leaves.py`,
  `~/workspace/fiesta_delta_v31/x/production/DELTA_AUDIT_v3_0_to_v3_1.md`,
  `~/workspace/fiesta_delta_v31/x/research/v31_s2_surface_triage.json`,
  `~/workspace/fiesta_delta_v31/x/research/v31_s3_multisurface_candidates.json`,
  `~/workspace/fiesta_delta_v31/x/research/v31_s10_live_panel_repro.json`;
  `harvest/query-register.csv`;
  `pricing/old2-control-docs/full.jsonl` + `texts/`.
