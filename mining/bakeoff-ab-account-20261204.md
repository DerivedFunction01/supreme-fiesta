# ML bake-off — entrant legs (a) + (b) account (lane 03, 2026-12-04)

Findings first. On the held-body basis as it stood at fire
time, the (a)/(b) legs are BODY-BOUND, not method-bound:
2 of 25 era-cells price; 23 return specimen coverage only
because one or both held-body sides fall under the §4
floor (30). Where a cell prices, both methods separate
strongly. The fixture-store expansion (673 cases captured
the same night, store 871 → 1,544) enlarges exactly this
basis; a re-run of these shards against the widened store
plus the register body banks is the priced next round.

## Basis (assembly, instrument, bar — per shard output)

- Assembly: knowns.csv at the synced register head
  (45,039 rows; 41,832 decided cells; byte-identical
  across shards, md5 371c4509…) joined to bodies held in
  three planted fixture-schema stores (held 871-case
  store sha e0e9bbf0…; pre2001 store; cp regbodies).
  Decided cells per class ≈ 8,360–8,369; no-body ≈ 8,100
  per class — held bodies cover only ~260 decided cells
  per class. That coverage, not the register, is the bar
  every figure below is priced against.
- Instrument: mining/bakeoff_ab.py over the standing
  kmeans_extract machinery (count_units_par /
  matrix_from_counts / run_basis, unmodified) + sklearn
  ComplementNB and L2 logistic regression.
- Bar: per era-cell, ACTIVE vs INACTIVE on held-body
  units; a cell enters the feature legs only with both
  sides ≥ 30 held (§4 floor); (a) = split-half AUC (two
  seeded splits, both directions, 4 evaluations);
  (b) = spherical KMeans stability + candidate leaves.
- Payload-face fact: the battery-phrase marking leg did
  not import in-session (`families` not staged with the
  shards), so candidate leaves are unmarked against the
  battery; the forma and kmeans legs are unaffected.

## Priced cells

- fx / pre2001 (held 78: 32 ACTIVE / 46 INACTIVE):
  (a) CNB AUC .9527, LR AUC .9762. (b) k=5, 13 candidate
  leaves over the clusters.
- cp / pre2001 (held 77: 46 ACTIVE / 31 INACTIVE):
  (a) CNB AUC .8139, LR AUC .7823. (b) k=9, 26 candidate
  leaves.

## Specimen-only cells (held ACTIVE / INACTIVE under floor)

- ir: pre2001 misses by ONE active unit (29 / 46);
  fas133 21, fas161 13, offsetting 14, asu 14 ACTIVE held.
- cr: ACTIVE held 5 / 0 / 4 / 2 / 3 across the eras —
  the thinnest class on held bodies.
- eq: ACTIVE held 10 / 5 / 2 / 6 / 9.
- fx, cp post-2001 eras: ACTIVE held 8–16 per era.

## Reading

The two priced cells corroborate the form-(a) family's
standing: on pre-2001 prose the tfidf family separates
ACTIVE from INACTIVE at .78–.98 AUC, and KMeans surfaces
double-digit candidate leaves per cell. No cross-era or
cross-class conclusion is priced — the basis does not
carry it. The binding constraint is body supply per cell,
which is precisely what the expansion capture and lane
02's register body banks feed; the (a)/(b) re-run prices
when the widened store is planted for the shards.

Per-shard outputs: mining/bakeoff-ab-{ir,fx,cp,cr,eq}.json
(full k-grids, cluster detail, candidate lists, assembly
blocks). Entrant sets (c) and (d) price on their own
staging (the (d) 514-leaf harvest is staffed at the
runner seat).
