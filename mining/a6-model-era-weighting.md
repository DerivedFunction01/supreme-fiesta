# A6 — Model-level era weighting: grid readout (lane 03)

Filed under `pricing/v28-augmentation-plan-2026-12-03.md`
item A6. Question priced: does the finalized classifier
train **era-branch models** or **one pooled model with era
features**? Instrument `mining/model_era_weighting.py`;
merged machine output `mining/a6-model-era-weighting.json`
(sha256 c8415aea…). Runs of record, in parallel on the
two-venue fleet: `derivative-mining-a6-local-20261204T031349Z`
(local-main; ir/fx/cp) and
`derivative-mining-a6-azure-20261204T031352Z` (azure;
cr/eq), both ran-green. (First fires `…T030116Z` /
`…T030136Z` ran red on an instrument misread — the
register's column is `risk_class` — cured at cd746abc and
re-fired; the re-fires are the runs of record.)

**Form.** Per class: L2 logistic regression over the
banked leaf hit matrix (30 leaves with hit rows across
the chain, beacon-b, and entryverb-b families), labels
ACTIVE_YE vs INACTIVE (EXITED_YE excluded), sha1-parity
split halves trained and tested in both directions, AUC
averaged. The learner is held fixed so the grid prices
the weighting structure, not the model class. Variants:
pooled (era one-hot features included), per-era branches
(leaf features only), and prediction-level shrunk
mixtures p = w·p_era + (1−w)·p_pooled, w = n_e/(n_e + k),
k ∈ {25, 100, 400}.

## Result (AUC by class)

| class | support | pooled | per-era | shrunk25 | shrunk100 | shrunk400 | winner |
|---|---|---|---|---|---|---|---|
| ir | 6,220 | **.8168** | .8149 | .8151 | .8154 | .8158 | pooled |
| fx | 6,257 | .7236 | .7220 | .7227 | .7227 | **.7237** | shrunk400 |
| cp | 6,325 | **.7912** | .7826 | .7825 | .7841 | .7859 | pooled |
| cr | 6,363 | .8941 | .8910 | .8917 | .8937 | **.8942** | shrunk400 |
| eq | 6,270 | .6581 | .6591 | .6596 | .6613 | **.6646** | shrunk400 |

## The price

**One pooled model with era features.** Per-era branching
wins no class, and loses cp by .0086. The three shrunk400
"wins" are nominal — +.0001 (fx), +.0001 (cr), +.0065
(eq) over pooled — and k=400 is the mixture closest to
pooled itself (w = n_e/(n_e+400) keeps most weight on the
pooled prediction at these era supports), so the grid's
own gradient points at pooling: every step away from the
pooled model costs or buys nothing beyond noise. This is
the model-level counterpart of the leaf-rating pattern
(the era signal is real per leaf, but a pooled model with
era features already carries it), and it settles the
delta comparison's open residual in the pooled direction:
the delta's fixed 0.70/0.30 blend is not reproduced here
as a winner at any k.

**Basis limits, on the face.** The leaf matrix is the
currently banked one — 30 leaves; the entryverb-a and
v27 matrices are not yet banked, and lane 11's
decomposition families will add columns. Margins this
small can move when the matrix grows; the grid re-runs
on the same instrument when the remaining families land,
and the pooled verdict stands unless a re-run inverts it
by more than the margins recorded here.
