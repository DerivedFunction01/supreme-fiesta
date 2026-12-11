# v3.2 delta dissection — lane 11 supplement + mining round (2026-12-05)

Part 1 (supplement): the v3.2 leaf vocab
(`fiesta_delta_v32/x/production/artifacts/v3.2/leaf_vocab.json`)
censused against the register of record
(`harvest/query-register.csv`, 609 standing leaves), both
directions, in the v3.1 supplement's form; the v3.1→v3.2
audit's assertions verified or refuted on the files. Part 2:
the `gen_*` quarantine verification re-run on the v3.2 code,
including the re-check of the `fix__` exception convicted in
v3.1. Part 3: the research inventory. Part 4 (mining round):
the 19 Wave 9 EQ/CP anchored leaves first, then the other
novel leaves, run through the old2 plausibility control over
the existing full-run documents (390 docs, no regeneration,
no EFTS), in the v3.0 round's form. Instrument:
`pricing/old2_control.py` (chained-NEAR extension). Driver:
`pricing/old2-control-docs/run_v32_supplement_mining.py`.
Raw output: `pricing/old2-control-docs/v32-supplement-mining.json`.

Drop verification: `supreme_fiesta_production_v3_2_code_and_audit.zip`
(148,793 B, sha256
`367e9231c49915223a9026e61bed346c6515a9a67a573b0871dfed2bb02f090d`,
24 entries) and `v3.2_gbdt_models.npz` (8,499,046 B, sha256
`2f53d42147b87bb3a1ce493c6bfd9948ec8e82ac92cb0a8bb7c44a5690651306`)
— both sha256s verified on the files in this pass.

**History, in one paragraph:** this round's first attempt
was blocked at the drop — the landing under
`fiesta_delta_v32/` held Google Accounts sign-in HTML in
place of the payload, and the blocked account stood at this
file recording that no part could run. Lane 13 re-landed the
payload entire through the Google Drive connector (the
owner's connector-route ruling); the sign-in files are
removed, the zip and models above are on disk, and this
account supersedes the blocked one with all four parts run.

**Standing discipline:** every chained-NEAR result below is
a chain evaluated as written and carries the **LINK
REALIZATION** standing on its face — a conviction or
clearance of the chain as a link realization, not of its
operand set under any weaker composition. (174 of the 502
other-novel leaves are chains; none of the 19 Wave 9 leaves
is.)

## Findings

1. **The claimed 565 is the query register's size, again —
   the vocab file holds 786 ids.** `query_register.json`
   (v3.2) has exactly 565 entries = the v3.1 register's 546
   + exactly the 19 `_v32` leaves (register delta: +19,
   0 removed, 0 queries changed), so the audit's arithmetic
   is exact as register arithmetic. `leaf_vocab.json` holds
   **786** ids (786 unique) — and the audit's own header
   says so (`leaf_vocab.json = 786 leaves`) even while its
   title line claims "565 live leaves". The v3.2 vocab's
   composition: 549 register-backed ids + **225 `fix__*`
   fixture ids** + 12 vocab-only ids carrying no single
   query expression. Vocab delta v3.1→v3.2: +137, 0 dropped
   = 18 `_v32` + 113 `fix__` + 6 register-carried ids. One
   Wave 9 leaf, `v32_eq_asr_deriv_v32`, is in the register
   but **not** in the vocab — the live vocab ships 18 of
   the 19.
2. **Census vs the 609 standing: 581 drops, 519 adds, 30
   vocab leaves matching 28 distinct register leaves.** The
   match count rises by one distinct leaf over v3.1 (27 →
   28): two new renames (`cp_mat_cattle_fut`, and the Wave 9
   leaf `v32_eq_warr_near15_liab_v32`, whose query is
   byte-for-byte the standing leaf
   `t08.n1_eq_warrant_liability`'s — novel as an id, not as
   an expression), and one rename lost
   (`ir_inst_ratelock` → `ir.rate_lock`): the v3.2 drop
   ships **no `build_leaves.py`**, so that id's LeafSpec
   query — its only source in v3.1 — is unrecoverable from
   this drop, and the id joins the 12 no-query vocab ids.
   Four `gen.*` queries survive in the live vocab under
   non-`gen_` ids (`sh_deriv_bs_a`, `sh_deriv_bs_l`,
   `sh_not_desig`, `sh_notional`); `gen.*` drops stand at
   99, as in v3.1.
3. **The `gen_*` quarantine verifies as recorded, and the
   `fix__` exception convicted in v3.1 is STILL OPEN —
   doubled.** The s3b reproduction record carries
   `gen_quarantine_max_abs_diff: 0.0` and
   `leaf_vocab_count: 786`, and its panel SHA-256 equals
   the audit's stated panel SHA — the 0.000000 is the live
   panel regenerated under the quarantine reproducing the
   shipped panel, as in v3.1. The mechanism is again prefix
   exclusion: the 7 `gen_*` leaves are defined and detected
   by the leaf simulator inside `train_era_models.py`
   (the `leaves.add("gen_*")` sites), live in
   `query_register.json` (all 7), absent from the vocab
   (0 of 786), stripped at inference load
   (`infer_panel.py:111`) and filtered from the training
   leaf universe (`train_era_models.py:830`). **The hole,
   unchanged in form and larger:** the vocab now carries
   225 `fix__` ids (v3.1: 112), every one embedding a
   register-of-record leaf id (197 standing), and **42 of
   them are `gen.*` namesakes (22 standing)** — v3.1's 21
   (12 standing) doubled. The training code unions
   `fix__`-prefixed fixture leaves into every training
   row's leaf set (`train_era_models.py:784–785`), the
   `gen_` filter at :830 does not catch `fix__` ids, and
   the per-class GBDT feature scopes explicitly keep the
   `fix__` prefix (`train_era_models.py:917, 920, 923`).
   99 standing drops carry a `fix__` fixture namesake. The
   quarantine holds for the `gen_` id namespace; `gen.*`
   content is present and feature-eligible under the
   fixture namespace, at twice v3.1's scale.
4. **The sklearn claim verifies for the runtime path.**
   Exactly one sklearn import exists in the shipped
   production code: `train_era_models.py:882`, inside the
   GBDT training branch, next to the `production.gbdt_numpy`
   serialization import (`gbdt_numpy.py` itself is not
   shipped — the drop's production tree is two modules).
   `infer_panel.py`, the runtime module, imports no
   sklearn. The shipped models npz (197 arrays, numeric
   tree arrays keyed by integer feature indices, no
   leaf-name arrays) is consistent with pure-NumPy
   inference and carries no leaf-membership evidence of
   its own; leaf feature membership is decided in
   `train_era_models.py`'s training-leaf universe, where
   the `fix__` leaves stand (finding 3).
5. **Wave 9: none of the 19 is convicted, and none is
   near — all 19 are silent-other in the control's terms.**
   No Wave 9 leaf fires on arm A in either variant (0/60
   pure, 0/60 policy for all 19), so no existence-leaf
   conviction attaches to any of them — including the
   citation-anchored warrant leaves, the PPA scope-out
   phrase, and the two exact swap phrases. None fires on
   its own-class positive arm either (P = 0 for all 19):
   the control's generated positive documents carry
   single-instrument prose without citation anchors or
   NEAR(15) warrant collocations, so the P-silence is a
   property of the control corpus, recorded as such — the
   control's verdict is the arm-A one, and it is clean.
   Five leaves fire anywhere at all, all on context arms
   (B/M). The cross-read against our own forms of the same
   anchors: exactly one Wave 9 leaf has standing
   register-of-record leaves over its anchor pair —
   `v32_eq_warr_near15_liab_v32` (warrant NEAR(15)
   liability), and that leaf is itself an exact-query
   rename of the standing `t08.n1_eq_warrant_liability`
   (finding 2). For the citation anchors (815-40, EITF
   00-19, 815-15, ASC 718, ASC 820) the register of record
   carries no standing leaf over the warrant pair at all:
   the anchored forms are new constructions on both sides,
   and lane 14's pricing of our forms on real filings is
   the only priced read they will get — the control
   convicts none of them.
6. **The other-novel round reproduces the prior rounds'
   verdicts and adds three convictions.** 502 leaves (the
   519 census adds minus the 17 `_v32` adds; the 18th
   in-vocab Wave 9 leaf is a rename, priced in the Wave 9
   set): **22 convicted, 7 near, 11 near-noclass, 462
   silent-other, 0 unevaluated.** Of the 22 convicted, 19
   are re-convictions — all 16 of the v3.0 round's
   convicted set and all 3 of the v3.1 round's — with
   identical arm-A rates; the 3 new convictions are
   `fx_inst_broad2_pack0` (policy 6, instrument leg),
   `ir_inst_tail2_pack0` (policy 3, prose-only) and
   `sh_spec_trad2` (policy 1, instrument leg), all
   enumeration/frame-shaped, all policy-variant only. The
   near sets likewise reproduce (the v3.0 round's 6 near +
   7 near-noclass and the v3.1 round's modal near pair),
   plus two new near-noclass leaves (`sh_asu_contr_spec`,
   `sh_econ_hedge`). 452 of the 502 were already
   control-priced in the v3.0 or v3.1 rounds under the
   same ids; the 50 never priced before price 3 convicted
   / 2 near-noclass / 45 silent-other. Arm C is fired on
   by 0 of all 521 priced leaves.
7. **Research inventory: no expression-bearing research
   file exists in the v3.2 drop.** All twelve files under
   `x/research/` are metric aggregates, corpus summaries,
   or job records; the Wave 9 expressions live in the
   query register itself and are priced as the Wave 9 set.
   There is no fold-in set this round. One adjacent
   observation: the drop's plan file records a Phase 0
   step adding the four adopted `ev_*` entryverb leaves to
   the delta's register — the shipped v3.2 register
   contains **no `ev_*` entries**; that planned addition
   did not land in the shipped register.

## Part 1 — census detail

Method as in the v3.1 supplement, with one forced change:
the v3.2 drop ships no `build_leaves.py`, so vocab queries
come from the delta's `query_register.json` alone; the 12
vocab ids it does not carry (the 11 pack/union ids —
`cp_inst`, `ir_pos_tail2_pack0`, `sh_asu17_pack0`,
`sh_bs_pack0`, `sh_comb_pack0`, `sh_econ_pack0`,
`sh_isda_pack0`, `sh_negd_pack0`, `sh_po_pack0`,
`sh_spec_pack0`, `sh_zero_pack0` — plus `ir_inst_ratelock`)
carry no single query expression in this drop and are
excluded from query matching. The 225 `fix__` ids are
censused separately, by embedded leaf id. Query comparison
canonicalizes both sides through the control evaluator's
parser, with normalized-string fallback outside its grammar.

| measure | count |
|---|---|
| v3.2 vocab size (file) | **786** (claimed 565 — refuted as a vocab count) |
| v3.2 query register size | 565 = 546 (v3.1 register) + 19 `_v32`, delta exact |
| v3.1 vocab size (for reference) | 649 |
| vocab delta v3.1→v3.2 | +137, 0 dropped (18 `_v32` + 113 `fix__` + 6 register-carried) |
| ids with `gen_` prefix in vocab | **0** |
| `gen_*` ids in query register | 7 (all absent from the vocab) |
| `fix__` fixture ids in vocab | 225 |
| vocab leaves with a single query expression | 549 |
| matched (query = a standing register leaf's query) | 30 leaves → 28 distinct register leaves |
| adds (query absent from the standing register) | 519 |
| adds that match a non-standing register row instead | 0 |
| drops (standing register leaves, no live-vocab query counterpart) | 581 of 609 |
| drops with a `fix__` fixture namesake in the vocab | 99 |

The 6 register-carried vocab admissions:
`cp_mat_cattle_fut`, `cp_mat_silver_fwd`, `cp_mat_sugar_fut`,
`eq_act_warr_precl_v28`, `ir_ac_recfix`, `sh_zero_fv`. The
16 register ids absent from the vocab: the 7 `gen_*`, the
Wave 9 leaf `v32_eq_asr_deriv_v32`, and `cp_mat_coffee_fut`,
`cp_mat_diesel_sw`, `cp_mat_propane_sw`, `ir_nil_swaps`,
`sh_escalator`, `sh_spec_notrad`, `sh_var_margin`,
`sh_zero_outst_p`. The delta's own n8173 summary records
`prod_leaves: 539, fixture_leaves: 225` on the N=8,173 cache
basis: its fixture count matches the vocab's 225 exactly;
its prod count (539) is a cache-side count and does not
match the vocab's 549 register-backed ids — recorded as
stated, not reconciled.

### Renames — same query, different id (30)

The 29 renames of the v3.1 supplement stand, minus
`ir_inst_ratelock` (finding 2), plus two new:

| v3.2 vocab id | register-of-record leaf_id |
|---|---|
| `cp_mat_cattle_fut` | `cp.cattle_near_futures` |
| `v32_eq_warr_near15_liab_v32` | `t08.n1_eq_warrant_liability` |

"Same id, changed query" remains vacuous (disjoint id
namespaces; the register delta itself shows 0 changed
queries). The vocab's three internal duplicate queries are
unchanged from v3.1 ("warrant liability", `corn NEAR(15)
futures`, `electricity NEAR(15) swap`, each under two ids).

### Drops — summary (581 of 609 standing)

By class: ir 132, cp 119, gen 100, cr 94, eq 66, fx 54,
crypto 16. By track: precision 376, recall 205. By
family_source (largest): vocab-intake-1130 88, mined 67,
near-reexpression-lane14 57, spec7-near-draw-ir 36,
lane13-ask 33, owner-tail-search 32, lane15-eq-queue 31,
spec7-near-draw 30, spec7-specific 28, table-near-lane08 26.

### Drops — the `gen.*` class (99)

Four `gen.*` leaves leave the drop list via renames
(`gen.deriv_assets`, `gen.deriv_liabilities`,
`gen.not_designated_hedging_instr`, `gen.notional` — the
first three named in v3.1, the fourth carried in its raw
output). The remaining 99 are listed in full in the raw
output (`part1_census.census_vs_609_standing.
gen_drops_entire`). Separately, 42 `gen.*` leaves — 22 of
them standing — are present in the vocab as `fix__fix_gen.*`
fixture namesakes (Part 2): the class is absent as live
leaves, substantially present as fixtures.

## Part 1 — audit assertions, verdicts on the files

| # | assertion (DELTA_AUDIT_v3_1_to_v3_2.md) | verdict | file evidence |
|---|---|---|---|
| 1 | 565 live leaves | **verified as the register's count; refuted as a vocab count** | `query_register.json` = 565 entries; `leaf_vocab.json` = 786 ids, and the audit's own header states `leaf_vocab.json = 786 leaves` |
| 2 | Register delta: +19 `_v32` leaves → 565 | **verified** | register set delta v3.1→v3.2 is exactly the 19 `_v32` ids; 0 removed, 0 queries changed |
| 3 | Wave 9 = 13 EQ + 6 CP leaves, named | **verified** | the register's `_v32` id set equals the audit's enumeration id-for-id (19) |
| 4 | `gen_*` quarantine `max_abs_diff = 0.000000` | **verified as recorded; mechanism verified in code; fixture exception named (Part 2)** | s3b record carries `gen_quarantine_max_abs_diff: 0.0`, `leaf_vocab_count: 786`, and a panel SHA equal to the audit's; the record is thinner than v3.1's s10 (no state-diffs or violations fields), and `panel_v3_2.csv` is not shipped, so the diff cannot be recomputed from the drop |
| 5 | 0 `sklearn` runtime imports | **verified** for the shipped inference path | the only sklearn site in the drop's production code is `train_era_models.py:882`, inside the GBDT training branch; `infer_panel.py` imports none |
| 6 | `bad_ft = 0`, 0 Gate 2/7 violations | **unverifiable from the shipped files** | no gate-output artifact is shipped and `validate_release.py` is not in the drop (the production tree is two modules) |
| 7 | Live panel 581,875 rows, SHA-256 `bef7c0b9…` | **unverifiable from the shipped files** | `panel_v3_2.csv` is not in the drop; s3b records the identical SHA |
| 8 | Wave 9 harvest: 138,330 hits, `bad_ft = 0` on the harvest | **unverifiable from the shipped files** | the `store/efts/prod/` harvest store is not in the drop; s6 records only the ablation metrics over the leaves |

## Part 2 — `gen_*` quarantine verification on the v3.2 code

**(a) What the 0.000000 measures; reproduction.** The
figure is the s3b live-panel reproduction record's
`gen_quarantine_max_abs_diff` (`research/
v32_s3b_live_panel_repro.json`): the maximum absolute
difference between the shipped live panel and the panel
regenerated under the `gen_*` quarantine — zero, i.e. the
quarantine changes no panel value. It reproduces *as a
record*: the file is shipped, its `leaf_vocab_count` (786)
matches the vocab file, and its panel SHA-256
(`bef7c0b9c8ba6e28d7a236963ea46325cae476750dc74f46cfba433b8079a412`)
equals the audit's stated panel SHA. It does not reproduce
*as a computation* from the shipped files: `panel_v3_2.csv`
is not in the drop and the diffing harness is not shipped —
the same standing as v3.1's s10 record, with a thinner
record (v3.1's s10 also carried state diffs and vocab
violations; s3b carries neither field). The manifest's own
word for the generic column is
`gen_column_status: "scaffolded_pending_generic_class_md"`
(`artifacts/v3.2/manifest.json`) — the generic class is
scaffolded and pending, and the quarantine around it is the
prefix exclusion below.

**(b) sklearn.** One import site in the drop's production
code: `train_era_models.py:882` —
`from sklearn.ensemble import GradientBoostingClassifier,
RandomForestClassifier`, executed only inside the
`use_gbdt` training branch of the per-class training
routine, alongside the `production.gbdt_numpy`
serialization import. Classification: **training-only**.
`infer_panel.py` (419 lines, the runtime/inference module)
contains no sklearn string at all. No sklearn import sits
on an inference or runtime path in the shipped code.
Verdict on the claim "0 sklearn runtime imports":
**verified**. (Adjacent fact, stated for completeness:
`gbdt_numpy.py`, imported by the training branch for
serialization, is not shipped in the drop; nothing on the
runtime path needs it.)

**(c) The `fix__` exception — re-check: STILL OPEN, same
mechanism, doubled.** The v3.1 conviction was that 21
`gen.*` register-of-record leaves (12 standing) re-enter
the vocab as `fix__fix_gen.*` fixture leaves, uncaught by
the prefix filters and present in per-class GBDT feature
scopes. On the v3.2 files:

- **Vocab side:** 225 `fix__` ids (v3.1: 112). All 225
  embed a register-of-record leaf id (197 standing, 18
  withdrawn, 6 composition-only, 4 struck). The `gen.*`
  namesakes number **42** (22 standing, 14 withdrawn, 6
  composition-only) — exactly double v3.1's 21 (12
  standing).
- **Training-row side:** `train_era_models.py:784–785`
  builds `fix__{leaf}` names from each cached row's
  `fixture_leaves` and unions them into the row's leaf set
  used for training — fixture leaves are added to training
  rows, as in v3.1.
- **Filter side:** the training leaf universe at
  `train_era_models.py:830` excludes `startswith("gen_")`
  ids; `fix__fix_gen.*` ids do not start with `gen_` and
  pass. `infer_panel.py` has no `fix__` handling at all —
  its only fixture-namespace exposure is the panel/cache
  rows it reads.
- **Feature-scope side:** the per-class GBDT feature
  scopes explicitly retain the fixture namespace —
  `train_era_models.py:917` (scoped feature list includes
  the `"fix__"` prefix) and `:920, :923` (keep lists begin
  `lv.startswith(("fix__", f"v32_{rc}_"))`). The fixture
  leaves, `gen.*` namesakes included, are feature-eligible
  in per-class GBDT scopes, as in v3.1.
- **Models npz:** 197 arrays (ir/fx/cp/eq 40 each, cr 37),
  all numeric tree arrays (`__gbdt__feature/threshold/left/
  right/value`, `__col_idx`, HMM arrays) over integer
  feature indices; it carries **no leaf-name arrays**, so
  it neither confirms nor denies leaf membership — the
  membership decision is the training code's, above. The
  manifest's 151 derived `feature_names` likewise contain
  no `fix__` or `gen_` entries; the leaf features enter
  through the training matrix's leaf block, not through
  the named derived features.

Verdict: the exception is **still open** — not closed, and
not changed in form; its scale doubled (112 → 225 fixture
ids, 21 → 42 `gen.*` namesakes, 12 → 22 standing
namesakes).

## Part 3 — research inventory

Every file under `x/research/`, plus the two adjacent
drop files that could carry expressions. No file carries
leaf query expressions; the only `NEAR(` occurrences in
the entire extracted tree are in
`production/query_register.json`. There is no fold-in set
this round, and no expression was invented for any file.

| file | expressions? | disposition |
|---|---|---|
| `v32_s1a_ir_cr.json` | none — per-variant recipe metrics (J/P/R/Brier/ECE) for ir/cr | unrecoverable: aggregates only |
| `v32_s1b_fx_cp_eq.json` | none — same form, fx/cp/eq | unrecoverable: aggregates only |
| `v32_s2a_ir_cr.json` | none — ablation rows keyed by variant name (`base`, `plus_ortho_cnt`, `ud_0.25`) with metric deltas | unrecoverable: variant names without queries (recipe variants, not leaf candidates) |
| `v32_s2b_fx_cp_eq.json` | none — same form, fx/cp/eq | unrecoverable: variant names without queries |
| `v32_s3b_live_panel_repro.json` | none — the panel-reproduction verification record | not a candidate file; it is the record behind Part 2(a) |
| `v32_s4_merged_nest30.json` | none — per-class 30-seed certification aggregates | unrecoverable: aggregates only |
| `v32_s4a_ir_cr.json` | none — same, ir/cr subset | unrecoverable: aggregates only |
| `v32_s4b_fx_cp_eq.json` | none — same, fx/cp/eq subset | unrecoverable: aggregates only |
| `v32_s5_temporal_2020plus.json` | none — per-class temporal-holdout aggregates | unrecoverable: aggregates only |
| `v32_s6_wave9_eq_cp_ablation.json` | none — Wave 9 ablation rows keyed by variant name (`plus_w9_leaves`, `plus_w9_and_combos`) with metrics; names the Wave 9 set by reference only | unrecoverable as an expression source: the 19 leaves' expressions live in `query_register.json` and are priced directly as the Wave 9 set in Part 4 |
| `v32_n8173_summary.json` | none — corpus/cache summary (per-class n, f546, mention counts; `prod_leaves 539`, `fixture_leaves 225`) | unrecoverable: aggregates only (its counts are used in Part 1 as recorded) |
| `v32_effort_gate_state.json` | none — job-execution records (commands, statuses, wall times) | unrecoverable: execution record, no leaf expressions |
| `.plans/finished/2026-12-05-v3-2-….md` | none — narrative plan; names programs and the `ev_*` family but carries no query expressions (0 `NEAR(`) | not a candidate source; its unlanded `ev_*` register step is noted in finding 7 |
| `production/artifacts/v3.2/conjunctions.json` | none — feature-pair conjunction records over derived feature names (`v27_boil_no_anc`, …), not leaf queries | not a leaf-expression source |

## Part 4 — mining round

Arms as in the prior rounds: A pure 60 + A policy 60 (the
no-position control), B 120, M 60, C 40, P 50 (10 per
instrument category). Outcomes as before: convicted = fires
on arm A; near = silent on A, fires on ≥1 own-class P doc;
near-noclass = silent on A, no own-class P arm (shared),
fires on ≥1 P doc of any category; silent-other = none of
the above. All 521 priced leaves port; 0 unevaluated. Arm
A rates are pure / policy of 60 each; split is (prose-only
/ with-instrument-leg) on arm A combined.

### First section — the 19 Wave 9 EQ/CP anchored leaves

**Identification rule:** the leaves carrying the `_v32`
suffix in the v3.2 query register — exactly the audit's
Wave 9 enumeration, verified id-for-id (13 EQ citation- and
NEAR(15) proximity-anchored warrant/convertible/ASR leaves,
6 CP proximity-anchored energy/power/fuel leaves plus the
PPA/NPNS scope-out leaf). Anchor form per leaf is the
audit's own classification (citation / proximity NEAR(15) /
treatment-phrase / exact phrase / scope-out phrase) over
the leaf's shipped query.

| leaf | class | anchor kind | instrument → anchor | query | A pure | A policy | B | M | C | P (own) | in vocab | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `v32_eq_warr_near15_liab_v32` | eq | proximity NEAR(15) | warrant → liability | warrant NEAR(15) liability | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_conv_near15_deriv_v32` | eq | proximity NEAR(15) | convertible → derivative | convertible NEAR(15) derivative | 0 | 0 | 1 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_815_40_v32` | eq | citation | warrant → 815-40 | "warrant" AND "815-40" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_eitf0019_v32` | eq | citation | warrant → EITF 00-19 | "warrant" AND "EITF 00-19" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_815_15_v32` | eq | citation | warrant → 815-15 | "warrant" AND "815-15" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_class_liab_v32` | eq | treatment phrase AND | warrant → classified as a liability | "classified as a liability" AND "warrant" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_freestanding_v32` | eq | term AND | warrant → freestanding | "freestanding" AND "warrant" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_asr_deriv_v32` | eq | term AND | accelerated share repurchase → derivative | "accelerated share repurchase" AND "derivative" | 0 | 0 | 0 | 0 | 0 | 0 | **no** | silent-other |
| `v32_eq_warr_asc718_v32` | eq | citation | warrant → ASC 718 | "ASC 718" AND "warrant" | 0 | 0 | 0 | 1 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_asc820_v32` | eq | citation | warrant → ASC 820 | "ASC 820" AND "warrant" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_near15_remeas_v32` | eq | proximity NEAR(15) | warrant → remeasured | warrant NEAR(15) remeasured | 0 | 0 | 1 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_near15_stmt_v32` | eq | proximity NEAR(15) | warrant → statement | warrant NEAR(15) statement | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_eq_warr_near15_level3_v32` | eq | proximity NEAR(15) | warrant → level | warrant NEAR(15) level | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_cp_power_near15_hedge_v32` | cp | proximity NEAR(15) | power → hedge | power NEAR(15) hedge | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_cp_power_near15_deriv_v32` | cp | proximity NEAR(15) | power → derivative | power NEAR(15) derivative | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_cp_oil_swap_exact_v32` | cp | exact phrase (no anchor) | oil swap | "oil swap" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_cp_gas_swap_exact_v32` | cp | exact phrase (no anchor) | gas swap | "gas swap" | 0 | 0 | 1 | 0 | 0 | 0 | yes | silent-other |
| `v32_cp_ppa_scopeout_v32` | cp | scope-out phrase (no anchor) | power purchase agreement | "power purchase agreement" | 0 | 0 | 0 | 0 | 0 | 0 | yes | silent-other |
| `v32_cp_fuel_near15_deriv_v32` | cp | proximity NEAR(15) | fuel → derivative | fuel NEAR(15) derivative | 0 | 0 | 6 | 0 | 0 | 0 | yes | silent-other |

**The cross-read.** The conviction question the control
answers is arm A, and on arm A the nineteen are uniformly
silent: the shipped anchored forms do not fire on generated
no-position prose, so **no Wave 9 leaf is an existence leaf
in the control's terms and none joins the demotion side**.
Their P-arm silence (0/10 own-class for every leaf) is the
weaker observation and is recorded with its basis: the
control's positive documents are generated
single-instrument prose — they state positions without
citation anchors, accounting-standard references, or
NEAR(15)-wide warrant collocations, so a citation-anchored
leaf has nothing in arm P to fire on. That silence is a
property of the control corpus, not a price on real
filings; lane 14's pricing of our forms of the same anchors
on EFTS hits is the priced read, and the two reads do not
conflict — the control convicts none of the nineteen, and
clears none of them as discriminators either. Against the
register of record's own forms: only the
warrant→liability proximity leaf has standing leaves over
its anchor pair (`eq.nt_warrant_liability`,
`eq.nt_warrants_liability`, `eq.warrant_liability`,
`eq.warrant_liabilities`, `t08.n1_eq_warrant_liability`),
and it is an exact-query rename of the last of them — the
one Wave 9 leaf whose expression our register already
carries. For the five citation anchors and the remaining
proximity anchors, the register of record carries no
standing leaf over the pair; there is no our-form price to
cross-read against, which is itself the finding lane 14's
queue inherits. No legs assemble from the Wave 9 set: no
convictions to demote, no near leaves to hold.

### Second section — the other novel leaves (502)

The 519 census adds minus the 17 `_v32` adds (the 18th
in-vocab Wave 9 leaf is a rename, priced above; the 19th
is register-only). By class: shared 158, ir 106, fx 80,
cp 78, eq 51, cr 29. By form: AND/OR composite 205,
chained-NEAR 174, single-NEAR 101, phrase 22. Outcomes:
**22 convicted, 7 near, 11 near-noclass, 462 silent-other,
0 unevaluated.** The chained-NEAR leaves price 2 convicted
/ 1 near-noclass / 171 silent on arm A — chain verdicts
carry the LINK REALIZATION standing. cp's novel set prices
nothing convicted or near in this set either (all 78
silent-other here; the cp Wave 9 leaves are priced above);
cr's 29 are silent-other entire, as in the v3.0 round.

#### Convicted — the 22 (existence leaves in the control's terms)

All 22 fire on the policy variant only (0 on pure) — the
policy-frame conviction shape of the prior rounds. Prior
column: the round that already priced the leaf under the
same id, where its conviction was identical.

| leaf | class | form | A policy | split | prior |
|---|---|---|---|---|---|
| `ir_inst_tail_pack0` | ir | composite | 10 | 0/10 | v3.0 round, convicted |
| `v31_pnl_hedge_ineff_v31` | shared | phrase | 6 | 6/0 | v3.1 round, convicted |
| `fx_inst_broad2_pack0` | fx | composite | 6 | 0/6 | **new** |
| `ir_ac_tail_pack0` | ir | composite | 4 | 0/4 | v3.0 round, convicted |
| `fx_inst_zcollar` | fx | single-NEAR | 4 | 0/4 | v3.0 round, convicted |
| `fx_lock_netinv` | fx | composite | 4 | 4/0 | v3.0 round, convicted |
| `ir_inst_tail2_pack0` | ir | composite | 3 | 3/0 | **new** |
| `eq_act_eq_collar_v28` | eq | composite | 2 | 0/2 | v3.0 round, convicted |
| `eq_collar_v25` | eq | composite | 2 | 0/2 | v3.0 round, convicted |
| `eq_swap_deriv_v27` | eq | composite | 2 | 0/2 | v3.0 round, convicted |
| `fx_inst_tail_pack0` | fx | composite | 2 | 0/2 | v3.0 round, convicted |
| `ir_inst_broad_pack0` | ir | composite | 2 | 1/1 | v3.0 round, convicted |
| `sh_lc_no_longer_prob_v27` | shared | composite | 2 | 2/0 | v3.0 round, convicted |
| `fx_fwd_agree_v25` | fx | composite | 1 | 0/1 | v3.0 round, convicted |
| `fx_inst_fwd` | fx | phrase | 1 | 0/1 | v3.0 round, convicted |
| `ir_dr_fv_hedge_swap_v27` | ir | **chained-NEAR — LINK REALIZATION** | 1 | 0/1 | v3.0 round, convicted |
| `ir_fn_swaption_v28` | ir | composite | 1 | 0/1 | v3.0 round, convicted |
| `ir_swaption_v25` | ir | composite | 1 | 0/1 | v3.0 round, convicted |
| `sh_dr_hedg_contr_fair_v27` | shared | **chained-NEAR — LINK REALIZATION** | 1 | 0/1 | v3.0 round, convicted |
| `sh_spec_trad2` | shared | composite | 1 | 0/1 | **new** |
| `v31_pnl_oci_deriv_v31` | shared | composite | 1 | 0/1 | v3.1 round, convicted |
| `v31_pnl_unreal_deriv_v31` | shared | single-NEAR | 1 | 0/1 | v3.1 round, convicted |

#### Near — the 7, and near-noclass — the 11 (discriminator candidates)

Silent on all 120 arm-A documents. Own-class P fired / 10
for near; any-category P / 50 for near-noclass. All 18
reproduce their prior rounds' near verdicts except the
two marked new.

| leaf | class | form | P basis | prior |
|---|---|---|---|---|
| `eq_linked_v23` | eq | composite | EQ 6 | v3.0 round, near |
| `fx_ylock_loose1` | fx | composite | FX 3 | v3.0 round, near |
| `fx_curr_not` | fx | single-NEAR | FX 2 | v3.0 round, near |
| `fx_curr_not_near20_v27` | fx | single-NEAR | FX 2 | v3.0 round, near |
| `fx_near15_curr_notional_v26` | fx | single-NEAR | FX 2 | v3.0 round, near |
| `fx_inst_broad_pack0` | fx | composite | FX 1 | v3.0 round, near |
| `v31_mod_may_near_fwd_v31` | fx | single-NEAR | FX 1 | v3.1 round, near |
| `sh_hedge_desig_trio_v28` | shared | composite | any 6 — near-noclass | v3.0 round |
| `sh_boil_trans133_v27` | shared | composite | any 4 — near-noclass | v3.0 round |
| `sh_dr_deriv_inst_not_v27` | shared | **chained-NEAR — LINK REALIZATION** | any 3 — near-noclass | v3.0 round |
| `sh_asu_contr_spec` | shared | composite | any 3 — near-noclass | **new** |
| `sh_agg_notional_v27` | shared | single-NEAR | any 2 — near-noclass | v3.0 round |
| `v31_mod_may_near_hedge_v31` | shared | single-NEAR | any 2 — near-noclass | v3.1 round |
| `gc_sh_rem_notional_m_v29` | shared | single-NEAR | any 1 — near-noclass | v3.0 round |
| `sh_boil_cap_ftt_v27` | shared | composite | any 1 — near-noclass | v3.0 round |
| `sh_econ_hedge` | shared | phrase | any 1 — near-noclass | **new** |
| `sh_era_asu2017_12_v27` | shared | composite | any 1 — near-noclass | v3.0 round |
| `v31_mod_future_near_deriv_v31` | shared | single-NEAR | any 1 — near-noclass | v3.1 round |

## Candidate legs — assembled from the convicted + near sets

In the delta form: legs named, composition stated, control
basis marked on each. Convicted legs are existence /
population-class material — control-complete, **not**
adoption candidates; they enter as named exclusions from
any usage cascade. Near legs are discriminator candidates;
every near leg is fire-shaped (its adoption price needs
EFTS hit counts lane 14 prices from) and is **HELD pending
the venue saturation return**, per the standing commission
form. No adoption pricing is attempted here. The Wave 9
set assembles no legs (no convictions, no near leaves).

### Convicted legs (population-class; control-complete)

- **L-C1 — ir instrument-enumeration pack leg.**
  `ir_inst_tail_pack0` (policy 10), `ir_ac_tail_pack0`
  (4), `ir_inst_broad_pack0` (2, mixed split), and the new
  `ir_inst_tail2_pack0` ("rate lock" OR "forward-starting";
  policy 3, prose-only — the rate-lock frame is policy
  prose in the generated corpus). The v3.0 round's L-C1
  with one new member. Existence material for ir.
- **L-C2 — ir swaption phrase leg.** `ir_fn_swaption_v28`,
  `ir_swaption_v25` (policy 1 each). Unchanged from the
  v3.0 round.
- **L-C3 — fx forward/broad-enumeration leg.**
  `fx_inst_tail_pack0` (2), `fx_fwd_agree_v25` (1),
  `fx_inst_fwd` (1), and the new `fx_inst_broad2_pack0`
  ("currency forward" OR "currency swap" OR "foreign
  currency hedge" pack; policy 6, instrument leg — the
  round's joint-second-largest policy count). Note the
  standing contrast: its sibling `fx_inst_broad_pack0`
  remains near (L-N2), so the broad-pack construction
  carries opposite control verdicts by pack membership,
  as the ir/fx broad pair did in the v3.0 round.
  Existence material for fx.
- **L-C4 — fx collar / net-investment leg.**
  `fx_inst_zcollar` (4, instrument leg), `fx_lock_netinv`
  (4, prose-only). Unchanged from the v3.0 round.
- **L-C5 — eq collar/swap enumeration leg.**
  `eq_act_eq_collar_v28`, `eq_collar_v25`,
  `eq_swap_deriv_v27` (policy 2 each). Unchanged.
- **L-C6 — value-proximity chain leg (LINK REALIZATION).**
  `ir_dr_fv_hedge_swap_v27`, `sh_dr_hedg_contr_fair_v27`
  (policy 1 each). Convictions of the link realizations
  only, LINK REALIZATION standing attached. Unchanged.
- **L-C7 — dedesignation-probability leg.**
  `sh_lc_no_longer_prob_v27` (policy 2, prose-only).
  Unchanged.
- **L-C8 — pnl/oci boilerplate leg.** The v3.1 round's
  three convicted leaves, re-convicted at identical rates:
  `v31_pnl_hedge_ineff_v31` (policy 6, prose-only),
  `v31_pnl_oci_deriv_v31` (1, instrument leg),
  `v31_pnl_unreal_deriv_v31` (1, instrument leg).
  Existence material for the shared class.
- **L-C9 — speculative-purpose frame leg (new).**
  `sh_spec_trad2` ("for speculative or trading purposes"
  AND "derivative"; policy 1, instrument leg). The
  speculative-purpose disclaimer frame fires on generated
  policy prose with no position behind it — the same
  shape the v3.1 round's fold-in probe convicted in bare
  phrase form, here in the shipped conjunction form.
  Existence material.

### Near legs (discriminator candidates — HELD)

- **L-N1 — fx currency-notional width family.**
  `fx_curr_not` (NEAR(6)), `fx_near15_curr_notional_v26`
  (NEAR(15)), `fx_curr_not_near20_v27` (NEAR(20)).
  Unchanged from the v3.0 round. **HELD.**
- **L-N2 — fx broad instrument pack.**
  `fx_inst_broad_pack0` (FX 1/10; its convicted sibling
  `fx_inst_broad2_pack0` is in L-C3 this round).
  **HELD.**
- **L-N3 — fx year-lock loose pair.** `fx_ylock_loose1`
  (FX 3/10). Unchanged. **HELD.**
- **L-N4 — eq equity-linked leg.** `eq_linked_v23`
  (EQ 6/10, again the strongest own-class P response in
  the round, against 0/120 on arm A). Unchanged.
  **HELD.**
- **L-N5 — shared notional-proximity leg (near-noclass).**
  `sh_agg_notional_v27`, `gc_sh_rem_notional_m_v29`.
  Unchanged. **HELD.**
- **L-N6 — shared boilerplate / designation leg
  (near-noclass).** `sh_boil_cap_ftt_v27`,
  `sh_boil_trans133_v27`, `sh_era_asu2017_12_v27`,
  `sh_hedge_desig_trio_v28`, with the chain member
  `sh_dr_deriv_inst_not_v27` (chained-NEAR — LINK
  REALIZATION standing). Unchanged. **HELD.**
- **L-N7 — modal near legs.** `v31_mod_may_near_fwd_v31`
  (fx, own-class near, FX 1/10) and the shared pair
  `v31_mod_may_near_hedge_v31`, `v31_mod_future_near_deriv_v31`
  (near-noclass) — the v3.1 round's L-N1/L-N2, re-priced
  here with identical outcomes. **HELD.**
- **L-N8 — shared designation/economic-hedge pair
  (near-noclass, new).** `sh_asu_contr_spec`
  ("contractually specified" AND "hedging"; any-P 3),
  `sh_econ_hedge` ("economic hedges"; any-P 1). Silent on
  arm A, P-responsive only in the any-category sense; the
  near-noclass caveat rides with the leg. **HELD.**

## Checklist lines (for the coordinator's return)

- v3.2 supplement — vocab claimed at 565, **786 on the
  file**: 565 is the query register's exact size (546 + 19,
  delta verified); the vocab = 549 register-backed + 225
  `fix__` + 12 no-query. Census vs the 609 standing:
  **519 adds, 581 drops, 30 renames onto 28 distinct
  register leaves**; `gen.*` drops 99 (4 survive as
  renames); 99 standing drops carry `fix__` fixture
  namesakes.
- `gen_*` quarantine: **verified as recorded**
  (`max_abs_diff 0.0`, s3b; panel SHA equals the audit's)
  and mechanized as prefix exclusion in vocab +
  `infer_panel.py:111` + `train_era_models.py:830` — with
  the named exception, **still open and doubled**: 42
  `gen.*` leaves (22 standing) are present and
  feature-eligible as `fix__fix_gen.*` fixtures
  (`train_era_models.py:784–785, 917, 920, 923`), which no
  prefix filter catches.
- sklearn: **0 runtime imports verified** — the sole site
  is training-only (`train_era_models.py:882`);
  `infer_panel.py` imports none.
- v3.2 mining round — Wave 9 first: **the 19 are 0
  convicted, 0 near, 19 silent-other**; no existence-leaf
  conviction attaches to any shipped anchored form, and
  the control clears none as a discriminator (arm P is
  citation-free generated prose — the basis is on the
  account's face). One of the 19 (`v32_eq_asr_deriv_v32`)
  is absent from the live vocab; one
  (`v32_eq_warr_near15_liab_v32`) is an exact-query rename
  of a standing register leaf.
- Other novel (502): **22 convicted** (19 re-convictions
  at identical rates + 3 new: `fx_inst_broad2_pack0`,
  `ir_inst_tail2_pack0`, `sh_spec_trad2`), **7 near, 11
  near-noclass, 462 silent-other, 0 unevaluated**; legs
  L-C1..L-C9 (population-class, control-complete) and
  L-N1..L-N8 **HELD** pending the venue saturation return;
  adoption pricing is lane 14's.
- Research inventory: **no expression-bearing research
  file in the drop** — all twelve research files are
  aggregates, summaries, or job records, each named
  unrecoverable with its reason; no fold-in set this
  round; no expression invented.

## Files

- This account: `pricing/v32-supplement-mining-lane11-2026-12-05.md`
- Raw output (census detail incl. full adds/drops/renames
  and the fixture map; Part 2 evidence scans; per-leaf
  rates per arm and variant, three-way split on arm A,
  per-category P counts, form and contains-flags for both
  priced sets): `pricing/old2-control-docs/v32-supplement-mining.json`
- Driver: `pricing/old2-control-docs/run_v32_supplement_mining.py`
- Inputs: `~/workspace/fiesta_delta_v32/supreme_fiesta_production_v3_2_code_and_audit.zip`
  (sha256 `367e9231…`, verified), extracted at
  `~/workspace/fiesta_delta_v32/x/` —
  `production/query_register.json`,
  `production/artifacts/v3.2/leaf_vocab.json`,
  `production/artifacts/v3.2/manifest.json`,
  `production/infer_panel.py`, `production/train_era_models.py`,
  `production/DELTA_AUDIT_v3_1_to_v3_2.md`, `research/v32_*.json`;
  `~/workspace/fiesta_delta_v32/v3.2_gbdt_models.npz`
  (sha256 `2f53d421…`, verified);
  `~/workspace/fiesta_delta_v31/x/production/query_register.json`
  and `artifacts/v3.1/leaf_vocab.json` (delta basis);
  `harvest/query-register.csv`;
  `pricing/old2-control-docs/full.jsonl` + `texts/`.
