# Battery-gap adoption pricing — eq-pre2001 (lane 14, successor 2, 2026-12-05)

Cell: eq/pre2001 — 97 candidate entries priced (97 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1714; bodies held: 1638 ({'INACTIVE': 1518, 'EXITED_YE': 12, 'ACTIVE_YE': 108}); INACTIVE base rate on bodies: 0.9267.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 0 / HOLD-AS-STRATUM 1 / REJECT 96.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| ended june | phrase | 614 | 37 | 574 | 3 | 0.0603 | 0.9349 | REJECT |
| filed as exhibit | phrase | 368 | 17 | 350 | 1 | 0.0462 | 0.9511 | REJECT |
| canceled outstanding | phrase | 12 | 0 | 12 | 0 | 0.0 | 1.0 | HOLD-AS-STRATUM |
| company's stock option | phrase | 331 | 20 | 311 | 0 | 0.0604 | 0.9396 | REJECT |
| herein by reference | phrase | 1187 | 79 | 1097 | 11 | 0.0666 | 0.9242 | REJECT |
| incorporated herein | phrase | 1229 | 81 | 1137 | 11 | 0.0659 | 0.9251 | REJECT |
| proxy statement | phrase | 1276 | 77 | 1189 | 10 | 0.0603 | 0.9318 | REJECT |
| company's stock | phrase | 728 | 47 | 676 | 5 | 0.0646 | 0.9286 | REJECT |
| federal income | phrase | 1298 | 84 | 1207 | 7 | 0.0647 | 0.9299 | REJECT |
| federal income tax | phrase | 1226 | 75 | 1144 | 7 | 0.0612 | 0.9331 | REJECT |
| federal income taxes | phrase | 514 | 37 | 476 | 1 | 0.072 | 0.9261 | REJECT |
| new york | phrase | 1247 | 97 | 1139 | 11 | 0.0778 | 0.9134 | REJECT |
| thousands of dollars | phrase | 229 | 8 | 218 | 3 | 0.0349 | 0.952 | REJECT |
| reference to exhibit | phrase | 539 | 46 | 487 | 6 | 0.0853 | 0.9035 | REJECT |
| non-employee directors | phrase | 479 | 37 | 438 | 4 | 0.0772 | 0.9144 | REJECT |
| stock option plans | phrase | 715 | 48 | 661 | 6 | 0.0671 | 0.9245 | REJECT |
| plan incorporated | phrase | 349 | 31 | 311 | 7 | 0.0888 | 0.8911 | REJECT |
| company recorded | phrase | 690 | 40 | 644 | 6 | 0.058 | 0.9333 | REJECT |
| preferred stock | phrase | 1234 | 85 | 1139 | 10 | 0.0689 | 0.923 | REJECT |
| purchase shares | phrase | 551 | 45 | 499 | 7 | 0.0817 | 0.9056 | REJECT |
| private securities litigation | phrase | 408 | 39 | 363 | 6 | 0.0956 | 0.8897 | REJECT |
| private securities | phrase | 413 | 41 | 366 | 6 | 0.0993 | 0.8862 | REJECT |
| litigation reform act | phrase | 411 | 40 | 365 | 6 | 0.0973 | 0.8881 | REJECT |
| litigation reform | phrase | 414 | 40 | 368 | 6 | 0.0966 | 0.8889 | REJECT |
| securities litigation reform | phrase | 412 | 40 | 366 | 6 | 0.0971 | 0.8883 | REJECT |
| reform act | phrase | 538 | 48 | 484 | 6 | 0.0892 | 0.8996 | REJECT |
| securities litigation | phrase | 434 | 44 | 384 | 6 | 0.1014 | 0.8848 | REJECT |
| million million | phrase | 5 | 1 | 4 | 0 | 0.2 | 0.8 | REJECT |
| future events | phrase | 374 | 31 | 341 | 2 | 0.0829 | 0.9118 | REJECT |
| fixed price | phrase | 199 | 14 | 184 | 1 | 0.0704 | 0.9246 | REJECT |
| future operating | phrase | 390 | 24 | 364 | 2 | 0.0615 | 0.9333 | REJECT |
| benefit obligation | phrase | 730 | 41 | 683 | 6 | 0.0562 | 0.9356 | REJECT |
| by national | ngram_phrase | 73 | 9 | 63 | 1 | 0.1233 | 0.863 | REJECT |
| underlying equity | ngram_phrase | 36 | 8 | 28 | 0 | 0.2222 | 0.7778 | REJECT |
| factors described | ngram_phrase | 98 | 11 | 86 | 1 | 0.1122 | 0.8776 | REJECT |
| which market | ngram_phrase | 30 | 5 | 25 | 0 | 0.1667 | 0.8333 | REJECT |
| credit and market | ngram_phrase | 42 | 12 | 30 | 0 | 0.2857 | 0.7143 | REJECT |
| fire insurance | ngram_phrase | 45 | 8 | 37 | 0 | 0.1778 | 0.8222 | REJECT |
| ratios for | ngram_phrase | 97 | 12 | 85 | 0 | 0.1237 | 0.8763 | REJECT |
| losses yr0000 | ngram_phrase | 41 | 7 | 32 | 2 | 0.1707 | 0.7805 | REJECT |
| such authorities | ngram_phrase | 19 | 2 | 17 | 0 | 0.1053 | 0.8947 | REJECT |
| fire insurance company | ngram_phrase | 19 | 7 | 12 | 0 | 0.3684 | 0.6316 | REJECT |
| at amortized cost | ngram_phrase | 239 | 22 | 216 | 1 | 0.0921 | 0.9038 | REJECT |
| maintain an adequate | ngram_phrase | 36 | 2 | 34 | 0 | 0.0556 | 0.9444 | REJECT |
| by such authorities | ngram_phrase | 7 | 2 | 5 | 0 | 0.2857 | 0.7143 | REJECT |
| funds securities | ngram_phrase | 31 | 5 | 26 | 0 | 0.1613 | 0.8387 | REJECT |
| a futures | ngram_phrase | 43 | 19 | 24 | 0 | 0.4419 | 0.5581 | REJECT |
| trading positions | ngram_phrase | 33 | 18 | 15 | 0 | 0.5455 | 0.4545 | REJECT |
| market liquidity | ngram_phrase | 26 | 8 | 18 | 0 | 0.3077 | 0.6923 | REJECT |
| rate equity | ngram_phrase | 6 | 5 | 1 | 0 | 0.8333 | 0.1667 | REJECT |
| forward rate | ngram_phrase | 71 | 20 | 50 | 1 | 0.2817 | 0.7042 | REJECT |
| this balance | ngram_phrase | 47 | 6 | 41 | 0 | 0.1277 | 0.8723 | REJECT |
| includes investments | ngram_phrase | 11 | 4 | 7 | 0 | 0.3636 | 0.6364 | REJECT |
| utilizes various | ngram_phrase | 25 | 4 | 20 | 1 | 0.16 | 0.8 | REJECT |
| reporting periods | ngram_phrase | 103 | 13 | 88 | 2 | 0.1262 | 0.8544 | REJECT |
| management continually | ngram_phrase | 33 | 6 | 26 | 1 | 0.1818 | 0.7879 | REJECT |
| and management of | ngram_phrase | 259 | 25 | 232 | 2 | 0.0965 | 0.8958 | REJECT |
| risk exposure of | ngram_phrase | 19 | 8 | 11 | 0 | 0.4211 | 0.5789 | REJECT |
| equity and commodity | ngram_phrase | 16 | 13 | 3 | 0 | 0.8125 | 0.1875 | REJECT |
| than amt0000 owned | ngram_phrase | 56 | 6 | 49 | 1 | 0.1071 | 0.875 | REJECT |
| is amt0000 with | ngram_phrase | 33 | 4 | 29 | 0 | 0.1212 | 0.8788 | REJECT |
| profile of | ngram_phrase | 67 | 19 | 48 | 0 | 0.2836 | 0.7164 | REJECT |
| profile of the | ngram_phrase | 37 | 13 | 24 | 0 | 0.3514 | 0.6486 | REJECT |
| total year | ngram_phrase | 75 | 10 | 65 | 0 | 0.1333 | 0.8667 | REJECT |
| portfolio is | ngram_phrase | 197 | 27 | 168 | 2 | 0.1371 | 0.8528 | REJECT |
| insurance regulatory | ngram_phrase | 58 | 6 | 51 | 1 | 0.1034 | 0.8793 | REJECT |
| exposure for | ngram_phrase | 86 | 19 | 66 | 1 | 0.2209 | 0.7674 | REJECT |
| data center | ngram_phrase | 33 | 7 | 26 | 0 | 0.2121 | 0.7879 | REJECT |
| support these | ngram_phrase | 49 | 11 | 37 | 1 | 0.2245 | 0.7551 | REJECT |
| banking services | ngram_phrase | 173 | 14 | 159 | 0 | 0.0809 | 0.9191 | REJECT |
| fair value value | ngram_phrase | 67 | 13 | 53 | 1 | 0.194 | 0.791 | REJECT |
| revenue growth in | ngram_phrase | 57 | 6 | 48 | 3 | 0.1053 | 0.8421 | REJECT |
| appreciation NEAR investments | near_pair | 72 | 26 | 45 | 1 | 0.3611 | 0.625 | REJECT |
| american NEAR national | near_pair | 143 | 19 | 123 | 1 | 0.1329 | 0.8601 | REJECT |
| operating NEAR underwriting | near_pair | 28 | 6 | 22 | 0 | 0.2143 | 0.7857 | REJECT |
| over NEAR represented | near_pair | 106 | 10 | 96 | 0 | 0.0943 | 0.9057 | REJECT |
| capital NEAR inherent | near_pair | 27 | 4 | 22 | 1 | 0.1481 | 0.8148 | REJECT |
| credit NEAR master | near_pair | 54 | 15 | 39 | 0 | 0.2778 | 0.7222 | REJECT |
| portfolio NEAR table | near_pair | 141 | 15 | 126 | 0 | 0.1064 | 0.8936 | REJECT |
| financial NEAR traditional | near_pair | 48 | 11 | 37 | 0 | 0.2292 | 0.7708 | REJECT |
| element NEAR to | near_pair | 191 | 21 | 167 | 3 | 0.1099 | 0.8743 | REJECT |
| exposure NEAR factors | near_pair | 48 | 11 | 36 | 1 | 0.2292 | 0.75 | REJECT |
| as NEAR profile | near_pair | 44 | 9 | 35 | 0 | 0.2045 | 0.7955 | REJECT |
| floating NEAR payment | near_pair | 32 | 5 | 27 | 0 | 0.1562 | 0.8438 | REJECT |
| aggregated NEAR net | near_pair | 60 | 12 | 48 | 0 | 0.2 | 0.8 | REJECT |
| certain NEAR derived | near_pair | 46 | 5 | 39 | 2 | 0.1087 | 0.8478 | REJECT |
| adjustments NEAR determine | near_pair | 39 | 4 | 34 | 1 | 0.1026 | 0.8718 | REJECT |
| american NEAR we | near_pair | 74 | 14 | 60 | 0 | 0.1892 | 0.8108 | REJECT |
| maturities NEAR range | near_pair | 55 | 8 | 47 | 0 | 0.1455 | 0.8545 | REJECT |
| funds NEAR range | near_pair | 38 | 10 | 28 | 0 | 0.2632 | 0.7368 | REJECT |
| relevant NEAR risk | near_pair | 38 | 7 | 31 | 0 | 0.1842 | 0.8158 | REJECT |
| present NEAR tables | near_pair | 99 | 11 | 87 | 1 | 0.1111 | 0.8788 | REJECT |
| markets NEAR underwriting | near_pair | 25 | 12 | 13 | 0 | 0.48 | 0.52 | REJECT |
| portfolio NEAR quality | near_pair | 132 | 14 | 116 | 2 | 0.1061 | 0.8788 | REJECT |
| investing NEAR loans | near_pair | 112 | 12 | 99 | 1 | 0.1071 | 0.8839 | REJECT |
| net NEAR personal | near_pair | 47 | 7 | 39 | 1 | 0.1489 | 0.8298 | REJECT |
| marketable NEAR stocks | near_pair | 20 | 4 | 16 | 0 | 0.2 | 0.8 | REJECT |
