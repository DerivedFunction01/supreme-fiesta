# Menu chain pair completion — cp and eq chains rejected, cliques stand; cr split, anchor node stands; GAP-DELIVERY closes on the pair (lane 14, 2026-12-04)

## Findings

- **GAP-DELIVERY closes on the rd1+rd2 pair**, with one named residual: five
  HTTP-500 errored year-cells carrying 25,396 counted-but-unharvested hits. Four are
  eq's (`menu.eq_options_warrants` 10-K 2003 / 10-K 2011 / 10-K 2016 / 10-Q 2016,
  24,592 hits) and bound only the eq clique ≥2/≥3 price band — every verdict is
  invariant across the maximal counterfactual (below). One is cr's
  (`menu.cr_guarantees_fv` 10-Q 2012, 804 hits) and binds nothing: exactly one gold
  specimen stands in that cell-form and the maximal counterfactual flips zero
  specimens in every cr form.
- **cp — REJECT the chain form; the clique stands as the combination price.**
  Coverage is complete (20/20 leaves, 1,000/1,000 cells — the 268 named cells and
  the `cp_options_fv` partial of fc78669e are harvested entire; no cp cell stands
  among the errored five). Chain ≥2 + position pair prices **P .528 / R .069** —
  below its own anchor node (P .576 / R .108) on both legs: the links buy nothing.
  The clique prices ≥2 P .418 / R .549, ≥4 **P .578 / R .302**.
- **eq — REJECT the chain form; the clique stands as the combination price.**
  Chain ≥2 prices **P .595 / R .052** against the clique ≥4's P .497 / R .099 and
  ≥2's P .227 / R .669: it fails the dominance test on recall, as fx's chain did.
  The clique ≥2 is a mass form (2,660 specimens, P .227 / R .669); ≥4 is its
  precision end (P .497 / R .099).
- **cr — HOLD both combination forms (priced, not adopted); the anchor node
  stands.** Chain ≥2 prices **P .939 / R .133** and clique ≥2 **P .802 / R .212** —
  a split decision: neither strictly dominates the other (chain +.137 precision /
  −.078 recall against ≥2; −.061 / +.084 against ≥3), and both sit far below the
  anchor node's recall (P .625 / **R .623**). The family's dominance test returns
  no winner; the prices stand as strata.
- **ir and fx do not move.** On the pair and the grown register: ir chain ≥2
  P .899 / R .225 (filed .906 / .231), clique ≥4 P .735 / R .223 — **ADOPT stands**,
  dominance intact; fx chain ≥2 P .971 / R .053, clique ≥4 P .609 / R .173 —
  **REJECT stands**. All movement ≤ .011 is register growth; both universe
  closing-in curves reproduce the filed curves exactly at every link.
- **Family property, now five for five:** in every class the chain contributes
  zero specimens the clique misses (chain-only = 0) — the chain is a pure
  precision selection within the clique wherever it earns, and earns only in ir.
- **GAP-INCUMBENT stands for all classes** — the pair is menu leaves only; no
  accession-level NEAR(15) incumbent hit set exists in any banked material.

## The pair, audited

Lane 02's terminal collection (2026-12-04T18:42:32Z): rd2 run
`derivative-efts-counts-menu-local-rd2-20261204T114518Z` complete / ran-green;
hits.jsonl 1,198,367,972 B / **3,576,546 lines = the terminal ledger's
hits_stored exact**, sha256
7766bc9ec0056ec34eb4e965dc4b316ce6b62ab65b16845ae2576d9f4b219b99 (verified at
this seat). rd1 bank: 2,023,573 lines = its hits_stored exact. Pair rows
5,600,119; rd2's ledger is cumulative over rd1's (rd1 coverage ⊆ rd2 coverage,
verified entry for entry; rd2-only year-cells 1,603, rd1-only 0).

Coverage ground truth is `harvested_cells` in the two banked progress files.
Union: **5,534 fully covered year-cells, zero partial** — the rd1 partial cell
(`menu.cp_options_fv`, 10-Q 2007) stands complete in the pair. Accounting
closes exactly: 5,534 harvested + 5 errored + 61 zero-total unwalked = 5,600.
Every uncovered cell classifies, asserted in the pass: the five errored cells,
or a zero-total cell (counts total 0 — nothing exists to harvest: eq
`warrants_notional` 9 cells; cr `swaps_participations` 8,
`protection_participations` 11, `participations_guarantees` 6,
`participations_notional` 27). Per class: ir 44/44 leaves, 2,200/2,200 cells;
fx 20/20, 1,000/1,000; **cp 20/20, 1,000/1,000 — complete**; eq 12/14 leaves
fully harvested, 687/700 cells; cr 9/14, 647/700 (of cr's 53 uncovered cells,
52 are zero-total and one is the errored cell).

**Partial rows stand in the hits files for the five errored cells** — the
harvester banks pagination before the cell's HTTP 500 (the gtrev2b amounts-cell
form): 16,585 distinct (leaf, id) rows — cr_guarantees_fv 700 of 804 counted;
eq_options_warrants 2,199 of 6,294 (2003), 5,591 of 7,128 (2011), 3,395 of
5,069 (10-K 2016), 4,700 of 6,101 (10-Q 2016). Counted totals are taken from
rd2's counts.json and agree with lane 02's account cell for cell. Pricing
excludes every row outside harvested coverage — the coverage filter removed
exactly those 16,585 rows and nothing else (every other banked row stands in a
harvested cell), so all prices below are harvested-set prices, the filed rd1
method unchanged. Priced distinct (leaf, id) pairs: 3,393,950.

Case pooling (owner fact, 2026-12-04) is vacuous on the pair, as on rd1:
variant rows pooled 0; leaf ids are exact in the registers and both banks.

## Verdicts

### cp — REJECT the chain form; clique price stands

Coverage complete; the verdict issues. Chain ≥2 + position pair: **P .528 /
R .069** (91 specimens) — strictly worse than the anchor node it hangs from
(P .576 / R .108) on both legs, and chain-only = 0 against the clique. Deeper
strata are thin and do not cure it (≥3 P .577 / R .043; ≥4 P .731 / R .027 on
26 specimens). The clique is cp's combination price: ≥2 P .418 / R .549
(922 specimens), ≥3 P .490 / R .424, ≥4 **P .578 / R .302**; the clique-only
residue prices P .406 (831 specimens). Against the incumbent's standing
document-side price (`commodity NEAR(15) instruments`, P .667 / R .194) the
clique ≥4 trades −.089 precision for +.108 recall; no accession-level
incumbent set exists to price a replacement, so the clique price is recorded
beside the incumbent, the fx disposition's shape. GAP-CLIQUE-CP **closes**;
GAP-INCUMBENT-CP stands.

### eq — REJECT the chain form; clique price stands, on a named band

Chain ≥2 + position pair: **P .595 / R .052** (79 specimens, 47 usage hits).
Under the dominance test that adopted ir it fails on recall — 0.53× the
clique ≥4's .099 and 0.08× the ≥2's .669 — and against its own anchor node
(P .487 / R .064, 58 usage hits) the links buy +.108 precision while
discarding 11 of the node's 58 usage hits. Chain ≥3/≥4 are degenerate
(2 specimens). Chain-only = 0. The clique stands as eq's combination price:
≥2 **P .227 / R .669** (2,660 specimens — the mass/recall end; the eq
adjacency pairs fire broadly through option-plan prose), ≥3 P .399 / R .239,
≥4 **P .497 / R .099** (the precision end); clique-only residue P .216
(2,581 specimens).

**The bound.** The four errored cells are all one leaf's — `options_warrants`,
an adjacency leaf and the first eq path edge. 604 gold specimens stand in an
affected (form, year) cell. The maximal counterfactual — the options–warrants
edge granted to every one of those 604 — moves chain ≥2 by +3 specimens
(P .598 / R .054) and clique ≥4 by +31 (P .481 / R .112); clique ≥2 moves
+473 (P .213 / R .738) and ≥3 +50 (P .387 / R .253). Every ordering the
verdicts rest on is invariant across the band: the chain's non-dominance
widens (clique recall only grows), and the chain-vs-node trade is unmoved.
The verdicts therefore issue on the harvested set. The ≥2/≥3 clique prices
carry the band as their stated uncertainty — harvested precision is an upper
bound within .014 (≥2) / .012 (≥3), recall a lower bound within .069 / .014 —
and the band is an outer bound: the true missing hits are a subset of the
counted 24,592 rows, and the grant assumed every candidate fires the leaf and
completes its form. GAP-CLIQUE-EQ **closes with this residual**: the four
named cells bound a price band, not a verdict; a re-walk of those cells is a
separate commission, and if fired it re-prices the ≥2/≥3 strata without
re-opening the verdicts (invariance shown, not asserted).

### cr — HOLD both forms; the anchor node stands

Coverage: the class's only counted-but-unharvested mass is the single
errored cell (`guarantees_fv`, 10-Q 2012, 804 counted hits). It binds
nothing in the gold pricing: exactly **one** gold specimen stands in any
(10-Q, 2012) cell, and the maximal counterfactual (a guarantees position
pair granted to it) flips **zero** specimens in every form — chain and
clique counterfactual prices are identical to the harvested prices. cr
prices stand entire.

Anchor node: **P .625 / R .623** (344 specimens; usage hits 215, unchanged
from filed — movement vs fc78669e's .636 / .634 is the frame denominator,
usage 320 → 345). Chain ≥2: **P .939 / R .133** (49 specimens); ≥3 is
2 specimens (P 1.000 / R .006); ≥4 is empty. Clique ≥2: **P .802 / R .212**
(91); ≥3 P 1.000 / R .049 (17); ≥4 is empty — no specimen in the universe
connects all four cr nouns with a position pair (curve L3 = 0). The chain
does not dominate the clique (split against both ≥2 and ≥3), the clique
does not dominate the chain, and neither combination approaches the anchor
node's recall. **HOLD** — both forms priced, neither adopted; the anchor
node remains cr's priced carrier and the chain ≥2 price stands as the
precision stratum beside it. GAP-CLIQUE-CR **closes**; GAP-INCUMBENT-CR
stands.

### ir — ADOPT stands (movement check)

Chain ≥2 + position pair **P .899 / R .225** (387 specimens) on the pair and
the grown register, still strictly dominating clique ≥4 (P .735 / R .223).
Movement vs filed (.906 / .231): −.007 / −.006, register growth alone —
chain usage hits 348 vs 346 (two specimens' keys entered the frame; frame
usage 1,463 → 1,550 across the two growth steps) and the universe closing-in
curve reproduces the filed curve exactly at every link (134,795 → 37,601 →
17,226 → 4,183 → 22,802). Chain-only = 0; clique-only residue P .450
(613 specimens).

### fx — REJECT stands (movement check)

Chain ≥2 **P .971 / R .053** (70 specimens); clique ≥4 **P .609 / R .173**,
≥2 P .478 / R .343; anchor node P .915 / R .084. Movement vs filed ≤ .011
in every figure, register growth alone (frame usage 1,244 → 1,292); the
universe curve reproduces the filed curve exactly (4,712 → 2,857 → 1,664 →
1,330 → 2,488). The chain still fails on recall against the clique; the
clique's price stands as the fx combination price. GAP-CLIQUE-FX remains
closed; GAP-INCUMBENT-FX stands.

## Prices — stratum (a), register heads (the decision stratum)

Frame: register heads at **7,525 (cik, fiscal_year) keys decided on all five
classes** at derivation (38,560 class-key heads over `register/knowns.csv`,
sha256 c5d3f9f62b74d06ed855a359522caa07b9abc89a8776f09f4d8a27242a96b10d,
45,235 lines, measured at this seat immediately before the pass; the
register was advancing under catch-up entry, and the heads counts are the
operative frame statement). Per class ≈5,902–5,906 decided specimens in
band — ir 5,902 (usage 1,550), fx 5,903 (1,292), cp 5,903 (701), eq 5,906
(904), cr 5,902 (345). Accessions standing under two keys with divergent
decided states dropped (ir 3, fx 4, cp 2, eq 0, cr 0 — the rd1 pass's set).
Method as filed in 304b71f4: accession-exact join with dash normalization on
BOTH sides; decided states only (ACTIVE_YE / EXITED_YE / INACTIVE);
filing-year 2001–2025 from the accession; hit sets deduplicated on
(leaf, id) and restricted to harvested coverage before joining. Precision =
(ACTIVE_YE + EXITED_YE hits) / specimens hit; recall = usage hits / frame
usage total. The two prices of a pair are kept separate, never merged: the
class price rides the anchor node, the state price rides the links.

### cp (complete coverage)

| form | stratum | specimens | precision | recall | active share |
|---|---|---|---|---|---|
| anchor node (class price) | — | 132 | .576 | .108 | .934 |
| chain (state price) | ≥2 + pos | 91 | **.528** | **.069** | .938 |
| chain | ≥3 + pos | 52 | .577 | .043 | .967 |
| chain | ≥4 + pos | 26 | .731 | .027 | .947 |
| clique | ≥2 + pos | 922 | .418 | .549 | .966 |
| clique | ≥3 + pos | 606 | .490 | .424 | .977 |
| clique | ≥4 + pos | 367 | **.578** | **.302** | .991 |
| clique-only residue | ≥2 + pos ∧ ¬chain | 831 | .406 | .481 | .959 |

Clique variant A sensitivity (position pair anywhere in the filing): ≥2
P .399 / R .571; ≥3 P .478 / R .425; ≥4 identical to variant B — no ordering
changes. Menu-only stratum: chain ≥2 P .519 / R .079 (106); clique ≥2
P .372 / R .643 (1,212). Closing-in curve (universe accessions): anchor
10,144 → ∧ any path edge 7,202 → path component ≥3: 3,038 → ≥4: 1,099 →
chain hit (component ≥2 + position pair) 5,211.

### eq (687/700 cells; band per the verdict section)

| form | stratum | specimens | precision | recall | active share |
|---|---|---|---|---|---|
| anchor node (class price) | — | 119 | .487 | .064 | .879 |
| chain (state price) | ≥2 + pos | 79 | **.595** | **.052** | .894 |
| chain | ≥3 + pos | 2 | 1.000 | .002 | 1.000 |
| chain | ≥4 + pos | 2 | 1.000 | .002 | 1.000 |
| clique | ≥2 + pos | 2,660 | .227 | .669 | .869 |
| clique | ≥3 + pos | 542 | .399 | .239 | .917 |
| clique | ≥4 + pos | 179 | **.497** | **.099** | .933 |
| clique-only residue | ≥2 + pos ∧ ¬chain | 2,581 | .216 | .617 | .864 |

Maximal-counterfactual band (the four errored cells granted): chain ≥2
82 specimens P .598 / R .054; clique ≥2 3,133 P .213 / R .738; ≥3 592
P .387 / R .253; ≥4 210 P .481 / R .112. Clique variant A: ≥2 P .225 /
R .677; ≥3 and ≥4 identical to variant B. Menu-only stratum: chain ≥2
P .500 / R .056 (102); clique ≥2 P .194 / R .710 (3,313). Closing-in curve
(universe): anchor 4,470 → ∧ any path edge 3,447 → path component ≥3: 43 →
≥4: 37 → chain hit 2,571 — the curve collapses at the ≥3 link: the
warrants–forwards path edge is rare among anchor carriers, which is the
chain form's structural thinness in this class, measured.

### cr (647/700 cells; the one errored cell binds nothing)

| form | stratum | specimens | precision | recall | active share |
|---|---|---|---|---|---|
| anchor node (class price) | — | 344 | .625 | .623 | .940 |
| chain (state price) | ≥2 + pos | 49 | **.939** | **.133** | .913 |
| chain | ≥3 + pos | 2 | 1.000 | .006 | 1.000 |
| chain | ≥4 + pos | 0 | — | .000 | — |
| clique | ≥2 + pos | 91 | **.802** | **.212** | .945 |
| clique | ≥3 + pos | 17 | 1.000 | .049 | 1.000 |
| clique | ≥4 + pos | 0 | — | .000 | — |
| clique-only residue | ≥2 + pos ∧ ¬chain | 42 | .643 | .078 | .929 |

Clique variant A: ≥2 P .794 / R .212 (92); ≥3 identical to variant B; ≥4
empty. Menu-only stratum: chain ≥2 P .873 / R .139 (55); clique ≥2 P .636 /
R .217 (118). Closing-in curve (universe): anchor 12,358 → ∧ any path edge
2,020 → path component ≥3: 21 → ≥4: 0 → chain hit 1,808.

### ir / fx (movement check, pair prices)

ir — anchor node 1,399 specimens P .721 / R .650; chain ≥2 **P .899 /
R .225** (387), ≥3 P .909 / R .155, ≥4 P .951 / R .050; clique ≥2 P .624 /
R .403, ≥3 P .685 / R .299, ≥4 P .735 / R .223; clique-only residue P .450
(613). Variant A: ≥2 P .599 / R .441; ≥3 P .668 / R .311; ≥4 P .734 / R .226.
Menu-only: chain ≥2 P .787 / R .288 (567); clique ≥2 P .528 / R .468
(1,373).

fx — anchor node 118 specimens P .915 / R .084; chain ≥2 **P .971 / R .053**
(70), ≥3 P .983 / R .043, ≥4 P .978 / R .035; clique ≥2 P .478 / R .343,
≥3 P .525 / R .247, ≥4 **P .609 / R .173**; clique-only residue P .438
(856). Variant A: ≥2 P .459 / R .357; ≥3 P .518 / R .251; ≥4 identical.
Menu-only: chain ≥2 P .948 / R .057 (77); clique ≥2 P .400 / R .376
(1,215).

## Stratum (b) and incumbents

Stratum (b) (the definitional frame of 304b71f4, lane 03 span emit) stands
as reported there — unpriced for the held classes; its positive leg is
unmeasured, not priced at zero. GAP-INCUMBENT stands for every class: no
accession-level NEAR(15) incumbent hit set exists in any banked material
(the pair harvested menu leaves only), so no incumbent price computes from
this delivery and the gap is not closable from it.

## GAP-DELIVERY disposition

GAP-DELIVERY **closes on the rd1+rd2 pair**. GAP-CLIQUE-CP closes entire
(coverage complete, verdict issued). GAP-CLIQUE-EQ closes with the named
residual — the four `menu.eq_options_warrants` cells (10-K 2003: 6,294
counted / 2,199 partial rows banked; 10-K 2011: 7,128 / 5,591; 10-K 2016:
5,069 / 3,395; 10-Q 2016: 6,101 / 4,700) bound the eq clique ≥2/≥3 price
band quantified above; no verdict is bounded. GAP-CLIQUE-CR closes entire
(the one errored cell, `menu.cr_guarantees_fv` 10-Q 2012: 804 counted /
700 partial rows banked, binds zero gold specimens, shown by the
counterfactual). The residual's disposition: the five cells are an
EFTS-side HTTP 500 class; a re-walk is a separate commission at the runner
seat — for eq it would settle the ≥2/≥3 strata prices inside their stated
band, for cr it would change nothing priced here.

## Method and sources

Chain register `pricing/tuning-menu-chain.json` (87bf1001): 5 anchor leaves
(strict double-quoted phrases), path edges a named subset of the clique
pairs, position pairs = the clique register's `menu.<cls>_<noun>_notional`
/ `_fv` leaves. Clique register `pricing/tuning-menu-clique.json`: 112
leaves. Chain hit ≥k = anchor fires ∧ a component under path edges only, of
size ≥k, exists ∧ a position pair fires for a noun in that component.
Clique hit ≥k = a component under ALL adjacency edges of size ≥k ∧ a
position pair on a component noun (no anchor condition). Gold: register
heads (last row per (cik, fiscal_year, risk_class) in `register/knowns.csv`
file order — the filed method's source). Hits: the rd1 bank
(`supreme-octo-robot/pipeline/venue/results/derivative-efts-counts-menu-local-rd1-20261204T014528Z/`)
and the rd2 bank
(`.../derivative-efts-counts-menu-local-rd2-20261204T114518Z/`), coverage
per their `efts-progress.json` files, counted totals per rd2's
`counts.json`. The errored-cell bound is a maximal counterfactual computed
in the same pass: the missing leaf's edge (eq) or position pair (cr)
granted to every gold accession standing in an affected (form, year) cell,
forms recomputed, flips counted. Scoring script:
`scratch/menu_chain_pair_completion_score.py`; full machine-readable
results in the companion JSON.

## Lane 13 checklist

- [x] **ir** — state: ADOPT, stands re-verified on the pair · price pair:
  anchor node P .721 / R .650; chain ≥2 + pos P .899 / R .225 · basis:
  complete harvested coverage (44/44 leaves, 2,200/2,200 cells); dominance
  over clique ≥4 (P .735 / R .223) holds; movement −.007 / −.006 vs filed
  is register growth, universe curve identical at every link · source: rd1
  + rd2 bank hits (harvested coverage) + register heads (7,525 keys).
- [x] **fx** — state: REJECT the chain form, stands; clique price stands ·
  price pair: anchor node P .915 / R .084; chain ≥2 + pos P .971 / R .053
  (recorded as the delta); clique ≥4 P .609 / R .173, ≥2 P .478 / R .343 ·
  basis: coverage complete (20/20 leaves, 1,000/1,000 cells); movement
  ≤ .011 vs filed is register growth, universe curve identical ·
  GAP-CLIQUE-FX remains closed; GAP-INCUMBENT-FX stands.
- [x] **cp** — state: REJECT the chain form; clique price stands · price
  pair: anchor node P .576 / R .108; chain ≥2 + pos P .528 / R .069
  (rejected — below its own node on both legs, chain-only = 0); clique ≥4
  P .578 / R .302, ≥2 P .418 / R .549 · basis: coverage complete (20/20
  leaves, 1,000/1,000 cells — the 268 named cells and the cp_options_fv
  partial of fc78669e harvested entire; no overlap with the errored five) ·
  source: pair bank hits + register heads. GAP-CLIQUE-CP closes;
  GAP-INCUMBENT-CP stands.
- [x] **eq** — state: REJECT the chain form; clique price stands on the
  named band · price pair: anchor node P .487 / R .064; chain ≥2 + pos
  P .595 / R .052 (rejected — fails dominance on recall, chain-only = 0);
  clique ≥4 P .497 / R .099, ≥2 P .227 / R .669 · basis: 687/700 cells
  harvested; the four `menu.eq_options_warrants` errored cells (24,592
  counted hits) bound the clique ≥2/≥3 prices only — maximal
  counterfactual: ≥2 P .213 / R .738, ≥3 P .387 / R .253, chain ≥2
  P .598 / R .054; every verdict ordering invariant across the band ·
  source: pair bank hits (partial rows in errored cells excluded) +
  register heads. GAP-CLIQUE-EQ closes with the named residual;
  GAP-INCUMBENT-EQ stands.
- [x] **cr** — state: HOLD both forms (priced, not adopted); anchor node
  stands · price pair: anchor node P .625 / R .623; chain ≥2 + pos
  P .939 / R .133; clique ≥2 P .802 / R .212 · basis: 647/700 cells
  harvested (52 of the 53 uncovered are zero-total); the one errored cell
  (`menu.cr_guarantees_fv` 10-Q 2012, 804 counted hits) binds nothing —
  one gold specimen stands in the cell-form, maximal counterfactual flips
  zero · source: pair bank hits + register heads. GAP-CLIQUE-CR closes;
  GAP-INCUMBENT-CR stands.
- [x] **GAP-DELIVERY** — state: CLOSED on the rd1+rd2 pair · basis: union
  harvested coverage 5,534 of 5,600 year-cells, zero partial; accounting
  5,534 + 5 errored + 61 zero-total = 5,600; GAP-CLIQUE-CP and
  GAP-CLIQUE-CR close entire, GAP-CLIQUE-EQ closes with the four named
  cells as a price-band residual, GAP-CLIQUE-FX already closed ·
  residual disposition: a re-walk of the five HTTP-500 cells is a separate
  commission; it settles eq's ≥2/≥3 prices inside their stated band and
  changes no verdict and no cr price.
