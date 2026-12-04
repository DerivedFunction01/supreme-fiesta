# Checklist extraction — lane 11 domain (generator / non-use)

For lane 13's assembly of register/CHECKLIST.md (plan
pricing/programme-checklist-plan-2026-12-04.md, 7211337b).
Each line: item — verdict/state — price — register basis —
source commit. STALE flags prices whose basis is >1,000
decided keys behind the current register (decided 6,986 at
catch-up 1523, 2026-12-04; 6,671 at catch-up 1387).

## Entryverb family (family 1, phrase decomposition)

Source: pricing/family-entryverb-2026-12-03.md, commit
1c17f058. Basis: register evidence over chain heads priced
2026-12-03 (decided ≈ 6.5k — not stale). Body scoring:
lane 14 fragments db7aa459 (shard B) + shard A on rd3.

- Anchor tense split — past "entered into" 420 INACT / 473
  ACT / 79 EXIT; present "enters into" 73/251/22 (evidence
  basis). The inflected forms carry the usage family.
- Infinitive "enter into" 436/67/18 — FENCED to the potential
  surface (capability prose), not a usage realization.
- Exact seed-shape leg ("entered into an interest rate swap
  agreement" shape) 3/73/8 — 96% ACTIVE: the family's
  precision leg.
- "entered into an interest rate" exact 20/90/11.
- Pairwise legs are class-only (verb NEAR(4) core is
  ir-concentrated on both states) — no state price claimed.
- Slots per class: cr near-pure on evidence (31/36 ACT) —
  REVERSED on bodies (lane 14 shard B: ev_slot_cr REJECT at
  zero/inert body yield; adjudicator-quote effect); fx
  159/210 in-class; cp slots split by name (forward forms
  shared with fx); eq weak by construction.
- Fences: bare-agreement NOT REJECTED as a cut (fires the
  seed form itself, 171 ACT). ev_fence_force REJECT as NOT
  leg on bodies (3 of 4 on-frame gold hits usage-bearing).
  ev_fence_merger / ev_fence_credit_facility REJECT (inert).
  ev_fence_slot_negative priced-by-absence (true zero).
  ev_slot_fx / ev_slot_cp_futures HOLD-BY-ERROR-GAP (their
  recorded zeros are not zeros; 500'd forms).

## Gentemplate rev1 — dimension pricing

Source: pricing/family-gentemplate-2026-12-03.md, commit
0c9d9d26; correction 2f72ca39. Basis: register evidence,
ACTIVE heads 5,058, priced 2026-12-03 (not stale). 234
leaves: 54 attested / 180 generated-unattested.

- Verb dimension (NEAR-window form): enters into .741, uses
  .764, utilizes .676, entered into .586 ACTIVE share; bare
  use .175 / hold .126 / purchase .228 collapse.
- CORRECTION (2f72ca39, from lane 14's rev2 shard-A body
  pricing 0811ebd6): in contiguous exact form use/uses carry
  (pooled .863/.923) — the bare-use collapse was the window
  form's, not the lexeme's. Collapse stands for
  hold/holds/purchase/maintain (near-absent as exact phrases,
  on-frame n ≤ 25 each).
- Phrase dimension alone is class context: ir .541, fx .570,
  cp .389, cr .239, eq .280 — realization lives at the
  verb × phrase intersection.
- Adverb lock is a state-neutral form gate: currently-locked
  statements .097 ACTIVE (locked statements include the
  non-use attestations).
- Subject is context, never crossed.
- Generator form defect: entry-verb × bare-plural crossings
  unattested (attested shape singular+article) — cured in
  rev2.
- Body counts (lane 02, rev1 shards): counts CLOSED; one
  error cell (gt_ir_uses_interest_rate_caps, 10-Q 2021)
  cured by date-split recount = 21, correction travels with
  the recount's collection.

## Gentemplate rev2 (A4)

Source: pricing/family-gentemplate-rev2-2026-12-03.md,
commits 1452e556 + corrections 299a4ff2. Basis: register
evidence priced 2026-12-03 (not stale). 253 leaves, 68
attested, 253 unique ids.

- Schema adopted (R-01): era_scope, year_lock_scope,
  slice_id, role, pack_group on every leaf + attested/
  generated provenance.
- Validators ported and FIRED: 12/265 first-pass leaves
  convicted (8 eq "equity contracts" dropped unbounded;
  2 axis-B NEAR dropped as anti-bleed mis-crossings; 2
  axis-C fragments re-formed AND-bound); 0 failures after
  dispositions — the schema changes what compiles.
- Axis B (P&L mechanics, 16 leaves): hedge ineffectiveness
  52 ACT / 0 INACT; not-designated 23/0; unrealized loss
  23/4 — named chain intersection/corroboration material,
  not standalone realizations (lane 14 placement call).
- Axis C (AOCI mechanics, 10 leaves): reclassified from
  aoci 32/8/7; reclassified from accumulated other
  comprehensive 6/0; ineffective portion 19/2 (fragment).
- Alias axis (9 leaves, 10 forms): introduction AND alias,
  document-level binding; evidence-unattested by
  construction; prices from body counts alone. Id collision
  cured 299a4ff2 (cp pair merged at 4,206 on the first form;
  second form fired separately).
- Cured flagship: "entered into an interest rate swap"
  53 ACT / 2 INACT / 3 EXIT.
- Shard-A chain pricing (lane 14, 0811ebd6; 127 usage-axis
  leaves, sets entire, 51,075 hits): adopt 5 / reject 34 /
  hold 53 / hold-by-gap 35. All 5 adoptions attested use/uses
  forms (ir uses/use × interest rate swaps .939/.890; ir
  uses × swap agreements .960; fx use/uses × foreign
  currency forward contracts .821/.833). Suffix costs ~.08,
  does not collapse (bare .914 vs suffix .829).
  Generated-unattested crossings price real pooled (.803,
  n=76), none reaches adoption mass singly. Family prices
  ACTIVE_YE only (585 ACT / 15 EXIT on-frame); no EXITED
  price claimed. Shard B (axes B/C, lock, entry, alias)
  prices on its hit sets landing.

## Locked non-use phrases and the NEAR fallback

Source: pricing/nonuse-chains-beacon-2026-12-02.md (commit
70f987ed) and the chain accounts. Basis: priced 2026-12-02
— STALE (register has since grown >1,000 decided keys;
lines enter the re-test queue).

- Non-use chain: L0 beacon → L1 class context → L2 state
  realization → L3 anchor-date → L4 attestation; junctions
  J-N1 (ZERO branch eliminated under R-B3 v2 — INACTIVE
  rests on whole-document read attestation, not a zero
  leaf), J-X1/J-X2 cross-chain gates. STALE basis.
- Locked form rule (owner, from the cascade work): a good
  contiguous phrase is locked by a present-usage anchor —
  the filing's own year in the assertion's date position,
  or a present-usage word (now, currently, presently). A
  phrase with neither lock is a population leaf, not a
  locked form.
- NEAR is the fallback for an interrupted construction
  only, terminal token a priced class anchor; a
  grammatically zero-distance construction is an exact
  phrase leaf. NEAR width prices the interruption.
- Termination chain junctions J-T1/T2/T3 and potential
  chain J-P1 stand as filed at 70f987ed. STALE basis.

## Definitional burden forms (J-B1) and the v2.7 delta test

Sources: pricing/nonuse-chains-boilerplate-2026-12-02.md
(commit daa2c662); pricing/v27delta-chains-test-2026-12-03.md
(commits d400b75c, sentence leg d98cf780). Bases: boilerplate
chain priced 2026-12-02 — STALE; delta test priced
2026-12-03 on the FP-guard sentence frame (150,754 sentences
/ 1,580 definitional) — not stale.

- Boilerplate/standards chain is a genre chain realizing no
  state. J-B1: definitional/policy/standards branches priced
  per basis, never pooled. J-B2: position-surface fork.
  J-X3: cross-chain gate, attestation exit to non-use at
  J-N1. Strip combination A1 × t=0.90 is candidate of record
  (cost 0 / value 7; adopted form cost 0 / value 8). STALE.
- sh_def_non_deriv — ADMITTED as J-B1 burden candidate at
  eq/ir (61 INACT / 8 ACT evidence; tracks the R-B7 ground);
  genre only, never a state form. Sentence leg: 0/10 def
  fires — stands on the register basis alone.
- ir_def_swap_agree — sentence leg 40 def / 50 nondef fires:
  RAISED to admitted ir definitional form (~42× the 1.05%
  definitional base rate). Its basis: the definitional
  sentence frame (lane 03 emit, FP-guard cells), not the
  register at large.
- fx_def_curr_is — REJECTED (0/147 sentence leg; its
  evidence hits are the register's own absence prose).
- cr_def_cds_is — 0/60: re-based to cr class context.
  eq_def_warr — 0/3: downgraded to candidate.
- sh_boil_legal_deriv — ADOPTED as window-level legal-genre
  burden (73/0 evidence). sh_boil_trans133 declined
  (NOT-context stands). sh_boil_cap_ftt declined for J-B1
  (it is the potential chain's J-P1 form, already homed).
- K-hop on the non-use chain: admitted as link realization
  form only (hop-2 for interrupted constructions, terminal
  token a priced class anchor); not a spine form, not a
  state link.
- N1c physical-contract branch (commit daa2c662): leg A
  8 INACT / 15 ACT / 0 EXIT on 23,225 chain heads; NPNS
  combination REVERSED on specimen read (all 3 INACTIVE
  hits negated/absent elections) — true election-grounded
  INACTIVE through the family = 0; verdict: routing branch
  at J-N1, not an absence realization; election is
  contract-scoped under R-B9. STALE basis (2026-12-02).
- Lane 14 physical-contract intake (commit 035cf051): class
  cp, 10 forms / 7 stems, queued to this seat's branch —
  priced with the N1c account. STALE basis.

## Addendum — fiesta generator lineage (full-source sweep,
owner expansion 2026-12-04)

Grouped by intent; era tags in the register's era vocabulary
(pre2001 / fas133 / fas161 / offsetting / asu — SFAS 133
effective FY2001 made recognition + hedge-accounting grammar
the filing's derivative language; FAS 161 (2009) expanded
tabular disclosure; ASU 2011-11 offsetting (2013) the netting
grammar). Source register for R-01..R-03:
pricing/v28-deep-research-register-2026-12-03.md.

### Intent: generate candidate leaf forms by crossing

- old2 grammar `[DESCRIPTOR] [BASE] [SUFFIX]`
  (acct-cik document/phase_overview.md) — the ancestor both
  the delta catalog and lane 11's gentemplate descend from;
  lane 11 prepends subject/adverb/verb slots. Era: all —
  a grammar, not a regime form.
- gentemplate rev1 uniform crossings (234 leaves, 180
  generated-unattested crossed with no plausibility prior) —
  ABANDONED as a generation form in rev2: crossings without
  attested inflection manufacture the collapsed half (bare
  use/hold/purchase at .126-.228 ACTIVE vs inflected
  .586-.764). Reason in the evidence's terms: morphology
  carries, the lexeme does not.
- Entry-verb × bare-plural crossings — abandoned at rev2
  compile (unattested shape; attested form is
  singular+article). Era: all.
- eq "equity contracts" crossings (8 leaves) — dropped at
  rev2 compile under the census bound (unbounded population,
  Gate-7 form). cr/eq bare-"swap" NEAR crossings (2) —
  dropped as anti-bleed mis-crossings (bare swap is no cr/eq
  anchor, R-B12 analogue).

### Intent: generate documents, not leaves

- acct-cik old2 `generator2.py` — document-from-state
  generator (ScenarioBuilder: company archetypes →
  exposures → instruments with histories → narrative + typed
  evidence objects; GENERATION_PROBABILITIES table;
  hedging_propensities per archetype). ABANDONED as a leaf
  source: it is a synthetic-filing generator, not a leaf
  generator (R-03), and its archetype probability tables are
  unprovenanced (SPEC §1's standing objection) — they do not
  transfer as priors. Two of its forms DO transfer:
  (i) defined-term aliases via `_create_contextual_alias`
  — became gentemplate rev2's alias axis (introduction AND
  alias, document-level binding); (ii) instrument histories
  with gaps (`_create_instrument_with_history`) — the
  generative shape of the EXITED/INACTIVE year-sequence
  question, already-homed in substance via SPEC §1's
  loose-entry taxonomy. Era: archetypes are era-blind;
  histories bind where the regime changes the narrative
  grammar (fas133 adoption language is pre-2001/early-133
  only).

### Intent: compile a curated catalog (the delta line)

- v2.7 delta `build_leaves` line — leaves authored by
  research waves into a catalog on a curator's say-so plus
  count-first verification; no attested/generated
  provenance distinction. Superseded by the v2.8 compiler
  form (R-01).
- v2.8 `production/build_leaves.py` (867 lines) — compiler +
  validator over the catalog (LeafSpec; compile_leaves
  packed/unpacked/hybrid, OR-packing under an 8,500-hit cap;
  validate_efts_syntax; Gate 7 validate_checklist with the
  per-class token map and banned bare modal phrases in
  active roles). TRANSFERRED at gentemplate rev2: the leaf
  schema fields (era_scope, year_lock_scope, slice_id, role,
  pack_group) and the Gate-7 validators, which fired
  (12/265 convicted). Era fields bind at fas133/fas161:
  era_scope is where a form's regime validity is stated.
- The delta's hard locks — ABANDONED by the delta itself
  (DELTA_AUDIT v2.7→v2.8 §2, surgical precision-audit
  demotions to S3_RESID): cr_t2_beacon_lock (46.2% ACT),
  eq_corp_notional_lock (35.3%), fx_3plus_k4_lock (63.7%),
  non-pure fx_t2_beacon_lock (80.5% overall / 66-69% on
  closing rows), eq_v22_liab_or_trs_lock post-2012 non-pure
  (48-59%), ir_t1_beacon_lock with ir_clos_swap_exp_v26
  (47.6%), ir_t2_beacon_lock in fas161 (50.0%),
  cp_t2_beacon_lock with sh_tbl_loc_bs_v27 (69.2%),
  cr_t1_beacon_lock combos (33-63%); leaky refusals
  exch_bd_excl (45.0% ACT ir / 60.0% eq) and rc_neg_refuse
  on eq (57.1%) demoted likewise. Reason, in the audit's
  terms: a lock whose ACTIVE share sits at a third to
  four-fifths is a population feature wearing a lock's
  name — the same conviction this programme's beacon
  finding states (beacon absence forms rate FOR active).
  Era binding named in the demotions themselves: ir_t2 in
  fas161, eq_v22 post-2012 (offsetting era).
- The delta's fixed 0.70/0.30 era blend — not reproduced
  anywhere in this programme (checklist standing finding;
  era wins at leaf level, one pooled model with era
  features at model level).

### Intent: factor by discourse function

- Delta Wave-5 taxonomy (72 candidates, axes A-F) —
  factored by discourse function where gentemplate rev1
  factored by statement slots. Axes B (P&L mechanics) and
  C (AOCI mechanics) had no gentemplate counterpart and
  were ADDED at rev2 (16 + 10 leaves, prices in the rev2
  section above); its #1 new IR feature
  (sh_act_entered_swap_v28 = entered NEAR(4) into NEAR(8)
  swap) is lane 11's entry-verb seed in NEAR-chain form —
  independent corroboration of the morphology verdict from
  a different gold. Termination axis overlaps lane 10/11
  sets already priced here (not re-imported).

### Deep-research items R-01..R-03, with grades

- R-01 (build_leaves is a compiler + validator, not a
  crossing generator; transfer = schema + validators) —
  grade: test-candidate; falsifier STATED AND RUN at
  gentemplate rev2 (schema adopted, validators fired
  12/265, 0 failures after dispositions) — the candidate
  survives its falsifier on this programme's register.
- R-02 (Wave-5 factored micro-primitives; axes B/C new) —
  grade: test-candidate; axes B/C priced at rev2 (evidence
  prices in the rev2 section); the factorization stands as
  rev2's generation checklist.
- R-03 (generator2 is a document-from-state generator;
  alias + history forms transfer, archetype priors do
  not) — grade: test-candidate (alias forms only); alias
  axis built at rev2 and priced from body counts alone
  (10 forms, id-collision cure 299a4ff2); history/archetype
  machinery already-homed via SPEC §1.
