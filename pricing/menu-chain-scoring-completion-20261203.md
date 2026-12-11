# Menu chain scoring — completion fragment (lane 14, 2026-12-03)

Completes `pricing/menu-chain-scoring-20261203.md` (304b71f4),
which adopted the chain form for ir and held fx/cp/eq/cr on the
incomplete clique harvest. Data companion:
`pricing/menu-chain-scoring-completion-20261203.json`.

**Headline finding: the set delivered as the clique completion
is not the clique completion.** The CPMATRIX merged set (run
derivative-efts-counts-cpmatrix-local-rd1-20261203T160316Z) was
audited leaf by leaf before any scoring: its own run registry
entry shows it fired
`derivative-efts-counts-cpmatrix-local-leaves.json`, and its
345,934 hit rows carry **208 distinct leaves, every one a
cp commodity-name NEAR leaf** (`cp.<commodity>_near_<term>`
at w8/w20/w30) — **zero of the 112 menu clique leaf ids, zero
menu leaves of any kind**. The original cpmatrix run
(T021411Z) is the same family (113 leaves, all cp.*). The only
banked menu clique hit store remains menu-local T021859Z —
2,417 of 5,600 cells, 48 leaves with hits (ir 44/44, fx 4/20,
cp 0/20, eq 0/14, cr 0/14) — exactly the inventory 304b71f4
recorded; a counts.json leaf census over every
derivative-efts-counts-* results dir finds no other store.
The four held classes are therefore exactly as computable as
they were at filing: not computable. No chain or clique price
for fx/cp/eq/cr is quoted in this fragment, because none
exists to quote.

**Supersession.** This fragment supersedes the held portion
of 304b71f4 in three respects only: (1) the four HOLD verdicts
are re-issued on the audited delivery, resting on the delivery
finding rather than on the expectation that the named supply
closes the gaps; (2) the anchor-node prices and the ir
figures are re-stated on the grown register; (3) the
"what closes the gaps" account is corrected (below). The ir
ADOPT verdict stands as filed.

**Specimen frame:** register current heads, decided states
only, accession filing-year 2001–2025 — the frame of
304b71f4, re-derived on the register as it now stands
(4,814 / 4,813 / 4,814 / 4,817 / 4,817 specimens per class;
usage 1,330 / 1,112 / 580 / 748 / 298). **Join discipline:
accession-exact, with dash normalization on BOTH sides** —
hit adsh and register accession alike are stripped of dashes
before the join. Accessions standing under two keys with
divergent decided states are dropped and counted (ir 5,
fx 6, cp 5, eq 0, cr 0); 630 register rows carry accessions
that are not 18-digit EFTS accessions and fall outside the
frame by construction. **Dedupe:** every hit set was
deduplicated on (leaf, id) — the harvest row identity —
before any intersection (duplicate rows found: CPMATRIX rd1
86 of 345,934; menu-local store 583 of 901,332; chain-a 93;
chain-b 2; the cpmatrix original 1 of 219,610). The delivery
note's duplicate warning is confirmed in kind — the merged
file does carry duplicates from the re-walked cell — and is
immaterial: the set prices nothing here, its leaf family
being disjoint from the menu register.

## Verdicts

- **fx — HOLD (stands).** Chain and clique remain unpriced:
  2/10 adjacency and 2/10 position leaves banked, 0/4 path
  edges — the position 304b71f4 recorded, unchanged by the
  delivery. The truncated 4-leaf clique artefact (4 specimens,
  P 1.0) remains a coverage artefact; no verdict rests on it.
  Anchor node re-priced: **P .919 / R .092** (filed .917 /
  .094). GAP-INCUMBENT stands: the verdict's incumbent leg
  rests on standing account prices, not a same-specimen
  re-score.
- **cp — HOLD (stands).** No link hit sets banked (0/20
  leaves); chain and clique unpriced. Anchor node re-priced:
  **P .558 / R .116** (filed .553 / .113). GAP-INCUMBENT
  stands; cp's named incumbent (`commodity NEAR(15)
  instruments`) still carries only its standing document-side
  price (P .667 / R .194).
- **eq — HOLD (stands).** No link hit sets banked (0/14
  leaves); chain and clique unpriced. Anchor node re-priced:
  **P .495 / R .071** (filed .490 / .069) — still the weakest
  node of the five. GAP-INCUMBENT stands.
- **cr — HOLD (stands).** No link hit sets banked (0/14
  leaves); chain and clique unpriced. Anchor node re-priced:
  **P .639 / R .718** (filed .636 / .730) — still the
  highest-recall node of the five. GAP-INCUMBENT stands.
- **ir — ADOPT stands as filed.** Re-derived on the grown
  register, the adoption pair moves by at most .004 in either
  figure: chain ≥2 + position **P .912 / R .248** (362
  specimens; filed .914 / .252 over 349) against the clique's
  best-precision stratum ≥4 at **P .763 / R .244** (filed
  .766 / .248) — strict dominance at equal-or-better recall
  is preserved, and the clique-only residue re-prices at
  **P .459** over 547 specimens (filed .455 over 527).

## Method reproduction (why the ir recheck can be trusted)

Two reproduction results fix the machinery before any
re-statement is read:

- **The chain definition reproduces the filed closing-in
  curve exactly** on universe accessions — a register-
  independent quantity: anchor 134,795 → ∧ any path edge
  37,601 → component ≥3: 17,226 → ≥4: 4,183 → chain hit
  (≥2 + position pair): **22,802**, digit for digit as filed.
- **The filed clique figures reproduce under
  position-on-a-component-noun, not under the family
  account's literal anywhere-in-filing reading.** On the
  grown register the on-component form gives clique ≥2
  P .639 / R .437 and ≥4 P .763 / R .244 (filed .638 / .441
  and .766 / .248); the anywhere-in-filing form gives ≥2
  P .613 / R .479 and does not reproduce the filed prices.
  The comparison in this fragment therefore rests on the
  on-component form — the definition the filed prices
  actually used — with the anywhere form carried in the
  companion as a sensitivity.

One stratum is **not reproduced and is carried as filed**:
the menu-only (stratum a absent) figures. Three candidate
definitions of the original population give ir chain cells of
48 / 155 / 199 specimens on the current frame against 497
filed on the smaller frame; none reproduces, and the filed
figures sit closest to the unconditioned component
populations themselves (517 chain / 1,223 clique on the
current frame). The original's exact menu-only population is
not recoverable from its artifacts. No verdict in either
fragment rests on this stratum; the companion records the
re-derived variant under its own definition, named as such.

Stratum (b) (definitional frame) stands as reported in
304b71f4 — unpriced for the four held classes there and here,
its positive leg unmeasured, not priced at zero.

## The two prices, per class (grown register)

**Class price — the anchor node alone:**

| class | anchor | specimens hit | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|---|
| ir | "interest rate swaps" | 1,266 | 862 / 66 / 338 | .733 | .698 |
| fx | "foreign currency swaps" | 111 | 100 / 2 / 9 | .919 | .092 |
| cp | "commodity swaps" | 120 | 63 / 4 / 53 | .558 | .116 |
| eq | "equity swaps" | 107 | 47 / 6 / 54 | .495 | .071 |
| cr | "credit default swaps" | 335 | 202 / 12 / 121 | .639 | .718 |

**State price — the links (ir only; the other classes' links
stand in no banked hit set):**

| ir form | specimens | ACTIVE / EXITED / INACTIVE | P | R |
|---|---|---|---|---|
| chain ≥2 + position | 362 | 320 / 10 / 32 | .912 | .248 |
| chain ≥3 + position | 248 | 225 / 5 / 18 | .927 | .173 |
| chain ≥4 + position | 74 | 69 / 2 / 3 | .959 | .053 |
| clique ≥2 + position | 909 | 553 / 28 / 328 | .639 | .437 |
| clique ≥3 + position | 612 | 417 / 17 / 178 | .709 | .326 |
| clique ≥4 + position | 426 | 314 / 11 / 101 | .763 | .244 |

## Named gaps

- **GAP-CLIQUE-FX / -CP / -EQ / -CR** — unchanged, in the
  same terms as 304b71f4: the menu clique hit harvest in
  menu-local T021859Z stands at 2,417 of 5,600 cells
  (ir complete; fx 178 cells / 4 leaves; cp/eq/cr untouched).
- **GAP-INCUMBENT** — unchanged: no accession-level hit set
  for any class's wide-window NEAR(15) incumbent exists; the
  incumbent leg of every verdict rests on standing account
  prices over non-identical frames.
- **GAP-DELIVERY** — new: the set delivered as the clique
  completion (CPMATRIX merged set) is a different leaf
  family and intersects the menu clique register in zero
  leaves. Whether the misfire sits in the run's leaf file or
  in the delivery's naming is lane 02's to say; the scoring
  consequence is identical either way.

## What closes the gaps

What 304b71f4 named, unchanged in substance and now the
only outstanding act: **completion of the menu-local clique
hit harvest** — 3,183 of 5,600 cells outstanding (fx 16
leaves, cp 20, eq 14, cr 14; 64 leaves), with counts for all
112 leaves already standing, so the completion is a hit
harvest only, no new counts fire. On its landing, fx/cp/eq/cr
chains and cliques price on this same frame and method with
no further precondition, and the four HOLDs convert to
verdicts. A same-specimen incumbent price still needs one
accession-level fire of the five classes' named NEAR(15)
forms, or a ruling that the standing account prices suffice
for the incumbent leg.
