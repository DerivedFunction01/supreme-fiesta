# CP cascade — pass 3: reconciliation compliance (lane 06)

Findings first:

- **Correction to pass 2, stated plainly.** Pass 2's headline —
  "fitted thresholds do not exist; counts enter the cascade
  nowhere" — was a pooled calibration, and the thin-cell rule
  (SPEC §7, RECONCILIATION.md §3) forbids exactly that: the pooled
  grid mixed the one at-floor cell (pre-2001 CP, 43 ACTIVE) with
  sub-floor eras and let the post-2001 boilerplate mass set the
  verdict. Derived where the basis carries it — the pre-2001
  counted population (70 accessions, 44 positives) — **fitted
  thresholds exist and are era-shaped**: total_hits alone
  (cp_hits never binds in any era, C=0 at every frontier point)
  gives, pre-2001 pooled, **T≥6 → P .721 / R 1.000** and
  **T≥30 → P .909 / R .455**. The pooled pass-2 verdict stands
  only as a statement about the pooled mixture and about the
  post-2001 eras, which remain sub-floor specimen readings.
- **The era's counts stage earns era-scoped seats** (pre-2001,
  counted subset; tree = U+list, negation-filtered, P .830 /
  R .886 on the subset): tree ∧ counts(T≥30) prices **P 1.000 /
  R .432** — a perfect-precision era tier; tree ∨ counts(T≥6)
  prices **R 1.000 at P .698** — a full-recall era tier. Neither
  combination was visible to the pooled fit.
- **Per-FY splits (lane 03's grain) sharpen it further.**
  FY1996–97 (28 counted): **T≥4 → P .909 / R 1.000** — the thin-
  vocabulary years separate almost perfectly at a low total
  threshold, exactly lane 03's "the era calibrates from its own
  distribution." FY1998–2000 (42 counted): T≥15 → P .710 /
  R .917; T≥60 → P 1.000 / R .333. The imported (20, 3) point
  sits inside the fitted family pre-2001 (it is the pooled
  best-at-P.80 point, P .800 / R .636) — Campbell's line was
  calibrated on this era's population shape, which is why it
  transfers here and nowhere post-2001.

Passes of record (MSI, caller `derivative-user`, exit 0, 222/222
bodies): `derivative-cp-pass7-20261129-20261129T134033Z` (era-
restricted grids + conflict register; `pricing/cp-pass7-results.json`)
and `derivative-cp-pass8-20261129-20261129T134518Z` (era-scoped
combinations; `pricing/cp-pass8-results.json`). Scripts
`pricing/cp_pass7.py`, `pricing/cp_pass8.py`.

## Fitted thresholds, era-restricted (counted subsets)

| population | n (pos) | point | P | R | note |
|---|---|---|---|---|---|
| pre-2001 pooled | 70 (44) | T≥6, C=0 | .721 | 1.000 | best at P≥.70 |
| pre-2001 pooled | 70 (44) | T≥30, C=0 | .909 | .455 | best at P≥.90 |
| pre-2001 pooled | 70 (44) | T≥60, C=0 | 1.000 | .295 | max precision |
| pre-2001 pooled | 70 (44) | (20, 3) imported | .800 | .636 | = fitted best at P≥.80 |
| FY1996–97 | 28 (20) | T≥4, C=0 | .909 | 1.000 | best at every floor |
| FY1996–97 | 28 (20) | (20, 3) imported | .917 | .550 | precision holds, recall halves |
| FY1998–2000 | 42 (24) | T≥15, C=0 | .710 | .917 | best at P≥.70 |
| FY1998–2000 | 42 (24) | T≥30, C=0 | .875 | .583 | best at P≥.80 |
| FY1998–2000 | 42 (24) | (20, 3) imported | .739 | .708 | |

What survives of pass 2's counts verdict: cp_hits is not a
threshold variable in any population (token mass, not positions);
post-2001 era fits remain unpriced as calibrations (sub-floor);
and the pooled (20,3) price (P .382) remains the correct warning
against importing the point across eras. What does not survive:
"no fitted point reaches P .70" and "counts enter the cascade
nowhere" — both are withdrawn and replaced by the era-scoped
seats above.

## Era-scoped combinations (pre-2001 counted subset, n=70)

| combination | P | R |
|---|---|---|
| counts (6,0) alone | .721 | 1.000 |
| counts (30,0) alone | .909 | .455 |
| tree (U+list) alone | .830 | .886 |
| tree ∨ counts (6,0) | .698 | 1.000 |
| tree ∧ counts (6,0) | .867 | .886 |
| tree ∨ counts (30,0) | .800 | .909 |
| tree ∧ counts (30,0) | **1.000** | .432 |
| tree ∧ counts (20,3) | .931 | .614 |

The pre-2001 cascade form is therefore: leaf pass → anchors
(notional + fair value; designated era-bound, per lane 03) →
phrases / recall / list / stance / VaR leaves → era counts stage
with two exits (∧T≥30 precision tier, ∨T≥6 recall tier). The
decision stage inherits this era form; post-2001 eras keep the
pass-2 tree without a counts stage until their cells reach the
floor or the decision pipeline arrives.

## Conflict register (SPEC §7 conflict rule)

54 accession-keyed conflicts between the panel, the tree
(U+list, negation-filtered) and gold, deposited at
`pricing/cp-conflict-register.json` — each row names accession,
CIK, fiscal year, era, gold state, panel cp, tree verdict, and
conflict kind, sourced to `register/knowns.csv` panel_reading +
the lane-06 tree. Composition: 30 tree-only disagreements,
15 panel-only, 9 both. By era: pre-2001 20, ASU 10, offsetting 9,
FAS 161 8, FAS 133 7.

Type specimen: **ADM FY2002, accession 0000007084-02-000017** —
gold ACTIVE_YE (register row superseded by the EX-13
adjudication), panel cp=0, tree does not keep: the body this
lane prices is the primary document only, so the tree's miss
prices the document-set gap, not a vocabulary gap; the filing's
CP evidence sits in the exhibit set the register read. The
register (the 54 rows) is routed to lane 13's conflict queue
with this hand-back; resolutions price back into the next pass
report per the rule. This lane reads none of the 54 whole —
whole reads are the register's protocol, and the queue is the
rule's named route.

## Goal-file state

`lanes/06-cp-cascade.md`'s state section is refreshed in this
pass's commit to the pass-2/pass-3 position (frontier U+list
.632/.887; stance and list leaves adopted; Comstock recovered;
threshold branch era-scoped, not closed; conflicts routed).
The reconciliation's state section (commit 946e482) recorded
the pass-1 position and is superseded by the refresh.
