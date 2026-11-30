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

## Addendum — normalized forms, recognizer price, NEAR equivalence

Three tokenization forms of the same census (data:
`coverage-census.json` literal, `coverage-census-norm.json`
years-only, `coverage-census-full.json` years+amounts; the
normalized stream binds NEAR/n-gram mining only, per the
scoping of record):

1. **The coverage verdict is invariant to normalization.**
   Battery share of held-out mass, literal / years / years+
   amounts: A-fx .0104 / .0105 / .0105; A-cp .0063 / .0062 /
   .0057; B-ir .0005 in all three; B-fx 0.0 in all three; B-cp
   .0003 in all three; B-cr .0022 in all three; B-eq .0022 /
   .0021 / .0022. Normalization shrinks the outside survivor
   mass slightly on the ACTIVE side (A-fx 1,479 → 1,443 →
   1,354) and moves nothing's order. The battery's
   non-exhaustiveness is not a tokenization artifact: year and
   amount fragmentation was not hiding battery mass.
2. **The amount recognizer, priced** (`amount-price.json`,
   over the instrument's loaded gold-panel bodies, 76 bodies /
   3,984,458 tokens): 82,540 non-zero amount spans claimed
   (currency 58,025; accounting parens 23,399; scale-digit 953;
   scale-word 163) → 314,921 amt0000 tokens; 2,694 zero-amount
   spans → 3,647 literal zero tokens (zero stays zero, the
   bound holding in the build). Residual numeric tokens after
   normalization: 6,355 tokens / 832 distinct, dominated by
   out-of-window years and statute years (1934 ×724 — the
   Exchange Act year, literal by design outside the reference
   window) and accession/CIK digit fragments in filing headers
   (1217, 5667, 3517 — header furniture, not amounts). The
   word-form miss estimate: of 80 scale-word contexts, 72 carry
   no claimed amount ('several million', 'hundreds of
   millions') — the recognizer's named miss class, unclaimed
   by design until a priced form claims it.
3. **NEAR equivalence headline** (`near-equivalence.json`, the
   owner's two-number form, pre-2001 panel, unranked per the J
   staging): the counted NEAR leaves (35 programme-wide; ir 5,
   fx 4, cp 5, cr 7, eq 4 by class) price at **zero delta in
   both directions on every basis** — removing them from the
   any-class-leaf detector loses no recall (ΔR = 0.0) and
   gains no precision (ΔP = 0.0); equivalently, admitting them
   to the simple-leaf set admits 0 false positives per 0 true
   gains. The NEAR leaves do fire (pass-2 panel leaf_docs:
   ir 5/5, fx 4/4, cp 5/5, cr 2/7, eq 3/4 with ≥1 doc) — they
   are fully shadowed at detector grain: every filing a class
   NEAR leaf fires in also fires a simple leaf of that class.
   Their value, if any, sits at finer grains (specific-leaf and
   cascade legs), not at the class-detector grain this form
   prices. No candidate stages from this leg.

## Post-2001 leg — priced on the fixture (2026-11-30)

The bound stated in finding 5 is discharged: the census re-ran
over the post-2001 fixture (450 bodies) with the loader's
reachability cure, in the same three forms. Population, stated
exactly: the accession-exact join of the run's knowns export
(7,194 rows) against the fixture — 180 units per class basis
(181 for B-ir). The join is accession-exact by the programme's
discipline; the fixture's 450-body census was a (cik, fy)-key
count, and the difference is the register's multi-accession
keys (amendment and packet accessions carry their own rows;
only the fixture-selected accession joins).

Run derivative-mining-census-post2001-20261130T222654Z on
local-main, exit 0; walls 127.5 / 140.3 / 143.2 s. Data:
mining/coverage-census-post2001.json (literal),
mining/coverage-census-post2001-norm.json (years only),
mining/coverage-census-post2001-full.json (years + amounts).

Shares inside the battery, literal form (norm / full in
parentheses):

- A-fx: .0116 (.0117 / .0114) — against pre-2001's .0104
- A-cp: .0142 (.0143 / .0140) — against pre-2001's .0063
- B-ir: .0000 (.0000 / .0000); B-fx: .0000 throughout;
  B-cp: .0000 throughout; B-cr: .0037 (.0037 / .0038);
  B-eq: .0021 (.0020 / .0020)

The verdict is invariant across eras: post-2001 the battery
carries the same ~1% of held-out discriminative mass on the
ACTIVE bases, and effectively none on the INACTIVE bases.
Endorsed share inside (literal): A-fx .0844, A-cp .0241,
zero on every B basis. Outside survivor mass post-2001 is
B-side heavy (B-cp 3,180 of 3,181 total mass; B-fx 1,881;
B-eq 1,158; B-cr 1,099) with the A-side residual small
(A-fx 12.46; A-cp 0) — the same shape as pre-2001, priced
now on post-2001 bodies rather than stated as a bound.
