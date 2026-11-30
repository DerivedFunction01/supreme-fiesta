# Item 6 — token interning: proof and landing (2026-11-29)

Findings first: **interning is result-preserving and lands.** The
fixed-seed smoke pair is identical on every determined section,
and the A-fx/B-fx harness proof is identical outright. The
interned path is the pipeline's path from this commit.

## What interning is

Inside `load_units(..., intern=True)`, each unit's tokens are
encoded once against the corpus vocabulary in **sorted-token
order**, so id-tuple comparison reproduces string-tuple order
exactly (including `build_matrix`'s vocabulary sort); token
lists and windows become `array('I')`; out-of-vocabulary encodes
to −1 and never matches. Boundary translation sits exactly
where string forms cross into the interned space:
`phrase_fires` (bake-off), the pipeline's `pair_distance` /
`phrase_fires_in` / `window_forms` (patterns built lazily in id
space) / `leaf_firing_sets` (parsed operands translated,
recursively for NEAR), with emission decoded back
(`decode_gram` for ranked terms, `decode_token` for PMI pairs
and distribution keys) and stopword checks against `STOPWORD_IDS`.
Opt-in by construction: the pipeline's main loads interned; the
forma benchmark and the other instruments keep the string path.

## Proof

Harness (A-fx + B-fx, `PYTHONHASHSEED=0`, verdict = parsed-JSON
deep-equality with wall/RSS stripped), run
`derivative-mining-internproof-20261130T031452Z` on MSI:
**IDENTICAL** (outputs `intern-proof-before.json` /
`intern-proof-after.json`, byte-equal at 151,871 B). Two
divergences were found and cured on the way, both tie-order /
boundary defects of the translation, not of the idea:

1. PMI's vocabulary cut (`most_common(600)`) breaks ties by
   document-frequency insertion order, which follows each unit's
   `seen`-set iteration — string-hash order in the string path,
   int-value order when interned. Cure: when interned, `leg_pmi`
   builds each unit's `seen` set over decoded strings in window
   order, reproducing the string path's insertion sequence.
2. `leg_ranking` passed the vocabulary entry itself to
   `phrase_fires` — under interning an id tuple, which the
   boundary then double-encoded (all −1) and never fired. Cure:
   pass `tuple(term.split())` — the decoded term's tokens.

Landing proof (the fixed-seed smoke pair): the settled smoke
re-fired twice on hp-envy under `PYTHONHASHSEED=0` with
identical inputs — HEAD string-path modules
(`derivative-mining-smoke-seed-before-20261130T034258Z`, 849 s)
and the interned modules
(`derivative-mining-smoke-seed-after-20261130T040357Z`, 800 s).
Deep-compared with timing/memory stripped: **identical on every
determined section**, `hit_legs` included (same shard population
both sides). The only differing sections are `walls_s` and
`walls_mem_mb` themselves. The earlier unseeded pair's
differences were the known hash-order tie instability in the
tie-sensitive sections, equal under the fixed seed — the same
adjudication as the optimization proof.

## Price

Per-leg on the harness bases: combination_plus wall 36.27 →
33.33 s with peak RSS 2,533 → 1,412 MB; ranking 11.14 → 9.01 s;
PMI 8.5 → 6.53 s; combinations 5.49 → 8.19 s (slower);
nonuse_leg 1.95 → 3.11 s (slower); every leg's cumulative peak
≈2,019 → 1,313 MB. Interning buys memory and the heavy legs'
wall; two light legs pay a small translation tax. Net: the
pipeline's memory ceiling drops by roughly a third on the
priced bases, which is the binding resource on the local
venues.
