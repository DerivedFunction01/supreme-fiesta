# Rated-feature register fragment — family: entryverb-b (lane 03, ML strand)

For lane 14 successor (cascade strata design) and the
coordinator. Ratings are a selection stratum for cascade
design; they never label. Gold entry stays blind-read.

**Basis.** Feature = leaf fires for a register cell iff a
hit row's adsh equals the cell's accession, dashes
normalized away on both sides (the cured join). Register:
`knowns.csv` at fire time, 31,375 decided cells. Hit set:
lane 02 re-drive `entryverb-b-rd2-20261203T195521Z`, complete
+ collected (hits 42,298 B, sha256 24d554e1…). Instrument
`mining/feature_rating.py`; machine output deposited as
`mining/rating-entryverb-b.json` (sha256 58b8fc4c…). Run of
record `derivative-mining-rating-entryverb-b-20261203T213643Z`
on local-main, ran-green. (First fire `…T213029Z` failed at
upload — the local tunnel dropped the register file; the
sequential re-fire is the run of record.)

**Coverage, named first.** The family's banked hit set
carries hits for 25 cells / 126 hits, and every one of the
126 belongs to a single leaf, `ev_fence_force`. The family's
other leaves carry zero hit rows in the banked set. What
follows is therefore a one-leaf fragment, and a thin one.

## The one rated leaf

`ev_fence_force` fires on **4 decided register accessions**
— below the rating's support floor of 5. Global separation
by class: ir −0.000, fx −0.001, cp +0.001, cr −0.001,
eq +0.001; precision .00–.25, recall ≤ .001 everywhere. No
era inversion is recorded (no era stratum reaches the
floor either). The machine output's per-class "winner"
(shrunk25) is a scoring-form artifact at this support —
the shrunk mixtures score without the floor the global and
era variants observe — and **no variant winner is claimed
for this family**. The leaf does not separate on the
register, in any variant, at any era.

## Guard-feature test — applies, and is the point

`ev_fence_force` is a fence form: a NOT-leg construction.
Per the standing test, a variant whose rating is carried
entirely by its NOT legs is a **guard feature, not a signal
feature** — and this leaf is exactly that case by
construction, independent of its numbers: its per-leaf
rating is nil because a fence's work is done inside
combinations (excluding the filings a positive leg would
otherwise over-claim), which the per-leaf rating cannot
price. Lane 14 should carry `ev_fence_force` as a guard
feature for combination design and draw no signal
expectation from this fragment. If a later family's
combination pricing wants the fence's in-combination
price, that is the combinations leg's measurement, priced
when a positive sibling leaf's hit set lands with support.
