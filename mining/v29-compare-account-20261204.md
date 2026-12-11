# v2.9 architecture compare — full five-class account (lane 03, 2026-12-04)

Form: split-half AUC both directions, ACTIVE_YE vs INACTIVE,
current register (≈7,030 decided; the delta's own basis was
N=4,378). Tree learner is sklearn HistGBDT — an architecture
test, not the delta's fitter. Legs: cr/eq from run
derivative-v29-compare-azure-20261204T131835Z (banked at
mining/v29-compare-azure.json); ir/fx/cp from run
derivative-v29-compare-azure2-20261204T175234Z (banked at
mining/v29-compare-azure2.json) — the azure re-drive of the
local leg after three local launch losses and two frozen
azure fires (the seam defect is routed at the runner seat).

## Per-class AUC (pooled_logistic_era / per_era / gbdt_full / gbdt_scoped)

- ir (support 6,696, pos 1,762): .8069 / .8075 / .8039 / .8013
- fx (support 6,734, pos 1,473): .7172 / .7126 / .7109 / .6946
- cp (support 6,803, pos 883): .7831 / .7800 / .7957 / .7779
- cr (support 6,840, pos 338): .8837 / .8704 / .8633 / .8588
- eq (support 6,745, pos 833): .6478 / .6526 / .6352 / .6107

## Verdicts

- **A6 stands in four of five classes**: one pooled logistic
  with era features wins outright in fx and cr and ties
  per-era in ir (Δ.0006). eq's per-era edge is +.005, inside
  the same small-margin class as before.
- **Named divergence — cp**: gbdt_full beats the pooled
  logistic by +.013 (.7957 vs .7831), the only class where a
  tree over the full feature set clearly leads. cp is the
  candidate exception if any class leaves the pooled form.
- **The delta's residual-only (slice-focused) training does
  not transfer, in any class**: on the residual stratum the
  resid-trained GBDT ties the ordinarily-trained scoped GBDT
  exactly in all five classes (ir .677, fx .614, cp .692,
  cr .696, eq .586), and its all-cells AUC collapses
  (.56–.59 vs .80/.71/.78/.86/.61 scoped on all cells). The
  residual stratum is 77–91% of every class's support, so
  the design prices as a no-op on its own stratum and a
  large loss off it.
