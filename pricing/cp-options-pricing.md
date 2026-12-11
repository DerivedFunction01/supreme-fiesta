# Options on specific commodities — priced (lane 06)

The specifics extension (owner direction, 2026-11-29):
options on specific commodities — agriculture and metals —
priced in the standing draw shape on the 213-accession
register basis. Script `pricing/cp_options.py`; run
`derivative-cp-options-20261129-20261129T175726Z`, MSI,
exit 0; per-(specific × era) cells computed in the run's
results file (readback pending at this writing; pooled and
group prices below are from the run's own output).

Forms: **opt8** = specific NEAR8 option/options;
**combo** = opt8 with a hedging/derivative anchor (hedge,
derivative, swap, futures, forward) within 20 of the
specific — the draw shape proper; **combo_mech** = combo
with mechanism vocabulary (strike, exotic, barrier,
knock-in/out, lookback, asian) within 20.

| group | opt8 | combo | combo_mech |
|---|---|---|---|
| agriculture (corn, wheat, soybeans, cattle, coffee) | P 1.000, tp 2, fp 0 | P 1.000, tp 2, fp 0 | no fires (tp 0) |
| metals (gold, silver, copper, aluminum) | P .750, tp 3, fp 1 | **P 1.000, tp 3, fp 0** | P 1.000, tp 3, fp 0 |
| ag + metals | P .833, tp 5, fp 1 | **P 1.000, tp 5, fp 0** | P 1.000, tp 3, fp 0 |

Readings:

- **The combination is the form.** Bare specific-NEAR-option
  already prices high (the specific does the work), and the
  hedging/derivative anchor strips the single metals FP to
  reach P 1.000 — the draw shape confirmed for the options
  family. Recall on the register base is thin (R .081
  combined): few register positives state options on ag or
  metals specifics in these words, so the family enters as a
  **precision-side draw source** (its specimens are keepers
  at a high rate), not as recall mass — and per-cell readings
  at this volume are specimen readings under the thin-cell
  rule.
- **Mechanism vocabulary behaves exactly as directed:**
  standalone it prices P .411 (tp 30, fp 43) and near a
  specific P .545 — it never spots CP. As combination context
  it holds P 1.000 where it fires (metals, tp 3) and is
  simply absent around the ag specimens (combo_mech tp 0) —
  context that supports the read when present, never a
  requirement and never a spotter. Its trading/no-trading
  manner reading on the options complex rides the same
  combination, per lane 13's FEATURES entry.

The draw composition (`pricing/cp-hunt-draw-composition.md`)
carries the options-on-specifics family in its selected form
from this pass.

**Reconciliation line (standing form):** lane 02's acct-cik
module-list inventory re-checked, first edition dated
2026-11-29 (unchanged). Gaps found: none new.

## Per-specific cells (appended 2026-11-29, on the readback's collection)

Data: `pricing/cp-options-results.json` (run
`derivative-cp-options-readback-20261129-20261129T180016Z`,
complete exit 0; collected under the restart reconciliation).
Per specific, pooled over the 213 basis (opt8 / combo;
combo_mech where it fires): **copper** opt8 and combo
P 1.000, tp 3; **gold** opt8 P .750, tp 3, fp 1 (the fp is
0001580808-16-000073, ASU era) → combo and combo_mech
P 1.000, tp 3; **corn** opt8 and combo P 1.000, tp 1;
**wheat** opt8 and combo P 1.000, tp 1; **silver** opt8
P 1.000, tp 1, but combo 0 — the silver specimen's option
mention carries no hedging/derivative anchor within 20, so
the anchored form does not spot it. **Cattle, coffee,
soybeans/soybean, aluminum/aluminium: zero fires in every
form** — named zero cells for the draw (the specifics list
stands as drawn; these specifics have no register specimen
in the options form). The group readings in the body are
unions over accessions (a miner filing carrying both gold
and copper options counts once), which is why the group
combo tp (5) is below the per-specific sum.
