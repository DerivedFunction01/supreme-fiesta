# v3.3 delta intake — lane 11 supplement + mining round (2026-12-06)

Part 1 (supplement): the v3.3 leaf vocab
(`fiesta_delta_v33/x/production/artifacts/v3.3/leaf_vocab.json`)
censused against the register of record
(`harvest/query-register.csv`, 609 standing leaves), both
directions, in the v3.1/v3.2 supplements' form; the
v3.2→v3.3 audit's assertions verified or refuted on the
files. Part 2: the `gen_*` quarantine verification re-run
on the v3.3 code, the re-check of the `fix__` exception,
and the register-side promised steps. Part 3: the research
inventory. Part 4 (mining round): the 19 Wave 10 `_v33`
leaves first, then the other novel leaves, run through the
old2 plausibility control over the existing full-run
documents (390 docs, no regeneration, no EFTS), in the
v3.0 round's form. Instrument: `pricing/old2_control.py`
(chained-NEAR extension). Driver:
`pricing/old2-control-docs/run_v33_supplement_mining.py`.
Raw output: `pricing/old2-control-docs/v33-supplement-mining.json`.

Drop verification: `supreme_fiesta_production_v3_3_code_and_audit.zip`
(168,179 B, sha256
`f589401ecd474f59e57abe652e3d557e6924619928d6c97e3fbe18b7f69fc03c`)
and `v3.3_gbdt_models.npz` (8,267,763 B, sha256
`2dc3eaafb8724848bc494edf3459640eb5a46831e584b885d6575699d6f880ec`)
— both sha256s computed on the files in this pass and
matching the coordinator's stated values; the npz loads
clean (197 arrays).

**Standing discipline:** every chained-NEAR result below is
a chain evaluated as written and carries the **LINK
REALIZATION** standing on its face — a conviction or
clearance of the chain as a link realization, not of its
operand set under any weaker composition. (11 of the 19
Wave 10 leaves and 173 of the 497 other-novel leaves are
chains.)

## Findings

1. **The claimed 584 is the query register's size, again —
   and the served vocab is the v3.1 vocab, entire.**
   `query_register.json` (v3.3) has exactly 584 entries =
   the v3.2 register's 565 + exactly the 19 `_v33` leaves
   (register delta: +19, 0 removed, 0 queries changed), so
   the audit's arithmetic is exact as register arithmetic,
   and its target line itself states `leaf_vocab.json =
   649 leaves`. The vocab file holds **649** ids — and as
   a set it is **identical to the v3.1 vocab**: 525
   register-backed ids + **112 `fix__*` fixture ids** + 12
   vocab-only ids carrying no single query expression. The
   v3.2 vocab expansion is rolled back entire: vocab delta
   v3.2→v3.3 is **+0 / −137** (the 18 in-vocab `_v32`
   leaves, 113 `fix__` ids, and the 6 register-carried
   admissions of v3.2). Neither the Wave 9 `_v32` leaves
   nor the Wave 10 `_v33` leaves are in the served vocab:
   59 register ids are absent from it (the 7 `gen_*`, all
   19 `_v32`, all 19 `_v33`, and 14 others). The delta's
   own n8246 summaries record `prod_leaves: 609,
   fixture_leaves: 225` on the N=8,246 cache basis: the
   fixture count is the v3.2 cache's, matching neither the
   shipped vocab's 112 fixture ids nor any other shipped
   stratum, and the prod count matches neither the
   register (584) nor the register-backed stratum (525) —
   recorded as stated, not reconciled.
2. **Census vs the 609 standing: 583 drops, 497 adds, 28
   vocab leaves matching 26 distinct register leaves.**
   The add set is the v3.1 supplement's add set (same
   vocab, same queries). The match count falls by two
   distinct leaves from v3.2 (28 → 26): the two renames
   the v3.2 vocab had gained — `cp_mat_cattle_fut` and the
   Wave 9 leaf `v32_eq_warr_near15_liab_v32` — leave with
   the rolled-back vocab. Four `gen.*` queries survive in
   the live vocab under non-`gen_` ids (`sh_deriv_bs_a`,
   `sh_deriv_bs_l`, `sh_not_desig`, `sh_notional`);
   `gen.*` drops stand at 99, as in v3.1 and v3.2.
3. **The `gen_*` quarantine verifies as recorded, and the
   `fix__` exception is STILL OPEN — unchanged in form,
   its scale halved back to exactly v3.1's.** The s3b
   reproduction record carries
   `gen_quarantine_max_abs_diff: 0.0`,
   `leaf_vocab_count: 649`, and a panel SHA-256 equal to
   the audit's stated panel SHA — the 0.000000 is the live
   panel regenerated under the quarantine reproducing the
   shipped panel, as in v3.1 and v3.2. The mechanism is
   again prefix exclusion: the 7 `gen_*` leaves live in
   `query_register.json` (all 7), absent from the vocab
   (0 of 649), stripped at inference load
   (`infer_panel.py:111`) and filtered from the training
   leaf universe (`train_era_models.py:830`). **The
   hole:** the vocab's 112 `fix__` ids are **exactly
   v3.1's fixture set** (v3.2: 225) — every one embeds a
   register-of-record leaf id (98 standing), and **21 of
   them are `gen.*` namesakes (11 standing on today's
   register read)** — v3.2's 42 halved back to v3.1's 21.
   The fixture machinery is unchanged and now sits in a
   fourth shipped module as well: `feature_matrix.py:236,
   256` attaches cached fixture leaves to filing leaf
   sets, `train_era_models.py:784–785` unions
   `fix__`-prefixed fixture leaves into every training
   row's leaf set, the `gen_` filter at :830 does not
   catch `fix__` ids, and the per-class GBDT feature
   scopes explicitly keep the `fix__` prefix
   (`train_era_models.py:920, 923`, whose keep lists now
   also name the `v32_`/`v33_` prefixes). 98 standing
   drops carry a `fix__` fixture namesake. The quarantine
   holds for the `gen_` id namespace; `gen.*` content
   remains present and feature-eligible under the fixture
   namespace, at v3.1's scale rather than v3.2's doubled
   one.
4. **The sklearn claim verifies for the runtime path.**
   Exactly one sklearn import exists in the shipped
   production code: `train_era_models.py:882`, inside the
   GBDT training branch, as in v3.2. The three other
   shipped modules — `infer_panel.py` (the runtime
   module), `feature_matrix.py`, `validate_release.py` —
   import no sklearn. The shipped models npz (197 arrays,
   numeric tree arrays keyed by integer feature indices,
   no leaf-name arrays) is consistent with pure-NumPy
   inference and carries no leaf-membership evidence of
   its own; leaf feature membership is decided in
   `train_era_models.py`'s training-leaf universe, where
   the `fix__` leaves stand (finding 3).
5. **Promised steps: the `ev_*` four still have not
   landed; the Wave 10 register step landed at 19 of the
   planned ~42; the three code mechanisms landed.** The
   shipped v3.3 register contains **no `ev_*` entries** —
   the Phase 0 step adding the four adopted entryverb
   leaves, recorded as unlanded in the v3.2 account, is
   unlanded again, and the v3.3 plan does not mention the
   `ev_*` family at all. The v3.3 plan's Phase 0 promised
   ~42 Wave 10 leaves appended and a target of ~607 live
   leaves; the register carries exactly the 19 the audit
   enumerates, and the audit's own account (19 shipped
   after 32 Gate-7-violating candidates pruned) implies a
   51-candidate pool the plan's ~42 does not reconcile
   with. The code-side promises verify on the files: the
   Gold HMM NON-F546 neighbor mask is in
   `train_era_models.py` (the mask at :1114ff skips
   non-F546 rows in both `panels_tr` and `by_cik_idx`
   when active; `infer_panel.py` carries no mask, as the
   audit's symmetric-live-smoothing statement implies);
   CP `soft_s1` is in the shipped thresholds
   (`thresholds.json`: cp `cascade_mode = "soft_s1"` —
   ir is also `soft_s1`, fx/cr `full_soft`, eq `hard`)
   and implemented at `infer_panel.py:184, 279, 326`;
   the `S0_ELIM -> S3_RESID` rescues are wired in
   `feature_matrix.py`, including a v3.3-specific rescue
   (`v33_ir_w10_s0_rescue`, :670). One claim verifies
   only in part: `has_mention` exists in
   `train_era_models.py` (:940ff) but `infer_panel.py`
   carries **no `has_mention` symbol** — its inference-side
   form is the threshold-driven `zero_mention_gate`
   (:263), so the audit's "has_mention parity into
   train_era_models.py and infer_panel.py" is verified
   for the training module and not verified as stated
   for the inference module. Full per-step verdicts in
   Part 2.
6. **Wave 10: one conviction — the first delta wave leaf
   convicted in its own shipping round — and one near.**
   The 19 `_v33` leaves price **1 convicted, 1 near, 17
   silent-other, 0 unevaluated**. The conviction is
   `v33_ir_int_rate_collar_v33` (`interest NEAR(2) rate
   NEAR(4) collar`, a chained-NEAR form — LINK
   REALIZATION standing), firing on the policy variant
   only (1/60, instrument leg): the interest-rate-collar
   chain lines up on generated no-position policy prose,
   so an existence-leaf conviction attaches to a shipped
   Wave 10 form, where Wave 9's nineteen drew none. The
   near leaf is `v33_eq_equity_swap_fv_v33` (`"equity
   swap" AND "fair value"`; silent on arm A, EQ P 1/10).
   All 19 are register-only — none is in the served
   vocab (finding 1) — so the round prices the register's
   Wave 10 set, and the vocab the delta actually serves
   carries none of it.
7. **The other-novel round reproduces the prior rounds'
   verdicts entire and adds no new conviction.** 497
   leaves (the census adds; the Wave 10 leaves are priced
   above): **22 convicted, 7 near, 11 near-noclass, 457
   silent-other, 0 unevaluated.** All 22 convicted are
   re-convictions at arm-A rates identical to the v3.2
   round's — the full convicted set of the v3.0, v3.1 and
   v3.2 rounds, with no new member. The near sets
   likewise reproduce the v3.2 round's membership exactly
   (the 6 near + modal near of L-N1..L-N7 and the 11
   near-noclass). Arm C is fired on by 0 of all 516
   priced leaves.
8. **Research inventory: no expression-bearing research
   file exists in the v3.3 drop.** All twelve files under
   `x/research/` are metric aggregates, corpus summaries,
   certification records, or job records; the Wave 10
   expressions live in the query register itself and are
   priced as the Wave 10 set. There is no fold-in set
   this round.

## Part 1 — census detail

Method as in the v3.1/v3.2 supplements: the v3.3 drop,
like v3.2's, ships no `build_leaves.py`, so vocab queries
come from the delta's `query_register.json` alone; the 12
vocab ids it does not carry (the 11 pack/union ids —
`cp_inst`, `ir_pos_tail2_pack0`, `sh_asu17_pack0`,
`sh_bs_pack0`, `sh_comb_pack0`, `sh_econ_pack0`,
`sh_isda_pack0`, `sh_negd_pack0`, `sh_po_pack0`,
`sh_spec_pack0`, `sh_zero_pack0` — plus `ir_inst_ratelock`)
carry no single query expression in this drop and are
excluded from query matching. The 112 `fix__` ids are
censused separately, by embedded leaf id. Query comparison
canonicalizes both sides through the control evaluator's
parser, with normalized-string fallback outside its
grammar.

| measure | count |
|---|---|
| v3.3 vocab size (file) | **649** (audit target line states 649; its "584 live leaves" is the register) |
| v3.3 query register size | 584 = 565 (v3.2 register) + 19 `_v33`, delta exact |
| v3.2 vocab size (for reference) | 786 |
| vocab delta v3.2→v3.3 | **+0, −137** (18 `_v32` + 113 `fix__` + 6 register-carried) |
| vocab set identity | **identical to the v3.1 vocab's 649 ids** |
| ids with `gen_` prefix in vocab | **0** |
| `gen_*` ids in query register | 7 (all absent from the vocab) |
| `fix__` fixture ids in vocab | 112 (= v3.1's fixture set; v3.2: 225) |
| vocab leaves with a single query expression | 525 |
| matched (query = a standing register leaf's query) | 28 leaves → 26 distinct register leaves |
| adds (query absent from the standing register) | 497 |
| adds that match a non-standing register row instead | 0 |
| drops (standing register leaves, no live-vocab query counterpart) | 583 of 609 |
| drops with a `fix__` fixture namesake in the vocab | 98 |

The 6 register-carried vocab drops (the v3.2 admissions,
rolled back): `cp_mat_cattle_fut`, `cp_mat_silver_fwd`,
`cp_mat_sugar_fut`, `eq_act_warr_precl_v28`, `ir_ac_recfix`,
`sh_zero_fv`. The 59 register ids absent from the vocab:
the 7 `gen_*`, all 19 `_v32`, all 19 `_v33`, and
`cp_mat_coffee_fut`, `cp_mat_diesel_sw`, `cp_mat_propane_sw`,
`cp_mat_silver_fwd`, `cp_mat_sugar_fut`, `cp_mat_cattle_fut`,
`eq_act_warr_precl_v28`, `ir_ac_recfix`, `ir_nil_swaps`,
`sh_escalator`, `sh_spec_notrad`, `sh_var_margin`,
`sh_zero_fv`, `sh_zero_outst_p`. The delta's own n8246
summaries record `prod_leaves: 609, fixture_leaves: 225`
on the N=8,246 cache basis: its fixture count is the
v3.2 cache's and matches no shipped v3.3 stratum; its
prod count (609) matches neither the register (584) nor
the vocab's register-backed stratum (525) — recorded as
stated, not reconciled.

### Renames — same query, different id (28)

The 28 renames are the v3.1 supplement's 29 minus
`ir_inst_ratelock` (lost in v3.2, not regained — the id
remains query-less in this drop) — the full map is in the
raw output (`part1_census.census_vs_609_standing.renames`).
The two renames the v3.2 vocab had added
(`cp_mat_cattle_fut` → `cp.cattle_near_futures` and
`v32_eq_warr_near15_liab_v32` → `t08.n1_eq_warrant_liability`)
are gone with the rolled-back vocab. "Same id, changed
query" remains vacuous (disjoint id namespaces; the
register delta itself shows 0 changed queries). The
vocab's three internal duplicate queries are unchanged
from v3.1/v3.2 ("warrant liability", `corn NEAR(15)
futures`, `electricity NEAR(15) swap`, each under two ids).

### Drops — summary (583 of 609 standing)

By class: ir 132, cp 120, gen 100, cr 94, eq 67, fx 54,
crypto 16. By track: precision 377, recall 206. By
family_source (largest): vocab-intake-1130 89, mined 67,
near-reexpression-lane14 57, spec7-near-draw-ir 36,
lane13-ask 33, owner-tail-search 32, lane15-eq-queue 31,
spec7-near-draw 30, spec7-specific 28, table-near-lane08
27.

### Drops — the `gen.*` class (99)

Four `gen.*` leaves leave the drop list via renames
(`gen.deriv_assets`, `gen.deriv_liabilities`,
`gen.not_designated_hedging_instr`, `gen.notional`), as
in v3.1 and v3.2. The remaining 99 are listed in full in
the raw output (`part1_census.census_vs_609_standing.
gen_drops_entire`). Separately, 21 `gen.*` leaves — 11
of them standing on today's register read — are present
in the vocab as `fix__fix_gen.*` fixture namesakes
(Part 2): the class is absent as live leaves, present
as fixtures at v3.1's scale.

## Part 1 — audit assertions, verdicts on the files

| # | assertion (DELTA_AUDIT_v3_2_to_v3_3.md) | verdict | file evidence |
|---|---|---|---|
| 1 | 584 live leaves | **verified as the register's count** | `query_register.json` = 584 entries; `leaf_vocab.json` = 649 ids, and the audit's own target line states `leaf_vocab.json = 649 leaves` |
| 2 | Register delta: +19 `_v33` leaves → 584 | **verified** | register set delta v3.2→v3.3 is exactly the 19 `_v33` ids; 0 removed, 0 queries changed |
| 3 | Wave 10 = 19 leaves (IR 4, FX 2, CP 5, EQ 8), named | **verified** | the register's `_v33` id set equals the audit's enumeration id-for-id (19) |
| 4 | `gen_*` quarantine `max_abs_diff = 0.000000`, `state_diffs = 0` | **verified as recorded in part** | s3b record carries `gen_quarantine_max_abs_diff: 0.0`, `leaf_vocab_count: 649`, and a panel SHA equal to the audit's; the record carries **no `state_diffs` field**, and `panel_v3_3.csv` is not shipped, so neither figure recomputes from the drop |
| 5 | 0 `sklearn` runtime imports/modules | **verified** for the shipped inference path | the only sklearn site in the drop's production code is `train_era_models.py:882`, inside the GBDT training branch; `infer_panel.py`, `feature_matrix.py`, `validate_release.py` import none |
| 6 | 7/7 release gates PASS; `bad_ft = 0`; 0 Gate 2/7 violations; 0 Gate 6 regressions | **unverifiable from the shipped files** | `validate_release.py` ships this round but imports `production.build_leaves` and `production.harvest_efts`, neither in the drop, so it cannot run from the drop; no gate-output artifact is shipped |
| 7 | Live panel 625,975 rows, SHA-256 `9ccd3e53…` | **unverifiable from the shipped files** | `panel_v3_3.csv` is not in the drop; s3b records the identical SHA |
| 8 | Wave 10: 32 Gate-7-violating candidates pruned prior to final freeze | **unverifiable from the shipped files; does not reconcile with the plan** | no candidate list is shipped; the plan's Phase 0 promised ~42 appended leaves, and 19 shipped + 32 pruned implies a 51-candidate pool |

## Part 2 — `gen_*` quarantine verification on the v3.3 code

**(a) What the 0.000000 measures; reproduction.** The
figure is the s3b live-panel reproduction record's
`gen_quarantine_max_abs_diff` (`research/
v33_s3b_live_panel_repro.json`): the maximum absolute
difference between the shipped live panel and the panel
regenerated under the `gen_*` quarantine — zero, i.e. the
quarantine changes no panel value. It reproduces *as a
record*: the file is shipped, its `leaf_vocab_count`
(649) matches the vocab file, and its panel SHA-256
(`9ccd3e5336995534586d805984ff41798ca58b94873714d6baedc815e50ca4d6`)
equals the audit's stated panel SHA. It does not
reproduce *as a computation* from the shipped files:
`panel_v3_3.csv` is not in the drop and the diffing
harness is not shipped — the same standing as v3.1's and
v3.2's records, with a thinner record still (the audit's
`state_diffs = 0` has no counterpart field in s3b). The
manifest's own word for the generic column remains
`gen_column_status: "scaffolded_pending_generic_class_md"`
(`artifacts/v3.3/manifest.json`) — the generic class is
scaffolded and pending, and the quarantine around it is
the prefix exclusion below.

**(b) sklearn.** One import site in the drop's production
code: `train_era_models.py:882` — `from sklearn.ensemble
import GradientBoostingClassifier,
RandomForestClassifier`, executed only inside the
`use_gbdt` training branch of the per-class training
routine, alongside the `production.gbdt_numpy`
serialization import. Classification: **training-only**.
`infer_panel.py` (419 lines, the runtime/inference
module), `feature_matrix.py` and `validate_release.py`
contain no sklearn string at all. No sklearn import sits
on an inference or runtime path in the shipped code.
Verdict on the claim "0 sklearn runtime imports":
**verified**. (Adjacent fact, stated for completeness:
`gbdt_numpy.py`, imported by the training branch for
serialization, is not shipped in the drop; nothing on the
runtime path needs it.)

**(c) The `fix__` exception — re-check: STILL OPEN, same
mechanism, scale halved back to v3.1's.** The v3.1
conviction was that 21 `gen.*` register-of-record leaves
(12 standing on that round's register read) re-enter the
vocab as `fix__fix_gen.*` fixture leaves, uncaught by the
prefix filters and present in per-class GBDT feature
scopes; v3.2 doubled it (225 fixture ids, 42 namesakes).
On the v3.3 files:

- **Vocab side:** 112 `fix__` ids — set-identical to
  v3.1's fixture set (v3.2: 225). All 112 embed a
  register-of-record leaf id (98 standing, 9 withdrawn,
  3 composition-only, 2 struck). The `gen.*` namesakes
  number **21** (11 standing, 7 withdrawn, 3
  composition-only on today's register read) — v3.2's 42
  halved back to v3.1's count, on the identical fixture
  set.
- **Attachment side (new module):** `feature_matrix.py`
  — shipped in this drop, absent from v3.2's two-module
  tree — attaches the cached fixture leaves to filing
  leaf sets at :236/:256 (`meta.leaves.add(f"fix__{lid}")`,
  under a comment dating the mechanism to v3.1).
- **Training-row side:** `train_era_models.py:784–785`
  builds `fix__{leaf}` names from each cached row's
  `fixture_leaves` and unions them into the row's leaf
  set used for training — fixture leaves are added to
  training rows, as in v3.1 and v3.2.
- **Filter side:** the training leaf universe at
  `train_era_models.py:830` excludes `startswith("gen_")`
  ids; `fix__fix_gen.*` ids do not start with `gen_` and
  pass. `infer_panel.py:111` strips `gen_` ids from the
  vocab at load; it has no `fix__` handling.
- **Feature-scope side:** the per-class GBDT feature
  scopes explicitly retain the fixture namespace —
  `train_era_models.py:920, 923` (keep lists begin
  `lv.startswith(("fix__", f"v32_{rc}_", f"v33_{rc}_"))`).
  The fixture leaves, `gen.*` namesakes included, are
  feature-eligible in per-class GBDT scopes, as in v3.1
  and v3.2.
- **Models npz:** 197 arrays (ir/fx/cp/eq 40 each, cr
  37), all numeric tree arrays over integer feature
  indices; it carries **no leaf-name arrays**, so it
  neither confirms nor denies leaf membership — the
  membership decision is the training code's, above. The
  manifest's 151 derived `feature_names` likewise contain
  no `fix__` or `gen_` entries; the leaf features enter
  through the training matrix's leaf block, not through
  the named derived features.

Verdict: the exception is **still open** — not closed,
and not changed in form; its scale is halved from
v3.2's (225 → 112 fixture ids, 42 → 21 `gen.*`
namesakes), landing exactly on v3.1's fixture set,
because the served vocab itself rolled back to v3.1's.

## Part 2 — register-side promised steps, verdicts per step

| # | promised step (source) | verdict | file evidence |
|---|---|---|---|
| 1 | Add the four adopted `ev_*` entryverb leaves to the delta's register (v3.2 plan Phase 0, carried) | **not landed** — second consecutive round | `query_register.json` (v3.3) contains **0 `ev_*` entries**; the v3.3 plan does not mention the `ev_*` family at all |
| 2 | Append ~42 Wave 10 `_v33` leaves (v3.3 plan Phase 0, `s0_v33_register_wave10`) | **not landed as planned** | the register carries exactly 19 `_v33` leaves; the audit's pruning account (32 pruned) implies a 51-candidate pool the plan's ~42 does not reconcile with |
| 3 | Target ~607 live leaves (v3.3 plan header) | **not landed as targeted** | register = 584; served vocab = 649 (v3.1's set) |
| 4 | Gold HMM NON-F546 neighbor mask in `train_era_models.py`; symmetric live-store HMM smoothing preserved in `infer_panel.py` (audit §1.1) | **landed** | mask implemented at `train_era_models.py:1114ff` (non-F546 rows skipped in both `panels_tr` and `by_cik_idx` when the mask is active); `infer_panel.py` carries no mask sites, as the audit's statement implies |
| 5 | CP cascade `soft_s1` (audit §1.2; plan Phase 1) | **landed** | `artifacts/v3.3/thresholds.json`: cp `cascade_mode = "soft_s1"` (ir also `soft_s1`; fx/cr `full_soft`; eq `hard`); implemented at `infer_panel.py:184, 279, 326` and in the training config at `train_era_models.py:838` |
| 6 | `S0_ELIM -> S3_RESID` rescues wired into `feature_matrix.py` (audit §1.3) | **landed** | the 4-slice cascade sits at `feature_matrix.py:474ff` with `S0_ELIM` resolutions at :481ff and `S3_RESID` rescue sites including the v3.3-specific `v33_ir_w10_s0_rescue` at :670 |
| 7 | `has_mention` parity into `train_era_models.py` and `infer_panel.py` (audit §1.3) | **landed in part** | `has_mention` is implemented in `train_era_models.py` (:940ff, and the combine at :1101); `infer_panel.py` carries no `has_mention` symbol — its inference-side counterpart is the threshold-driven `zero_mention_gate` (:263), a differently named mechanism |

## Part 3 — research inventory

Every file under `x/research/`, plus the two adjacent
drop files that could carry expressions. No file carries
leaf query expressions; the only `NEAR(` occurrence in
the entire extracted tree outside
`production/query_register.json` is the plan file's
descriptive `NEAR(<=15)` in its Phase 0 step text — a
form description, not an expression set. There is no
fold-in set this round, and no expression was invented
for any file.

| file | expressions? | disposition |
|---|---|---|
| `v33_s2a_ir_fx.json` | none — ablation rows for ir/fx keyed by variant name with metric deltas | unrecoverable: variant names without queries (recipe variants, not leaf candidates) |
| `v33_s2b_cp_struct.json` | none — CP structural ablation rows, same form | unrecoverable: variant names without queries |
| `v33_s2c_cp_w10.json` | none — CP Wave 10 ablation rows keyed by variant name | unrecoverable as an expression source: the Wave 10 expressions live in `query_register.json` and are priced directly as the Wave 10 set in Part 4 |
| `v33_s2d_eq_w10.json` | none — EQ Wave 10 ablation rows, same form | unrecoverable as an expression source: same basis as s2c |
| `v33_s3a_ir_cr.json` | none — 30-seed nested-CV certification aggregates, ir/cr | unrecoverable: aggregates only |
| `v33_s3b_fx_cp_eq.json` | none — same, fx/cp/eq subset | unrecoverable: aggregates only |
| `v33_s3_merged_nest30.json` | none — merged 30-seed certification aggregates | unrecoverable: aggregates only |
| `v33_s3b_live_panel_repro.json` | none — the panel-reproduction verification record | not a candidate file; it is the record behind Part 2(a) |
| `v33_n8246_summary.json` | none — corpus/cache summary (per-class n, f546; `prod_leaves 609`, `fixture_leaves 225`) | unrecoverable: aggregates only (its counts are used in Part 1 as recorded) |
| `v33_n8246_w10_summary.json` | none — same form, Wave 10 cache basis | unrecoverable: aggregates only |
| `v33_recipe.json` | none — per-class winning-recipe records keyed by class | unrecoverable: recipe records, no leaf expressions |
| `v33_effort_gate_state.json` | none — job-execution records (commands, statuses, wall times) | unrecoverable: execution record, no leaf expressions |
| `.plans/finished/2026-12-05-v3-3-….md` | none — narrative plan; its single `NEAR(` occurrence is the descriptive `NEAR(<=15)` form note in Phase 0 | not a candidate source; its promised steps are verified in Part 2 |
| `production/artifacts/v3.3/conjunctions.json` | none — feature-pair conjunction records over derived feature names (`v27_boil_no_anc`, …), not leaf queries | not a leaf-expression source |

## Part 4 — mining round

Arms as in the prior rounds: A pure 60 + A policy 60 (the
no-position control), B 120, M 60, C 40, P 50 (10 per
instrument category). Outcomes as before: convicted = fires
on arm A; near = silent on A, fires on ≥1 own-class P doc;
near-noclass = silent on A, no own-class P arm (shared),
fires on ≥1 P doc of any category; silent-other = none of
the above. All 516 priced leaves port; 0 unevaluated. Arm
A rates are pure / policy of 60 each; split is (prose-only
/ with-instrument-leg) on arm A combined.

### First section — the 19 Wave 10 `_v33` leaves

**Identification rule:** the leaves carrying the `_v33`
suffix in the v3.3 query register — exactly the audit's
Wave 10 enumeration, verified id-for-id (IR 4, FX 2, CP 5,
EQ 8: bare-token NEAR(≤15) proximity forms, flat AND
conjunctions, chained-NEAR rescue chains, and one exact
phrase). All 19 are register-only: **none is in the
served leaf vocab** (finding 1), so this section prices
the register's Wave 10 set as shipped in the register,
and the "in vocab" column is uniformly no.

| leaf | class | form | query | A pure | A policy | B | M | C | P (own) | in vocab | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `v33_ir_int_rate_collar_v33` | ir | **chained-NEAR — LINK REALIZATION** | interest NEAR(2) rate NEAR(4) collar | 0 | **1** | 8 | 5 | 0 | 1 | no | **convicted** |
| `v33_eq_equity_swap_fv_v33` | eq | AND/OR composite | "equity swap" AND "fair value" | 0 | 0 | 6 | 0 | 0 | 1 | no | **near** |
| `v33_cp_cfd_elec_n15_v33` | cp | single-NEAR | differences NEAR(15) electricity | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_cp_crude_collar_n15_v33` | cp | single-NEAR | crude NEAR(15) collar | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_cp_crypto_deriv_n15_v33` | cp | single-NEAR | crypto NEAR(15) derivative | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_cp_steel_deriv_n15_v33` | cp | single-NEAR | steel NEAR(15) derivative | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_cp_steel_hedge_n15_v33` | cp | single-NEAR | steel NEAR(15) hedge | 0 | 0 | 2 | 0 | 0 | 0 | no | silent-other |
| `v33_eq_capped_call_deriv_v33` | eq | AND/OR composite | "capped call" AND "derivative" | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_eq_exit_warr_liab_exp_v33` | eq | **chained-NEAR — LINK REALIZATION** | warrant NEAR(10) liability NEAR(12) expired | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_eq_exit_warr_reclass_eq_v33` | eq | **chained-NEAR — LINK REALIZATION** | warrant NEAR(10) liability NEAR(12) reclassified NEAR(6) equity | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_eq_neg_warr_class_sheq_v33` | eq | **chained-NEAR — LINK REALIZATION** | warrants NEAR(12) classified NEAR(8) stockholders NEAR(4) equity | 0 | 0 | 13 | 3 | 0 | 0 | no | silent-other |
| `v33_eq_neg_warr_eq_81540_v33` | eq | **chained-NEAR — LINK REALIZATION** | warrants NEAR(10) stockholders NEAR(4) equity | 0 | 0 | 2 | 0 | 0 | 0 | no | silent-other |
| `v33_eq_trs_common_fv_v33` | eq | AND/OR composite | "total return swap" AND "common stock" AND "fair value" | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_eq_warr_assets_fv_v33` | eq | **chained-NEAR — LINK REALIZATION** | warrants NEAR(10) assets NEAR(12) equity | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_fx_curr_deriv_liab_v33` | fx | **chained-NEAR — LINK REALIZATION** | foreign NEAR(2) currency NEAR(8) derivative NEAR(8) liabilities | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_fx_curr_futures_v33` | fx | **chained-NEAR — LINK REALIZATION** | foreign NEAR(2) currency NEAR(4) futures | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |
| `v33_ir_ccirs_int_swap_v33` | ir | **chained-NEAR — LINK REALIZATION** | currency NEAR(4) swaps NEAR(10) interest | 0 | 0 | 2 | 0 | 0 | 0 | no | silent-other |
| `v33_ir_int_rate_futures_v33` | ir | **chained-NEAR — LINK REALIZATION** | interest NEAR(2) rate NEAR(4) futures | 0 | 0 | 4 | 0 | 0 | 0 | no | silent-other |
| `v33_ir_rate_swaps_are_v33` | ir | phrase | "rate swaps are" | 0 | 0 | 0 | 0 | 0 | 0 | no | silent-other |

**The Wave 10 read.** One of the nineteen is an existence
leaf in the control's terms: the interest-rate-collar
chain (`interest NEAR(2) rate NEAR(4) collar`) fires once
on the policy variant of the no-position arm, with the
instrument leg — the chain as written lines up inside
generated policy prose that enumerates interest-rate
instruments with no position behind them, the policy-frame
conviction shape of the prior rounds, here in chained-NEAR
form and carrying the LINK REALIZATION standing. It is the
first conviction of a delta wave leaf in its own shipping
round (Wave 9: 0 of 19). The conviction is of the chain as
a link realization, not of its operand set under any
weaker composition. One further leaf,
`v33_eq_equity_swap_fv_v33`, is a discriminator candidate
in the control's terms (silent on all 120 arm-A documents,
fires on its own-class positive arm) and assembles as a
near leg below. The remaining 17 are silent-other: they
do not fire on generated no-position prose, and — the
standing caveat, recorded with its basis — their P-arm
silence (0/10 own-class for 18 of the 19) is the weaker
observation, since the control's positive documents are
generated single-instrument prose without NEAR-chain
collocations of the Wave 10 forms; lane 13 holds the
candidate pricing of these forms on real filings this
round, and the two reads do not conflict — the control
convicts one of the nineteen, holds one as a near
candidate, and clears none of the other seventeen as
discriminators.

### Second section — the other novel leaves (497)

The 497 census adds — the v3.1 supplement's add set entire
(same vocab, same queries; every one was already
control-priced in the v3.1 or v3.2 rounds under the same
id). By class: shared 157, ir 105, fx 80, cp 76, eq 50,
cr 29. By form: AND/OR composite 204, chained-NEAR 173,
single-NEAR 99, phrase 21. Outcomes: **22 convicted, 7
near, 11 near-noclass, 457 silent-other, 0
unevaluated.** The chained-NEAR leaves price 2 convicted
/ 1 near-noclass / 170 silent on arm A — chain verdicts
carry the LINK REALIZATION standing. cp's novel set
prices nothing convicted or near (all 76 silent-other);
cr's 29 are silent-other entire, as in every prior round.

#### Convicted — the 22 (existence leaves in the control's terms)

All 22 fire on the policy variant only (0 on pure) — the
policy-frame conviction shape of the prior rounds. Every
one is a **re-conviction**: the v3.2 round's convicted
set entire, at arm-A rates identical to that round's.
This round adds no new member to the convicted set.

| leaf | class | form | A policy | split | prior |
|---|---|---|---|---|---|
| `ir_inst_tail_pack0` | ir | composite | 10 | 0/10 | v3.0 round, convicted; v3.2 re-convicted |
| `v31_pnl_hedge_ineff_v31` | shared | phrase | 6 | 6/0 | v3.1 round, convicted; v3.2 re-convicted |
| `fx_inst_broad2_pack0` | fx | composite | 6 | 0/6 | v3.2 round, convicted |
| `ir_ac_tail_pack0` | ir | composite | 4 | 0/4 | v3.0 round, convicted; v3.2 re-convicted |
| `fx_inst_zcollar` | fx | single-NEAR | 4 | 0/4 | v3.0 round, convicted; v3.2 re-convicted |
| `fx_lock_netinv` | fx | composite | 4 | 4/0 | v3.0 round, convicted; v3.2 re-convicted |
| `ir_inst_tail2_pack0` | ir | composite | 3 | 3/0 | v3.2 round, convicted |
| `eq_act_eq_collar_v28` | eq | composite | 2 | 0/2 | v3.0 round, convicted; v3.2 re-convicted |
| `eq_collar_v25` | eq | composite | 2 | 0/2 | v3.0 round, convicted; v3.2 re-convicted |
| `eq_swap_deriv_v27` | eq | composite | 2 | 0/2 | v3.0 round, convicted; v3.2 re-convicted |
| `fx_inst_tail_pack0` | fx | composite | 2 | 0/2 | v3.0 round, convicted; v3.2 re-convicted |
| `ir_inst_broad_pack0` | ir | composite | 2 | 1/1 | v3.0 round, convicted; v3.2 re-convicted |
| `sh_lc_no_longer_prob_v27` | shared | composite | 2 | 2/0 | v3.0 round, convicted; v3.2 re-convicted |
| `fx_fwd_agree_v25` | fx | composite | 1 | 0/1 | v3.0 round, convicted; v3.2 re-convicted |
| `fx_inst_fwd` | fx | phrase | 1 | 0/1 | v3.0 round, convicted; v3.2 re-convicted |
| `ir_dr_fv_hedge_swap_v27` | ir | **chained-NEAR — LINK REALIZATION** | 1 | 0/1 | v3.0 round, convicted; v3.2 re-convicted |
| `ir_fn_swaption_v28` | ir | composite | 1 | 0/1 | v3.0 round, convicted; v3.2 re-convicted |
| `ir_swaption_v25` | ir | composite | 1 | 0/1 | v3.0 round, convicted; v3.2 re-convicted |
| `sh_dr_hedg_contr_fair_v27` | shared | **chained-NEAR — LINK REALIZATION** | 1 | 0/1 | v3.0 round, convicted; v3.2 re-convicted |
| `sh_spec_trad2` | shared | composite | 1 | 0/1 | v3.2 round, convicted |
| `v31_pnl_oci_deriv_v31` | shared | composite | 1 | 0/1 | v3.1 round, convicted; v3.2 re-convicted |
| `v31_pnl_unreal_deriv_v31` | shared | single-NEAR | 1 | 0/1 | v3.1 round, convicted; v3.2 re-convicted |

#### Near — the 7, and near-noclass — the 11 (discriminator candidates)

Silent on all 120 arm-A documents. Own-class P fired / 10
for near; any-category P / 50 for near-noclass. All 18
reproduce their prior rounds' near verdicts and membership
exactly — the same sets as the v3.2 round's table (the
detail is in the raw output; the leg assembly below
carries the membership).

## Candidate legs — assembled from the convicted + near sets

In the delta form: legs named, composition stated, control
basis marked on each. Convicted legs are existence /
population-class material — control-complete, **not**
adoption candidates; they enter as named exclusions from
any usage cascade. Near legs are discriminator candidates;
every near leg is fire-shaped (its adoption price needs
EFTS hit counts lane 13 prices from this round) and is
**HELD pending the saturation/venue returns**, per the
standing commission form. No adoption pricing is attempted
here.

### Convicted legs (population-class; control-complete)

- **L-C1 — ir instrument-enumeration pack leg.**
  `ir_inst_tail_pack0` (policy 10), `ir_ac_tail_pack0`
  (4), `ir_inst_broad_pack0` (2, mixed split), and
  `ir_inst_tail2_pack0` ("rate lock" OR "forward-starting";
  policy 3, prose-only). Carried from the v3.2 round,
  all members re-convicted at identical rates. Existence
  material for ir.
- **L-C2 — ir swaption phrase leg.** `ir_fn_swaption_v28`,
  `ir_swaption_v25` (policy 1 each). Carried, re-convicted.
- **L-C3 — fx forward/broad-enumeration leg.**
  `fx_inst_tail_pack0` (2), `fx_fwd_agree_v25` (1),
  `fx_inst_fwd` (1), `fx_inst_broad2_pack0` (policy 6,
  instrument leg). Note the standing contrast: its sibling
  `fx_inst_broad_pack0` remains near (L-N2), so the
  broad-pack construction carries opposite control
  verdicts by pack membership, as in the prior rounds.
  Carried, re-convicted. Existence material for fx.
- **L-C4 — fx collar / net-investment leg.**
  `fx_inst_zcollar` (4, instrument leg), `fx_lock_netinv`
  (4, prose-only). Carried, re-convicted.
- **L-C5 — eq collar/swap enumeration leg.**
  `eq_act_eq_collar_v28`, `eq_collar_v25`,
  `eq_swap_deriv_v27` (policy 2 each). Carried, re-convicted.
- **L-C6 — value-proximity chain leg (LINK REALIZATION).**
  `ir_dr_fv_hedge_swap_v27`, `sh_dr_hedg_contr_fair_v27`
  (policy 1 each). Convictions of the link realizations
  only, LINK REALIZATION standing attached. Carried,
  re-convicted.
- **L-C7 — dedesignation-probability leg.**
  `sh_lc_no_longer_prob_v27` (policy 2, prose-only).
  Carried, re-convicted.
- **L-C8 — pnl/oci boilerplate leg.**
  `v31_pnl_hedge_ineff_v31` (policy 6, prose-only),
  `v31_pnl_oci_deriv_v31` (1, instrument leg),
  `v31_pnl_unreal_deriv_v31` (1, instrument leg).
  Carried, re-convicted at identical rates.
- **L-C9 — speculative-purpose frame leg.**
  `sh_spec_trad2` ("for speculative or trading purposes"
  AND "derivative"; policy 1, instrument leg). Carried,
  re-convicted.
- **L-C10 — Wave 10 collar chain leg (LINK REALIZATION;
  new).** `v33_ir_int_rate_collar_v33` (`interest NEAR(2)
  rate NEAR(4) collar`; policy 1, instrument leg) — the
  round's one Wave 10 conviction, a delta wave leaf
  convicted in its own shipping round. The conviction is
  of the chain as a link realization only. Population-class
  control material; **not** an adoption candidate. The
  leaf stands in the delta's register only — it is not in
  the served vocab.

### Near legs (discriminator candidates — HELD)

- **L-N1 — fx currency-notional width family.**
  `fx_curr_not` (NEAR(6)), `fx_near15_curr_notional_v26`
  (NEAR(15)), `fx_curr_not_near20_v27` (NEAR(20)).
  Carried from the prior rounds. **HELD.**
- **L-N2 — fx broad instrument pack.**
  `fx_inst_broad_pack0` (FX 1/10; its convicted sibling
  `fx_inst_broad2_pack0` is in L-C3). Carried. **HELD.**
- **L-N3 — fx year-lock loose pair.** `fx_ylock_loose1`
  (FX 3/10). Carried. **HELD.**
- **L-N4 — eq equity-linked leg.** `eq_linked_v23`
  (EQ 6/10, again the strongest own-class P response in
  the round, against 0/120 on arm A). Carried. **HELD.**
- **L-N5 — shared notional-proximity leg (near-noclass).**
  `sh_agg_notional_v27`, `gc_sh_rem_notional_m_v29`.
  Carried. **HELD.**
- **L-N6 — shared boilerplate / designation leg
  (near-noclass).** `sh_boil_cap_ftt_v27`,
  `sh_boil_trans133_v27`, `sh_era_asu2017_12_v27`,
  `sh_hedge_desig_trio_v28`, with the chain member
  `sh_dr_deriv_inst_not_v27` (chained-NEAR — LINK
  REALIZATION standing). Carried. **HELD.**
- **L-N7 — modal near legs.** `v31_mod_may_near_fwd_v31`
  (fx, own-class near, FX 1/10) and the shared pair
  `v31_mod_may_near_hedge_v31`, `v31_mod_future_near_deriv_v31`
  (near-noclass) — re-priced here with identical outcomes.
  **HELD.**
- **L-N8 — shared designation/economic-hedge pair
  (near-noclass).** `sh_asu_contr_spec` ("contractually
  specified" AND "hedging"; any-P 3), `sh_econ_hedge`
  ("economic hedges"; any-P 1). Carried. **HELD.**
- **L-N9 — Wave 10 equity-swap fair-value leg (new).**
  `v33_eq_equity_swap_fv_v33` (`"equity swap" AND "fair
  value"`; silent on arm A, EQ P 1/10, B 6). A Wave 10
  register leaf, not in the served vocab; its adoption
  price is lane 13's candidate pricing this round.
  **HELD.**

## Checklist lines (for the coordinator's return)

- v3.3 supplement — vocab claimed at 584, **649 on the
  file**: 584 is the query register's exact size (565 +
  19, delta verified; the audit's target line itself
  states `leaf_vocab.json = 649 leaves`); the vocab =
  525 register-backed + 112 `fix__` + 12 no-query, and
  is **set-identical to the v3.1 vocab** — the v3.2
  expansion rolled back entire (vocab delta +0 / −137).
  Census vs the 609 standing: **497 adds, 583 drops, 28
  renames onto 26 distinct register leaves**; `gen.*`
  drops 99 (4 survive as renames); 98 standing drops
  carry `fix__` fixture namesakes. Neither the `_v32`
  nor the `_v33` wave leaves are in the served vocab
  (59 register ids absent from it).
- `gen_*` quarantine: **verified as recorded**
  (`max_abs_diff 0.0`, s3b; panel SHA equals the audit's;
  the record carries no `state_diffs` field) and
  mechanized as prefix exclusion in vocab +
  `infer_panel.py:111` + `train_era_models.py:830` — with
  the named exception, **still open, scale halved back
  to v3.1's**: 21 `gen.*` leaves (11 standing) are
  present and feature-eligible as `fix__fix_gen.*`
  fixtures (`feature_matrix.py:236, 256`;
  `train_era_models.py:784–785, 920, 923`), which no
  prefix filter catches. Fixture ids 225 → 112, the
  exact v3.1 fixture set.
- sklearn: **0 runtime imports verified** — the sole site
  is training-only (`train_era_models.py:882`);
  `infer_panel.py`, `feature_matrix.py` and
  `validate_release.py` import none.
- Promised steps: the four adopted `ev_*` leaves are
  **still not in the register** (0 `ev_*` entries; second
  consecutive round; the v3.3 plan does not mention the
  family); Wave 10 landed at **19 of the planned ~42**
  (the audit's 32-pruned account implies 51 candidates
  and does not reconcile with the plan); the plan's ~607
  live-leaf target landed at 584 register / 649 vocab.
  Landed on the files: the NON-F546 HMM mask
  (`train_era_models.py:1114ff`), CP `soft_s1`
  (thresholds + `infer_panel.py:184, 279, 326`), and the
  `S0_ELIM -> S3_RESID` rescues (`feature_matrix.py`,
  incl. `v33_ir_w10_s0_rescue` at :670). `has_mention`
  parity landed in part: present in
  `train_era_models.py`, absent as a symbol from
  `infer_panel.py` (its form there is the
  `zero_mention_gate`).
- v3.3 mining round — Wave 10 first: **1 convicted**
  (`v33_ir_int_rate_collar_v33`, chained-NEAR, LINK
  REALIZATION, policy 1 — the first delta wave leaf
  convicted in its own shipping round), **1 near**
  (`v33_eq_equity_swap_fv_v33`), **17 silent-other**;
  all 19 register-only, none in the served vocab. Other
  novel (497): **22 convicted — all re-convictions at
  identical rates, no new member** — **7 near, 11
  near-noclass, 457 silent-other, 0 unevaluated**; legs
  L-C1..L-C10 (population-class, control-complete) and
  L-N1..L-N9 **HELD** pending the saturation/venue
  returns; adoption pricing is lane 13's this round.
- Research inventory: **no expression-bearing research
  file in the drop** — all twelve research files are
  aggregates, summaries, certification records, or job
  records, each named unrecoverable with its reason; no
  fold-in set this round; no expression invented.

## Files

- This account: `pricing/v33-supplement-mining-lane11-2026-12-06.md`
- Raw output (census detail incl. full adds/drops/renames
  and the fixture map; Part 2 evidence scans incl. the
  promised-step scans; Part 3 inventory scans; per-leaf
  rates per arm and variant, three-way split on arm A,
  per-category P counts, form and contains-flags for both
  priced sets): `pricing/old2-control-docs/v33-supplement-mining.json`
- Driver: `pricing/old2-control-docs/run_v33_supplement_mining.py`
- Inputs: `~/workspace/fiesta_delta_v33/supreme_fiesta_production_v3_3_code_and_audit.zip`
  (168,179 B, sha256 `f589401ecd474f59e…`, verified),
  extracted at `~/workspace/fiesta_delta_v33/x/` —
  `production/query_register.json`,
  `production/artifacts/v3.3/leaf_vocab.json`,
  `production/artifacts/v3.3/manifest.json`,
  `production/artifacts/v3.3/thresholds.json`,
  `production/feature_matrix.py`, `production/infer_panel.py`,
  `production/train_era_models.py`, `production/validate_release.py`,
  `production/DELTA_AUDIT_v3_2_to_v3_3.md`,
  `.plans/finished/2026-12-05-v3-3-….md`, `research/v33_*.json`;
  `~/workspace/fiesta_delta_v33/v3.3_gbdt_models.npz`
  (8,267,763 B, sha256 `2dc3eaafb8724848…`, verified);
  `~/workspace/fiesta_delta_v32/x/production/query_register.json`
  and `artifacts/v3.2/leaf_vocab.json` (delta basis);
  `harvest/query-register.csv`;
  `pricing/old2-control-docs/full.jsonl` + `texts/`.
