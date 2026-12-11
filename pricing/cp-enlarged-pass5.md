# CP cascade — pass 5: derivation by combination (lane 06)

Owner principle of record for this pass: **derivation is by
combination** — single-leaf prices stand as inputs to combination
pricing, not verdicts. This pass prices the extraction pass's two
era forms (`futures contracts`, `forward contracts` — singles
priced in `pricing/cp-extraction-pass1.md`) in combination with
the tree, which is where their verdicts live.

Venue run `derivative-cp-pass10-20261129-20261129T141444Z`, MSI,
exit 0, 222/222 bodies; script `pricing/cp_pass10.py`, data
`pricing/cp-pass10-results.json`. Negation-filtered, gold,
accession-keyed:

| combination | pooled P / R | pre-2001 P / R |
|---|---|---|
| U + specific-list (standing frontier) | .632 / .887 (fn 7) | .833 / .889 (fn 5) |
| U + list + `futures contracts` | .600 / .919 (fn 5) | .840 / .933 (fn 3) |
| U + list + `forward contracts` | .528 / .903 (fn 6) | .837 / .911 (fn 4) |
| U + list + era pair (both) | .532 / .935 (fn 4) | **.843 / .956 (fn 2)** |

The verdict is era-scoped, as the principle predicts: pooled,
the era pair buys recall at a steep precision price (`forward
contracts` is generic across classes — its pooled fp mass is
IR/FX forward prose); **pre-2001, the pair improves the frontier
on both axes** (.833/.889 → .843/.956, missed positives 5 → 2).
The extracted era forms therefore enter the CP account as
combination members of the pre-2001 set — not as pooled leaves,
and not as standalone verdicts. Their single prices stand in
the extraction report as inputs, per the principle.

**Reconciliation line (standing form):** lane 02's acct-cik
module-list inventory re-checked, first edition dated
2026-11-29 (unchanged since pass 4's check). Gaps found: none
new — the cattle/coffee cure of pass 4 stands, and this lane's
scoped set (`lanes/06-cp-cascade.md`, convergence scope) is the
set the hourly diff now runs against.
