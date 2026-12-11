# Live-EFTS slop verification — the "~N form on this programme's route

Findings (run derivative-efts-slop-probe-20261203T123326Z, local-main,
collected; machine record at the runner seat's results store,
probe-results.json with each probe's exact URL as sent):

1. **The slop operator works mechanically on this route** — every
   slop probe returned HTTP 200 with an exact count (relation eq).
   It is not a dead form.
2. **For the delta's leaf it buys nothing over the exact phrase on
   this frame**: `"do not use derivative financial instruments to"~4`
   = 10 hits, identical to the exact phrase's 10. The delta's Wave J
   account claims 1,042 hits for the same leaf; that figure does not
   reproduce on this programme's frame and route (frame below; the
   wJ1 account states no frame). The leaf's local price is 10, and
   its slop form contributes zero documents beyond its exact form.
3. **For lane 11's locked non-use phrases, slop carries no mass at
   any width while the bare-token NEAR chain carries all of it.**
   Exact = 0 and slop ~2 / ~4 / ~8 = 0 for all three phrases, while
   the NEAR(4) bare-token chains return 86 / 179 / 1,670. Whatever
   interrupts these constructions in real filings is not priced by
   phrase slop at widths up to 8 on this route; the NEAR chain is
   the form that reaches the interrupted population. Slop is
   therefore NOT a working exact-form for the interrupted case for
   these phrases — the locked-form doctrine's NEAR fallback stands,
   in its bare-token chain realization.
4. **Both controls confirm at 0**: the parenthesized document-level
   combination returns 0 on this route (the Wave J claim holds
   here), and the quoted-operand NEAR returns 0 (this programme's
   closure mechanism re-confirmed).

Frame for all 19 probes: forms 10-K, 10-K/A, 10-K405, 10-K405/A,
10-KSB, 10-KSB/A, 10-KT, 10-KT/A, 20-F, 20-F/A, 40-F, 40-F/A; filed
2016-01-01..2025-12-31; counts route (size=1) against
https://efts.sec.gov/LATEST/search-index in the harvester's request
form. All totals exact (relation eq).

| # | Form | Query | HTTP | Hits |
|---|------|-------|------|------|
| 1 | slop ~4 (delta leaf verbatim) | "do not use derivative financial instruments to"~4 | 200 | 10 |
| 2 | exact | "do not use derivative financial instruments to" | 200 | 10 |
| 3 | P1 exact | "currently has no derivative instruments" | 200 | 0 |
| 4 | P1 slop ~2 | "currently has no derivative instruments"~2 | 200 | 0 |
| 5 | P1 slop ~4 | "currently has no derivative instruments"~4 | 200 | 0 |
| 6 | P1 slop ~8 | "currently has no derivative instruments"~8 | 200 | 0 |
| 7 | P1 NEAR chain (4) | currently NEAR(4) has NEAR(4) no NEAR(4) derivative NEAR(4) instruments | 200 | 86 |
| 8 | P2 exact | "has no outstanding interest rate swaps" | 200 | 0 |
| 9 | P2 slop ~2 | "has no outstanding interest rate swaps"~2 | 200 | 0 |
| 10 | P2 slop ~4 | "has no outstanding interest rate swaps"~4 | 200 | 0 |
| 11 | P2 slop ~8 | "has no outstanding interest rate swaps"~8 | 200 | 0 |
| 12 | P2 NEAR chain (4) | has NEAR(4) no NEAR(4) outstanding NEAR(4) interest NEAR(4) rate NEAR(4) swaps | 200 | 179 |
| 13 | P3 exact | "is not a party to any contracts" | 500 | error: {"message": "Internal server error"} |
| 14 | P3 slop ~2 | "is not a party to any contracts"~2 | 200 | 0 |
| 15 | P3 slop ~4 | "is not a party to any contracts"~4 | 200 | 0 |
| 16 | P3 slop ~8 | "is not a party to any contracts"~8 | 200 | 0 |
| 17 | P3 NEAR chain (4) | is NEAR(4) not NEAR(4) a NEAR(4) party NEAR(4) to NEAR(4) any NEAR(4) contracts | 200 | 1,670 |
| 18 | control: parenthesized combination | "derivative instruments" ("does not use" OR "do not use") | 200 | 0 |
| 19 | control: quoted-operand NEAR | "has no" NEAR(4) "derivative instruments" | 200 | 0 |

Notes on the face of the results:

- Probe 13 is the set's only non-200: the exact form of P3 returned
  HTTP 500 and stands reported as-is (the commission's one-retry
  rule covered transport errors only). Its count is bounded above
  by its slop siblings: an exact phrase match is a slop-~2 match,
  and probes 14–16 all returned 0 at 200, so P3's exact count is 0
  on this frame by containment, with the 500 standing as the
  probe's own result.
- The three phrases are lane 11's locked non-use forms (tranche 6
  lock slot: "currently has no derivative instruments",
  "has no outstanding interest rate swaps"; tranche 7: "is not a
  party to any contracts"). Their exact counts of 0 on the 10-year
  annual frame are the population fact the lock discussion starts
  from; the NEAR-chain counts are chain-form counts, not phrase
  counts, and price accordingly in lane 14's scoring.
- Consequence for the v2.7 candidate register
  (pricing/v27-candidate-firing.json): the held-out slop leaf's
  local price on this frame is 10 documents, all of them already
  carried by its exact form; whether it enters the fire is lane
  14's pricing call on this account.
