# Battery-gap adoption pricing — eq-fas161 (lane 14, successor 2, 2026-12-05)

Cell: eq/fas161 — 69 candidate entries priced (69 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1479; bodies held: 1419 ({'INACTIVE': 1243, 'ACTIVE_YE': 158, 'EXITED_YE': 18}); INACTIVE base rate on bodies: 0.876.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 1 / HOLD-AS-STRATUM 0 / REJECT 68.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| common shares | phrase | 1232 | 139 | 1076 | 17 | 0.1128 | 0.8734 | REJECT |
| property plant | phrase | 538 | 69 | 465 | 4 | 0.1283 | 0.8643 | REJECT |
| plant and equipment | phrase | 560 | 72 | 484 | 4 | 0.1286 | 0.8643 | REJECT |
| principal amount | phrase | 674 | 116 | 551 | 7 | 0.1721 | 0.8175 | REJECT |
| the conversion feature | ngram_phrase | 80 | 32 | 48 | 0 | 0.4 | 0.6 | REJECT |
| the warrants issued | ngram_phrase | 100 | 44 | 54 | 2 | 0.44 | 0.54 | REJECT |
| warrants will | ngram_phrase | 85 | 34 | 51 | 0 | 0.4 | 0.6 | REJECT |
| us treasury | ngram_phrase | 48 | 12 | 34 | 2 | 0.25 | 0.7083 | REJECT |
| warrant agreement | ngram_phrase | 74 | 29 | 44 | 1 | 0.3919 | 0.5946 | REJECT |
| of these warrants | ngram_phrase | 100 | 39 | 55 | 6 | 0.39 | 0.55 | REJECT |
| conversion option | ngram_phrase | 74 | 29 | 42 | 3 | 0.3919 | 0.5676 | REJECT |
| investments fixed | ngram_phrase | 22 | 12 | 10 | 0 | 0.5455 | 0.4545 | REJECT |
| embedded conversion | ngram_phrase | 57 | 28 | 26 | 3 | 0.4912 | 0.4561 | REJECT |
| schedules of investments | ngram_phrase | 22 | 13 | 7 | 2 | 0.5909 | 0.3182 | REJECT |
| total investment income | ngram_phrase | 30 | 16 | 12 | 2 | 0.5333 | 0.4 | REJECT |
| losses investment | ngram_phrase | 18 | 10 | 8 | 0 | 0.5556 | 0.4444 | REJECT |
| exposure to equity | ngram_phrase | 20 | 13 | 7 | 0 | 0.65 | 0.35 | REJECT |
| the embedded conversion | ngram_phrase | 50 | 24 | 24 | 2 | 0.48 | 0.48 | REJECT |
| recapitalizations | ngram_phrase | 51 | 17 | 33 | 1 | 0.3333 | 0.6471 | REJECT |
| valuations may | ngram_phrase | 21 | 10 | 10 | 1 | 0.4762 | 0.4762 | REJECT |
| the reverse stock | ngram_phrase | 82 | 17 | 63 | 2 | 0.2073 | 0.7683 | REJECT |
| was exchanged | ngram_phrase | 54 | 14 | 40 | 0 | 0.2593 | 0.7407 | REJECT |
| of series d | ngram_phrase | 46 | 17 | 28 | 1 | 0.3696 | 0.6087 | REJECT |
| warrants and the | ngram_phrase | 88 | 30 | 54 | 4 | 0.3409 | 0.6136 | REJECT |
| equitably | ngram_phrase | 26 | 6 | 19 | 1 | 0.2308 | 0.7308 | REJECT |
| surge | ngram_phrase | 35 | 12 | 23 | 0 | 0.3429 | 0.6571 | REJECT |
| in the fund | ngram_phrase | 48 | 15 | 33 | 0 | 0.3125 | 0.6875 | REJECT |
| written to | ngram_phrase | 23 | 12 | 11 | 0 | 0.5217 | 0.4783 | REJECT |
| conversion options | ngram_phrase | 34 | 20 | 12 | 2 | 0.5882 | 0.3529 | REJECT |
| increased liquidity | ngram_phrase | 25 | 10 | 15 | 0 | 0.4 | 0.6 | REJECT |
| annuity payments | ngram_phrase | 17 | 12 | 5 | 0 | 0.7059 | 0.2941 | REJECT |
| which may significantly | ngram_phrase | 34 | 13 | 21 | 0 | 0.3824 | 0.6176 | REJECT |
| from inception of | ngram_phrase | 33 | 8 | 25 | 0 | 0.2424 | 0.7576 | REJECT |
| liquidity in our | ngram_phrase | 30 | 13 | 15 | 2 | 0.4333 | 0.5 | REJECT |
| be the beneficial | ngram_phrase | 229 | 26 | 201 | 2 | 0.1135 | 0.8777 | REJECT |
| valuations that | ngram_phrase | 39 | 14 | 25 | 0 | 0.359 | 0.641 | REJECT |
| private equity fund | ngram_phrase | 39 | 13 | 26 | 0 | 0.3333 | 0.6667 | REJECT |
| exchange control regulations | ngram_phrase | 51 | 16 | 33 | 2 | 0.3137 | 0.6471 | REJECT |
| the warrants will | ngram_phrase | 53 | 22 | 31 | 0 | 0.4151 | 0.5849 | REJECT |
| effective conversion | ngram_phrase | 59 | 22 | 34 | 3 | 0.3729 | 0.5763 | REJECT |
| effective conversion price | ngram_phrase | 47 | 16 | 29 | 2 | 0.3404 | 0.617 | REJECT |
| lower rate of | ngram_phrase | 32 | 12 | 19 | 1 | 0.375 | 0.5938 | REJECT |
| our warrants | ngram_phrase | 39 | 27 | 11 | 1 | 0.6923 | 0.2821 | REJECT |
| thereafter if | ngram_phrase | 37 | 14 | 23 | 0 | 0.3784 | 0.6216 | REJECT |
| level NEAR warrants | near_pair | 45 | 29 | 12 | 4 | 0.6444 | 0.2667 | REJECT |
| inputs NEAR warrants | near_pair | 36 | 25 | 9 | 2 | 0.6944 | 0.25 | REJECT |
| associated NEAR warrants | near_pair | 81 | 35 | 44 | 2 | 0.4321 | 0.5432 | REJECT |
| protection NEAR warrants | near_pair | 25 | 20 | 4 | 1 | 0.8 | 0.16 | REJECT |
| decrease NEAR warrants | near_pair | 43 | 21 | 19 | 3 | 0.4884 | 0.4419 | REJECT |
| conversion NEAR warrant | near_pair | 85 | 35 | 45 | 5 | 0.4118 | 0.5294 | REJECT |
| risk-free NEAR warrants | near_pair | 43 | 19 | 23 | 1 | 0.4419 | 0.5349 | REJECT |
| sectors NEAR were | near_pair | 20 | 12 | 8 | 0 | 0.6 | 0.4 | REJECT |
| appreciation NEAR decrease | near_pair | 23 | 12 | 10 | 1 | 0.5217 | 0.4348 | REJECT |
| convertible NEAR embedded | near_pair | 69 | 34 | 33 | 2 | 0.4928 | 0.4783 | REJECT |
| days NEAR warrants | near_pair | 166 | 23 | 139 | 4 | 0.1386 | 0.8373 | REJECT |
| asc NEAR warrants | near_pair | 61 | 28 | 29 | 4 | 0.459 | 0.4754 | REJECT |
| sheet NEAR warrants | near_pair | 42 | 22 | 17 | 3 | 0.5238 | 0.4048 | REJECT |
| embedded NEAR warrants | near_pair | 28 | 20 | 7 | 1 | 0.7143 | 0.25 | REJECT |
| investment NEAR refers | near_pair | 23 | 11 | 11 | 1 | 0.4783 | 0.4783 | REJECT |
| considered NEAR warrants | near_pair | 52 | 20 | 31 | 1 | 0.3846 | 0.5962 | REJECT |
| gross NEAR warrants | near_pair | 46 | 22 | 23 | 1 | 0.4783 | 0.5 | REJECT |
| plus NEAR warrants | near_pair | 38 | 12 | 26 | 0 | 0.3158 | 0.6842 | REJECT |
| observable NEAR warrants | near_pair | 9 | 9 | 0 | 0 | 1.0 | 0.0 | ADOPT |
| inception NEAR warrants | near_pair | 27 | 9 | 17 | 1 | 0.3333 | 0.6296 | REJECT |
| par NEAR warrants | near_pair | 31 | 10 | 20 | 1 | 0.3226 | 0.6452 | REJECT |
| as NEAR securitizations | near_pair | 24 | 12 | 12 | 0 | 0.5 | 0.5 | REJECT |
| asc NEAR feature | near_pair | 33 | 18 | 14 | 1 | 0.5455 | 0.4242 | REJECT |
| lapse NEAR loss | near_pair | 13 | 8 | 4 | 1 | 0.6154 | 0.3077 | REJECT |
| do NEAR warrants | near_pair | 57 | 21 | 35 | 1 | 0.3684 | 0.614 | REJECT |
