# CIK-grouped splits — pass 1 (external candidate item 4)

Findings first. The exposure is real and large; the prices mostly
survive it. Under the standing (cik, fy)-stratified split, 10–15
CIKs straddle the halves on every basis and 16–26 of ~38 pricing
units (42–67%) have their filer in the derivation half — the
pricing half is not filer-blind anywhere. Under a CIK-grouped split
(whole filers in one half, seeded greedy balance on target counts),
survivor counts move by small amounts on most legs, in both
directions; no basis changes character except where noted. Two
bases carry the real deltas: A-cp's ranking leg softens (CNB
survivors 6 → 2, chi2 6 → 4) — part of CP's weak ranking price was
filer familiarity — and B-eq's combination leg deflates (assoc
survivors 15 → 8). One grouped cell is degenerate and its numbers
carry no separation information: B-cr's grouped pricing half is
37/37 target (the class's target share is .93 and its multi-year
CIK groups landed lopsided), so its 10/10 ranking survivors under
the grouped form are a base-rate artifact, named here, not a price.

Instrument: `mining/split_grouped.py` — the bake-off gold legs
(ranking, combinations, PMI) and the pass-1 candidate pricing run
under both split forms on identical inputs; same seed. Run of
record `derivative-mining-splitgrouped-20261130T021947Z` on
hp-envy, exit 0; walls 137.5 s (standing) / 149.1 s (grouped).
Data: `mining/split-grouped.json`. Bases: the seven standing bases
over the corrected pre-2001 store and the current register export.

## Split statistics

| basis | straddling CIKs (standing) | pricing units with CIK in derivation | grouped halves (der/pri units) |
|---|---|---|---|
| A-fx | 12 | 20/38 | 39/37 |
| A-cp | 15 | 26/38 | 44/33 |
| B-ir | 12 | 18/39 | 43/33 |
| B-fx | 13 | 20/38 | 36/40 |
| B-cp | 14 | 21/39 | 48/29 |
| B-cr | 10 | 18/39 | 39/37 (pricing 37/37 target — degenerate) |
| B-eq | 10 | 16/39 | 39/37 |

## Survivor deltas (standing → grouped)

- Ranking: A-fx unchanged in substance (CNB 8→8, chi2 8→8, MI 3→2).
  A-cp softens (CNB 6→2, chi2 6→4, MI 2→4). B-ir/B-fx stay near
  zero under both. B-cp moves 0 → small (CNB 2, chi2 1, MI 1) —
  the standing zero was partly split luck. B-eq mixed (CNB 10→4,
  MI 2→6, chi2 0→3). B-cr not readable (degenerate half, above).
- Combinations: assoc survivors 15/15 under both forms on A-fx,
  A-cp, B-cr, and 0/15 under both on B-ir, B-fx, B-cp. B-eq deflates
  15 → 8.
- PMI: small movements both ways (A-cp 4→6, B-ir 0→3, B-eq 8→5,
  A-fx 2→1).
- Pass-1 candidate phrases: `forward contracts` on A-cp survives
  under both forms (.900/10 standing → .812/16 grouped, still above
  the cut); `rate swaps` on A-cp falls .667 → .579; most other
  deltas are small-n noise in both directions (full per-phrase
  table in the JSON).

## Disposition

The grouped split is the honest form for any price that will be
quoted as filer-generalization; the standing split's prices stand
as within-corpus prices with the leakage measured above. Nothing
in the bake-off's settled conclusions flips on the delta: FX's
strength, CP's weakness, and the B-side absence structure all read
the same under both forms, with A-cp's ranking leg and B-eq's
combination leg carrying the two named softenings. Which split the
harness adopts as its standing form is the register's act; this
pass prices the difference and recommends nothing by itself.
