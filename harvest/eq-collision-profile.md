# EQ hit-set collision profile — lane 02's side of the joint EQ capture account

Commission (owner EQ direction, 2026-11-29): per eq leaf, the share of
hits landing in comp/issuer contexts vs position contexts, so lane
15's tightening prices on hit-set evidence. Lane 15's census and lane
13's stage-side confirmation join this account at their seats.

## Instruments and their limits

- **Volume side**: the EFTS counts table (harvest/efts-counts.json) —
  true totals per leaf over the grid (10-K/10-Q/EX-13 × 2001–2025).
  The harvested eq hit sets (job derivative-efts-hits-b, complete)
  carry metadata only — no text spans — so context shares cannot be
  read off the hit rows; they are measured over held bodies.
- **Context side**: the pre-2001 fixture store's 487 held bodies
  (FY1996–2000). Era caveat: this corpus pre-dates the EFTS grid era;
  its shares are a pre-2001 read of context behaviour, not a sample of
  the 2001–2025 hit population. Gold-side shares are lane 13's leg.
- **Method**: sentence grain. A sentence carrying a leaf's pattern is
  a hit; its context is classified by two marker sets — comp/issuer:
  compensat-, executive, director, officer, employee, grant, vesting,
  incentive, remuneration, issuer, repurchas-, treasury, earnings per
  share, diluted, board of directors, stockholder/shareholder;
  position: hedg-, notional, counterpart-, fair value, mark-to-market,
  settlement, maturit-, exposure, risk management, collateral, swap
  agreement, forward contract. Buckets: comp-only / position-only /
  both / neither. The comp set is conservative — comp-plan prose
  without a marker word in the same sentence lands in "neither", so
  comp shares here are floors, not estimates.
- Pattern caveat: the eq.black_scholes leaf pattern ("black scholes",
  whitespace) does not match the hyphenated "Black-Scholes" common in
  bodies — its body-hit count reads 0 while its EFTS total (which uses
  the same query form against EFTS's tokenizer) is the second-largest
  in the class. Lane 15's tightening should price the hyphen form
  explicitly.

## Per-leaf profile (EFTS total = grid total; body shares over 487 bodies)

| leaf | EFTS total | body hits | comp-only % | position-only % | both % | neither % |
|---|---|---|---|---|---|---|
| eq.stock_options | 465,513 | 845 | 38.0 | 0.8 | 2.7 | 58.5 |
| eq.black_scholes | 323,834 | 0 | — | — | — | — |
| eq.option_pricing_model | 255,571 | 16 | 25.0 | 0.0 | 6.2 | 68.8 |
| eq.warrants_outstanding | 74,594 | 2 | 0.0 | 0.0 | 0.0 | 100.0 |
| eq.monte_carlo | 67,638 | 3 | 0.0 | 0.0 | 0.0 | 100.0 |
| eq.near_equity_contract | 66,743 | 1 | 0.0 | 0.0 | 0.0 | 100.0 |
| eq.near_equity_forward | 51,452 | 26 | 0.0 | 19.2 | 0.0 | 80.8 |
| eq.warrant_liability | 32,509 | 0 | — | — | — | — |
| eq.near_warrant_deriv | 30,928 | 0 | — | — | — | — |
| eq.near_equity_swap | 22,882 | 10 | 0.0 | 50.0 | 0.0 | 50.0 |
| eq.equity_price_risk | 20,942 | 12 | 0.0 | 16.7 | 0.0 | 83.3 |
| eq.warrant_liabilities | 20,183 | 0 | — | — | — | — |
| eq.total_return_swaps | 6,327 | 0 | — | — | — | — |
| eq.equity_derivatives | 5,254 | 10 | 0.0 | 30.0 | 0.0 | 70.0 |
| eq.total_return_swap | 4,700 | 0 | — | — | — | — |
| eq.equity_swaps | 4,598 | 10 | 0.0 | 10.0 | 0.0 | 90.0 |
| eq.equity_derivative | 4,179 | 11 | 0.0 | 27.3 | 0.0 | 72.7 |
| eq.equity_forward | 2,277 | 0 | — | — | — | — |
| eq.equity_swap | 1,607 | 17 | 0.0 | 23.5 | 0.0 | 76.5 |
| eq.equity_forwards | 349 | 0 | — | — | — | — |
| **class total** | **≈1,441,000** | **963** | **33.7** | **3.1** | **2.5** | **60.6** |

## Reading

- The collision is concentrated, not diffuse. The four valuation-guard
  leaves (stock_options, black_scholes, option_pricing_model,
  monte_carlo) carry ≈1,112,556 of ≈1.44M eq EFTS hits — **~77% of
  the class's volume is comp/valuation context vocabulary**. On the
  body side, eq.stock_options alone is 845 of 963 sentence hits
  (87.7%), with ≥40.7% explicitly comp-marked (floor; most of its
  "neither" share is unmarked comp-plan prose).
- The contract-form leaves (equity swap/forward/derivative, total
  return swap, warrant liability forms) are thin everywhere (349–
  32,509 EFTS hits each) and show **0.0% comp-only contexts in every
  body sentence where they fire** — their hits read position or
  unmarked. The loose NEAR forms sit between: larger volume
  (near_equity_contract 66,743; near_equity_forward 51,452) with no
  comp marking in this corpus but high neither shares — their
  collision behaviour prices from lane 15's census on the gold
  corpora, not from this era's bodies.
- For the tightening: the comp/issuer mass the owner named rides the
  guard leaves and the stock-compensation complex, not the position
  forms. A tightened eq set that separates the guard leaves'
  comp-context hits from position hits prices on ~77% of the class's
  raw volume.

## Erratum + residue account (2026-11-29, lane 15's census reconciliation)

11 of 12 leaves reproduced lane 15's census shares exactly; the
eq.stock_options residue closes here. The profile's printed marker
list was a lossy prose rendering of the coded sets. The coded sets of
record (scratch/eq_profile_bodies.py) are regexes:

- COMP: `compensat|executive|director|officer|employee|grant(?:ed|s|ing)?\b|vesting|vested|incentive|remuneration|issuer|repurchas|treasury|earnings per share|diluted|board of directors|stockholder|shareholder`
- POS: `hedg|notional|counterpart|fair value|mark(?:ed)?[- ]to[- ]market|settlement|maturit|exposure|risk management|collateral|swap agreement|forward contract`

Run over the dump's 845 stock_options rows, the coded sets reproduce
the published shares exactly (comp-only 321 = 38.0%, neither 494 =
58.5%, both 23, position-only 7). Lane 15's classifier A, transcribed
from the printed list, reads 315 / 500. The differing rows are exactly
those whose only comp marker is **vested** (6 rows) or the phrase
**earnings per share** (1 row — it contains no "eps" substring):
both markers are in the coded regex and absent from the printed list,
which also rendered "earnings per share" as "eps", "board of
directors" as "board", and omitted "shareholder" (the last two cut the
other way and bind no row here). The coded regexes are the record;
the printed list is superseded by this erratum wherever they differ.
