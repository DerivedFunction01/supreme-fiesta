# v2.9 delta vs the checklist — comparison of record

Lane 13 (register of record), 2026-12-04. Delta of record:
`~/workspace/fiesta_delta_v29/` (DELTA_AUDIT_v2_8_to_v2_9.md;
production/query_register.json, 487 leaves). Checked against
register/CHECKLIST.md. Three outcomes per claim: CARRIED (the
checklist already carries it, line cited), CONTRADICTED (the
checklist carries a local price that governs), GAP (filed as a
checklist line in this same movement).

**Basis discrepancy, recorded on the checklist's face:** the
delta certifies on Clean Gold-Only N = 4,378 filings (21,882
decided class-rows, 0 Campbell). The register stands at 7,030
decided filings / 42,229 events (catch-up 1526). Every delta
figure in this comparison and in the ledger carries the
N = 4,378 basis stamp; no delta figure is a register price.

## The 30 grammar chains (compile_grammar_chains.py; 487-leaf register)

- gc_act_we_ent_swap (tight/medium) — CARRIED in substance,
  form corrected locally. The checklist carries the
  entry-verb seed and the gentemplate cured flagship "entered
  into an interest rate swap" (53 ACT / 2 INACT / 3 EXIT), and
  the lineage's own NEAR-chain form (F-28-14
  sh_act_entered_swap_v28). Local price governs the form
  question: contiguous exact form displaces the NEAR window
  (pooled use .863 / uses .923) — the chain's NEAR(w) shape is
  the window form the rev2 pricing displaced.
- gc_ir_no_swaps_outst — CONTRADICTED. The checklist's beacon
  record prices none-outstanding forms FOR active (N1b branch
  rejected entire as INACTIVE detectors; standing finding:
  beacon absence is presence). As a lock input this chain is
  the demoted-lock class itself. Local governs.
- gc_fx_curr_fwd_contr / gc_fx_curr_hedg_fair /
  gc_fx_fwd_contr_sett — CARRIED as families, unpriced as
  chains. Local prices: gentemplate rev2 adoptions fx use/uses
  × foreign currency forward contracts (.821/.833); the
  economic/non-designated hedge content prices under the
  register's undesignated-position forms.
- gc_cp_crude_swap / gc_cp_natgas_swap — CARRIED as families.
  Local price for the natgas form: v27 shard-B adoption
  cp_natgas_swap P(ACTIVE) .917 (n = 72). The crude chain is
  unpriced locally as a chain.
- gc_eq_warr_acct_liab / gc_eq_warr_not_idx /
  gc_phr_eq_downrnd / gc_phr_eq_fix4fix — CARRIED, and locally
  priced by rule: the R-B2 anchor-classification line (the
  catch-up 1513 ruling; specimens 882291, 813716, 1211805,
  1236275) prices exactly this population — a liability-
  carried, non-indexed warrant/conversion feature is eq
  ACTIVE_YE. The delta's rescue direction agrees; the local
  rule price governs.
- gc_phr_modal_may (fp_guard) — CARRIED: modal/infinitive
  forms are fenced to the potential surface on the checklist
  (entryverb tense split; J-P1; the Gate-7 banned-bare-modal
  rule transferred at rev2).
- Dynamic-year chains — CARRIED in principle: year-lock is a
  rev2 schema field (year_lock_scope), and the lock rule (the
  filing's own year in the assertion's date position) is a
  standing checklist line.
- GAP — gc_pas_swaps_term (passive termination voice): the
  checklist prices termination through the J-T junctions and
  the rejected beacon EXITED branches; a passive-voice
  termination chain is not separately priced locally.
- GAP — gc_phr_part_term / gc_phr_cp_exc_trap
  (partial-termination and exception-trap guards): unpriced
  locally as chains; the register prices EXITED on itemized
  books, not on partial-termination phrases.
- GAP — gc_phr_month_may (the May/month disambiguator as an
  active signal): no local line.
- GAP — gc_sh_rem_notional (remaining-notional chain): no
  local line.

## S0/S1 demote / rescue rules (feature_matrix.py)

- v29_ir_s1_demote — priced per leg by lane 14's guard-fix
  fragment (`c4b06ca4`, checklist lines V29-1…V29-3): the
  no-swaps-outstanding leg ADOPTED (its decided population is
  91.9% INACTIVE of 1,193 — the lock over-fires; demotion is
  the local price too); the closure/expiry extension REJECTED
  (the form prices 79.9% usage-bearing); the B1b branch-wide
  leg REJECTED as coded (no impurity condition in the code).
  This refines the chain verdict above: as an S1_LOCK input
  the no-swaps form is demote-adopted, which is consistent
  with the CONTRADICTED verdict on the chain as usage
  evidence — absence is not usage in either direction.
- v29_cp_s1_demote — priced per leg (V29-4…V29-6):
  cp_t2_beacon_lock's utility-marketing leg REJECTED (co-fire
  population 61.4% ACTIVE of 44; v2.8's conditioned demotion
  of the same lock prices a different subpopulation and
  stands); cp_k9_band_lock and cp_4to8_csa_nopo_lock
  HOLD-BY-GAP — the gap is now priced precisely: k_rc counts
  the delta's own leaf set and no local per-filing leaf
  vectors exist; the nopo lock's population is locally empty.
- v29_cp_s0_rescue — REJECTED entire (V29-7): crude/natgas
  swap forms land on live books at 94.3% of 158 decided
  firings, and the 10 INACTIVE specimens read in full carry
  zero eliminated-true-usage specimens; the mod09-era seat
  leg likewise has no local specimen. The delta's 4-of-16 FN
  record is quoted as its record and does not transfer.

## Per-class pipelines (train_era_models.py)

- CONTRADICTED as a model-level claim, filed as a GAP for
  pricing. The checklist's standing model verdict (A6) is one
  pooled model with era features — per-era branches win no
  class, and the delta's fixed blend is not reproduced at any
  k. Per-class feature scoping is a different axis the local
  record does not price. On the delta's own certification,
  the macro gain is +0.0080 (98/150 folds) and four of five
  per-class bootstrap CIs cross zero (IR, CP, EQ, CR); only
  FX's CI excludes zero ([+0.0016, +0.0616], McNemar
  p = 0.0385). No checklist line adopts per-class pipelines;
  the claim stands as an unpriced GAP against the A6 line it
  would have to displace, basis N = 4,378.

## Certification suite and release gates

- CARRIED as method: strictly nested paired CV with
  bootstrap CIs and McNemar is a stronger certification form
  than the register's split-half admission for model-level
  claims; the methods ledger notes it as the form a future
  model-level re-price should carry. The headline macro gain
  is NOT carried as a ledger price (basis above; CIs above).
- CARRIED as the delta's own record: 7/7 release gates PASS,
  487/487 leaves Gate-2/Gate-7 clean, the live panel
  SHA-256-verified, gen quarantine max_abs_diff = 0. The
  checklist's Gate-7 line already carries the validator
  transfer these gates exercise.

## Net

Of the delta's material claims: the chain families are
carried in substance with local prices governing the form
questions; one chain is contradicted outright
(gc_ir_no_swaps_outst); the S1 demote rules are the
checklist's own demotion record operationalized, except two
cp locks the ledger never carried — the gap the owner named,
now filed. The per-class pipeline claim stands unpriced
against A6. Every figure above carries the N = 4,378 basis.
