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

_(Filled when the readiness re-fire settles and the proof run
lands.)_
