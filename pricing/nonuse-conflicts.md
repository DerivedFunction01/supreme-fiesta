# Lane 11 — Conflict specimens for lane 13's queue

Deposited under SPEC §7's conflict-driven gold expansion rule
(RECONCILIATION.md §3): a non-use form firing against an ACTIVE register
row is a conflict specimen with both readings named, not a pass-local
note. Source for every entry: lane 11 pass-1 pricing
(`pricing/nonuse-pass1-data.json`, evidence-string basis) and the pass-2
ZERO probe (`pricing/nonuse-zero-probe-data.json`, body basis). In every
case the register reading rests on a whole-document read already
deposited; the form reading is what a form-only pass would say. Lane 11's
own pricing resolves each as **instrument-scoped firing — register stands**
(the A2 boundary); they are queued so the resolution is lane 13's record,
priced back into lane 11's next pass per the rule.

## NU-2 (none-outstanding) firing on ACTIVE_YE rows — 7

| specimen | form reading | register reading |
|---|---|---|
| 59527 FY2018 fx, acc 0000059527-19-000008 | net-investment hedge forwards: none outstanding | ACTIVE_YE — $45,909 designated + $328,534 undesignated forwards outstanding |
| 106640 FY1997 fx, acc 0000950131-98-001851 | foreign currency options: none outstanding | ACTIVE_YE — transaction forwards $736M + net-investment $7M outstanding |
| 106640 FY1998 fx, acc 0000950131-99-001612 | no foreign currency options outstanding | ACTIVE_YE — transaction forwards $424M + net-investment $19M outstanding |
| 1800 FY1999 fx, acc 0000912057-00-011377 | a none-outstanding clause stands in the class disclosure | ACTIVE_YE — $1.4B forwards + $85M purchased call options held at Dec 31, 1999 |
| 23632 FY1999 ir, acc 0001047862-00-000017 | a none-outstanding clause stands in the class disclosure | ACTIVE_YE — O&R Utilities swap outstanding at Dec 31, 1999 ($55M NYSERDA note) |
| 65984 FY1996 ir, acc 0000065984-97-000020 | a none-outstanding clause stands in the class disclosure | ACTIVE_YE — subsidiary swaps A$900M notional outstanding, maturities 1999–2000 |
| 884624 FY2006 fx, acc 0001140361-07-005916 | a none-outstanding clause stands in the class disclosure | ACTIVE_YE — cross-currency swap in place, $63.0M notional, expiring 2016 |

## NU-4 / NU-5 (potential-only / programme) firing on ACTIVE_YE rows — 4

| specimen | form reading | register reading |
|---|---|---|
| 1481792 FY2022 fx, acc 0001481792-23-000012 | NU-4 — "periodically enters into" programme language | ACTIVE_YE — FX contracts designated as cash flow / fair value hedges (Note 13) |
| 874766 FY2013 eq, acc 0000874766-14-000007 | NU-4 pattern in evidence text | ACTIVE_YE — equity index swaps/options $358M notional at Dec 31, 2013 |
| 103730 FY2021 fx, acc 0000103730-22-000010 | NU-5 pattern in evidence text | ACTIVE_YE — forwards $100M notional at Dec 31, 2021, not designated (row also disagrees with panel fx=0) |
| 53456 FY2000 cp, acc 0000040779-01-000013 | NU-5 pattern ("companies use NYMEX futures…") | ACTIVE_YE — commodity derivatives in use at Dec 31, 2000 |

## ZERO family firing on ACTIVE_YE rows — 5 (pass-2 probe, body basis)

| specimen | form reading | register reading |
|---|---|---|
| 1136893 FY2024 ir/fx, acc 0001136893-25-000014 | €0M notional leg; £0M liability line | ACTIVE_YE both — $1,854M / £925M swap legs outstanding |
| 1258602 FY2020 ir, acc 0001258602-21-000027 | contracts recorded "with a fair value of zero" | ACTIVE_YE — zero is the daily variation-margin settlement mechanic, positions live |
| 1140361 FY2017 ir/cr, acc 0001140361-18-011238 | AOCI hedge-effects line carries "$-" | ACTIVE_YE — the dash is one prior-year reclassification column |
| 1581760 FY2024 eq, acc 0001581760-25-000008 | "fair value of the derivative liability was zero" at year-end | ACTIVE_YE — held warrant asset $3.9M; the zero is the liability side only |
| 71824 FY2000 fx/cp, acc 0000927356-01-000391 | call options' fair value "will be zero" at expiration | ACTIVE_YE both — future/hypothetical zero over live contracts |

## EXITED_YE specimens surfaced by lane 11's passes

None new. Lane 11's passes read deposited evidence and already-held
bodies; every EXITED specimen they priced (42888 FY2002 fx and 75288
FY2005 fx as A1's type specimens; 16040 FY2000 ir/cp; 3000 FY1999 cp;
19704 FY2000 ir) is already a register row deposited by lane 13. Under
the hunt-stratum rule, any EXITED specimen a future lane-11 pass surfaces
from a fresh read is deposited as one, in the movement it surfaces.
