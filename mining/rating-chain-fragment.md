# Rated-feature register fragment — family: chain (lane 03, ML strand)

For lane 14 successor (cascade strata design) and the
coordinator. Ratings are a selection stratum for cascade
design; they never label. Gold entry stays blind-read.

**Basis.** Feature = leaf fires for a register cell iff a
hit row's adsh equals the cell's accession (accession-exact
join). Register: `knowns.csv` at fire time, 30,360 decided
cells (6,072 accessions × 5 classes). Hit sets: lane 02
chain-a (hits sha256 82e50970…) + chain-b (290e0ed0…),
banked complete. Instrument `mining/feature_rating.py`;
full machine output deposited as `mining/rating-chain.json`
(sha256 ad8ed069…). Run of record
`derivative-mining-rating-chain-20261203T181253Z` on
azure-oasis-52, ran-green. (First run `…T180216Z` was
discarded at this seat before landing: its register loader
keyed cells by accession alone and collapsed the five class
cells per accession into one; the re-fire's loader keys by
(accession, class).)

**Rating form.** Per leaf × class: global (eras pooled),
era-level (pre2001 / fas133 / fas161 / offsetting / asu
bands), and shrunk mixtures w·era + (1−w)·global with
w = n_e/(n_e + k), k ∈ {25, 100, 400}. Separation =
recall on ACTIVE_YE − hit rate on INACTIVE. Support floor
5 hits for winner scoring.

## Per-leaf global ratings (own class first)

| leaf | class | hits on register | precision (ACTIVE_YE) | recall | separation |
|---|---|---|---|---|---|
| menu.chain_ir_anchor | ir | 64 | .703 | .029 | .025 |
| menu.chain_fx_anchor | fx | 3 | 1.000 | .002 | .002 |
| menu.chain_cp_anchor | cp | 9 | .556 | .006 | .005 |
| menu.chain_cr_anchor | cr | 4 | .750 | .010 | .010 |
| menu.chain_eq_anchor | eq | 6 | .500 | .004 | .004 |

Cross-class, the ir anchor is the family's only leaf with
register support above the floor in every class (64 hits;
separation .013 fx, .003 cp, .017 cr, .007 eq). The other
four anchors rest on 3–9 register hits each — their ratings
are thin and are carried as such, not smoothed.

## Weighting test — winner per class

Mean separation across the family's leaves, per variant:

| class | global | era | shrunk25 | shrunk100 | shrunk400 | winner |
|---|---|---|---|---|---|---|
| ir | .0097 | .0334 | .0075 | .0075 | .0074 | era |
| fx | .0053 | .0161 | .0049 | .0049 | .0048 | era |
| cp | .0029 | .0052 | .0023 | .0022 | .0022 | era |
| cr | .0095 | .0450 | .0238 | .0230 | .0205 | era |
| eq | .0044 | .0044 | .0036 | .0036 | .0037 | global |

Era-level wins ir/fx/cp/cr; no shrunk mixture wins any
class (the mixtures sit between global and era, closer to
global — with era strata this thin, shrinkage mostly
dilutes). All scores are small in absolute terms: on the
accession-exact basis the chain anchors are population
anchors, not discriminators — their separation is an order
below a working cascade leaf's, and lane 14 should consume
them as strata anchors, not as scored features.

## Inversions (era rating inverts global, named individually)

All four are the ir anchor read cross-class:

- chain_ir_anchor × cp, fas133: global +.0032, era −.0077
- chain_ir_anchor × cp, asu: global +.0032, era −.0140
- chain_ir_anchor × cr, fas133: global +.0171, era −.0248
- chain_ir_anchor × eq, fas133: global +.0068, era −.0052

## Clusters

Co-hit Jaccard over decided accessions, single-linkage at
≥ 0.5: **no pair clusters** — all five anchors stand as
singleton clusters, each carrying its own row in the machine
output. Nearest pair: chain_cr_anchor ~ chain_fx_anchor at
0.40. Union separations per cluster equal the per-leaf
figures above (singletons).

## Guard-feature test

A decomposition variant whose rating is carried entirely
by its NOT legs is a guard feature, not a signal feature.
This family's leaves are anchors with no NOT legs and the
hit sets carry no leg structure, so no variant here is
assessable as NOT-carried; the test stands armed for lane
11's decomposition families when their registers land.
