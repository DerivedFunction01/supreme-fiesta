# IR leaf FP/FN census — lane 14, 2026-12-06

Findings first. **The IR recall deficit is not a leaf-coverage deficit.** The union of the 89 positive standing IR leaves catches 1,724 of the 1,768 gold IR ACTIVE_YE cells with a reachable body — 97.5% coverage — against the classifier's live-reproduced recall of .5562 (P .8992 at 0.5, AP .7907). The missed 44% are cells where leaves fire and the decision layer does not credit them, and the FP column shows the arithmetic that forces it: the leaves carrying the ACTIVE mass carry FP shares of .21–.73, so crediting them at a .8992 precision line collapses the precision the line is priced at. **The sole-coverage FN set is 44 cells and it is a body-basis artifact entire**: 25 of the 44 reachable bodies are shells of at most 200 tokens (median 33), 32 of 44 are FY2001–2002, and across all 44 bodies combined there are zero occurrences of the tokens swap, swaps, cap or caps — no phrasing form exists in them to census; the position evidence stands outside the reachable body. The missed-form census therefore returns a null form set with a named cause, not a form list. Machine account: ir-leaf-fpfn-census-20261206.json (all 96 leaf rows, per-leaf anchor FN, the 44 keys, the dedesignation pocket per key).

## Frame and instrument

Gold frame of record (lane 13 extract 2026-12-04-1633): 7,570 IR cells — ACTIVE_YE 1,932, EXITED_YE 183, INACTIVE 5,455. Bodies reachable for 7,128 keys (94.2%); the 442 keys without a locally reachable body count as non-hits for every leaf (the standing convention of this seat's pricings). Leaves: the 96 standing IR leaves of the battery of record (a199e73a8 harvest/leaves.json) — 89 positive-evidence leaves and 7 nonuse (nu_*) leaves. Matching in mining token space, each NEAR at its own query window. FP share = the share of a leaf's hits whose gold IR cell is not ACTIVE_YE, split by what the cell actually is. Anchor FN = ACTIVE_YE cells where a NEAR leaf's anchor (its left operand) occurs but the leaf does not fire; phrase and term leaves have no anchor distinct from the form itself, so their FN contribution is through the union only.

## The FP side — material leaves

| leaf | hits | ACTIVE | EXITED | INACTIVE | FP share |
|---|---|---|---|---|---|
| ir.interest_rate | 6,278 | 1,704 | 169 | 4,405 | .729 |
| ir.floor | 3,116 | 943 | 81 | 2,092 | .697 |
| ir.cap | 2,647 | 990 | 86 | 1,571 | .626 |
| ir.collar | 560 | 226 | 27 | 307 | .596 |
| ir.swap | 3,020 | 1,559 | 137 | 1,324 | .484 |
| ir.nd_swap_near35_outstanding | 901 | 614 | 54 | 233 | .319 |
| ir.near_swap_outstanding | 686 | 475 | 40 | 171 | .308 |
| ir.irs_pl | 1,643 | 1,144 | 87 | 412 | .304 |
| ir.swap_agreements | 1,251 | 879 | 67 | 305 | .297 |
| ir.near_ir_swap | 1,764 | 1,256 | 112 | 396 | .288 |
| ir.irs | 1,676 | 1,202 | 108 | 366 | .283 |
| ir.nd_swap_near35_fv | 1,343 | 1,008 | 81 | 254 | .249 |
| ir.near_swap_fv | 1,127 | 863 | 69 | 195 | .234 |
| ir.nd_swap_near35_designated | 677 | 521 | 39 | 117 | .230 |
| ir.irs_agreements | 903 | 707 | 50 | 146 | .217 |
| ir.nd_swap_near35_notional | 1,134 | 896 | 61 | 177 | .210 |
| ir.near_swap_notional | 1,005 | 794 | 58 | 153 | .210 |
| ir.cash_near_swaps | 714 | 583 | 32 | 99 | .183 |

Three structural facts ride on the column. (1) EXITED_YE is a first-order FP component for every swap leaf (ir.swap 137 of 3,020 hits; ir.near_ir_swap 112 of 1,764): a leaf cannot distinguish a standing position from an exited one, because the prose of an exited swap is the prose of a swap. (2) The bare instrument terms (cap, floor, collar, swap) and the context phrase "interest rate" are majority-FP — they are retrieval terms, not evidence. (3) The nonuse leaves fire inside ACTIVE cells at scale (ir.nu_not_swaps: 788 hits, 494 of them ACTIVE_YE) — nonuse prose co-occurs with standing positions in the same filing, the absence/non-use conflation measured on the IR class.

## The named silent-class leaves (FP side)

The three successor-less silent-class leaves are not silent on this frame — they are among the highest-coverage leaves in the battery, and their FP mass is material: ir.near_ir_swap 1,764 hits, FP share .288 (396 INACTIVE + 112 EXITED); ir.near_swap_fv 1,127 hits, FP share .234 (195 + 69); ir.nd_swap_near35_fv 1,343 hits, FP share .249 (254 + 81). The actually-silent class is elsewhere: **29 leaves fire zero times on the whole frame** — the entire ir.nd_callable_* NEAR grid (16), the entire ir.nd_cms_* NEAR grid (8), and the phrases ir.nd_callable_swap, ir.nd_callable_swaps, ir.nd_cms_swap, ir.nd_cms_swaps and ir.nd_callables_near20_fv — the phrases "callable swap(s)" and "constant maturity swaps" never occur in 7,128 bodies, so the grid built on them has no gold support at all. The constant-maturity singular family is thin but clean (ir.nd_cm_swap 6 hits, all ACTIVE, FP 0; its NEAR grid mostly zero, ir.nd_cm_near35_notional 4 hits all ACTIVE). A further 18 leaves are thin (1–19 hits), including ir.fra (13 hits, 6 ACTIVE, FP .538) and the tail specimens.

## The FN side — per-leaf anchor misses and the union

Every NEAR leaf's anchor misses are caught by other leaves, with one exception. The largest anchor-FN counts (ACTIVE_YE cells where the anchor occurs, the leaf does not fire, and no other leaf is needed because another leaf catches the cell): ir.cash_near_swaps 1,141 anchor misses, of which 14 are caught by no leaf; ir.near_swap_designated 1,030 (0 sole), ir.near_swap_outstanding 988 (0), ir.nd_swap_near35_designated 942 (0), ir.nd_swap_near35_outstanding 849 (0), ir.near_swap_notional 669 (0), ir.near_swap_fv 600 (0), ir.nd_swap_near35_notional 567 (0), ir.nd_swap_near35_fv 455 (0), ir.near_ir_swap 448 (0). Window width is therefore not a coverage variable at battery level: each leaf's window failures are another leaf's hits, and widening any single window buys nothing the union does not already hold — it buys only FP mass, per the dilution measured in this seat's chain pricing (widening 40→160 moved warrant chains .617→.495).

## The missed-form census (the 44 sole-coverage misses)

The 44 ACTIVE_YE cells no positive leaf catches decompose by body, not by phrasing: 25 bodies of at most 200 tokens, 6 more under 2,000, 13 larger; fiscal years 1995–2009 with 32 of 44 in FY2001–2002. A 30-form stem panel run over the 44 (swap token; the interest-rate-swap, swap-agreement, rate-lock, treasury-lock, lock-commitment, protection, contract, agreement and option phrases; the notional/fair-value/designated/cash-flow-hedge NEAR forms; cap/floor rate-context NEAR forms; basis swap; FRA; swaption; ISDA; master agreement) returns zero on every form, and the raw token census agrees: across the 44 bodies combined, swap 0, swaps 0, cap 0, caps 0, futures 0, hedge 3, derivative 5, rate 9, interest 37 (interest expense/income prose), option 42 (compensation prose). There is no uncovered IR phrasing in the reachable bodies. What the classifier's missing 44% is made of, on this frame, is (a) cells the leaves catch and the decision layer discounts for the FP shares above, and (b) 164 ACTIVE_YE cells on keys with no reachable body at all, which no leaf or classifier can read locally.

## The dedesignation pocket (FN side)

The gold frame carries 64 dedesignated IR cells (54 ACTIVE_YE, 10 EXITED_YE) — the commissioned figure of 15 family cells does not reproduce on this frame; the pocket as measured here is the full 64. Of the 63 with a reachable body, all 63 are caught by the positive union as positions. The flag itself has zero coverage by construction: no standing IR leaf carries a dedesignation operand, so the battery can neither catch nor miss a dedesignation — it is invisible to the leaf layer entire, and a derivation that declines to manufacture it (the CategoryMismatch refusal) is the only leaf-consistent outcome. Any dedesignation signal has to come from a form the battery does not contain (a dedesignated/dedesignation NEAR form over the swap family), priced as a flag layer, not as a state leaf.

## Basis and limits

Leaf prices are document-level firings in token space against gold cells; the classifier's line is a model over leaf features, so the union coverage (97.5%) is a ceiling the line cannot exceed, not a prediction of it — the gap between the ceiling and R .5562 is the decision layer's, and this census prices the leaf side of that gap only. Bodies are the staged packets else the store's largest file, as in this seat's earlier pricings; the 44-cell FN set is sensitive to that basis in the direction stated (its bodies are fragments under either source). The dedesignated split uses the gold extract's flag column.
