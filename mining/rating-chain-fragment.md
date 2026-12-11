# Rated-feature register fragment — family: chain (lane 03, ML strand) — CORRECTED

For lane 14 successor (cascade strata design) and the
coordinator. Ratings are a selection stratum for cascade
design; they never label. Gold entry stays blind-read.

**Correction notice.** This fragment supersedes the version
landed at fb667b91 in full. That version's figures rested on
a defective join in the rating instrument: `knowns.csv`
accessions are mixed-format (249 dashed of 6,112 distinct;
the rest dashless) while every hit adsh is dashed, and the
instrument joined verbatim — so it fired only on the dashed
minority (ir anchor support read 64 against a true 1,313).
Lane 14's verification (2026-12-03) established the defect
from split fingerprints; the cure is dash normalization on
both sides of the join in `mining/feature_rating.py`
(empty-accession rows dropped), and every figure below is
re-derived on the cured join. The earlier winner pattern
and inversions do not survive and are replaced, not
annotated.

**Basis.** Feature = leaf fires for a register cell iff a
hit row's adsh equals the cell's accession, dashes
normalized away on both sides. Register: `knowns.csv` at
fire time, 30,030 decided cells. Hit sets: lane 02 chain-a
(hits sha256 82e50970…) + chain-b (290e0ed0…), banked
complete. Instrument `mining/feature_rating.py`; machine
output deposited as `mining/rating-chain.json` (sha256
ecf4f1f6…). Run of record
`derivative-mining-rating-chain-20261203T183512Z` on
azure-oasis-52, ran-green.

**Rating form.** Per leaf × class: global (eras pooled),
era-level (pre2001 / fas133 / fas161 / offsetting / asu
bands), and shrunk mixtures w·era + (1−w)·global with
w = n_e/(n_e + k), k ∈ {25, 100, 400}. Separation =
recall on ACTIVE_YE − hit rate on INACTIVE. Support floor
5 hits for winner scoring. A leaf's hit count is
class-independent (each accession carries all five class
cells); precision/recall/separation vary by class gold.

## Per-leaf global ratings

| leaf | register hits | own class | precision | recall | separation |
|---|---|---|---|---|---|
| menu.chain_ir_anchor | 1,313 | ir | .654 | .552 | .469 |
| menu.chain_fx_anchor | 114 | fx | .877 | .076 | .074 |
| menu.chain_cp_anchor | 123 | cp | .512 | .079 | .068 |
| menu.chain_cr_anchor | 344 | cr | .584 | .679 | .657 |
| menu.chain_eq_anchor | 108 | eq | .435 | .065 | .054 |

Cross-class, the anchors are broad: the ir anchor carries
separation .227 (fx), .172 (cp), .569 (cr), .141 (eq) —
its cr separation exceeds every leaf's except the cr
anchor's own .657; the cr anchor separates .132 (ir),
.123 (fx), .095 (cp), .210 (eq) besides its own class.
These are real features on the cured basis, not merely
population anchors; the superseded fragment's contrary
reading was the join artifact.

## Weighting test — winner per class

Mean separation across the family's leaves, per variant:

| class | global | era | shrunk25 | shrunk100 | shrunk400 | winner |
|---|---|---|---|---|---|---|
| ir | .1405 | .1574 | .1463 | .1457 | .1441 | era |
| fx | .0953 | .1064 | .0954 | .0952 | .0946 | era |
| cp | .0768 | .1171 | .1057 | .1039 | .0984 | era |
| cr | .3048 | .2591 | .2390 | .2426 | .2536 | global |
| eq | .1007 | .0946 | .0798 | .0807 | .0836 | global |

Era-level wins ir/fx/cp; global wins cr/eq; no shrunk
mixture wins any class. (Against the superseded fragment:
cr flips from era to global; the rest of the winner pattern
holds, at separations an order of magnitude larger.)

## Inversions (era rating inverts global, named individually)

Five, all in the late eras:

- chain_cp_anchor × cr, offsetting: global +.0243, era −.0133
- chain_cp_anchor × cr, asu: global +.0243, era −.0229
- chain_fx_anchor × cr, asu: global +.1756, era −.0124
- chain_fx_anchor × eq, asu: global +.0718, era −.0041
- chain_ir_anchor × eq, asu: global +.1405, era −.0541

The asu-era cross-class readings of these anchors run
against their pooled sign — lane 14's strata design should
not carry a cross-class anchor leg into the asu era on its
global rating.

## Clusters

Co-hit Jaccard over decided accessions, single-linkage at
≥ 0.5: **no pair clusters** — all five anchors stand as
singleton clusters (no pair reaches even 0.2 on the cured
basis). Union separations per cluster equal the per-leaf
figures in the machine output.

## Guard-feature test

A decomposition variant whose rating is carried entirely
by its NOT legs is a guard feature, not a signal feature.
This family's leaves are anchors with no NOT legs and the
hit sets carry no leg structure, so no variant here is
assessable as NOT-carried; the test stands armed for lane
11's decomposition families when their registers land.
