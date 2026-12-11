# Menu chain clique completion — fx priced and rejected; cp/eq/cr hold on the named remainder; ir adoption stands (lane 14, 2026-12-04)

## Findings

- **fx — REJECT the chain form.** Coverage is complete, so the verdict issues: the fx chain
  ≥2 + position pair prices **P .971 / R .054** (69 specimens) against the clique ≥4's
  P .620 / R .177. Under the dominance test that adopted ir — strictly better precision at
  equal-or-better recall — fx fails on recall by 3.3×. Against its own anchor node
  (P .915 / R .086) the links buy +.056 precision for −.032 recall. The clique's price stands
  as the fx combination price.
- **cp, eq, cr — HOLD-BY-GAP.** The rd1 harvest is partial (lane 02 correction, below): cp's
  deciding leaves are unharvested in named cells, and no eq or cr leaf was harvested at all.
  Their chain and clique forms are unpriced — not zero. Only the anchor-node class prices
  stand, re-stated on the grown register.
- **ir — ADOPT stands**, re-verified on complete harvested coverage: chain ≥2 + position pair
  **P .906 / R .231** (382 specimens), still strictly dominating the clique ≥4 (P .748 /
  R .228). Movement vs filed (P .914 / R .252): −.008 / −.021, attributable to register
  growth alone — usage hits are unchanged (346) and the universe closing-in curve reproduces
  the filed curve exactly at every link.
- **GAP-DELIVERY does not close on rd1.** It narrows: GAP-CLIQUE-FX closes; GAP-CLIQUE-CP
  narrows to 268 named cells + 1 partial; GAP-CLIQUE-EQ and GAP-CLIQUE-CR stand entire.
  Closure is on the rd1+rd2 pair.
- **GAP-INCUMBENT stands for all classes** — no accession-level NEAR(15) incumbent hit set
  exists in any banked material; rd1 is menu leaves only.

## Correction of record — the rd1 set is partial

Run `derivative-efts-counts-menu-local-rd1-20261204T014528Z` exited 0 at its tranche
deadline with **4,024 of 5,600 cells harvested, 1,576 remainder**; `tranche_complete` was
never set, and the collection record's complete-coverage claim is withdrawn (lane 02
correction, 2026-12-04 ~07:10 EST). Coverage ground truth is `harvested_cells` in the
progress file: the counts file carries entries for all 5,600 cells, but entry presence is
not harvest (its all-zero EX-13 grid likewise has no cell in `harvested_cells`). The hits
stand entire: hits.jsonl 679,732,055 B / 2,023,573 lines, agreeing line-exact with the
progress file's `hits_stored`, hash-verified at the runner seat. Pricing below runs on the
hits of harvested cells only.

In year-cell units (112 leaves × {10-K, 10-Q} × 2001–2025), the harvested set is 3,931
fully covered cells + 1 partial cell (`menu.cp_options_fv`, 10-Q 2007, quarters Q1–Q3
only) of 5,600; 1,668 year-cells are unharvested (cp 268, eq 700, cr 700), plus the partial
cell's missing quarter. The 92-entry difference from the run's 4,024 is quarter
sub-entries beyond one per capped cell. Per class: **ir 44/44 leaves, 2,200/2,200 cells —
complete; fx 20/20, 1,000/1,000 — complete**; cp 14 full leaves + 1 partial of 20 (731
fully covered cells); eq 0/14 leaves, 0/700; cr 0/14, 0/700.

Delivery audit: 2,023,573 hit rows; 1,919 duplicate rows on (leaf, id), deduplicated
before joining; 79 leaves carry hits — exactly the 79 leaves with harvested cells. The 36
`gte` cells are priced on their harvested hits/splits, never as silent lower bounds; the
one partially harvested capped cell (`menu.cp_options_fv` 10-Q 2007) banks 7,810 hits
against a splits sum of 11,100, consistent with the missing Q4. Counts-file totals never
enter pricing.

Case pooling (owner fact, 2026-12-04): EFTS is case insensitive — case variants of a leaf
are one leaf, pooled under the canonical form and priced once. The rule is applied in the
scoring pass and is vacuous on this set: no case variants stand in the registers or the
banked set (variant rows pooled: 0). Leaf ids are exact in both; the query texts shared
across classes (e.g. `swaps NEAR(5) collars` serving ir/fx/cp) are byte-identical, not
case variants, and class attribution rides the register — cross-class identical queries
are not pooled.

## Verdicts

### ir — ADOPT (stands, re-verified)

Chain ≥2 + position pair **P .906 / R .231** on complete harvested coverage (44/44 leaves,
2,200/2,200 cells) and the grown register. The dominance over the clique holds on the same
specimens: clique ≥4 P .748 / R .228, ≥3 P .700 / R .305, ≥2 P .636 / R .411; the
clique-only residue prices P .460 (587 specimens) and the chain contributes no specimen
the clique misses (chain-only = 0) — the anchor + path restriction remains a pure
precision selection within the clique. Movement: filed P .914 / R .252 (304b71f4) →
completion fragment P .912 / R .248 (f829ebe1) → here P .906 / R .231. The frame grew
4,814 → 5,475 specimens (usage 1,463 → 1,500); chain usage hits are unchanged at 346 —
the dilution is INACTIVE specimens added by register growth (chain INACTIVE hits
16 → 36), not a change in the delivery: the universe closing-in curve on the rd1 sets
reproduces the filed curve exactly (below).

### fx — REJECT the chain form

Coverage complete (20/20 leaves, 1,000/1,000 cells); the verdict issues on harvested
coverage. Chain ≥2 + position pair: **P .971 / R .054** (69 specimens, 67 usage hits, all
ACTIVE_YE). The chain fails the adoption test: against the clique's best-precision stratum
(≥4, P .620 / R .177) its recall is a third of the clique's; against its own anchor node
(P .915 / R .086, 117 specimens) the links add +.056 precision while discarding 40 of the
node's 107 usage hits. Deeper chain strata do not cure it (≥3 P .982 / R .044; ≥4
P .978 / R .036). The fx usage mass sits in the clique outside the chain: clique ≥2
P .489 / R .351 (894 specimens), clique-only residue P .449 (825 specimens, 370 usage
hits); chain-only = 0. **The clique's price stands as the fx combination price** (≥4
P .620 / R .177 the precision end, ≥2 P .489 / R .351 the recall end); the chain price is
recorded as the delta. GAP-CLIQUE-FX closes on this delivery. GAP-INCUMBENT-FX stands
(no banked incumbent set; the verdict rests on the chain-vs-clique and chain-vs-node
comparisons, as the ir adoption's did).

### cp — HOLD-BY-GAP

Chain and clique unpriced: deciding leaves are unharvested. Missing entire (0/50 cells
each): the path edge `menu.cp_options_swaps`, the adjacency leaf `menu.cp_swaps_collars`,
and the position leaves `menu.cp_options_notional`, `menu.cp_swaps_notional`,
`menu.cp_swaps_fv`. Partial: `menu.cp_options_fv` — 31 full cells + 10-Q 2007 Q1–Q3 of
50; 10-Q 2008–2025 (18 cells) and the 2007 Q4 quarter missing. Total gap: 268 unharvested
year-cells + 1 partial cell of 1,000; 14 of 20 leaves stand fully harvested, 3 of 4 path
edges. The anchor-node class price stands on the grown register: **P .581 / R .112**
(129 specimens; filed .553 / .113, completion fragment .558 / .116 — movement is register
growth). GAP-CLIQUE-CP narrows to the named cells; GAP-INCUMBENT-CP stands (the named
incumbent `commodity NEAR(15) instruments` carries only its standing document-side price
P .667 / R .194).

### eq — HOLD-BY-GAP (entire)

No eq leaf was harvested: 0/14 leaves, 0/700 year-cells — all 6 adjacency leaves and all
8 position leaves are the gap. Chain and clique unpriced. The anchor-node class price
stands: **P .491 / R .063** (108 specimens; completion fragment .495 / .071). GAP-CLIQUE-EQ
stands entire; GAP-INCUMBENT-EQ stands.

### cr — HOLD-BY-GAP (entire)

No cr leaf was harvested: 0/14 leaves, 0/700 year-cells — all 6 adjacency leaves and all 8
position leaves are the gap. Chain and clique unpriced. The anchor-node class price
stands: **P .636 / R .634** (338 specimens; completion fragment .639 / .718 — precision
unchanged; the recall movement is the frame denominator: anchor usage hits are unchanged
at 215 while frame usage grew 320 → 339). GAP-CLIQUE-CR stands entire; GAP-INCUMBENT-CR
stands.

## Prices — stratum (a), register heads (the decision stratum)

Frame: register heads at 7,033 (cik, fiscal_year) keys decided on all five classes at
derivation (catch-up 1526 face: 7,030); per class ≈5,475 decided specimens in band —
ir 5,475 (usage 1,500), fx 5,474 (1,244), cp 5,475 (669), eq 5,479 (843), cr 5,474 (339).
Accessions standing under two keys with divergent decided states dropped (ir 3, fx 4,
cp 2, eq 0, cr 0). Method as filed in 304b71f4: accession-exact join with dash
normalization on BOTH sides; decided states only (ACTIVE_YE / EXITED_YE / INACTIVE);
filing-year 2001–2025 from the accession; hit sets deduplicated on (leaf, id) before
joining. Precision = (ACTIVE_YE + EXITED_YE hits) / specimens hit; recall = usage hits /
frame usage total. The two prices of a pair are kept separate, never merged: the class
price rides the anchor node, the state price rides the links.

### ir (complete coverage)

| form | stratum | specimens | precision | recall | active share |
|---|---|---|---|---|---|
| anchor node (class price) | — | 1,366 | .726 | .661 | .920 |
| chain (state price) | ≥2 + pos | 382 | **.906** | **.231** | .968 |
| chain | ≥3 + pos | 259 | .919 | .159 | .979 |
| chain | ≥4 + pos | 78 | .962 | .050 | .973 |
| clique | ≥2 + pos | 969 | .636 | .411 | .948 |
| clique | ≥3 + pos | 654 | .700 | .305 | .959 |
| clique | ≥4 + pos | 457 | .748 | .228 | .968 |
| clique-only residue | ≥2 + pos ∧ ¬chain | 587 | .460 | .180 | .922 |

Clique variant A sensitivity (position pair anywhere in the filing): ≥2 P .610 / R .451;
≥3 P .681 / R .317; ≥4 P .747 / R .231 — no ordering changes. Menu-only stratum,
re-derived on the unconditioned component populations (the filed menu-only figures are
not reproducible and no verdict rests on them): chain ≥2 (no position condition)
P .795 / R .294 (555); clique ≥2 P .547 / R .477 (1,308).

Closing-in curve (universe accessions, register-independent), rd1 sets: anchor 134,795 →
∧ any path edge 37,601 → path component ≥3: 17,226 → ≥4: 4,183 → chain hit (component
≥2 + position pair) 22,802 — identical to the filed curve at every link.

### fx (complete coverage)

| form | stratum | specimens | precision | recall | active share |
|---|---|---|---|---|---|
| anchor node (class price) | — | 117 | .915 | .086 | .981 |
| chain (state price) | ≥2 + pos | 69 | **.971** | **.054** | 1.000 |
| chain | ≥3 + pos | 56 | .982 | .044 | 1.000 |
| chain | ≥4 + pos | 46 | .978 | .036 | 1.000 |
| clique | ≥2 + pos | 894 | .489 | .351 | .970 |
| clique | ≥3 + pos | 586 | .536 | .252 | .965 |
| clique | ≥4 + pos | 355 | .620 | .177 | .973 |
| clique-only residue | ≥2 + pos ∧ ¬chain | 825 | .449 | .297 | .965 |

Menu-only stratum, re-derived as for ir: chain ≥2 P .947 / R .058 (76); clique ≥2
P .414 / R .383 (1,151). Closing-in curve (universe accessions): anchor 4,712 → ∧ any
path edge 2,857 → path component ≥3: 1,664 → ≥4: 1,330 → chain hit 2,488.

### cp / eq / cr — anchor nodes only (links are the named gap, not zeros)

| class | anchor specimens | precision | recall | active share | curve L0 (universe) |
|---|---|---|---|---|---|
| cp | 129 | .581 | .112 | .933 | 10,144 |
| eq | 108 | .491 | .063 | .887 | 4,470 |
| cr | 338 | .636 | .634 | .940 | 12,358 |

Closing-in curves for these classes stand at L0 only; every later link depends on
unharvested leaves and is the named gap above, not a measured zero.

## Stratum (b) and incumbents

Stratum (b) (the definitional frame of 304b71f4, lane 03 span emit) stands as reported
there — unpriced for the four held classes; its positive leg is unmeasured, not priced
at zero. GAP-INCUMBENT stands for every class: no accession-level NEAR(15) incumbent hit
set exists in any banked material (rd1 harvested menu leaves only), so no incumbent price
computes from this delivery and the gap is not closable from it.

## GAP-DELIVERY disposition

GAP-DELIVERY **does not close on rd1** — the delivery is partial (4,024 of 5,600 cells
harvested). It narrows: **GAP-CLIQUE-FX closes** on rd1's harvested coverage (fx complete
at 20/20 leaves, superseding the T021859Z partial bank where fx stood at 4/20);
**GAP-CLIQUE-CP narrows** to the 268 named unharvested year-cells + 1 partial cell;
**GAP-CLIQUE-EQ and GAP-CLIQUE-CR stand entire** at 700 cells each. GAP-DELIVERY closes
on the rd1+rd2 pair; the resume run menu-local-rd2 (T114518Z) is already fired at the
runner seat. The earlier partial banks (menu-local T021859Z) remain superseded for the
cells rd1 harvested.

## Method and sources

Chain register `pricing/tuning-menu-chain.json` (87bf1001): 5 anchor leaves (strict
double-quoted phrases), path edges a named subset of the clique pairs, position pairs =
the clique register's `menu.<cls>_<noun>_notional` / `_fv` leaves. Clique register
`pricing/tuning-menu-clique.json`: 112 leaves. Chain hit ≥k = anchor fires ∧ a component
under path edges only, of size ≥k, exists ∧ a position pair fires for a noun in that
component. Clique hit ≥k = a component under ALL adjacency edges of size ≥k ∧ a position
pair on a component noun (no anchor condition). Gold: register heads (last row per
(cik, fiscal_year, risk_class) in `register/knowns.csv` file order — verified identical,
accession for accession and state for state, to the register store's `current_state`
view, the filed method's source). Hits: rd1 bank
(`supreme-octo-robot/pipeline/venue/results/derivative-efts-counts-menu-local-rd1-20261204T014528Z/`),
harvested cells per its `efts-progress.json`. Scoring script:
`scratch/menu_chain_clique_completion_score.py`; full machine-readable results in the
companion JSON.

## Lane 13 checklist

- [x] **ir** — state: ADOPT, stands re-verified · price pair: anchor node P .726 / R .661;
  chain ≥2 + pos P .906 / R .231 · basis: complete harvested coverage (44/44 leaves,
  2,200/2,200 cells), dominance over clique ≥4 (P .748 / R .228) holds; movement −.008 /
  −.021 vs filed is register growth, usage hits unchanged (346), universe curve identical
  · source: rd1 bank hits + register heads (7,033 keys).
- [x] **fx** — state: REJECT the chain form; clique price stands · price pair: anchor node
  P .915 / R .086; chain ≥2 + pos P .971 / R .054 (recorded as the delta); clique ≥4
  P .620 / R .177, ≥2 P .489 / R .351 · basis: coverage complete (20/20 leaves, 1,000/1,000
  cells); chain fails the ir dominance test on recall (.054 vs .177) and halves its own
  node's recall for +.056 precision · source: rd1 bank hits + register heads.
  GAP-CLIQUE-FX closes; GAP-INCUMBENT-FX stands.
- [ ] **cp** — state: HOLD-BY-GAP · price pair: anchor node P .581 / R .112 stands; chain
  and clique unpriced · basis: deciding leaves unharvested — `menu.cp_options_swaps`
  (path edge), `menu.cp_swaps_collars`, `menu.cp_options_notional`,
  `menu.cp_swaps_notional`, `menu.cp_swaps_fv` at 0/50 cells each, `menu.cp_options_fv`
  partial (10-Q 2008–2025 + 2007 Q4 missing); 268 cells + 1 partial of 1,000 · source:
  rd1 `harvested_cells` + register heads. GAP-CLIQUE-CP narrowed to the named cells;
  GAP-INCUMBENT-CP stands.
- [ ] **eq** — state: HOLD-BY-GAP entire · price pair: anchor node P .491 / R .063 stands;
  chain and clique unpriced · basis: 0/14 leaves, 0/700 cells harvested · source: rd1
  `harvested_cells` + register heads. GAP-CLIQUE-EQ stands entire; GAP-INCUMBENT-EQ stands.
- [ ] **cr** — state: HOLD-BY-GAP entire · price pair: anchor node P .636 / R .634 stands;
  chain and clique unpriced · basis: 0/14 leaves, 0/700 cells harvested · source: rd1
  `harvested_cells` + register heads. GAP-CLIQUE-CR stands entire; GAP-INCUMBENT-CR stands.
- [ ] **GAP-DELIVERY** — state: narrowed, NOT closed on rd1 · basis: rd1 partial (4,024 of
  5,600 cells harvested; `tranche_complete` never set); GAP-CLIQUE-FX closed, GAP-CLIQUE-CP
  narrowed to named cells, GAP-CLIQUE-EQ/-CR entire · closes on: the rd1+rd2 pair (resume
  run menu-local-rd2 T114518Z already fired at the runner seat).
