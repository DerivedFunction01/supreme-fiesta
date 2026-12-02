# Lane 03 — extraction bake-off plan (commissioned 2026-11-29)

**The call (lane 03, recorded per the commission's either/or): merged.**
The extraction programme is one programme with one pricing harness and
several instruments, not a KMeans pass followed by a separate bake-off:
the bases and the price are identical across instruments, so a merged
programme is what makes the yields comparable. KMeans is instrument 1
(pass 1, `mining/kmeans-pass1.md`); the legs below are passes 2 and 3 of
the same programme. Every instrument emits candidates in the same form
and every candidate prices the same way; the report line per method is
**candidates emitted / candidates surviving price / wall seconds /
cost per surviving candidate**.

## Shared bases

Identical to the KMeans pass. Supervised legs: the two at-floor ACTIVE
cells as full cells (pre-2001 fx 71 gold rows, pre-2001 cp 72) and the
INACTIVE side per class (886 register rows; held-body subset priced,
drops counted). Sub-floor ACTIVE cells stay out of the supervised legs
(specimens, not features — SPEC §7). Unsupervised legs run on the
hit-store spans where they sit, regardless of gold.

**Named dependency (inherited from pass 1):** post-2001 bodies and the
EFTS hit sets are venue-resident — the EQ fixture copy on local-main
(transport down at plan time) and hit shards on both local venues,
with bulk return to `store/efts/` an open coordinator/venue item.
Passes therefore execute where the data sits and return candidates
only; a leg's coverage states which bodies/spans it actually read.

## Shared price (identical for every candidate)

- A candidate is a single leaf (term/phrase), a combination (AND of
  leaves, or a NEAR pair with a width), or a tree path (conjunction of
  leaf firings/negations), targeted at one class and one state.
- Supervised pricing splits each basis, stratified by state, into a
  derivation half and a pricing half (fixed seed, recorded). Candidates
  are derived on the derivation half only and priced on the pricing
  half: per class, precision toward the target state and firing
  support. **Survival cut for this programme's tables: held-out
  precision ≥ .80 with ≥ 3 pricing-half firings** — raw numbers are
  always reported alongside, so class lanes can re-cut at the §4 bar.
- INACTIVE-side (context/absence) candidates price by separation on
  the class's full held register: INACTIVE firings vs ACTIVE firings
  per class; a context shape that fires as often on ACTIVE filings is
  not spotting absence, whatever its cluster said.
- Specimen-emitting legs (PU ordering, isolation forest) have no
  candidate price until lane 13's blind reads land; their table rows
  carry emitted count and cost with survival marked pending-reads, and
  the verified-positive rate joins the table when the reads land.

## Pass 2 — gold legs (one venue job, sklearn venv)

1. **Necessity ranking** — which n-grams are necessary, per class.
   L1-penalized logistic regression and complement Naive Bayes on the
   same TF-IDF n-gram space as pass 1 (identical features, not just
   identical bases); chi-square / mutual-information selection as the
   cheap baseline. Output: ranked term lists per class; top phrases
   (content-edged, not already in the 182-leaf battery) are candidates.
2. **Combination discovery** — which leaves fire together. The 182
   leaves evaluated over the gold units' held bodies (the pass-1 leaf
   evaluator's grammar), then FP-Growth / association rules over the
   firing sets (support / confidence / lift per combination) and a
   depth-limited decision tree (depth ≤ 4) per class on the firing
   features — tree paths are combination candidates in literal
   control-flow form (the owner's keep-or-compile choice, priced).
3. **Window derivation** — PMI collocations over the gold spans:
   term-pair PMI by distance band (≤5 / ≤10 / ≤20 / ≤40 / ≤80), so
   NEAR widths are measured per pair, not fitted by hand. A pair whose
   PMI peaks in a band is emitted as a NEAR candidate at that width.

## Pass 3 — venue-resident legs (run where the hit shards sit)

4. **Vocabulary discovery over the unlabeled store** — the hit
   shards carry hit metadata only, no text spans (probed 2026-11-29:
   leaf, accession, doc, ciks, cell, file_date, names), so these legs
   run on the **document × leaf firing matrix** the shards directly
   give: NMF topics over the matrix (top leaves per topic as
   combination candidates); HDBSCAN on SVD-reduced firing vectors
   for dense families, with the noise share reported (noise is a
   result, not a failure); leaf-graph neighbours (PPMI vectors over
   leaf co-firing) of the per-class seed leaves. Text-span forms
   (hit-span TF-IDF, corpus embeddings) await body coverage and are
   not claimed until then. No gold needed to discover; the shared
   price decides.
5. **Draw prioritization for the hunt** — PU learning (gold positives
   + unlabeled hits; Elkan–Noto bagging over a logistic base, on
   firing-matrix features) and uncertainty-ranked active learning,
   emitting lane 13's draw order so readers see the most informative
   specimens first.
6. **Tail finding** — isolation-forest outliers over firing vectors:
   the specimens no vocabulary names (the FTR shape), emitted to
   lane 13 as a named anomaly draw.

Named combos the programme expects to price: NMF topics → per-topic
supervised ranking (leg 4 into leg 1's harness); PU ranking → reader
verification → gold growth → L1 extraction on the enlarged basis (the
loop that grows its own basis); leaf-feature tree → compiled cascade
form (leg 2's paths handed to the class lanes as control flow).

## Pipeline phase — build and smoke-test now (owner direction, 2026-11-29)

The programme is sequenced for readiness: the full pipeline is built
and smoke-tested **now**, on the bases that clear sufficiency today,
so that when a thin cell's samples arrive the pipeline runs on it as
built — per-cell activation is a census re-read, not a design task.
The pipeline is one entry over the programme's parts:

- **Ingestion**: gold spans (held bodies → subject windows, as pass 1)
  and leaf-firing sets (the 182 leaves evaluated per gold unit, as
  pass 2), plus the document × leaf firing matrix for the
  unsupervised legs, built from the venue-resident hit shards where
  they sit.
- **Instruments**: KMeans (pass 1), necessity ranking, combination
  discovery, PMI collocations (pass 2), and the venue-resident legs
  (pass 3: NMF, HDBSCAN, embedding neighbours, PU draw ordering,
  isolation-forest tail) — each behind the same candidate form.
- **Distance as a measured output**: NEAR widths are not hand-fitted.
  The PMI leg proposes pairs and peak bands; a **window sweep** then
  prices each candidate pair at every width in {5, 10, 20, 40, 80}
  per class on the pricing half, and the emitted width is the priced
  argmax with its curve attached. As the data supports each class,
  measured widths replace the battery's hand-fitted ones.
- **Emission + pricing**: the common candidate form and the shared
  harness above; the smoke test's success shape is a whole run on
  today's bases emitting candidates that price, with the per-method
  table filled for every instrument that ran.
- **Activation**: a cell enters the supervised legs when lane 13's
  census puts it at its counted floor; the pipeline reads the census
  at run start and states which cells it activated and which it
  skipped as sub-floor. Lane 13 carries the readiness state in the
  extraction accounting.
- **Bare instrument names price recall only (owner rule,
  2026-11-30)**: a bare instrument-name hit is recall evidence,
  never precision evidence, however high its in-sample precision
  reads — a rare instrument phrase's precision is a property of
  the negative pool, not of corroborated structure, and does not
  survive a change of pool, era, or population. Bare-instrument
  leaves are spotting leaves: they generate candidates and
  harvest, their TP enters recall accounting, and no precision
  figure rests on them. Precision is priced only on the
  combination: instrument + at least one non-instrument slot
  (notional / designated / fair value / maturity / agreement
  structure), NEAR-bound where the binding is the claim.
  Equivalence classes admit true surface variants only — a
  neighbouring instrument's phrase (treasury rate lock is the
  named specimen) buys no precision for this class.
- **Derivation is by combination (owner principle, 2026-11-29)**:
  single features spot and propose; no single feature carries a
  verdict. The combination legs (FP-Growth over firing sets, the
  leaf-feature tree) are the bake-off's centre of gravity, and
  single-feature yields (KMeans top terms, ranking survivors) are
  **inputs to combination pricing**, reported as such. The pipeline
  makes this mechanical: its combination-plus leg builds an extended
  feature space per basis — leaf firings + ranking-survivor phrases
  + subject-form presence + class absence + frame n-grams — and runs
  the combination instruments over it; that leg's yield is the
  headline line of the smoke test.
- **Tagging corpus (owner direction, 2026-11-29)**: acct-cik's prose
  capture (`web_data.db`) is a tagging corpus for the pipeline —
  filing-originated text, tagged with the module lists, becomes
  extraction material alongside the gold spans: vocabulary discovery
  and feature derivation at a scale the gold alone does not reach,
  with gold still pricing everything it emits. Ingestion is designed
  now against lane 02's inventoried schema (webpage_result ⋈
  report_data on url; category/attributes as tags;
  discarded_sentences as the negative-side corpus); the capture is
  absent from this checkout (lane 02's named gap), so the stage runs
  in named-gap form and runs whole on the first named slice.
- **INACTIVE-side basis (lane 11 pass 4, commit ee54599)**: the
  pipeline's ingestion takes lane 11's non-use basis in its stated
  form — NU forms as categorical features, per-class battery counts
  and the 20 frame n-grams as numeric features, class absence as a
  first-class feature (cr INACTIVE median battery 0 vs ACTIVE 45) —
  refreshed by lane 11's own scripts as bodies deposit. Its priced
  warnings are pipeline rules: mined grams are candidate vocabulary
  (form families unify what exact grams fragment); window scope is
  not class scope unless the gram's subject is the class; nothing
  below 3 INACTIVE filings enters the basis. Lane 11's one proposed
  family — fx "to date we have not [used]", cumulative-history
  denial, 4 filings / 0 ACTIVE — rides as a named NU-1 candidate,
  priced by the harness as a specimen.

## Direction-pairing pass (owner direction, 2026-11-29)

The FP problem is not solved all at once from the cascading side;
the two directions are testable forms, and this pass prices the
**order itself** on one priced basis per class, per era the bases
carry (today: pre-2001, the only era with held bodies; the form is
per class × era as bases arrive under census activation).

- **Order (a) — recall-first, as it stands**: harvest set (unit
  fires ≥ 1 class battery leaf over the full body) → cascade (the
  class's surviving combination from the combination leg) → strip
  stages (the class's priced context families, stripped).
- **Order (b) — precision-first, from the dispositioned deltas**:
  P1 obligatory-artifact patterns first (the standards-derived
  disclosure forms for the era — notional ∧ fair-value forms,
  AOCI/hedge-accounting artifact leaves: the disclosure a standard
  obliges a user to print) → P3 seed-and-expand (seeds = the
  derivation half's verified target specimens; expansion = units
  matching the seeds' characteristic firing profile, plus
  same-filer adjacent-year neighbours in the held set) → cascade
  and strips, with the **noise matrix as ordering prior only**
  (the class's priced context rates order the strip stages; the
  prior orders, it never evidences) and **longitudinal features
  admitted as combination inputs** at the cascade stage
  (combination-plus form).
- **Priced comparison is the deliverable**: per stage per order —
  pool in/out, keepers (target units surviving), false mass
  (non-target surviving), surviving-pool precision, reads-equivalent
  cost (pool size at each stage boundary), wall cost per stage —
  under the shared harness and the shared survival cut. Adoption
  follows the prices as with every bake-off instrument; the pass
  report recommends, adoption is the register's act.

## Cost account (owner cost frame, 2026-11-29; CSV-RUN-PLAN §5)

The ML route's tier prices from this column. Two forms, costed
separately: **(a) train a model** on the filled decisions (keep
side); **(b) extract features so no model is needed at decision
time** (compile side). Every pass on this lane's record to date
is form (b); form (a)'s benchmark and training passes stand at
`mining/forma-benchmark-pass1.md` and
`mining/forma-training-pass1.md`. The route's sunk basis is the filled register
itself — already paid at the decision stage (the decision-model
route's measured $0.000046/decision, d1.2, is what filled it) —
and its distinguishing cost line is the whole-corpus fetch:
EFTS returns hits only, ML fetches every filing once (the held
pre-2001 store: 487 bodies / 50,327,552 B, ~103 KB per body,
linear at scale; priced in lane 02's harvest record), after
which decisions compute locally at $0 marginal money cost.

| pass (form b unless named) | prep | extraction wall | compute home | marginal / decision |
|---|---|---|---|---|
| pass 1 — KMeans extraction | register staging (knowns.csv snapshot) | 17 s | hp-envy (owned, unmetered) | $0 money; ~0.04 s owned compute per unit evaluation |
| pass 2 — gold legs | register staging | 135 s | hp-envy | $0 money; ~0.28 s per unit evaluation |
| pipeline smoke (all legs, one run) | register staging + hit-shard ingest (60,000-doc cap) | per-leg walls in `mining/bakeoff-pass2.md` addendum | hp-envy | $0 money; per-leg |
| direction-pairing pass 1 | pipeline outputs as staged | 354 s | MSI local-main (owned, unmetered) | $0 money; ~0.74 s per unit evaluation |
| guards leg pass 1 | lane 09's guard export as data | 61 s | MSI | $0 money; per-base pricing over 381 units |
| suffix account pass 1 | GEN re-derivation from acct-cik's generator (~3–4 min, inside the wall) | 1,240.3 s over 381 units (3.3 s/unit) | MSI | $0 money; the crossed space prices per unit, not per decision |
| suffix account pass 2 | GEN re-derivation + evaluated prefix pools (inside the wall) | 5,219.1 s settled shard wall over 381 units (13.7 s/unit); named waste: one dead full run (~3,600 s, timeout) + two starved hp-envy shards | MSI | $0 money; per unit as pass 1 |
| optimization proof (PMI leg, before → after) | stored basis, identical-output burden | 726.16 s → 8.03 s | MSI | the optimized path is the pipeline's path; the delta is the form-(b) prep dividend |
| **form (a) — benchmark pass 1** (train a model; report `mining/forma-benchmark-pass1.md`) | register staging (the filled register is the sunk basis) | 198.1 s for the full grid (105 fits over 534 basis units, assembly included); per fit ≤0.87 s (forest), ≤0.07 s (logits / NB / tree) | hp-envy | $0 money; per decision 1–2×10⁻⁵ s (linear / NB / tree), ~2.5×10⁻³ s (forest) |
| **form (a) — training pass 1** (training itself: full-basis fits, both eras; report `mining/forma-training-pass1.md`) | register staging (the filled register is the sunk basis) | 267.2 s for all 210 fits over 1,795 basis units, assembly included; per fit ≤0.81 s | MSI local-main | $0 money; per decision ≤2.4×10⁻⁴ s (linear / NB / tree), ≤6.2×10⁻⁴ s (forest) |

Read against the decision-model route's $0.000046/decision
forever: form (b)'s marginal money cost is $0 after the
one-time fetch, paid instead in owned-compute seconds per
evaluation (two to four orders of magnitude slower than a
model call) and in prep that rides entirely on the sunk gold.
A form that wins on P/R but loses on total cost says so in its
row — the standing examples are in `mining/bakeoff-pass2.md`
(PMI in pass 2: 14.1 s, zero emitted; the ranking leg against
the combination leg).

## Tree readings — the consolidated evaluator (commissioned 2026-11-29, coordinator; instrument corrected same day on the owner's correction)

The register's `tree_reading` column reads 'not run' on every
row (lane 13's tier census). The tree is the QUERY-TREE-PLAN
boolean tree — YAML data, set algebra over the stored hit sets
(TERM/PHRASE/NEAR leaves; AND/OR/NOT/COUNT≥k/REL nodes;
passes) — and `register/CORE.md` defines the reading as
**"tier + pass that decided"**. It is not an ML classifier's
verdict; this lane's ML line feeds the tree only in its
chartered place (SPEC §7): vocabulary, features and candidate
leaves that price into the cascade, or compile into control
flow. An earlier draft of this section specced a bake-off
classifier run as the reading instrument; that run was never
fired and is withdrawn — the readings are the boolean tree's
evaluations, and producing them requires the consolidated
evaluator of SPEC §9, specced and priced here.

**State of the art.** No consolidated evaluator exists: the
repo carries no YAML tree data and no shared cascade engine.
The class lanes' cascades live as priced pass scripts — the
pre-consolidation state §9 describes, with consolidation
rolling as shared shapes emerge.

**The build.**

- *Representation* — one YAML tree schema, per QUERY-TREE-PLAN's
  node types: leaves TERM / PHRASE / NEAR(n) carrying their
  stored-hit-set identity; internal nodes AND / OR / NOT /
  COUNT ≥ k / REL ≥ p%; passes as ordered stages with
  survival-matrix licences (a killer class acts only on the
  tiers the matrix licenses); tier gates at the cascade's end.
  Per (era × class × tier) cascade instances are data against
  the schema, never code.
- *Evaluator* — one engine over the stored hit sets
  (accession × leaf — the same store the pipeline's
  `build_hit_matrix` ingests), with document-set union at
  filing level (EX-13 promotion per QUERY-TREE-PLAN), set
  algebra per node, and the cascade's passes in the plan's
  order (leaf → accumulation → tag families → year-anchor →
  exclusions → tier gates). Each pass records, per cell, the
  tier reached and the pass that decided it — `tree_reading`
  is read off the pass trace directly. Elimination only where
  the pass's adjudicated price licenses it (earned
  elimination); unlicensed passes rank and carry.
- *Tree data* — per class, the owning lane's priced cascade
  forms transcribed to YAML: leaves and probes, NOT classes,
  COUNT/REL constants, pass licences. Each transcription is a
  §9 consolidation wave under result preservation — the lane's
  pass outputs on its adjudicated sample and stored sets are
  identical before and after the swap, or every difference is
  enumerated, priced and accepted. IR's worked shape in
  QUERY-TREE-PLAN is the first transcription.
- *Reading run* — the evaluator over the stage-store
  population (`register/stage-readings.csv`, 2,099 cells over
  437 filings, tier O first) and, as tree data lands per class,
  over the register population itself. Per cell: tree state,
  tier, deciding pass. The (cik, fiscal year) → accession
  keying of the stage population into the hit store is the
  build's store join (lane 13's accession map, landed complete
  at 437 of 437 filings,
  `scratch/stream/stage-store/accession-map.csv`). Cells whose
  filings the store does not hold keep 'not run', counted in
  the run's coverage account. **Delivery form** (lane 13, the
  register seat): one file keyed (cik, fiscal_year, risk_class)
  carrying (tree state, tier, deciding pass) from the pass
  trace; the stage store builder's refresh joins it in place of
  its 'not run' constant, and the tier then runs on four
  readings where they exist.

**Price.** The evaluator's run cost is set algebra over the
hit store: the matrix ingest is the measured floor (the
pipeline smoke paid it over the capped 60,000-doc ingest);
evaluation per cell is set operations over ≤ a few hundred
leaf sets — minutes-scale venue wall per full-population run,
priced exactly at the first fire and carried in the cost
account thereafter. The build cost is the representation +
evaluator core (one build, this lane's mining side supplying
the priced candidate leaves it consumes) plus one
transcription wave per class, each wave priced by its owning
lane at scheduling from its adjudicated sample's size — no
wave's price is asserted here in advance of its sample.
Form (a) of the cost account (train a model) is priced
separately, by its own benchmark (pass 1 landed,
`mining/forma-benchmark-pass1.md`); nothing in this build is
form (a).

## Form provenance (owner correction, 2026-11-29)

Before a mechanism is built lane-side, acct-cik's form for it is
the first reference; inheritance is carried as inheritance, and
divergence is deliberate and named. The pipeline's mechanisms,
checked against lane 02's inventory (the reference available in
this checkout; source-level checks are owed when a capture slice
lands):

- **Candidate form (generic + context)** — *inheritance*:
  acct-cik's composition form (generic bases composed with
  context; loose forms admitted only with context), carried into
  the pipeline's candidate records by the generic-context
  annotation.
- **Tagging corpus stage** — *inheritance by design*: schema and
  label taxonomy (matched spans, discarded spans with reasons;
  EvidenceReason / NoiseReason) from acct-cik's capture and
  `prefiltered_lib`.
- **Subject-form dimension** — *inheritance / convergence*:
  acct-cik's `shared_context` is the reference inventory the
  register's tracked list reconciles against.
- **Seed vocabulary** — *convergence*: acct-cik's module lists are
  the reference inventory (standing convergence rule).
- **Strip / context families** — *partial inheritance, named*:
  the strip's form (a context family that removes, never
  evidences) follows acct-cik's exclusion shape
  (`exclusion_regex`, `hypo`, `regul`); the families themselves
  are priced from gold programme-side rather than taken from
  acct-cik's curated lists — deliberate, because promotion here is
  per (term × class × era) on counts and specimens.
- **Non-use basis** — *checked at source level 2026-11-29*
  (`mining/nonuse-source-check.md`): NU-1/NU-2/NU-4 are
  inheritance — the same constructions as acct-cik's
  DID_NOT_HOLD / ABSENCE / POTENTIAL regexes (`verb_core` /
  `verb_regex`) — with two named apparatus gaps (the verb
  "invest" in no verb family; the activity noun "hedging" as a
  denial's object); NU-3/NU-5/NU-6 divergence is deliberate and
  sourced (no apparatus home; ROUTINE_REGEX is the opposite
  valence from NU-5); the anchor discipline and class scoping
  are the register's own layer on top of the apparatus. The
  immaterial regex set is recorded as a non-NU apparatus form
  that must stay out of any non-use cascade.
- **NEAR / window machinery** — *deliberate divergence*: the
  pipeline measures distance from gold (the window sweep) where
  acct-cik composes proximity in its regex forms; the
  measured-distance rule governs.
- **Pricing harness (derivation/pricing split, survival cut)** —
  the programme's own §4 discipline; no acct-cik counterpart
  claimed.

## Optimization form for n-gram / NEAR mining (owner, 2026-11-29) — the build checked against it

The object of the mining is the gap: phrases between anchor words
inside fired NEAR windows. The form, and this build's standing
against each point, with departures named and priced:

1. **Bounded space.** Candidates enumerate only inside fired
   spans/windows between battery anchor pairs, gap length bounded
   by the window in force; corpus-wide n-gram enumeration never
   runs. *Departure, priced:* the legs enumerate over anchor
   windows (±40 tokens around subject/instrument positions,
   merged), not over fired-NEAR-span interiors only. The space is
   bounded and anchor-tied, never corpus-wide, but it is wider
   than the gap: window text outside any NEAR span enters the
   candidate space, which is part of where the coverage census's
   prose mass comes from. Risk side: weakness (dilution) and
   cost. Narrowing the enumeration to NEAR-span interiors is a
   mining-leg change priced as its own pass when the cascade
   portion begins; the census's window form stands as the
   coverage measurement of record.
2. **One tokenization over normalized tokens, indexed once.**
   The token-to-positions index and token interning are built
   (proof-carrying, point 6); the year/amount normalization is
   built in the same tokenization path and its phrase-space
   pricing is in flight (coverage census, three forms). Until
   the normalized forms land, the legs run on the literal stream
   — *departure in transition, priced by the census delta*:
   without normalization, date/amount variants fragment support
   below floors. Risk side: weakness.
3. **Suffix-structure counting; support-threshold emission,
   longest-first, subsumed phrases pruned.** *Departure, priced:*
   the legs materialize n-grams (build_matrix counts 1–3-grams
   into a 6,000 vocab cap ordered by document frequency; PMI
   counts token pairs). No suffix-automaton counting, and no
   subsumption pruning — nested phrases ('foreign currency',
   'foreign currency exchange') are counted and can co-survive,
   inflating the emitted set; the vocab cap can in principle cut
   a discriminating long phrase below the cap line. Risk side:
   cost (materialization) and weakness (cap truncation). The
   suffix account priced battery-phrase suffix extensions; a
   suffix-structure counter is a named build, not a claim.
4. **Crossed-viable pruning before materializing; one
   Aho-Corasick pass back over spans.** Conformant: built in the
   shared mine path (crossed_viable + PhraseMatcher), with
   randomized equivalence shown locally; its four-variant venue
   proof is the standing blocked item (execution-risk stop,
   owner's go-ahead outstanding).
5. **Score cheap, price dear.** Conformant in the legs: cheap
   scores over the full candidate set (four ranking methods,
   PMI/support), held-out survival pricing only on the ranked
   head, emission gates between stages. *Named exception:* the
   coverage census prices the full vocabulary — a measurement
   instrument, priced as such (106 s wall for the full price),
   not a standing leg form.
6. **Every speed change result-preserving and proof-carrying.**
   Conformant: the optimization proof settled (the 61 diffs
   adjudicated as hash-order tie instability, equal under
   PYTHONHASHSEED=0); the interning proof is IDENTICAL after two
   diagnosed tie-order cures, the PMI tie-order divergence being
   the standing example of the failure this point guards.
7. **Per era × class, never pooled.** Conformant: bases are
   era × class by construction in every leg; pooled figures
   appear only as descriptive corpus context, named as such.

## Standing constraints

Venue execution throughout (SPEC §7); decision models only at the
decision stage — every instrument here is an extraction/pricing
instrument over stored text, none decides a filing. Nothing is adopted
from any instrument: candidates go to the owning class lanes (context
families to lanes 09/11, CP frame-vs-instrument material to lane 06)
and are priced again on the lanes' own samples before any register
entry. Mixed/impure structure is reported as a finding about the
vocabulary, never laundered into a candidate.
