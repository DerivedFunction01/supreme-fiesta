# EQ chain candidates — mining account (lane 03, 2026-12-05)

Deliverable: mining/eq-chain-candidates-20261205.json
(mined set, full form) + this account. Instrument:
mining/eq_chain_mine.py — the (c)-leg mining form
extended to chain shape — over the eq decided cells
whose bodies are held in the supplemented fixture
store set (2,187-case store + pre2001/regbodies
stores; assembly: knowns-bakeoff.csv, 8,367 decided
eq cells, 978 held bodies). Run
derivative-eqchain-20261205T155037Z, local-main,
complete ran-green.

## Form

A chain instance is one 40-token window (the (c)
NEAR window) containing at least one term from each
link: an equity-instrument term (warrants,
convertibles, capped calls, accelerated share
repurchase, forward sale, own-equity forms), a
derivative anchor (ASC 815, derivative(s), embedded,
bifurcat*, hedging, hedge accounting), and a
treatment term (fair value, liability/equity
classification forms, mark-to-market, earnings,
remeasurement). Candidates are (instrument, anchor,
treatment) triples at document frequency per side,
ranked by the (c) leg's smoothed log-odds separation
under its support floors (support >= 8, active >= 3).
Each candidate states its EFTS form as
"instrument" NEAR/40 "anchor" NEAR/40 "treatment",
its body-basis separation, and its source cells.

## Yield — thin, and the thinness is the finding

15 pooled chains clear the floors; per era: asu 6,
offsetting 5, fas161 2, fas133 1, pre2001 0. The
head of the pooled list is strong and exactly the
commissioned shape:

- "warrants" NEAR/40 "derivatives" NEAR/40 "fair
  value" — 31 ACTIVE / 0 INACTIVE, separation 4.899
- "warrants" NEAR/40 "hedging" NEAR/40 "fair value"
  — 13 / 0, 4.052
- "warrants" NEAR/40 "derivative" NEAR/40 "fair
  value" — 62 / 3, 3.639
- "convertible notes" NEAR/40 "embedded" NEAR/40
  "fair value" — 13 / 1, 2.953

Every pooled chain closes on "fair value" — no
classification-form or earnings-closing chain clears
the floors at this window and support. Two named
limits: the single-window form misses chains whose
links straddle a window boundary or spread wider
than 40 tokens (a two-hop form with independent
windows per hop prices wider), and pre2001 yields
zero at these floors on 14 held ACTIVE bodies — the
era's chain population is below the mining floors,
not shown absent. Both limits are stated so lane
14's gold pricing and lane 11's phrase trace read
the yield as a floor-bound subset of the chain
population, not the population.

## Routing

To lane 14 successor 2 (prices chain forms against
gold under the anchor commission, part 2 as amended)
and lane 11 (phrase trace names the chain contexts).
Bar as standing: mining figures only — nothing
enters the battery from body-basis separation.
