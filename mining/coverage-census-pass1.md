# Vocabulary coverage census — pass 1 (lane 03)

Measurement commission (coordinator, 2026-11-29): is acct-cik's
vocabulary near-exhaustive, as claimed? Priced over the held-body
store, per era × class, in three components. Instrument:
`mining/coverage_census.py`; data: `mining/coverage-census.json`
(run `derivative-mining-census-20261130T040207Z`, hp-envy, rc=0,
wall 106 s). Mass definition, stated once: over the ranking leg's
own feature space — `build_matrix`'s 1–3-gram vocabulary (cap
6,000) over the units' anchor windows, min_df as the leg uses it —
every gram is priced on the pricing half from the matrix, and a
gram's signal mass is max(0, precision − base rate) × firings:
excess true-positive mass over the basis's own base rate. Battery
membership is the ranking leg's own test (the gram's surface form
in `load_battery_phrases`' set; 184 battery phrases). The census
measures coverage of the signal that prices; a phrase that never
discriminates is outside the space that matters, by construction.

## Findings

1. **The battery carries at most ~1% of the held-out
   discriminative mass on every pre-2001 basis.** Shares of total
   mass inside the battery: A-fx .0104, A-cp .0063, B-ir .0005,
   B-fx .0000, B-cp .0003, B-cr .0022, B-eq .0022. Restricted to
   the ranking instruments' own surfaced space (the union of the
   four methods' derivation top-25s), the battery's share is
   A-fx .163, A-cp .016, and 0.0 on every B basis. The forma
   benchmark's first estimate (leaf space ≈ all-words space) is
   not contradicted as a *prediction* result — a small feature
   set can predict as well as the full space while carrying a
   small share of the priced mass — but as a *coverage* claim,
   acct-cik's vocabulary is measurably non-exhaustive: the signal
   that prices in bodies sits overwhelmingly outside it.
2. **The outside mass is mostly not missing instrument phrases.**
   On the INACTIVE (B) bases the top outside survivors are prose
   and structure grams — 'expected to', 'fiscal', 'form k',
   "company's common stock", 'financial statements and',
   'actual results' — the forma benchmark's structural-signal
   finding at census scale. B-cr and B-eq carry 4,220 and 3,235
   outside survivors respectively; those counts are inflated by
   near-empty ACTIVE support in their pricing halves (any gram
   absent from a handful of ACTIVE units prices 1.0 toward
   INACTIVE) and are specimen-scale as counts — the mass shares
   in finding 1 are the robust figures.
3. **A real instrument-vocabulary residual exists on the ACTIVE
   side, concentrated in FX.** A-fx: 357 outside survivors
   carrying 1,479 of 7,661 total mass, the top of the list
   instrument-shaped ('dollar' .882/17, 'exchange rates' .933/15,
   'in foreign' 1.0/12). A-cp: 1,136 outside survivors carrying
   2,909 of 7,125 mass, but its top list mixes prose glue
   ('under this', 'uses', 'charged') with instrument forms, and
   one membership artifact: the bare unigram 'commodity' prices
   as outside because battery membership is phrase-form equality
   (the battery holds 'commodity swaps / futures / contracts',
   not the unigram). The residual vocabulary that would extend
   the battery is therefore a filtered subset of the A-side
   survivor lists — per (term × class × era), adjudicated — not
   the raw counts.
4. **NEAR-space coverage of the generated pairing space is
   0.0 per class.** The battery counts 35 NEAR leaves programme-
   wide (ir 5, fx 4, cp 5, cr 7, eq 4, gen 8, crypto 2) at widths
   {6, 10, 15, 20}. The generated space — surviving terms (the
   settled smoke's per-class survivor sets) × class anchors —
   holds 18 (ir) to 243 (cr) pairings per class, and **no counted
   NEAR leaf covers any of them**: the battery's NEAR forms pair
   instrument anchors with each other (swap × notional,
   currency × forward), while the surviving terms are collocation
   bigrams ('currency contracts', 'forward contracts') that no
   counted NEAR form uses as a side. In the anchor × anchor
   subspace the counted leaves cover 5/15 (ir), 4/15 (fx),
   5/15 (cp), 7/36 (cr), 4/15 (eq) of unordered anchor pairings.
   The discovery space and the counted NEAR space are disjoint
   as built — the standing cycle's NEAR-variant generation
   (priced in `mining/discovery-cycle-price.md`) is the bridge,
   with one correction to that price: its §1(3) widths {20, 40,
   80} are the window sweep's discovery widths; the battery's
   counted NEAR widths are {6, 10, 15, 20}, and a staged NEAR
   variant enters the counted battery at the counted widths.
5. **Post-2001, the thinner instrument's read.** Bodies at census
   scale do not exist post-2001; the era leg's leaf-space forms
   (`mining/era-leaf-leg-pass1.md`) are the read: on the ~30%
   shard-joined subset, single battery leaves survive toward
   ACTIVE post-2001 (fas133 A-ir 13, A-fx 4; fas161 A-ir 7,
   A-fx 2, A-cp 2), and combinations add survivors on top
   (fas133 A-ir combinations 13/15, plus 15/15). Because the
   shard matrix can only fire battery leaves, post-2001 outside
   mass is unobservable from shards by construction — the
   post-2001 coverage question is body-supply-bound, and no
   coverage fraction is stated for it.

## Bounds

Pre-2001 only for components 1–2 (held bodies); component 3's
generated space uses the settled smoke's survivor sets and
refreshes when the census's own survivor lists are adopted as
the input. Mass is a held-out pricing-half quantity under the
standing split; the CIK-grouped split (commission item 4) would
move individual grams' prices, not the orders of magnitude
above. Nothing here enters the cascade, the register, or the
stage; the residual lists are discovery-cycle input.
