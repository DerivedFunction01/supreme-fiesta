# Battery-gap adoption pricing — ir-pre2001 (lane 14, successor 2, 2026-12-05)

Cell: ir/pre2001 — 98 candidate entries priced (98 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1714; bodies held: 1638 ({'INACTIVE': 1146, 'ACTIVE_YE': 462, 'EXITED_YE': 30}); INACTIVE base rate on bodies: 0.6996.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 5 / HOLD-AS-STRATUM 0 / REJECT 93.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| foreign currency | phrase | 831 | 323 | 492 | 16 | 0.3887 | 0.5921 | REJECT |
| rate swaps | phrase | 314 | 244 | 64 | 6 | 0.7771 | 0.2038 | REJECT |
| interest rate swaps | phrase | 312 | 244 | 62 | 6 | 0.7821 | 0.1987 | REJECT |
| foreign exchange | phrase | 541 | 231 | 297 | 13 | 0.427 | 0.549 | REJECT |
| interest rate | phrase | 1456 | 454 | 973 | 29 | 0.3118 | 0.6683 | REJECT |
| preferred stock | phrase | 1234 | 376 | 833 | 25 | 0.3047 | 0.675 | REJECT |
| plan incorporated | phrase | 349 | 123 | 218 | 8 | 0.3524 | 0.6246 | REJECT |
| non-employee directors | phrase | 479 | 181 | 287 | 11 | 0.3779 | 0.5992 | REJECT |
| stock option | phrase | 1333 | 393 | 914 | 26 | 0.2948 | 0.6857 | REJECT |
| filed as exhibit | phrase | 368 | 116 | 246 | 6 | 0.3152 | 0.6685 | REJECT |
| company's stock option | phrase | 331 | 71 | 252 | 8 | 0.2145 | 0.7613 | REJECT |
| herein by reference | phrase | 1187 | 361 | 804 | 22 | 0.3041 | 0.6773 | REJECT |
| incorporated herein | phrase | 1229 | 364 | 843 | 22 | 0.2962 | 0.6859 | REJECT |
| company's stock | phrase | 728 | 179 | 532 | 17 | 0.2459 | 0.7308 | REJECT |
| reference to exhibit | phrase | 539 | 165 | 363 | 11 | 0.3061 | 0.6735 | REJECT |
| fiscal year | phrase | 1635 | 460 | 1145 | 30 | 0.2813 | 0.7003 | REJECT |
| private securities litigation | phrase | 408 | 133 | 266 | 9 | 0.326 | 0.652 | REJECT |
| private securities | phrase | 413 | 133 | 271 | 9 | 0.322 | 0.6562 | REJECT |
| securities litigation reform | phrase | 412 | 135 | 268 | 9 | 0.3277 | 0.6505 | REJECT |
| litigation reform | phrase | 414 | 137 | 268 | 9 | 0.3309 | 0.6473 | REJECT |
| litigation reform act | phrase | 411 | 135 | 267 | 9 | 0.3285 | 0.6496 | REJECT |
| securities litigation | phrase | 434 | 141 | 284 | 9 | 0.3249 | 0.6544 | REJECT |
| reform act | phrase | 538 | 163 | 365 | 10 | 0.303 | 0.6784 | REJECT |
| million million | phrase | 5 | 3 | 2 | 0 | 0.6 | 0.4 | REJECT |
| future events | phrase | 374 | 124 | 244 | 6 | 0.3316 | 0.6524 | REJECT |
| regulatory assets | phrase | 147 | 59 | 85 | 3 | 0.4014 | 0.5782 | REJECT |
| health care | phrase | 749 | 292 | 442 | 15 | 0.3899 | 0.5901 | REJECT |
| fixed price | phrase | 199 | 65 | 132 | 2 | 0.3266 | 0.6633 | REJECT |
| future operating | phrase | 390 | 101 | 283 | 6 | 0.259 | 0.7256 | REJECT |
| exchange contracts | phrase | 307 | 156 | 146 | 5 | 0.5081 | 0.4756 | REJECT |
| executive officers | phrase | 1582 | 447 | 1105 | 30 | 0.2826 | 0.6985 | REJECT |
| vice president | phrase | 1504 | 437 | 1037 | 30 | 0.2906 | 0.6895 | REJECT |
| forward exchange | phrase | 183 | 92 | 88 | 3 | 0.5027 | 0.4809 | REJECT |
| the swap | ngram_phrase | 229 | 183 | 39 | 7 | 0.7991 | 0.1703 | REJECT |
| banks amt0000 | ngram_phrase | 333 | 125 | 203 | 5 | 0.3754 | 0.6096 | REJECT |
| banks amt0000 amt0000 | ngram_phrase | 265 | 97 | 163 | 5 | 0.366 | 0.6151 | REJECT |
| of the swap | ngram_phrase | 124 | 105 | 18 | 1 | 0.8468 | 0.1452 | REJECT |
| swaps amt0000 | ngram_phrase | 116 | 95 | 20 | 1 | 0.819 | 0.1724 | REJECT |
| the contractual | ngram_phrase | 337 | 124 | 207 | 6 | 0.368 | 0.6142 | REJECT |
| exposure to credit | ngram_phrase | 221 | 89 | 123 | 9 | 0.4027 | 0.5566 | REJECT |
| required at | ngram_phrase | 149 | 52 | 95 | 2 | 0.349 | 0.6376 | REJECT |
| of market risk | ngram_phrase | 85 | 42 | 41 | 2 | 0.4941 | 0.4824 | REJECT |
| currency swaps | ngram_phrase | 88 | 76 | 12 | 0 | 0.8636 | 0.1364 | REJECT |
| are not significant | ngram_phrase | 173 | 69 | 96 | 8 | 0.3988 | 0.5549 | REJECT |
| maturity of amt0000 | ngram_phrase | 123 | 54 | 65 | 4 | 0.439 | 0.5285 | REJECT |
| citibank | ngram_phrase | 141 | 76 | 64 | 1 | 0.539 | 0.4539 | REJECT |
| citibank n | ngram_phrase | 121 | 66 | 54 | 1 | 0.5455 | 0.4463 | REJECT |
| citibank n a | ngram_phrase | 121 | 66 | 54 | 1 | 0.5455 | 0.4463 | REJECT |
| foreign companies | ngram_phrase | 58 | 22 | 34 | 2 | 0.3793 | 0.5862 | REJECT |
| acquired is | ngram_phrase | 166 | 62 | 102 | 2 | 0.3735 | 0.6145 | REJECT |
| series is | ngram_phrase | 71 | 32 | 39 | 0 | 0.4507 | 0.5493 | REJECT |
| amounts used | ngram_phrase | 189 | 57 | 128 | 4 | 0.3016 | 0.6772 | REJECT |
| are entered | ngram_phrase | 122 | 69 | 51 | 2 | 0.5656 | 0.418 | REJECT |
| repurchase agreements | ngram_phrase | 230 | 86 | 139 | 5 | 0.3739 | 0.6043 | REJECT |
| credit loss | ngram_phrase | 237 | 119 | 111 | 7 | 0.5021 | 0.4684 | REJECT |
| of total assets | ngram_phrase | 177 | 68 | 106 | 3 | 0.3842 | 0.5989 | REJECT |
| compensation of executive | ngram_phrase | 118 | 44 | 70 | 4 | 0.3729 | 0.5932 | REJECT |
| rate swaps amt0000 | ngram_phrase | 66 | 62 | 4 | 0 | 0.9394 | 0.0606 | ADOPT |
| rate swaps are | ngram_phrase | 71 | 68 | 3 | 0 | 0.9577 | 0.0423 | ADOPT |
| the notional amounts | ngram_phrase | 116 | 88 | 25 | 3 | 0.7586 | 0.2155 | REJECT |
| are entered into | ngram_phrase | 112 | 64 | 46 | 2 | 0.5714 | 0.4107 | REJECT |
| amt0000 depreciation expense | ngram_phrase | 169 | 52 | 114 | 3 | 0.3077 | 0.6746 | REJECT |
| cost of shares | ngram_phrase | 48 | 21 | 25 | 2 | 0.4375 | 0.5208 | REJECT |
| amt0000 the notes | ngram_phrase | 152 | 52 | 94 | 6 | 0.3421 | 0.6184 | REJECT |
| at a weighted | ngram_phrase | 129 | 52 | 75 | 2 | 0.4031 | 0.5814 | REJECT |
| credit risk associated | ngram_phrase | 73 | 39 | 32 | 2 | 0.5342 | 0.4384 | REJECT |
| when deemed | ngram_phrase | 72 | 41 | 30 | 1 | 0.5694 | 0.4167 | REJECT |
| and when deemed | ngram_phrase | 6 | 6 | 0 | 0 | 1.0 | 0.0 | ADOPT |
| exposure of | ngram_phrase | 155 | 75 | 75 | 5 | 0.4839 | 0.4839 | REJECT |
| in africa | ngram_phrase | 31 | 20 | 11 | 0 | 0.6452 | 0.3548 | REJECT |
| geographic markets | ngram_phrase | 124 | 37 | 86 | 1 | 0.2984 | 0.6935 | REJECT |
| in germany | ngram_phrase | 156 | 63 | 91 | 2 | 0.4038 | 0.5833 | REJECT |
| the swaps | ngram_phrase | 105 | 96 | 9 | 0 | 0.9143 | 0.0857 | ADOPT |
| foreign NEAR swaps | near_pair | 146 | 118 | 28 | 0 | 0.8082 | 0.1918 | REJECT |
| currency NEAR swaps | near_pair | 150 | 117 | 33 | 0 | 0.78 | 0.22 | REJECT |
| swap NEAR swaps | near_pair | 93 | 80 | 11 | 2 | 0.8602 | 0.1183 | REJECT |
| counterparties NEAR or | near_pair | 174 | 117 | 54 | 3 | 0.6724 | 0.3103 | REJECT |
| agreements NEAR swaps | near_pair | 126 | 102 | 21 | 3 | 0.8095 | 0.1667 | REJECT |
| exchange NEAR swaps | near_pair | 134 | 109 | 24 | 1 | 0.8134 | 0.1791 | REJECT |
| currently NEAR notes | near_pair | 104 | 31 | 71 | 2 | 0.2981 | 0.6827 | REJECT |
| changes NEAR swaps | near_pair | 62 | 47 | 14 | 1 | 0.7581 | 0.2258 | REJECT |
| amt0000 NEAR manages | near_pair | 158 | 89 | 68 | 1 | 0.5633 | 0.4304 | REJECT |
| as NEAR counterparty | near_pair | 74 | 50 | 23 | 1 | 0.6757 | 0.3108 | REJECT |
| amounts NEAR swaps | near_pair | 111 | 99 | 11 | 1 | 0.8919 | 0.0991 | REJECT |
| cash NEAR swaps | near_pair | 71 | 64 | 7 | 0 | 0.9014 | 0.0986 | ADOPT |
| consolidated NEAR currencies | near_pair | 40 | 19 | 21 | 0 | 0.475 | 0.525 | REJECT |
| for NEAR movements | near_pair | 89 | 52 | 37 | 0 | 0.5843 | 0.4157 | REJECT |
| hedges NEAR net | near_pair | 56 | 40 | 15 | 1 | 0.7143 | 0.2679 | REJECT |
| hedging NEAR investment | near_pair | 29 | 17 | 11 | 1 | 0.5862 | 0.3793 | REJECT |
| companies NEAR depreciation | near_pair | 56 | 28 | 27 | 1 | 0.5 | 0.4821 | REJECT |
| hedges NEAR rate | near_pair | 79 | 62 | 15 | 2 | 0.7848 | 0.1899 | REJECT |
| currency NEAR new | near_pair | 99 | 58 | 39 | 2 | 0.5859 | 0.3939 | REJECT |
| board NEAR system | near_pair | 344 | 115 | 221 | 8 | 0.3343 | 0.6424 | REJECT |
| swaps NEAR u | near_pair | 42 | 34 | 8 | 0 | 0.8095 | 0.1905 | REJECT |
| recorded NEAR swaps | near_pair | 38 | 32 | 6 | 0 | 0.8421 | 0.1579 | REJECT |
| s NEAR swaps | near_pair | 48 | 39 | 9 | 0 | 0.8125 | 0.1875 | REJECT |
| highly NEAR subsidiaries | near_pair | 62 | 34 | 27 | 1 | 0.5484 | 0.4355 | REJECT |
| combined NEAR significant | near_pair | 96 | 39 | 57 | 0 | 0.4062 | 0.5938 | REJECT |
