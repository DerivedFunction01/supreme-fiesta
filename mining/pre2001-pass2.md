# Pre-2001 mining — pass 2: the chain-head re-run (2026-11-29)

The re-run pass 1's machinery owed when lane 02's chain-head
captures landed in the pre-2001 store. Store of record:
sha256 `f2ce82b58870f3fde1682fd1ff3c058349f08c798a2e4b4c9cb0034dd1754f8f`
(50,327,552 B; pass 1 mined `306e5868…`, 49,618,944 B), manifest
500 rows. Run of record
`derivative-mining-pre2001-pass2-20261129T171147Z` on local-main
(MSI), exit 0; outputs `mining/pre2001-pass2.json`,
`verbs-pre2001-pass2.json`, `glue-pre2001-pass2.json`. Prices
here are against the current register (knowns.csv, 1,394 lines
at staging) as well as the corrected store — both moved since
pass 1, and the pass is reported as a new pass, not an
overwrite.

## What the corrected store changed

- Docs mined: 487 → 487, failures 0 → 0; tokens 26,402,590 →
  26,446,727 (+44,137). The captures corrected and rebalanced
  bodies inside the draw rather than enlarging it: FY split
  {1996: 97→100, 1997: 101→98, 1998: 96→98, 1999: 99→98,
  2000: 94→93}; panel user split 219/268 → 218/269.
- The firing leaf set is identical: the same 126 of 182 leaves
  fire, the same 56 stay silent (all 19 crypto, the
  dedesignation family, the AOCI hard forms, the CR CDS
  conjunction family — the pass-1 era reading stands unchanged).

## Carriers, pass 1 → pass 2 (docs / panel agreement)

| leaf | docs | agree |
|---|---|---|
| ir.near_ir_swap | 203 → 202 | .734 → .733 |
| ir.irs_pl | 168 → 167 | .780 → .778 |
| ir.near_swap_notional | 140 → 140 | .757 → .750 |
| fx.near_currency_forward | 169 → 168 | .669 → .661 |
| fx.currency_swaps | 70 → 70 | .829 → .829 |
| fx.cross_currency | 10 → 10 | 1.00 → 1.00 |
| cp.near_comm_fv | 145 → 145 | .862 → .855 |
| cp.commodity_derivatives | 47 → 47 | 1.00 → 1.00 |
| cp.near_comm_notional | 60 → 59 | .933 → .915 |
| cp.commodity_futures | 101 → 101 | .842 → .842 |
| gen.hedging (user) | 368 → 368 | .538 → .535 |
| gen.notional (user) | 243 → 242 | .720 → .715 |

No carrier moves more than 2 docs or .018 of agreement; the
largest single move is cp.near_comm_notional (.933 → .915 on
one fewer panel-flagged doc). The §9 promotion candidates are
equally stable: `forward contracts` 157 → 157 docs,
`futures contracts` 181 → 181, `derivative transactions`
68 → 67, `interest rate and currency swaps` 29 → 29,
`hedging transactions` 64 → 64.

## Reading

Pass 1's era findings survive the corrected store intact: the
designated-anchor collapse, NEAR 20 for swap × notional /
fair value, and the carrier table are properties of the era's
prose, not of the 13 corrected bodies. Nothing in this pass
contradicts a register reading, so no specimen order goes to
lane 13's conflict queue from it. Pass 1 remains the cited
report for the era's findings; this pass is its stability
proof over the corrected store.
