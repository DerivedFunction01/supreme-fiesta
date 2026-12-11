# Rated-feature register fragment — family: beacon-b (lane 03, ML strand)

For lane 14 successor (cascade strata design) and the
coordinator. Ratings are a selection stratum for cascade
design; they never label. Gold entry stays blind-read.

**Basis.** Feature = leaf fires for a register cell iff a
hit row's adsh equals the cell's accession, dashes
normalized away on both sides (the cured join). Register:
`knowns.csv` at fire time, 31,375 decided cells. Hit set:
lane 02 re-drive `beacon-b-rd1-20261203T195638Z`, complete +
collected (hits 77,012,433 B, sha256 ad4c5bdb…; terminal
counts complete at 2,325 cells). Instrument
`mining/feature_rating.py`; machine output deposited as
`mining/rating-beacon-b.json` (sha256 6294ff0c…). Run of
record `derivative-mining-rating-beacon-b-20261203T214100Z`
on local-main, ran-green. (First fire `…T213037Z` failed at
upload with the register file, tunnel flap; sequential
re-fire is the run of record.)

**Rating form.** Per leaf × class: global, era-level
(pre2001 / fas133 / fas161 / offsetting / asu), shrunk
mixtures w·era + (1−w)·global, w = n_e/(n_e + k),
k ∈ {25, 100, 400}. Separation = recall on ACTIVE_YE −
hit rate on INACTIVE. Support floor 5.

## The direction finding (read before the tables)

The beacon family's absence forms do **not** rate as
nonuse evidence. The n1b forms ("none outstanding" /
"not outstanding" at year-end) separate **for** ACTIVE_YE,
strongly: `n1b_cr_not_outstanding` × cr separation **.413**
(197 register hits, precision .645), `n1b_ir_not_outstanding`
× ir **.260** and × cr **.332** (751 hits),
`n1b_cp_not_outstanding` × cp **.153**. The mechanism is
visible in the components: a filing that states nothing is
outstanding is a filing running a derivatives programme —
INACTIVE filers almost never discuss outstanding status
(inactive hit rates .005–.104 against active recall
.14–.42). The n1a general forms are weaker and mixed:
`n1a_gen_does_not_use` separates mildly for ACTIVE
(+.014…+.053 across classes, 318 hits);
`n1a_gen_no_derivative_financial_instruments` is the only
n1a form that separates against ACTIVE, and only at
−.004…−.010 (50 hits). **No beacon absence form in this
family should be consumed as a nonuse signal on its face
rating**; the n1b forms are programme-presence markers
whose statement happens to be an absence at year-end —
which is precisely the ACTIVE_YE / EXITED distinction the
register's states exist to keep apart.

The positive forms rate as expected: `p1a_cr_may_use` × cr
.292, `p1a_cr_may_enter_into` × cr .227, `l1_fx_outstanding`
× fx .197 / × cr .211, `p1a_cp_may_use` × cp .091 at
precision .806.

## Weighting test — winner per class

| class | global | era | shrunk25 | shrunk100 | shrunk400 | winner |
|---|---|---|---|---|---|---|
| ir | .0414 | .0515 | .0446 | .0443 | .0436 | era |
| fx | .0357 | .0441 | .0377 | .0375 | .0370 | era |
| cp | .0403 | .0645 | .0550 | .0541 | .0514 | era |
| cr | .1012 | .0897 | .0764 | .0776 | .0816 | global |
| eq | .0352 | .0361 | .0279 | .0282 | .0293 | era |

Era-level wins ir/fx/cp/eq; global wins cr; no shrunk
mixture wins any class — the same winner pattern as the
corrected chain family except eq, which flips to era here.

## Inversions

43 era inversions are recorded in the machine output;
the ten largest by swing are:

- n1b_ir_none_outstanding × cr, asu: +.1485 → −.0211
- n1b_ir_none_outstanding × cr, pre2001: +.1485 → −.0051
- n1b_ir_not_outstanding × eq, asu: +.0830 → −.0430
- n1b_fx_not_outstanding × cr, asu: +.1153 → −.0079
- p1a_fx_may_use × cr, asu: +.0933 → −.0062
- n1b_cp_not_outstanding × cr, offsetting: +.0371 → −.0300
- n1b_fx_none_outstanding × cr, asu: +.0582 → −.0044
- p1a_cp_may_use × cr, asu: +.0224 → −.0318
- n1b_fx_not_outstanding × eq, asu: +.0468 → −.0071
- p1a_cp_may_enter_into × cr, fas161: +.0393 → −.0111

The pattern is consistent: cross-class cr readings invert
in the late eras (asu especially), where the pooled
rating's sign does not survive era stratification.

## Clusters

Co-hit Jaccard over decided accessions, single-linkage at
≥ 0.5: **no pair clusters** — all 31 leaves stand as
singleton clusters. Nearest pairs are the within-class
absence/potential twins: n1b_cr_not_outstanding ~
p1a_cr_may_use at .399, n1b_fx_not_outstanding ~
p1a_fx_may_use at .386, p1a_cr_may_enter_into ~
p1a_cr_may_use at .380 — the absence and potential forms
of a class co-fire in the same filings, which is the
direction finding stated geometrically.

## Guard-feature test

No leaf in this family is a NOT-leg construction; the
family's absence forms are direct phrases, rated above on
their own legs. The guard test does not apply here — its
first positive case in the programme is entryverb-b's
`ev_fence_force`, filed in that family's fragment.
