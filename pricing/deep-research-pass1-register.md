# Deep research pass 1 (Pole T) — live-test register over the programme residual

Findings first. The pass produced five gate-passing candidates that are not in the
incumbent record, two of them census-verified at this seat before delivery:

1. **The unresolved residual is denominated wrong.** Priced on entry events it reads
   596; the live residual is **78 chain heads over 17 filings** — 498 of the 596 events
   sit on keys whose head is already decided. The capture queue's true size is 17
   filings, and the all-five-decided count reconciles exactly: 2,401 filings carry all
   five heads, minus the 17 with an unresolved head = the register's 2,384.
2. **Most historical unresolved keys were cured without any capture.** Of 443
   UNRESOLVED→decided chain transitions, 268 are on the same accession vs 145 on a
   different one, and 159 superseded events terminate at ACTIVE_YE heads. The dominant
   cure route was re-read under a relaxed cap on evidence already held — "capture debt"
   mislabels the majority component; it is a cap-rule / read-depth debt.
3. **The cr lifecycle is truncated at both ends** — the one candidate two independent
   lanes derived from disjoint material. Entry: cr ACTIVE (175 events) is entered only
   on slot-corroborated structure (notional in 119/175), and missed cr positions live
   outside derivative notes (commitments-and-contingencies note, MD&A credit-risk
   section, Item 1 business text — verified on 835324, 811830, 29646), where
   derivative-keyed retrieval cannot see them. Exit: cr ACTIVE:EXITED is 22:1 against
   ir's 11:1, and no panel cross-check exists for cr (or eq) to force a second look.
4. **EXITED_YE undercounts designation exits.** dedesignated=true rides on 51 events:
   40 ACTIVE_YE, 10 UNRESOLVED, **1 EXITED_YE** (census-verified at this seat). The
   state as constituted counts position-termination exits; designation exits are filed
   as ACTIVE+dedesignated and no evaluation surface reads them as exits.
5. **Three of trace 2's separate causes are one family.** Registrant-scope FP (A, 25),
   exhibit-absent FN (F1, 27) and cross-class bleed (C, 4) are the same relational
   shape at three grains — evidence correctly read but belonging to a different unit
   than the row (registrant / document / class). Trace 2 already cross-lists the same
   CIKs (106170, 23426) under both A and C as "overlap"; the family form prices them
   once: 56 of 151 binary errors (37%) under one attribution mechanism.

Also carried below: the read-and-capped vs unread split of UNRESOLVED, the
denial object-phrase partition, the filing-grain recount of the error mass, and a set
of plausible-but-unpriced candidates whose falsifier checks are the depth-2 work —
including one that bears directly on the programme's priced first fix: shipping
EX-13 exhibits into packets is predicted to import a new FP class from the exhibits'
own group-level boilerplate, so the fix's yield should be priced on both directions
before it fires.

## Intake and pole

- Pole T. Corpus: the gold register (`register/knowns.csv`, catch-up 249 state) and
  the pricing/mining record (`pricing/calibration-trace-1.md`,
  `calibration-trace-2.md`, `nonuse-gap-pricing.md`, `precision-pricing-rule.md`).
  Gold is in scope as oracle — the routing condition that puts this under deep_research
  Pole T rather than scoped_open_research alone.
- Question: what structure in the programme's residual — stage-vs-gold disagreements,
  the unresolved mass, the thin cells — is not named by the incumbent taxonomy
  (trace-2 causes A–H / F1–F3, the NU-1 apparatus, the capture-debt reading)?
- Pricing buckets (the register's own): risk class (ir/fx/cp/cr/eq) × direction
  (false present / missed present / EXITED / UNRESOLVED), counted in cells, events,
  chain heads and filings as each candidate's grain requires.
- Decision the result changes: what the bake-off and the capture/cure queues treat as
  their residual — its size, its cure routes, and which error mechanisms a fix must
  flip. Adoption surface: lane 13's intake; nothing in this register is adopted,
  built, or commissioned by the pass itself.

## Bound (carried in unchanged)

- Depth 1. Budget: this session; census and checks over files already held; no new
  venue fires, no OpenRouter spend. (Azure-oasis-52 stood idle and available
  throughout; a depth-2 pricing leg is its natural load.)
- Stop condition: every residual cluster of size ≥5 priced in the buckets above or
  named as a singleton; generation by ≥2 independent lanes on disjoint slices.
- Census discrepancy recorded per the skill: the residual's own population figure
  moved under census — UNRESOLVED is 596 events but 78 heads (candidate 1). The
  censused population is what is priced below; every other term of the bound stands.

## Census

- Register: 16,399 entry events; 12,005 unique (cik × fiscal_year × risk_class) keys;
  2,401 filings with all five class heads; 2,384 with all five decided.
- Decided events by state: INACTIVE 12,580; ACTIVE_YE 2,975 (ir 964, fx 818, cp 620,
  eq 398, cr 175); EXITED_YE 248 (ir 90, fx 71, eq 42, cp 37, cr 8).
- UNRESOLVED: 596 events (540 plain + 56 prose, 14 reason strings) → 78 heads over
  17 filings; 498 events superseded by decisions (332 INACTIVE / 159 ACTIVE / 7 EXITED
  at head). Era of plain events: 2001–2009 = 313 (58%), pre-2001 = 30.
- Calibration residual (traces 1–2): 3,146 scored cells, 185 disagreements — 151
  binary (65 FP, 86 FN; span coverage 145) + 34 gold-EXITED with no stage form.
  Misses: 80/86 peak below 0.30, none in 0.30–0.70. Top-band (≥0.90) agreement 93.7%.
- dedesignated=true: 51 events — 40 ACTIVE_YE, 10 UNRESOLVED, 1 EXITED_YE.
- 89 keys carry >1 distinct decided state across their chain (supersession traffic;
  the head is single-valued — see the label-multiplicity note under relabels).

## Residual inventory (generation input)

Primary residual, two slices:
- Slice A (calibration): the 151 binary errors with trace-2's cause counts — FP:
  A registrant scope 25, B window-no-position 26, C cross-class bleed 4+, D
  tense/modality 8, E gold-side 2. FN: F1 exhibit absent 27, F2 span starvation 15,
  F3 span misalignment 34, G criteria-vs-register 2, H undecidable-in-window 8.
  Span-supply causes are 76/86 misses (88%); ~85% of binary errors had the deciding
  fact outside the evidence shown.
- Slice B (unresolved / thin): the 596-event UNRESOLVED mass and its reason forms
  (EX-13 delegation, amendment-only captures, document-set limits, one temporal
  case); cr's thin cells (ACTIVE 175, EXITED 8, INACTIVE 2,976 — the largest
  INACTIVE cell); the NU-1 priced scopings.
Extreme items, held separate: 1067286 FY2011 eq (both-limbs keeper cell, catch-up
249); 40211 FY2008 eq (two same-day chain rows, INACTIVE then ACTIVE_YE).

## Generation record

Two lanes, independent, disjoint slices, no worked examples, no shared output;
forced moves run in order (abduction ≥3 facts × ≥3 explanations, negative-case
analysis, constant comparison, morphological box, distant analogy,
assumption-negation/pre-mortem throughout). Lane A (slice A) returned 24 candidates;
lane B (slice B) returned 18. TRIZ/SCAMPER supporting sweeps: not run as separate
moves in either lane — recorded as not-run, not no-yield. No move in either lane
returned a complete no-yield.

Convergence check (identical outputs read as contamination): the lanes' sets are
disjoint in over 80% of items. Two themes converged from different material by
different mechanisms — cr invisibility (A: specimen locations; B: entry-bar census)
and register multiplicity (A: conflicting same-day rows on a scored specimen;
B: events-vs-heads denomination). Both are recorded as independent convergence,
which is evidence for the merged candidates, not contamination: the slices,
specimens and mechanisms differ.

Gate-seat verification before gating (this seat, direct census of knowns.csv,
2026-12-01): 78 unresolved heads / 17 filings — exact; 498 superseded events —
exact; 40211 FY2008 eq dual rows — exact; dedesignated 40/10/1 — exact; all-five
decided 2,384 — exact against lane 13's headline.

## Items — novelty-gate records, prices, grades

Gate tests per candidate: (1) different prediction with a pre-stated falsifier;
(2) different partition (old × new movement stated); (3) residual-mass capture in
numbers; (4) falsifier survival — falsifier run or scheduled, negative-case search,
synonym-swap (replacing the new term with the old must break the statement).

### 1. Live-residual denomination — heads, not events
- Claim: the unresolved residual is 78 chain heads over 17 filings; the 596-event
  figure is chain traffic (518 events), including duplicate re-entries of one debt
  (65 keys with ≥2 unresolved events; 13 filings entered at exactly 10 events).
- Price: UNRESOLVED bucket — 596 events → 78 heads → 17 filings. Capture queue
  denominated in filings drops ~7× against the event reading.
- Gate: prediction ✓ (forbids most unresolved events being their key's head —
  incumbent event pricing does not); partition ✓ (UNRESOLVED splits live heads vs
  chain traffic); residual capture ✓ (87% of the event mass re-denominated);
  falsifier survival ✓ (census run at the gate seat, exact).
- Grade: **matched by specimens** (census-verified). P-novel.

### 2. Cure-route ordering — re-read before capture
- Claim: the dominant historical cure for UNRESOLVED was a same-accession re-read
  (268 of 443 transitions) over different-accession capture (145); 159 superseded
  events terminate at ACTIVE_YE, a state requiring affirmative evidence the cap
  claimed was unavailable. The binding constraint was the cap rule / read depth.
- Price: ~60% of historically unresolved keys sat in the wrong queue; of the 78 live
  heads, the expected cure mix follows the same ordering until measured otherwise.
- Gate: prediction ✓ (forbids same-accession cures outnumbering capture cures —
  the incumbent capture-debt reading predicts the opposite); partition ✓ (awaiting
  capture vs awaiting re-read); residual capture ✓ (268/443 transitions move);
  falsifier survival ✓ (lane census; corroborated at the gate seat by the 498/159
  counts). Synonym-swap ✓ ("cap debt" for "capture debt" changes the cure).
- Grade: **matched by specimens**. P-novel.

### 3. cr lifecycle truncation (two-lane convergence)
- Claim: cr is thin at both ends by mechanism, not population. Entry: cr ACTIVE is
  entered only on slot-corroborated structure (notional 119/175, CDS 117/175), and
  credit positions are disclosed in non-derivative locations (commitments note —
  835324 FY2009; MD&A Credit Risk Management — 811830 FY2010; Item 1 Business,
  Credit Products — 29646 FY2000) that derivative-keyed retrieval and derivative-note
  anchoring do not reach. Exit: positions leave via dedesignation or silence
  (candidate 4), not EXITED_YE. No panel flag exists for cr/eq, so no disagreement
  ever forced a re-read of the class.
- Price: cr buckets — ACTIVE 175, EXITED 8, against ir 964/90; the shadow mass is a
  subset of cr INACTIVE (2,976) plus the narrative-form misses inside F2/F3 (the
  named zero-span cells are all cr). Falsifier check (lane A deduction): missed cr
  gold locations sit outside derivative notes at a higher rate than other classes' —
  held on 3 of 4 named CIKs; 59558 is a filer-dependent exception, recorded.
- Gate: prediction ✓ (the location-rate forbiddance); partition ✓ (cr gains two
  shadow cells: sub-bar use inside INACTIVE, narrative-form use invisible to
  derivative-keyed retrieval; F2/F3 shrink to their non-cr remainder); residual
  capture ✓ (all named F2 zero-span cells + the cr share of F3); falsifier
  survival ✓ (deduction run in generation; exception recorded, not smoothed).
- Grade: **matched by specimens**, with the 59558 exception named. P-novel.

### 4. Designation exits are filed as ACTIVE
- Claim: EXITED_YE counts position-termination exits (settlement / termination /
  expiry / maturity vocabulary) and excludes designation exits, which the register
  files as ACTIVE_YE + dedesignated. The true exit mass is EXITED_YE plus a subset
  of the 40 ACTIVE/dedesignated events.
- Price: EXITED bucket 248 events stands beside 40 ACTIVE/dedesignated events the
  exit reading never touches (40:1 against EXITED's single dedesignated event).
- Gate: prediction ✓ (forbids dedesignated riding on ACTIVE above its EXITED rate
  — observed 40:1); partition ✓ (ACTIVE_YE splits designated vs
  dedesignated-continuing; EXITED gains a designation-exit sibling); residual
  capture ✓ (the 40 events move cells); falsifier survival ✓ (census at gate seat).
- Grade: **matched by counts**. P-novel. (The DEDESIGNATED flag itself is in the
  panel spec already; the candidate is about EXITED's composition, not the flag.)

### 5. Wrong-unit evidence family (A + F1 + C merged)
- Claim: registrant-scope FP, exhibit-absent FN and cross-class bleed are one
  family — evidence correctly read, belonging to a different unit than the row —
  at registrant, document and class grains, sharing one fix shape (unit
  attribution), distinct from genuine absence (F2) and presence-misread (D, H).
- Price: 25 + 27 + 4 = 56 of 151 binary errors (37%) under one mechanism, before
  overlap adjustment; trace 2's fix items (1) exhibit, (3) scope, (4) class-purity
  collapse into one attribution item.
- Gate: prediction ✓ (forbids zero-span F2 cells from carrying a unit-confusion
  signature; forbids the family's specimens from being classifiable as pure
  absence); partition ✓ (three incumbent causes merge; the traces' own cross-listing
  of 106170/23426 under A and C is the movement, already in the record); residual
  capture ✓ (56 cells); falsifier survival ✓ (negative-case search was the
  generating move; synonym-swap: "wrong-unit" does not swap with any single
  incumbent cause name without breaking the claim).
- Grade: **matched by specimens**. P-novel.

### 6. Read-and-capped vs unread UNRESOLVED
- Claim: UNRESOLVED holds two unlike forms — unread (shell / amendment-only, zero
  class signal) and read-and-capped (body adjudicated per class, capped on a
  could-speak standard: "could speak/could carry" in 103/540 plain events,
  "partial coverage" in 121/540). 63754 FY2010's five rows store class-differentiated
  body verdicts under the unresolved label. Within blocked filings the verdict also
  propagates laterally by citation (≥44 events "on the same facts as" a sibling row),
  so a filing's five rows are one debt with five citations, not five judgments.
- Price: splits the 78 live heads by stored-signal content; read-and-capped rows
  carry a predicted decision (their stored body verdict) that the unread rows lack.
- Gate: prediction ✓ (forbids read-and-capped rows' eventual decisions correlating
  with stored body verdicts at no better than chance); partition ✓; residual
  capture ✓ (the could-speak/partial-coverage mass, ≥224/540 plain events carry
  one of the two markers); falsifier survival — scheduled (the correlation check
  runs when the 17 filings cure; the specimen form is verified in the record now).
- Grade: **matched by specimens** (63754 read in its evidence strings); the
  correlation prediction is the depth-2 check. P-novel.

### 7. Denial force lives in the object phrase, not the verb
- Claim: NU-1 denials partition by object-phrase grammar — unscoped (grounds
  INACTIVE), purpose-scoped (speculative/trading), designation-frame (FAS 133
  non-designation prose), exposure-phrase (net investment) — and a cascade carrying
  verb families without the object-phrase scopings flips exactly the specimens the
  pricing note already absolved (24454 FY2000 cp ACTIVE; 1011509 FY2005 cp ACTIVE;
  1006837 FY2009 fx EXITED; the 790051 net-investment carve-out).
- Price: NU-1 activity-noun cell 53 heads (50 INACTIVE / 2 ACTIVE / 1 EXITED) plus
  the 5 invest-denial heads; every non-INACTIVE carrier is a scoping specimen.
- Gate: prediction ✓ (forbids same-verb/different-grammar denials grounding the
  same state); partition ✓ (one cell → four); residual capture ✓ (the full priced
  NU-1 gap mass); falsifier survival ✓ (specimens are the negative cases, already
  priced in nonuse-gap-pricing.md).
- Grade: **matched by specimens**. P-novel as a cascade-form claim (the scopings
  exist at read level; the candidate is that they are load-bearing in cascade form).

### 8. Errors are filing-events, not cell-events
- Claim: disagreement counts are overdispersed at filing grain (70858 ×5 cells,
  764180 ×3, 73124 ×2; the Entergy cluster recurring across CIKs and years), so the
  first counting unit is the filing-event with cells as multiplicity — and the
  priced fix-yield order inverts between grains (single-cell causes D/G/H are the
  majority of events, the minority of cells).
- Price: F1's 27 cells recount as ~a dozen filing-events; every A–H cell gains a
  filing-multiplicity attribute.
- Gate: prediction ✓ (forbids per-filing error distribution matching independent
  per-cell errors at the observed rate); partition ✓ (cell grain → filing grain);
  residual capture ✓ (the multi-cell mass named above); falsifier survival —
  the overdispersion check is arithmetic on the classified set, specified here,
  run at depth 2.
- Grade: **matched by specimens**; formal dispersion test scheduled. P-novel.

### Plausible, falsifier stated, check not yet run (priced as depth-2 work)
- **Detection vs occupancy** (lane A, occupancy-modelling analogy): filing-form
  covariates (incorporation flag, combined-filing flag, era, exhibit presence)
  predict FN membership better than span-count alone. If it holds, FN work orders
  itself by filing form before any span is read.
- **Supply-fix backfire**: EX-13 inclusion (trace 2's priced fix 1) converts FNs
  but also creates A/B-type FPs from the exhibits' group-level boilerplate; F1
  splits registrant-local vs group/consolidated exhibit text. Falsifier: no
  currently-agreeing INACTIVE cell whose position-like text lives only in its
  exhibit, in a control sample of exhibit-carrying filings.
- **Table-shape mimicry**: the scorer fires on tabular numeric shape independent
  of subject (all of B's named ≥0.90 specimens are tables). Falsifier: no
  comparable ≥0.90 fire rate on table-free narrative windows in a control replay.
- **Top-band floor**: the ~6% error inside the ≥0.90 band is a distinct
  sub-population (duplication, definitional, table-shape) that supply fixes do
  not touch. Falsifier: ≥0.90 FPs not disproportionately those types vs 0.70–0.90.
- **Definitional-disagreement stratum**: E's 2 cells plus rule-boundary cells
  inside A (jointly-bound group positions — guarantees, shared facilities) and D;
  sized by re-adjudication of A/D specimens under the written rules.
- **Rule-conflict as a cross-cutting flag**: G's 2 counted cells are a detectability
  floor; the prompt-vs-register conflict (own-issued liability-classified
  instruments, R-B2 v3 / R-B7) may sit uncounted inside F/H.
- **Paired displacement in combined filings**: every A-type FP predicts a mirrored
  FN (the subsidiary's own position consumed by the parent's row) at above base
  rate; never yet counted.
- **Balance-line-only positions**: missed presents whose only trace is a bare
  derivative balance line, unreachable by heading-anchored extraction (glimpsed in
  40211, 1529377; the no-narrative-anywhere configuration is uncounted).
- **Sibling-reconstructed provisional state** (lane B, stemmatics analogy): a
  blocked filing's adjacent-year decided states (865 sibling events over the 85
  unresolved CIKs) predict its eventual state better than base rate; if so,
  UNRESOLVED gains a provisional cell distinct from both debt and decision.
- **Era composition**: error-cause mix differs by disclosure era (early = document
  form, late = instrument form); and separately, the UNRESOLVED era skew
  (2001–2009) may be a residue-pass assignment artifact — falsifier needs
  per-era read denominators the current record does not carry.
- **Retrieval-gate score artifact**: the empty 0.30–0.70 miss band as a two-population
  artifact of binary retrieval rather than graded recognition; falsifier over
  agreement cells' second-best spans, unrun.
- **Forward debt**: keys determinable only from the next year's filing — a
  morphological-box survivor with zero observed specimens.

## Relabels (failed the gate, logged with the failed test)
- **Header-stripping as the scope mechanism** (lane A C3): trace 2's own fix (3)
  restated — fails different-prediction against the incumbent record.
- **Duplicate-window pseudo-corroboration** (lane A B2): one named pair
  (774459/67646) — fails residual-mass capture as a standalone candidate; its
  testable form survives inside the detection candidate (span-set multiplicity as
  a measurable variable).
- **Label multiplicity on scored specimens** (lane A N3/AN2): the register carries
  89 keys with >1 decided state across their chain and one scored specimen
  (40211) with same-day conflicting rows — but the chain head is single-valued
  and supersession is the register's normal correction traffic, so as stated it
  fails different-partition: it renames supersession. What survives of it is
  candidate 1's denomination and a standing caution: any stage-vs-gold scoring
  must name the chain position it scored against, or its disagreement count is
  not reproducible.

## Falsified and zero-price findings
- **Forward debt** (above): zero specimens in the material — kept as a finding
  with the grade *no specimens — kept as finding*, per the gate's zero-price rule.
- **Threshold/calibration as an error lever**: already falsified by trace 1 before
  this pass (the marginal band prices at par); the pass's generation independently
  re-derived the exclusion from the miss distribution's shape and did not overturn it.

## Residual (named, unexplained by any surviving candidate)
- The 34 gold-EXITED cells: excluded by both traces as a missing output form and
  untouched by this pass's generation, except as candidate 4 reprices what EXITED
  counts. Anchor-dating forms are unexamined mass.
- The 6 binary errors without local span coverage, and batch 2's span set riding
  local-main state.
- All priced candidates are in-sample: derived from and checked against the same
  register and traces that produced the incumbent. Out-of-sample pricing — against
  batch 3's fresh decisions — is the depth-2 test of every price above.

## Next-depth statement
Depth 2 takes: (a) the falsifier checks for the plausible set, run as one replay
over the 145 covered calibration specimens plus a control sample of agreements —
the classified specimen set already exists (`scratch/stream/`), and the replay is
non-decision work that rides azure-oasis-52 (idle, CPU High-RAM) or local-main;
(b) the overdispersion arithmetic for candidate 8 and the read-and-capped
correlation for candidate 6, both register-local; (c) re-pricing of candidates
1–5 against batch 3's out-of-sample decisions when they land. First attacked:
the supply-fix-backfire control sample, because fix (1) is already the
programme's priced next move and its FP side is currently unpriced.

## Pass-2 falsifier replay — outcomes (2026-12-01, lane 13 accounting)

Replay fired on azure-oasis-52 (run
derivative-falsifier-replay-20261201T194414Z);
results at pricing/deep-research-pass2-replay-results.json
(6b140281, sha256 02578de7…). Verdicts in the
register's check order:

1. Supply-fix backfire: FALSIFIER SURVIVES —
zero witnesses; the candidate is falsified at
this sample. The sample is thin on its face
(1,052 agreeing INACTIVE cells over 397
filings, but only 4 exhibit-carrying filings
sampled, 8 cells tested): the thinness is the
exhibit supply in store/filings, priced on the
face — the falsification stands at the tested
population, no wider.
2. Table-shape mimicry: UNRESOLVED — the key
plant was absent at fire time, so no scorer
decisions exist. Packaging defect named by
the executor: the check sourced agreement
spans from an on-session clone that returned
zero spanmaps; the completion fire ships the
buffer spanmaps as a packaged upload. Check 2
re-fires alone when the plant lands.
3. Top-band floor: FALSIFIER SURVIVES — the
named FP types are 30.3% of the ≥0.90 band
against 31.25% of the 0.70–0.90 band; no
disproportion at the top.
4. Detection vs occupancy: FALSIFIER FAILS —
filing-form covariates alone reach AUC 0.6885
against span-count alone at 0.2666 (span count
anti-predictive on this population), jointly
0.7708; the gap clears the 0.05 bar by a wide
margin. The span-supply reading of the error
population is refuted in its priced form:
filing FORM, not excerpt supply, carries the
predictive weight (era post-2008 0.5761,
exhibit presence 0.5407; the incorporation
covariate is missing — its submissions fetch
failed on-session, named in the results file).

Candidates 6/8 were register-local and not
part of this fire, as commissioned. Standing
consequence: trace-2's span-supply headline
(88% of binary errors) is a description of the
error population, not a lever — supply-side
cures are not priced on it; form-side features
are the priced direction for the bake-off's
next round.
