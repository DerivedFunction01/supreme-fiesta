# Battery-gap adoption pricing — eq-offsetting (lane 14, successor 2, 2026-12-05)

Cell: eq/offsetting — 68 candidate entries priced (68 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1383; bodies held: 1318 ({'INACTIVE': 1116, 'ACTIVE_YE': 166, 'EXITED_YE': 36}); INACTIVE base rate on bodies: 0.8467.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 2 / HOLD-AS-STRATUM 0 / REJECT 66.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| common stock | phrase | 1244 | 149 | 1060 | 35 | 0.1198 | 0.8521 | REJECT |
| net loss | phrase | 1048 | 146 | 868 | 34 | 0.1393 | 0.8282 | REJECT |
| shares of common | phrase | 1134 | 136 | 968 | 30 | 0.1199 | 0.8536 | REJECT |
| long positions | ngram_phrase | 37 | 21 | 15 | 1 | 0.5676 | 0.4054 | REJECT |
| annuity products | ngram_phrase | 28 | 15 | 13 | 0 | 0.5357 | 0.4643 | REJECT |
| and annuities | ngram_phrase | 43 | 22 | 19 | 2 | 0.5116 | 0.4419 | REJECT |
| and annuity products | ngram_phrase | 20 | 14 | 6 | 0 | 0.7 | 0.3 | REJECT |
| client assets | ngram_phrase | 24 | 14 | 9 | 1 | 0.5833 | 0.375 | REJECT |
| annuities the | ngram_phrase | 17 | 14 | 3 | 0 | 0.8235 | 0.1765 | REJECT |
| equity fixed | ngram_phrase | 33 | 13 | 19 | 1 | 0.3939 | 0.5758 | REJECT |
| in one country | ngram_phrase | 75 | 28 | 39 | 8 | 0.3733 | 0.52 | REJECT |
| equity fixed income | ngram_phrase | 32 | 12 | 19 | 1 | 0.375 | 0.5938 | REJECT |
| sales practices | ngram_phrase | 51 | 18 | 32 | 1 | 0.3529 | 0.6275 | REJECT |
| morbidity and | ngram_phrase | 28 | 14 | 13 | 1 | 0.5 | 0.4643 | REJECT |
| default swaps to | ngram_phrase | 13 | 11 | 2 | 0 | 0.8462 | 0.1538 | REJECT |
| policy benefits and | ngram_phrase | 16 | 13 | 3 | 0 | 0.8125 | 0.1875 | REJECT |
| yr0000 warrants | ngram_phrase | 94 | 28 | 60 | 6 | 0.2979 | 0.6383 | REJECT |
| value of warrants | ngram_phrase | 81 | 33 | 44 | 4 | 0.4074 | 0.5432 | REJECT |
| the underlying instrument | ngram_phrase | 33 | 18 | 13 | 2 | 0.5455 | 0.3939 | REJECT |
| annuity business | ngram_phrase | 14 | 13 | 1 | 0 | 0.9286 | 0.0714 | ADOPT |
| mortality morbidity | ngram_phrase | 15 | 12 | 3 | 0 | 0.8 | 0.2 | REJECT |
| whose securities | ngram_phrase | 68 | 23 | 42 | 3 | 0.3382 | 0.6176 | REJECT |
| stressed conditions | ngram_phrase | 15 | 11 | 4 | 0 | 0.7333 | 0.2667 | REJECT |
| securities loaned | ngram_phrase | 16 | 9 | 7 | 0 | 0.5625 | 0.4375 | REJECT |
| the related policies | ngram_phrase | 18 | 11 | 7 | 0 | 0.6111 | 0.3889 | REJECT |
| with further | ngram_phrase | 41 | 13 | 24 | 4 | 0.3171 | 0.5854 | REJECT |
| hedge fund and | ngram_phrase | 29 | 17 | 10 | 2 | 0.5862 | 0.3448 | REJECT |
| decrease in credit | ngram_phrase | 13 | 10 | 3 | 0 | 0.7692 | 0.2308 | REJECT |
| trials the | ngram_phrase | 103 | 26 | 68 | 9 | 0.2524 | 0.6602 | REJECT |
| such warrants | ngram_phrase | 51 | 15 | 33 | 3 | 0.2941 | 0.6471 | REJECT |
| warrants stock | ngram_phrase | 29 | 11 | 17 | 1 | 0.3793 | 0.5862 | REJECT |
| size to | ngram_phrase | 43 | 11 | 31 | 1 | 0.2558 | 0.7209 | REJECT |
| purchase an aggregate | ngram_phrase | 108 | 23 | 78 | 7 | 0.213 | 0.7222 | REJECT |
| a bbb | ngram_phrase | 16 | 12 | 4 | 0 | 0.75 | 0.25 | REJECT |
| new trading | ngram_phrase | 27 | 16 | 10 | 1 | 0.5926 | 0.3704 | REJECT |
| trading strategies | ngram_phrase | 38 | 17 | 20 | 1 | 0.4474 | 0.5263 | REJECT |
| strategies used | ngram_phrase | 30 | 16 | 13 | 1 | 0.5333 | 0.4333 | REJECT |
| annuities are | ngram_phrase | 20 | 11 | 8 | 1 | 0.55 | 0.4 | REJECT |
| or enforceability | ngram_phrase | 59 | 14 | 40 | 5 | 0.2373 | 0.678 | REJECT |
| equity indices | ngram_phrase | 18 | 10 | 5 | 3 | 0.5556 | 0.2778 | REJECT |
| annuity product | ngram_phrase | 13 | 11 | 2 | 0 | 0.8462 | 0.1538 | REJECT |
| level premium | ngram_phrase | 11 | 10 | 1 | 0 | 0.9091 | 0.0909 | ADOPT |
| credited interest | ngram_phrase | 17 | 12 | 5 | 0 | 0.7059 | 0.2941 | REJECT |
| provisions NEAR warrants | near_pair | 69 | 36 | 29 | 4 | 0.5217 | 0.4203 | REJECT |
| classified NEAR warrants | near_pair | 74 | 34 | 32 | 8 | 0.4595 | 0.4324 | REJECT |
| follows NEAR warrants | near_pair | 79 | 27 | 48 | 4 | 0.3418 | 0.6076 | REJECT |
| otc NEAR reporting | near_pair | 19 | 11 | 8 | 0 | 0.5789 | 0.4211 | REJECT |
| dividend NEAR warrants | near_pair | 65 | 26 | 33 | 6 | 0.4 | 0.5077 | REJECT |
| black-scholes NEAR warrants | near_pair | 99 | 31 | 58 | 10 | 0.3131 | 0.5859 | REJECT |
| accrued NEAR warrants | near_pair | 53 | 19 | 31 | 3 | 0.3585 | 0.5849 | REJECT |
| accounts NEAR warrants | near_pair | 45 | 19 | 21 | 5 | 0.4222 | 0.4667 | REJECT |
| reporting NEAR warrants | near_pair | 50 | 21 | 25 | 4 | 0.42 | 0.5 | REJECT |
| issued NEAR member | near_pair | 51 | 16 | 30 | 5 | 0.3137 | 0.5882 | REJECT |
| annuities NEAR business | near_pair | 16 | 13 | 3 | 0 | 0.8125 | 0.1875 | REJECT |
| morbidity NEAR mortality | near_pair | 45 | 20 | 22 | 3 | 0.4444 | 0.4889 | REJECT |
| is NEAR morbidity | near_pair | 34 | 13 | 18 | 3 | 0.3824 | 0.5294 | REJECT |
| holder NEAR warrants | near_pair | 66 | 27 | 35 | 4 | 0.4091 | 0.5303 | REJECT |
| research NEAR scientific | near_pair | 103 | 24 | 73 | 6 | 0.233 | 0.7087 | REJECT |
| investors NEAR warrants | near_pair | 90 | 35 | 48 | 7 | 0.3889 | 0.5333 | REJECT |
| inc NEAR responsibilities | near_pair | 32 | 16 | 14 | 2 | 0.5 | 0.4375 | REJECT |
| annuity NEAR products | near_pair | 30 | 16 | 14 | 0 | 0.5333 | 0.4667 | REJECT |
| morbidity NEAR of | near_pair | 33 | 16 | 16 | 1 | 0.4848 | 0.4848 | REJECT |
| embedded NEAR reported | near_pair | 16 | 12 | 4 | 0 | 0.75 | 0.25 | REJECT |
| and NEAR survival | near_pair | 64 | 17 | 42 | 5 | 0.2656 | 0.6562 | REJECT |
| are NEAR commercialize | near_pair | 126 | 29 | 89 | 8 | 0.2302 | 0.7063 | REJECT |
| contain NEAR warrants | near_pair | 40 | 17 | 21 | 2 | 0.425 | 0.525 | REJECT |
| own NEAR warrants | near_pair | 33 | 12 | 19 | 2 | 0.3636 | 0.5758 | REJECT |
| advisors NEAR trade | near_pair | 44 | 18 | 21 | 5 | 0.4091 | 0.4773 | REJECT |
