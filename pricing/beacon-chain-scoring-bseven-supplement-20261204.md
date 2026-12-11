# Beacon chain scoring — B-seven supplement: the residual cell closed (lane 14, 2026-12-04)

Discharges the one delivery caveat in
`pricing/beacon-chain-scoring-bseven-20261203.md` (e2be8d0e):
the `bch.p1a_gen_may_use` 10-Q 2023 cell (counted 2,201)
stood unwalked on a hits-phase HTTP 500, so that leaf, the
P1a gen union and the gen chain stages riding it were filed
as lower bounds. **The cell is now walked entire, the merged
prices close within register-growth drift of the filed lower
bounds, and no verdict moves. No price in the beacon family
stands as a lower bound any longer.** Data companion:
`pricing/beacon-chain-scoring-bseven-supplement-20261204.json`.

**Closure set:** run
`derivative-efts-hits-byref-datesplit-20261204T054933Z`
(local-main, complete / exit 0) quartered the failed window
and walked every sub-window clean — Q1 76, Q2 712, Q3 733,
Q4 680 hits; **union 2,201 = the counted 2,201, exact**.
hits.jsonl 754,642 B, sha256 1974e318… verified first-hand
against the delivery face.

**Dedupe reconciliation (the two bases named):** the
delivery dedupes on its walk identity (accession:document)
— 2,201 distinct ids, zero duplicates. The family prices
accessions, so the merged leaf set is stated on the family
basis alone, (leaf, accession), dash-normalized: the cell
carries **2,169 distinct accessions** — 32 rows collapse on
the accession basis (29 accessions carry more than one
document: 28 with two, one with five; distinct documents of
one filing, not duplicates). Of the 2,169, **300 already
stood in the walked leaf set** — the beacon7b hits phase had
harvested part of the cell's pages before the 500; the cell
was errored, not untouched. The merge adds 1,869 accessions:
the leaf's set closes at **63,969 distinct accessions, 50 of
50 cells walked**.

**Frame:** the register grew since e2be8d0e (gen specimen
frame 5,169 → 5,228; all-INACTIVE 2,580 → 2,599). Every
price below is therefore given as filed (lower bound,
B-seven frame), restated walked-only on the current frame
(isolating register growth), and closed (isolating the
closure — the restated-to-closed difference).

## The closed prices

| quantity | filed lower bound | restated (current frame) | closed |
|---|---|---|---|
| leaf `p1a_gen_may_use` | 915 hits, 184 all-INACTIVE, P .201 / R .071 (universe 62,100) | 927, 185, P .200 / R .071 | **927, 185, P .200 / R .071** (universe 63,969) |
| P1a gen union | 1,382 hits, 294 all-INACTIVE, P .213 / R .114 (universe 97,736) | 1,399, 295, P .211 / R .114 | **1,399, 295, P .211 / R .114** (universe 98,978) |
| chain ∧ branch | 487 hits, 44 all-INACTIVE, P .090 / R .017 | 492, 44, P .089 / R .017 | **492, 44, P .089 / R .017** |
| full chain (∧ L1 ∧ branch) | 260 hits, 7 all-INACTIVE, P .027 / R .003 | 261, 7, P .027 / R .003 | **261, 7, P .027 / R .003** |

The closure's own contribution is the universe growth and
nothing else: the cell is a 10-Q cell, and every on-frame
accession in it already stood in the walked set — the closed
on-frame prices equal the restated walked-only prices at
every stage (the filed-to-restated differences are register
growth: +12 leaf hits, +5 chain hits, no composition change).
The chain stage universes the cell feeds are likewise
unchanged (anchor ∧ branch 12,347; anchor ∧ L1 ∧ branch
5,613): of the 1,869 accessions the merge adds to the leaf,
627 already stood in the union through `may_enter_into`,
and none of the 1,242 new to the union stands in the
contracts beacon's universe.

**The N1a gen chain is not touched.** Its branch set
contains no p1a leaf, so the closure cannot reach its
stages; recomputed as the control on the current frame, its
full chain lands on 70 hits with 3 all-INACTIVE, **P .043 —
identical to filed** — and the completion fragment's N1a gen
REJECT stands as filed, now with no lower bound anywhere in
its family.

## Verdict movement

**None.** The leaf remains a stratum price (P .200 against
ALL-INACTIVE), the P1a gen branch remains a stratum (P
.211), detector adoption barred for the branch by
construction and unsupported on the composition in any case;
the chain stages close at their filed prices. Every other
verdict in 47e1c3ac, c82b5538, 2bd5f419 and e2be8d0e stands
as filed. The beacon family's remaining named gap is
unchanged and stands outside this closure: the
`gen.deriv_instruments` spine hit set, owed via lane 02's
by-reference harvest, on which the gen beacon still prices
on its contracts leg only.
