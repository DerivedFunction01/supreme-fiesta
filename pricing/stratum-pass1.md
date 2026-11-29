# Selection stratum, pass 1 — the priced stage as a draw source (lane 13, 2026-11-29)

**Findings.** The model-ranked stratum's first execution prices the ranking
itself, per the pairing rule. In the starved EXITED cells the ranking is
weak: **1 keeper in 4 accepted reads (acceptance error rate 3/4)** — the
three misses are two live positions whose filings carry termination prose
(1070985_2003 ir ACTIVE, 23217_1997 ir ACTIVE) and one residue shape
(837465_2009 cp INACTIVE). Ranked keepers/read (.25) barely exceeds the
unselected baseline (1 EXITED in 6 filings, .17), so at this n the
ranking's lift in the starved cells is unproven and its accepted set is
mostly wrong — the stratum's ordering is not relied on in these cells
until a later paired pass prices it better. In CR the single acceptance
verified (1281761_2010 cr ACTIVE_YE, the participation family) and the
rejected side is clean on both pools: **no keeper in 12 rejected reads**.
The unselected baseline is not sparse in this population — 16 of 23
deposited filings carry a non-INACTIVE cell — so keepers/read
comparisons ride on the target classes only, as tabled.

## The pass

Shard 1's Tier A span maps (96 filings) formed two pools: CR (16
filings / 28 spans — filings carrying cr spans) and EXITED (241 cells /
466 spans — the tightened conjunction form: none-outstanding phrase OR
closure verb within 120 chars of an instrument term). 492 unique spans
after filing-level dedupe (R-S4), scored by Jev only (instrument of
record) under the priced v6 assembly regenerated from the register at
run time (byte-identical, 6,398 chars). Spend $0.0560, zero errors.
Paired plan at bar 0.80, seed 20261129: ranked / rejected / unselected
6/6/6 by design; the pools carried only 1 CR acceptance and 4 EXITED
acceptances, so the ranked legs are n=1 and n=4. 24 unique filings read
blind (12 readers × 2), whole coverage, register protocol; readers
never saw stratum membership.

## Yield accounting (target cells; the pass's priced object)

| pool | stratum | reads | keepers | misses named |
|---|---|---|---|---|
| CR | ranked (accepts) | 1 | 1 (1281761 cr ACTIVE) | — |
| CR | rejected | 6 | 0 | none — all cr INACTIVE |
| CR | unselected | 6 | 0 | baseline 0/6 |
| EXITED | ranked (accepts) | 4 | 1 (3673_1999 ir EXITED) | 1070985 ir ACTIVE; 23217 ir ACTIVE; 837465 cp INACTIVE |
| EXITED | rejected | 6 | 0 | none — all target cells INACTIVE |
| EXITED | unselected | 6 filings | 1 (1179929 ir EXITED) | baseline 1/6 |

Starved-cell accounting, first-class form: CR accepts-read 1, pair error
rate 0/1; EXITED accepts-read 4, rejects-read 6, pair error rate 3/4.
No model acceptance counted toward any cell's gold floor — every
specimen entered by blind read.

## Deposits

23 filings deposited per-filing into register/knowns.csv (115 rows:
26 ACTIVE_YE, 2 EXITED_YE, 87 INACTIVE); counts joined (register at
1,332 rows / 1,230 keys; counts 278). One filing, 1140361_2017, was
already registered: drawn unselected in error (the draw did not exclude
register keys — process defect, cured in the draw form: unselected and
rejected draws exclude registered (cik, fy) keys henceforth), and its
blind read agreed with the register on all five classes — a free blind
verification, recorded here, not re-deposited.

One adjudication at deposit: 1179929_2010 (Molina) — the reader placed
the auction-rate-securities Rights at eq EXITED_YE; classed **ir**
EXITED_YE at this seat (class by underlying — ARS are debt securities),
consistent with the same pass's Forrester read of the identical
instrument family (1023313_2009, ir). The correction is named in both
rows' evidence. Molina is also the unselected stratum's EXITED find:
Rights live through H1 FY2010, settled at par June 30 / July 1, 2010,
none at the anchor.

## Specimens carried by the pass

SLM 1032033_2002: ir ACTIVE with dedesignated=true ($31M of
discontinued hedges reclassified in 2002) and eq ACTIVE on bilateral
own-share forward purchases as buyer (R-B10). Valmont 102729_2022:
CCIRS double-grounded ir+fx (R-B1 v2) plus cp ACTIVE on steel and
natural-gas forwards. GMAC 40729_2002: ir+fx ACTIVE. Franklin
38777_2005: fx ACTIVE on contracts outstanding at the anchor with no
notional stated — grounded on the dated credit-exposure statement,
flagged in the row.
