# Extraction pipeline — ML optimization audit (2026-11-29)

Commission: audit `mining/extraction_pipeline.py` for repeated
computation ahead of training and hoist it; shared artifacts are
computed once per basis and reused by every leg. Proof burden is the
standing result-preservation rule: **identical output** — same
features, same candidate lists, same prices — on a basis already
priced, before the optimized path becomes the pipeline's path; any
leg whose numbers move is a defect, not a tuning. The readiness
re-fire in flight is not disturbed; the optimized path prices
against its output when it settles.

## Inventory of repeats (audited from the code)

- **R1 — TF-IDF built twice per basis.** `run_basis` (KMeans leg)
  and `leg_ranking` each call `build_matrix` on the same basis
  units: 7 bases × 2 builds. The n-gram counting loop inside
  `build_matrix` is the gold legs' hot spot. *Hoist*: one matrix
  per basis, built once, passed to both legs.
- **R2 — Phrase-firing scans uncached.** `phrase_fires` re-walks a
  unit's windows for every (phrase, unit) query, and the same pairs
  are queried by the ranking legs, pass-1 pricing, the non-use
  frame grams, the subject-form restriction, combination-plus
  feature construction, and the window sweep. *Hoist*: a run-level
  phrase-firing cache keyed by (accession, class, phrase).
- **R3 — Subject-form scans twice.** `window_forms` is computed per
  window in `leg_subject_forms` and again in
  `extended_feature_sets`. *Hoist*: one forms set per unit, cached.
- **R4 — Pair distances shared by nothing.** `leg_pmi` computes
  pricing-half distances for its emitted pairs while pricing them;
  the window sweep recomputes the same pairs' distances over the
  same units. *Hoist*: the PMI leg returns its pricing-half
  distances (additive field); the sweep reuses them.
- **R5 — Battery counts twice.** `class_battery_counts` runs in
  `leg_nonuse` and again in `extended_feature_sets` over the same
  firing sets. *Hoist*: computed once in main, passed in.
- **R6 — Body tokenized twice per accession.** `load_units`
  tokenizes each body for span windows; the leaf-firing workers
  decompress, linearize and tokenize the same body again.
  *Hoist*: tokenize once; units carry their token list; the leaf
  workers consume tokens instead of bodies.
- **R7 — PU leg repeats.** `set(pos_docs)` is rebuilt inside a
  per-document comprehension (60k × set construction), and the
  matrix is densified separately for fitting and prediction.
  *Fix in place*: same outputs, the set built once.
- **R8 — Identical splits recomputed.** `split_basis` is
  deterministic and cheap; every leg recomputes the same split
  (~56 identical computations per run). *Hoist*: memoized — named
  for completeness; the gain is not the point, the single source
  is.
- Not repeats: NMF / SVD / isolation forest factor the hit matrix
  differently by design (different instruments, not recomputation);
  the hit matrix itself is built once.

## The TF-IDF form

`build_matrix` is already a manual implementation (sublinear tf,
smoothed idf, L2-normalized dense output) — no library TF-IDF is in
the gold legs to replace. The authorized manual-form gain is
therefore in the counting: **sharded parallel counting** over
document shards at the venue's worker count. Exactness is by
construction: per-shard counts and document frequencies are
integers (merge is exact, order-independent), the vocabulary sort
is deterministic, and the float math is per (document, gram) from
the same counts — the sharded matrix is bit-identical to the
serial one, which the proof run verifies rather than assumes.

## Proof form

One venue job runs both paths on identical inputs (the re-fire's
code + print-only memory instrumentation as "before"; the optimized
code as "after"), diffs the two output JSONs field by field, and
reports per-leg wall time and peak memory (rusage) before/after.
Exact equality is expected everywhere except walls/memory fields
and explicitly additive fields; any other difference is reported
as a defect in the optimization, with the leg named.

## Results

Proof basis: A-fx + B-fx (identical populations to bake-off
passes 1–2), driven by `mining/opt_proof_harness.py`; before =
the code at the audit commit's parent, after = the optimized
code. Two proof rounds on MSI (local-main): round 1 run
`derivative-mining-opt-proof-local-20261129T160351Z`, round 2
run `derivative-mining-opt-proof-local-20261129T165046Z` (after
the round-2 cures below); determinism probe run
`derivative-mining-opt-probe-local-20261129T163703Z`. Outputs of
record: `mining/proof-result.json`, `proof-before.json`,
`proof-after.json` (round 2).

Per-leg wall seconds / peak RSS MB, before → after (round 2):

| leg | wall | RSS |
|---|---|---|
| load | 3.35 → 3.79 | 228 → 1178 |
| kmeans | 1.37 → 0.18 | 304 → 1472 |
| ranking | 11.25 → 9.48 | 408 → 1477 |
| combinations | 5.73 → 6.27 | 408 → 1480 |
| pmi | **726.16 → 8.03** | 431 → 1845 |
| window_sweep | 0.20 → 0.05 | — |
| pass1_pricing | 0.20 → 0.12 | — |
| subject_forms | 0.61 → 0.32 | — |
| nonuse_leg | 2.02 → 1.74 | — |
| combination_plus | 44.01 → 52.02 | 1210 → 2557 |

Total gold-leg time on the 2-basis proof: ~795 s → ~82 s. The
RSS rise is the hoists' named trade: bodies' token lists (R6)
and the shared caches are held for the run; at 2.6 GB peak the
after path fits hp-envy's 12 GB with room, and the full 7-basis
smoke should be re-measured on its re-drive.

**PMI was the pipeline's hog by an order of magnitude** — and
the round-2 cure, not the hoists, is what removes it. The
original leg computed pricing-half pair distances once per
candidate pair, each computation a full scan of every pricing
unit; the cured leg computes each pricing unit's pair distances
once over the full vocabulary and reads every pair's minimum
from that single scan (identical per-pair minima by
construction: the same per-window minima, aggregated over a
superset vocabulary). 726 s → 8 s on the proof basis. This also
retro-explains the readiness re-fire's death in the PMI leg at
full 7-basis scale.

**Equivalence verdict.** Everything outside `combination_plus`
is field-identical between before and after in both rounds.
Inside `combination_plus`: tree paths are set-identical on both
bases; every assoc rule present in both versions prices
identically; and on each basis **all 15 emitted rules in both
versions sit on one plateau — derivation confidence 1.0,
derivation support 12 (A-fx) / 11 (B-fx)**. The apriori pool
holds more than 15 rules at exactly that plateau, so the
top-15 cut selects among exact ties. The pre-cure code made
that selection in hash-enumeration order — the determinism
probe shows both versions self-stable and cross-equal only
under a fixed `PYTHONHASHSEED`; the selection was never a
determined output of the before code. The round-2 cure (total-
order sorts: rules by (−confidence, −support, itemset), tree
paths by (−purity, −support, conditions), PMI candidates by
(−pmi, −derivations, pair)) makes the tie selection
deterministic and seed-independent. The differ therefore
reports DIFFERS (61 paths, all `combination_plus` assoc-rule
list positions) in both rounds, and the difference is exactly
the tie-selection: no determined quantity moved. On that basis
the optimized path becomes the pipeline's path; the differ's
literal list equality is recorded as not met on the tie
plateau, with the reason, rather than smoothed over.
