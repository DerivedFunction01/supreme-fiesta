# Menu chain scoring — priced fragment (lane 14, 2026-12-03)

Register scored: `pricing/tuning-menu-chain.json` (5 anchor leaves /
250 cells), priced beside the clique under
`pricing/instrument-menu-family.md` (chain form; successive
intersections, link by link; the two prices — class price on the
anchor node, state price on the links — kept separate throughout).
Data companion: `pricing/menu-chain-scoring-20261203.json`.

**Specimen frame:** register current heads, decided states only,
accession filing-year 2001–2025 (the fired cells' universe), hits
joined to gold by accession. Frame per class: ir 4,568 specimens
(1,268 usage), fx 4,568 (1,067), cp 4,567 (557), eq 4,568 (714),
cr 4,568 (289). Delivered shards verified before merging: both
counts.json sha256 and both hits.jsonl line counts (157,814 /
17,624) match the delivery record exactly.

## Verdicts

- **ir — ADOPT the chain form** (anchor ∧ path component ≥2 ∧
  position pair on a component noun): **P .914 / R .252** (349
  specimens: 309 ACTIVE_YE / 10 EXITED_YE / 30 INACTIVE). The chain
  strictly dominates the clique's best-precision stratum (clique
  ≥4: P .766 / R .248) at the same recall, and the clique-only
  residue — the complete graph's extra pairs — prices **P .455**
  (240 usage against 287 INACTIVE over 527 specimens): the extra
  pairs buy recall .189 at a stratum precision no adoption reads.
  The delta is recorded here as the price; the clique-pooled form
  (P .638 / R .441) is not the earning form. Verdict's incumbent
  leg rests on GAP-INCUMBENT below.
- **fx — HOLD.** The chain is not computable on banked sets:
  0 of 4 path edges stand in the only clique hit store. The anchor
  node's class price stands (below). The truncated clique over
  the 4 banked fx leaves returns 4 specimens at P 1.0 — a coverage
  artefact, not a family price, and no verdict rests on it.
- **cp — HOLD.** No link hit sets banked (0/20 clique leaves;
  counts only, and counts cannot intersect). Chain and clique both
  unpriced; only the anchor node's class price stands.
- **eq — HOLD.** No link hit sets banked (0/14 clique leaves).
  Chain and clique both unpriced; only the anchor node's class
  price stands.
- **cr — HOLD.** No link hit sets banked (0/14 clique leaves).
  Chain and clique both unpriced; only the anchor node's class
  price stands.

## The two prices, per class

**Class price — the anchor node alone** (the node's class
certainty; per the register note it prices nothing for adoption
by itself and is reported as the pair's first member):

| class | anchor | specimens hit | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|---|
| ir | "interest rate swaps" | 1,213 | 821 / 65 / 327 | .730 | .699 |
| fx | "foreign currency swaps" | 109 | 98 / 2 / 9 | .917 | .094 |
| cp | "commodity swaps" | 114 | 59 / 4 / 51 | .553 | .113 |
| eq | "equity swaps" | 100 | 44 / 5 / 51 | .490 | .069 |
| cr | "credit default swaps" | 332 | 199 / 12 / 121 | .636 | .730 |

**State price — the links** (computable for ir only; the chain
hit's usage mass is 96.9% ACTIVE_YE — the links separate
held-at-anchor from never-used, and land on EXITED_YE only
10 times in 319 usage hits):

| ir form | specimens | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| chain ≥2 + position | 349 | 309 / 10 / 30 | .914 | .252 |
| chain ≥3 + position | 238 | 216 / 5 / 17 | .929 | .174 |
| chain ≥4 + position | 70 | 65 / 2 / 3 | .957 | .053 |
| chain ≥2, menu-only (stratum a absent) | 497 | 391 / 14 / 92 | .815 | .319 |
| clique ≥2 + position | 876 | 532 / 27 / 317 | .638 | .441 |
| clique ≥3 + position | 590 | 405 / 16 / 169 | .714 | .332 |
| clique ≥4 + position | 411 | 304 / 11 / 96 | .766 | .248 |
| clique ≥2, menu-only | 1,180 | 611 / 37 / 532 | .549 | .511 |

Stratum (a) reads as the family's hypothesis: the position pair
is worth +.099 precision on the chain (.815 → .914) and +.089 on
the clique (.549 → .638); menu-only forms carry the false mass
in both topologies.

## Closing-in curves (successive intersections, universe accessions)

ir (the only class whose links stand banked): anchor 134,795 →
∧ any path edge 37,601 → path component ≥3: 17,226 → ≥4: 4,183 →
∧ position pair on a component noun (the chain hit): 22,802. The
curve closes in monotonically and no single link carries the
chain: the position intersection, applied last, removes 39% of
the ≥2-component set — the position pair is the discriminating
member, priced as such; the path edges before it close the set
to 28% of the anchor universe without collapsing it.

fx / cp / eq / cr curves stand at L0 only (anchor accessions:
4,712 / 10,144 / 4,470 / 12,358); every later link is the named
gap below, not a zero.

## Stratum (b) — definitional frame, accession-level roll-up

On the gold ∩ fixture-held sub-population (ir: 368 specimens, 124
usage; lane 03's span emit, `definition_only` roll-up — the
coarser form, named as such): **no chain or clique hit in the
sub-population is definition-only** — the frame-present cell is
empty (n = 0), so no frame-present price exists to report, and
the frame-absent stratum carries the pooled sub-population price
unchanged (chain P .885 / R .186, n = 26; clique P .693 / R .419,
n = 75). The boilerplate-gradient hypothesis is not contradicted
on this sub-population; its positive leg is unmeasured, not
priced at zero.

## Named gaps

- **GAP-CLIQUE-FX** — fx clique hit sets partial in the one
  banked store (menu-local T021859Z): 4/20 leaves (adjacency
  fx_forwards_collars, fx_forwards_futures; position
  fx_collars_notional, fx_collars_fv); **0/4 chain path edges**.
  The fx chain and the true fx clique are unpriced.
- **GAP-CLIQUE-CP** — no cp clique hit sets banked (0/20 leaves).
  Counts for all 112 clique leaves stand (menu-local counts.json,
  both runs); counts cannot intersect, so cp chain and clique are
  unpriced.
- **GAP-CLIQUE-EQ** — no eq clique hit sets banked (0/14 leaves);
  eq chain and clique unpriced.
- **GAP-CLIQUE-CR** — no cr clique hit sets banked (0/14 leaves);
  cr chain and clique unpriced.
- **GAP-INCUMBENT** — no accession-level hit set for the
  wide-window NEAR(15) incumbent exists in any class (1,526 venue
  run dirs and the repo's store/efts searched). cp's named
  incumbent (`commodity NEAR(15) instruments`) carries only its
  standing document-side price (P .667 / R .194, instruments
  account); the other classes' incumbents stand only as body-side
  account prices over non-identical specimen frames. Every
  verdict's incumbent leg therefore rests on those standing
  prices, not on a same-specimen re-score, and is held to that
  strength.

## What closes the gaps

Completion of the menu-local clique harvest (the run's counts
already cover all 112 leaves; the hit harvest stands at 2,417 of
5,600 cells, ir complete, fx at 178 cells, cp/eq/cr untouched)
prices fx/cp/eq/cr chains and cliques on this same frame with no
new fire. A same-specimen incumbent price needs one accession-
level fire of the five classes' named NEAR(15) forms, or a
ruling that the standing account prices suffice for the
incumbent leg.
