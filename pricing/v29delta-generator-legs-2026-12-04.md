# v2.9 delta — generator legs judged against gentemplate rev2

Lane 11 fragment for the coordinator's v2.9 commission
(2026-12-04). Delta at ~/workspace/fiesta_delta_v29
(production/build_leaves.py 898 lines; compile_grammar_chains.py
161 lines; DELTA_AUDIT_v2_8_to_v2_9; research
v29_s9_live_efts_count_audit.json; finished plan
2026-12-03-v2-9-grammar-chain-compiler-and-eq-precision-pass).

## What the v2.9 generator legs are

build_leaves.py v2.9 is the v2.8 compiler carried forward
intact — no v2.8 leaf ids were removed (id-set diff is
additions only); the growth is the grammar-chain leaves and
per-class feature scoping. The new machinery is
compile_grammar_chains.py: a 7-slot clause grammar
([Subject/Polarity] → [Adverb/Modality] → [Verb] → [Risk
Prefix] → [Derivative Core] → [Suffix] → [Context] — the
gentemplate slot factorization plus polarity and context)
compiled into 2-hop and 3-hop NEAR(w) sub-chains over tight
(w=2-3), medium (4-6) and wide (8-10) tiers: 43 skeletons ×
tiers = 108 compiled candidates, Gate-7-audited in the
compiler (0 violations, incl. zero bare "commodity" in cp).

Selection was a three-stage funnel, not the compile: (1)
offline stream-scan ablation over the delta's clean gold
(N=4,378) scoring each chain on its trigger-combination fix
rate and choosing the optimal window w* per chain, shortlist
~55-75; (2) live EFTS count-first audit, band
50 <= hits <= 25,000 (s9 record: 60 audited, 46 in band,
14 TOO_LOW, 1 HTTP error); (3) nested-CV pruning in the
model pass. 30 leaves stand live: 20 gc_ chains from the
compiler plus 10 gc2_/gc3_ chains (forward-starting swaps,
economic/non-designated FX hedges, embedded FX derivative,
not-hold-derivatives guard, EQ derivative-liability fair
value, stock index futures, warrant fair-value changes,
embedded conversion bifurcation, no-longer-reclassified).

## The judgment: complement, with one genuine beat

The compiler's grounding discipline beats rev2's at the
front of the pipeline and loses to it at the back.

Where v2.9 beats rev2: skeleton selection is failure-mode
first. Before compiling anything, the delta ran trigger-
combination forensics over its incumbent model's
out-of-fold errors — which leaf/branch conjunctions produce
confident FPs and FNs — with verbatim 10-K snippets exported
per cluster, and every grammar chain maps to a named failure
mode (partial termination tripping an exit leaf; month-May
tripping the modal guard; generic warrant leaf firing
without a scope-exception counter-signal). Rev2 generates
the grammar's full crossing and lets compile validators and
after-the-fact pricing sort it out; nothing in rev2 targets
a construction at a measured failure, and rev2's window
widths are fixed tiers priced afterward where v2.9 picks
w* per chain by ablation. Adopt into the gentemplate line:
forensics-first skeleton selection and per-form width
ablation.

Where rev2 beats v2.9: everything after the count. The
delta's "Gate-7-clean live verification" certifies syntax
and a count band (53 <= hits <= 1,577 on the live leaves) —
population, not precision. No chain carries a body-read
price, a state price, or attested/generated provenance;
chains enter as model features on the delta's own gold
(N=4,378 clean, 0 Campbell per the audit's corpus line)
and are kept or pruned by nested-CV movement of ±0.00x,
which at EQ is a wash (nest30 delta -0.0002, McNemar
p=1.0000). On this programme's discipline a form is priced
by bodies against the register before it is a form; the
v2.9 chains are unpriced candidates here, however clean
their compile. One further discipline clash: several tight
chains are grammatically zero-distance constructions
compiled as NEAR chains (gc_ir_no_swaps_outst tight =
no NEAR(3) swaps NEAR(2) outstanding) — under the owner's
lock rule those are exact-phrase leaves with NEAR only as
the interrupted-construction fallback, and the count band
cannot tell the two apart.

Net: adopt the front (forensics, w* ablation), keep rev2's
back (provenance, body pricing, chain placement). The 30
chains enter this programme, if at all, as candidates for
lane 14's chain pricing, not as priced forms.

## Chain constructions with no rev2 counterpart

- Voice-order pairs: active and passive as separate chains
  (we entered / swaps were entered; we terminated / swap
  was terminated). Rev2's template is voice-blind — the
  subject slot never orders the verb.
- Modal-May vs month-May separation as a dedicated family
  (we may enter / company may utilize as fp_guards against
  ended May 31 / effective May as active signals). Rev2
  fences capability prose through the infinitive and bare
  forms; it has no May/modal chain set.
- Year-tied dynamic chains: {fy} / {fy_prev} / {fy_fut}
  tokens resolved per filing year inside the chain
  (terminated {fy} swaps; outstanding december {fy}).
  Rev2 carries year_lock as a leaf field, never as a chain
  token.
- Exit decomposition by subject-tied quantifier: full exit
  (terminated all / no outstanding / matured / settled)
  vs partial-exit guards (terminated certain / portion,
  remaining notional) vs residual-amortization guards
  (unamortized swaps amortized; AOCI reclassification on
  terminated swaps as INACTIVE-side fp_guards). Rev2 has
  no exit-quantifier family; its termination material is
  the delta-imported axis priced as corroboration.
- ASC 815-40 disambiguator phrase chains ("down-round" AND
  "derivative liability" AND "ASC 815-40"; "fixed-for-fixed"
  AND "ASC 815" AND "variable number of shares") — standard
  citations as chain terminals. No rev2 counterpart.
- EQ scope-exception guards as chains (warrants equity-
  classified no-remeasurement; FVO not bifurcated; forward
  sale classified equity) — the R-B2 classification split
  expressed as hit-side guards. Rev2 prices the split only
  through register reads.

## Rev2 forms the delta lacks

- Alias axis: introduction-bound defined terms. The v2.9
  compiler has no alias binding; alias-only position
  sentences are as invisible to its chains as to v2.8's.
- Attested/generated provenance on every leaf (rev2's
  register carries it; the delta's catalog still enters
  leaves by wave plus count verification).
- The suffix dimension as a priced axis (delta cores are
  bare; rev2 measured the suffix cost at ~.08 without
  collapse).
- Definitional-burden forms (J-B1 family): the compiler's
  only burden is gc_phr_modal_may's category tag; there is
  no genre/burden role in its chain schema.
- Subject priced as context across forms (the compiler's
  subjects are fixed tokens inside skeletons: we / company).

## Dropped and shelved between v2.8 and v2.9 (dispositions)

- 88 of 108 compiled candidates are not live leaves.
  Disposition: shelved by the selection funnel, not
  convicted — 14 named TOO_LOW in the s9 audit (under the
  50-hit floor, incl. both tiers of terminated-all-swaps,
  swaps-matured, terminated-certain/portion, the modal-May
  guards, warrants-expired and warrants-exercised/expired);
  the remainder fell at the ablation shortlist or the
  nested-CV prune. They stand in compile_grammar_chains.py
  as compiled-but-unselected; no per-candidate price exists
  on any register.
- Two phrase chains shelved entire: gc_phr_modal_may
  ("we may enter into" OR "we may utilize" OR "may from
  time to time" — the burden form of the modal family) and
  gc_phr_month_may, gc_phr_cp_exc_trap, gc_phr_eq_fix4fix;
  only gc_phr_eq_downrnd and gc_phr_part_term stand live
  of the six compiled.
- The wide tier (w=8-10) produced no live leaf: every live
  gc_ chain is tight or medium. The compiler still emits
  wide variants; the funnel has now twice (tiers priced in
  rev2 shard work, widths ablated here) found the wide
  window unemployable as a form.
- feature_matrix surgical demotions (not deletions):
  v29_ir_s1_demote (weak ir S1_LOCK rows on combined 10-Ks
  or firing the no-swaps-outstanding chains demoted to
  S3_RESID), v29_cp_s1_demote (cp_k9_band_lock,
  cp_4to8_csa_nopo_lock, utility-marketing cp_t2_beacon_lock
  demoted), v29_cp_s0_rescue (cp_4to8_mod09_era_po_unmet and
  crude/natural-gas S0_ELIM rows rescued to S3_RESID).
  The lock-demotion direction continues the v2.8 audit's:
  locks keep failing their precision audits and are demoted
  to features, never repaired as locks.
- No v2.8 leaf, schema field, or validator was dropped in
  build_leaves v2.9.

## Checklist lines (for lane 13's assembly)

- v2.9 grammar-chain compiler — 108 candidates compiled
  Gate-7-clean from 43 skeletons; 30 live after ablation +
  count band (50-25,000) + nested-CV prune; chains unpriced
  on this programme's register (delta gold N=4,378, 0
  Campbell) — candidates for chain pricing, not forms.
  Source: fiesta_delta_v29 compile_grammar_chains.py +
  DELTA_AUDIT_v2_8_to_v2_9.
- Forensics-first skeleton selection + per-chain width
  ablation (w*) — ADOPT into the gentemplate line (beats
  rev2's generate-then-validate at the front of the
  pipeline).
- Voice-order chain pairs; May modal/month family;
  year-tied dynamic {fy} chains; exit-quantifier family
  (full / partial / amortization guards); ASC 815-40
  disambiguator phrases; EQ scope-exception guards — no
  rev2 counterpart; candidate families, unpriced here.
- Wide NEAR tier (w=8-10) — no live leaf in v2.9; second
  independent failure of the wide window as a form.
- 88 compiled-but-unselected chains — shelved by funnel
  (14 named TOO_LOW in the s9 audit), not convicted; no
  price on any register.
- v2.9 lock demotions (ir/cp S1 locks to S3_RESID;
  cp S0 rescues) — the delta's locks continue to demote
  to features under precision audit; none repaired as a
  lock. No v2.8 leaf or validator dropped in v2.9.
