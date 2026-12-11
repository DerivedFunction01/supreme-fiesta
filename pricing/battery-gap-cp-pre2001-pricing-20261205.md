# Battery-gap adoption pricing — cp-pre2001 (lane 14, successor 2, 2026-12-05)

Cell: cp/pre2001 — 162 candidate entries priced (125 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1714; bodies held: 1638 ({'INACTIVE': 1328, 'ACTIVE_YE': 295, 'EXITED_YE': 15}); INACTIVE base rate on bodies: 0.8107.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 0 / HOLD-AS-STRATUM 0 / REJECT 162.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| foreign currency | phrase | 831 | 195 | 629 | 7 | 0.2347 | 0.7569 | REJECT |
| rate swaps | phrase | 314 | 105 | 206 | 3 | 0.3344 | 0.6561 | REJECT |
| interest rate swaps | phrase | 312 | 104 | 205 | 3 | 0.3333 | 0.6571 | REJECT |
| regulatory assets | phrase | 147 | 75 | 72 | 0 | 0.5102 | 0.4898 | REJECT |
| new york | phrase | 1247 | 270 | 967 | 10 | 0.2165 | 0.7755 | REJECT |
| investment tax | phrase | 237 | 89 | 146 | 2 | 0.3755 | 0.616 | REJECT |
| vice president | phrase | 1504 | 281 | 1211 | 12 | 0.1868 | 0.8052 | REJECT |
| income per common | phrase | 344 | 60 | 280 | 4 | 0.1744 | 0.814 | REJECT |
| income per | phrase | 703 | 98 | 599 | 6 | 0.1394 | 0.8521 | REJECT |
| filed as exhibit | phrase | 368 | 91 | 270 | 7 | 0.2473 | 0.7337 | REJECT |
| ended june | phrase | 614 | 141 | 466 | 7 | 0.2296 | 0.759 | REJECT |
| dollars in thousands | phrase | 492 | 71 | 417 | 4 | 0.1443 | 0.8476 | REJECT |
| currency exchange | phrase | 524 | 132 | 388 | 4 | 0.2519 | 0.7405 | REJECT |
| foreign currency | phrase | 831 | 195 | 629 | 7 | 0.2347 | 0.7569 | REJECT |
| forward contracts | phrase | 294 | 123 | 169 | 2 | 0.4184 | 0.5748 | REJECT |
| reference to exhibit | phrase | 539 | 117 | 416 | 6 | 0.2171 | 0.7718 | REJECT |
| herein by reference | phrase | 1187 | 221 | 955 | 11 | 0.1862 | 0.8045 | REJECT |
| incorporated herein | phrase | 1229 | 228 | 990 | 11 | 0.1855 | 0.8055 | REJECT |
| raw materials | phrase | 657 | 125 | 524 | 8 | 0.1903 | 0.7976 | REJECT |
| fiscal year ended | phrase | 1597 | 281 | 1301 | 15 | 0.176 | 0.8147 | REJECT |
| plan incorporated | phrase | 349 | 83 | 262 | 4 | 0.2378 | 0.7507 | REJECT |
| fiscal year | phrase | 1635 | 295 | 1325 | 15 | 0.1804 | 0.8104 | REJECT |
| comprehensive income | phrase | 661 | 172 | 482 | 7 | 0.2602 | 0.7292 | REJECT |
| plan incorporated | phrase | 349 | 83 | 262 | 4 | 0.2378 | 0.7507 | REJECT |
| incorporated by reference | phrase | 1596 | 289 | 1292 | 15 | 0.1811 | 0.8095 | REJECT |
| income net | phrase | 723 | 151 | 563 | 9 | 0.2089 | 0.7787 | REJECT |
| are those | ngram_phrase | 353 | 82 | 266 | 5 | 0.2323 | 0.7535 | REJECT |
| retirement plan as | ngram_phrase | 132 | 59 | 71 | 2 | 0.447 | 0.5379 | REJECT |
| of consolidated net | ngram_phrase | 170 | 35 | 135 | 0 | 0.2059 | 0.7941 | REJECT |
| the net deferred | ngram_phrase | 331 | 58 | 272 | 1 | 0.1752 | 0.8218 | REJECT |
| capacity for | ngram_phrase | 330 | 98 | 230 | 2 | 0.297 | 0.697 | REJECT |
| act amt0000 | ngram_phrase | 440 | 77 | 360 | 3 | 0.175 | 0.8182 | REJECT |
| to exercise the | ngram_phrase | 296 | 62 | 233 | 1 | 0.2095 | 0.7872 | REJECT |
| and excluding | ngram_phrase | 149 | 40 | 107 | 2 | 0.2685 | 0.7181 | REJECT |
| common amt0000 | ngram_phrase | 182 | 55 | 125 | 2 | 0.3022 | 0.6868 | REJECT |
| for services rendered | ngram_phrase | 302 | 55 | 244 | 3 | 0.1821 | 0.8079 | REJECT |
| incorporation i | ngram_phrase | 189 | 53 | 134 | 2 | 0.2804 | 0.709 | REJECT |
| of incorporation i | ngram_phrase | 187 | 53 | 132 | 2 | 0.2834 | 0.7059 | REJECT |
| incorporation i r | ngram_phrase | 177 | 50 | 125 | 2 | 0.2825 | 0.7062 | REJECT |
| assumptions were used | ngram_phrase | 278 | 56 | 216 | 6 | 0.2014 | 0.777 | REJECT |
| yr0000 file no | ngram_phrase | 246 | 76 | 167 | 3 | 0.3089 | 0.6789 | REJECT |
| debenture | ngram_phrase | 245 | 61 | 180 | 4 | 0.249 | 0.7347 | REJECT |
| regulatory or | ngram_phrase | 153 | 38 | 114 | 1 | 0.2484 | 0.7451 | REJECT |
| trustee of | ngram_phrase | 333 | 79 | 252 | 2 | 0.2372 | 0.7568 | REJECT |
| and derivative | ngram_phrase | 103 | 46 | 57 | 0 | 0.4466 | 0.5534 | REJECT |
| results or | ngram_phrase | 241 | 54 | 186 | 1 | 0.2241 | 0.7718 | REJECT |
| of excess | ngram_phrase | 306 | 70 | 231 | 5 | 0.2288 | 0.7549 | REJECT |
| limited in | ngram_phrase | 289 | 72 | 215 | 2 | 0.2491 | 0.7439 | REJECT |
| origination | ngram_phrase | 254 | 36 | 217 | 1 | 0.1417 | 0.8543 | REJECT |
| holders in | ngram_phrase | 153 | 31 | 122 | 0 | 0.2026 | 0.7974 | REJECT |
| flows to | ngram_phrase | 137 | 29 | 105 | 3 | 0.2117 | 0.7664 | REJECT |
| risk at | ngram_phrase | 112 | 26 | 85 | 1 | 0.2321 | 0.7589 | REJECT |
| company's products are | ngram_phrase | 284 | 41 | 240 | 3 | 0.1444 | 0.8451 | REJECT |
| cash flows to | ngram_phrase | 132 | 27 | 102 | 3 | 0.2045 | 0.7727 | REJECT |
| series c amt0000 | ngram_phrase | 77 | 33 | 42 | 2 | 0.4286 | 0.5455 | REJECT |
| risk at december | ngram_phrase | 71 | 18 | 52 | 1 | 0.2535 | 0.7324 | REJECT |
| are conducted in | ngram_phrase | 142 | 43 | 96 | 3 | 0.3028 | 0.6761 | REJECT |
| interest expense to | ngram_phrase | 54 | 12 | 42 | 0 | 0.2222 | 0.7778 | REJECT |
| understandings between | ngram_phrase | 149 | 43 | 104 | 2 | 0.2886 | 0.698 | REJECT |
| conversions | ngram_phrase | 288 | 70 | 214 | 4 | 0.2431 | 0.7431 | REJECT |
| correlation | ngram_phrase | 150 | 88 | 58 | 4 | 0.5867 | 0.3867 | REJECT |
| agreements were | ngram_phrase | 234 | 59 | 173 | 2 | 0.2521 | 0.7393 | REJECT |
| plan an | ngram_phrase | 185 | 52 | 131 | 2 | 0.2811 | 0.7081 | REJECT |
| in trading | ngram_phrase | 108 | 44 | 61 | 3 | 0.4074 | 0.5648 | REJECT |
| of the commission | ngram_phrase | 142 | 31 | 111 | 0 | 0.2183 | 0.7817 | REJECT |
| employee with | ngram_phrase | 122 | 29 | 92 | 1 | 0.2377 | 0.7541 | REJECT |
| commodity NEAR fair | near_pair | 124 | 107 | 16 | 1 | 0.8629 | 0.129 | REJECT |
| commodity NEAR forward | near_pair | 125 | 89 | 34 | 2 | 0.712 | 0.272 | REJECT |
| commodity NEAR recognized | near_pair | 46 | 38 | 7 | 1 | 0.8261 | 0.1522 | REJECT |
| certain NEAR commodity | near_pair | 110 | 78 | 31 | 1 | 0.7091 | 0.2818 | REJECT |
| commodity NEAR through | near_pair | 115 | 80 | 32 | 3 | 0.6957 | 0.2783 | REJECT |
| equity NEAR principally | near_pair | 144 | 40 | 103 | 1 | 0.2778 | 0.7153 | REJECT |
| derivative NEAR enters | near_pair | 90 | 47 | 43 | 0 | 0.5222 | 0.4778 | REJECT |
| commodity NEAR underlying | near_pair | 86 | 74 | 11 | 1 | 0.8605 | 0.1279 | REJECT |
| assets NEAR specific | near_pair | 212 | 39 | 173 | 0 | 0.184 | 0.816 | REJECT |
| unit NEAR volume | near_pair | 152 | 50 | 102 | 0 | 0.3289 | 0.6711 | REJECT |
| commodities NEAR with | near_pair | 105 | 74 | 30 | 1 | 0.7048 | 0.2857 | REJECT |
| commodity NEAR used | near_pair | 87 | 66 | 19 | 2 | 0.7586 | 0.2184 | REJECT |
| futures NEAR these | near_pair | 102 | 79 | 20 | 3 | 0.7745 | 0.1961 | REJECT |
| commodity NEAR does | near_pair | 71 | 39 | 29 | 3 | 0.5493 | 0.4085 | REJECT |
| commodity NEAR option | near_pair | 85 | 53 | 28 | 4 | 0.6235 | 0.3294 | REJECT |
| east NEAR other | near_pair | 120 | 44 | 76 | 0 | 0.3667 | 0.6333 | REJECT |
| activities NEAR commodity | near_pair | 65 | 52 | 13 | 0 | 0.8 | 0.2 | REJECT |
| commodity NEAR primarily | near_pair | 83 | 52 | 30 | 1 | 0.6265 | 0.3614 | REJECT |
| losses NEAR price | near_pair | 137 | 78 | 57 | 2 | 0.5693 | 0.4161 | REJECT |
| capital NEAR minority | near_pair | 111 | 35 | 75 | 1 | 0.3153 | 0.6757 | REJECT |
| commodity NEAR reduce | near_pair | 66 | 50 | 15 | 1 | 0.7576 | 0.2273 | REJECT |
| associated NEAR derivative | near_pair | 75 | 52 | 23 | 0 | 0.6933 | 0.3067 | REJECT |
| agreements NEAR commodity | near_pair | 91 | 68 | 20 | 3 | 0.7473 | 0.2198 | REJECT |
| be NEAR commodity | near_pair | 136 | 88 | 43 | 5 | 0.6471 | 0.3162 | REJECT |
| commodities NEAR these | near_pair | 70 | 53 | 17 | 0 | 0.7571 | 0.2429 | REJECT |
| net earnings | phrase | 495 | 96 | 393 | 6 | 0.1939 | 0.7939 | REJECT |
| foreign currency | phrase | 831 | 195 | 629 | 7 | 0.2347 | 0.7569 | REJECT |
| company's stock option | phrase | 331 | 43 | 286 | 2 | 0.1299 | 0.864 | REJECT |
| company's annual | phrase | 604 | 116 | 482 | 6 | 0.1921 | 0.798 | REJECT |
| currency exchange | phrase | 524 | 132 | 388 | 4 | 0.2519 | 0.7405 | REJECT |
| forward contracts | phrase | 294 | 123 | 169 | 2 | 0.4184 | 0.5748 | REJECT |
| retirement plan as | ngram_phrase | 132 | 59 | 71 | 2 | 0.447 | 0.5379 | REJECT |
| of consolidated net | ngram_phrase | 170 | 35 | 135 | 0 | 0.2059 | 0.7941 | REJECT |
| to exercise the | ngram_phrase | 296 | 62 | 233 | 1 | 0.2095 | 0.7872 | REJECT |
| common amt0000 | ngram_phrase | 182 | 55 | 125 | 2 | 0.3022 | 0.6868 | REJECT |
| of excess | ngram_phrase | 306 | 70 | 231 | 5 | 0.2288 | 0.7549 | REJECT |
| assumptions were used | ngram_phrase | 278 | 56 | 216 | 6 | 0.2014 | 0.777 | REJECT |
| regulatory or | ngram_phrase | 153 | 38 | 114 | 1 | 0.2484 | 0.7451 | REJECT |
| series c amt0000 | ngram_phrase | 77 | 33 | 42 | 2 | 0.4286 | 0.5455 | REJECT |
| stock options are | ngram_phrase | 235 | 51 | 182 | 2 | 0.217 | 0.7745 | REJECT |
| are conducted in | ngram_phrase | 142 | 43 | 96 | 3 | 0.3028 | 0.6761 | REJECT |
| interest expense to | ngram_phrase | 54 | 12 | 42 | 0 | 0.2222 | 0.7778 | REJECT |
| understandings between | ngram_phrase | 149 | 43 | 104 | 2 | 0.2886 | 0.698 | REJECT |
| agreements were | ngram_phrase | 234 | 59 | 173 | 2 | 0.2521 | 0.7393 | REJECT |
| plan an | ngram_phrase | 185 | 52 | 131 | 2 | 0.2811 | 0.7081 | REJECT |
| in trading | ngram_phrase | 108 | 44 | 61 | 3 | 0.4074 | 0.5648 | REJECT |
| employee with | ngram_phrase | 122 | 29 | 92 | 1 | 0.2377 | 0.7541 | REJECT |
| common amt0000 amt0000 | ngram_phrase | 120 | 38 | 82 | 0 | 0.3167 | 0.6833 | REJECT |
| equities | ngram_phrase | 161 | 48 | 111 | 2 | 0.2981 | 0.6894 | REJECT |
| contracts at december | ngram_phrase | 122 | 64 | 56 | 2 | 0.5246 | 0.459 | REJECT |
| subsidiary company | ngram_phrase | 105 | 36 | 69 | 0 | 0.3429 | 0.6571 | REJECT |
| certain commodities | ngram_phrase | 33 | 26 | 7 | 0 | 0.7879 | 0.2121 | REJECT |
| until the first | ngram_phrase | 126 | 41 | 84 | 1 | 0.3254 | 0.6667 | REJECT |
| amounts in millions | ngram_phrase | 60 | 20 | 40 | 0 | 0.3333 | 0.6667 | REJECT |
| within five years | ngram_phrase | 104 | 23 | 80 | 1 | 0.2212 | 0.7692 | REJECT |
| within two years | ngram_phrase | 120 | 35 | 85 | 0 | 0.2917 | 0.7083 | REJECT |
| person entitled to | ngram_phrase | 175 | 52 | 122 | 1 | 0.2971 | 0.6971 | REJECT |
| may revoke | ngram_phrase | 101 | 31 | 68 | 2 | 0.3069 | 0.6733 | REJECT |
| swaps and options | ngram_phrase | 50 | 38 | 11 | 1 | 0.76 | 0.22 | REJECT |
| provide a basis | ngram_phrase | 78 | 23 | 54 | 1 | 0.2949 | 0.6923 | REJECT |
| yr0000 yr0000 shares | ngram_phrase | 114 | 50 | 64 | 0 | 0.4386 | 0.5614 | REJECT |
| underlying commodity | ngram_phrase | 63 | 53 | 10 | 0 | 0.8413 | 0.1587 | REJECT |
| yr0000 seven | ngram_phrase | 30 | 9 | 21 | 0 | 0.3 | 0.7 | REJECT |
| held with | ngram_phrase | 92 | 19 | 70 | 3 | 0.2065 | 0.7609 | REJECT |
| and trading | ngram_phrase | 174 | 82 | 91 | 1 | 0.4713 | 0.523 | REJECT |
| off less | ngram_phrase | 33 | 15 | 18 | 0 | 0.4545 | 0.5455 | REJECT |
| plans provide | ngram_phrase | 191 | 69 | 117 | 5 | 0.3613 | 0.6126 | REJECT |
| currency interest | ngram_phrase | 38 | 24 | 14 | 0 | 0.6316 | 0.3684 | REJECT |
| commodity swaps | ngram_phrase | 41 | 34 | 6 | 1 | 0.8293 | 0.1463 | REJECT |
| payment was | ngram_phrase | 138 | 34 | 101 | 3 | 0.2464 | 0.7319 | REJECT |
| applicable federal state | ngram_phrase | 175 | 35 | 138 | 2 | 0.2 | 0.7886 | REJECT |
| commodity NEAR fair | near_pair | 124 | 107 | 16 | 1 | 0.8629 | 0.129 | REJECT |
| commodity NEAR forward | near_pair | 125 | 89 | 34 | 2 | 0.712 | 0.272 | REJECT |
| certain NEAR commodity | near_pair | 110 | 78 | 31 | 1 | 0.7091 | 0.2818 | REJECT |
| commodity NEAR recognized | near_pair | 46 | 38 | 7 | 1 | 0.8261 | 0.1522 | REJECT |
| commodity NEAR underlying | near_pair | 86 | 74 | 11 | 1 | 0.8605 | 0.1279 | REJECT |
| commodity NEAR used | near_pair | 87 | 66 | 19 | 2 | 0.7586 | 0.2184 | REJECT |
| futures NEAR these | near_pair | 102 | 79 | 20 | 3 | 0.7745 | 0.1961 | REJECT |
| commodity NEAR does | near_pair | 71 | 39 | 29 | 3 | 0.5493 | 0.4085 | REJECT |
| commodities NEAR with | near_pair | 105 | 74 | 30 | 1 | 0.7048 | 0.2857 | REJECT |
| unit NEAR volume | near_pair | 152 | 50 | 102 | 0 | 0.3289 | 0.6711 | REJECT |
| activities NEAR commodity | near_pair | 65 | 52 | 13 | 0 | 0.8 | 0.2 | REJECT |
| commodity NEAR primarily | near_pair | 83 | 52 | 30 | 1 | 0.6265 | 0.3614 | REJECT |
| east NEAR other | near_pair | 120 | 44 | 76 | 0 | 0.3667 | 0.6333 | REJECT |
| commodity NEAR option | near_pair | 85 | 53 | 28 | 4 | 0.6235 | 0.3294 | REJECT |
| commodity NEAR reduce | near_pair | 66 | 50 | 15 | 1 | 0.7576 | 0.2273 | REJECT |
| agreements NEAR commodity | near_pair | 91 | 68 | 20 | 3 | 0.7473 | 0.2198 | REJECT |
| commodities NEAR these | near_pair | 70 | 53 | 17 | 0 | 0.7571 | 0.2429 | REJECT |
| her NEAR officer | near_pair | 121 | 31 | 89 | 1 | 0.2562 | 0.7355 | REJECT |
| day NEAR his | near_pair | 176 | 58 | 117 | 1 | 0.3295 | 0.6648 | REJECT |
| cost NEAR maximum | near_pair | 62 | 17 | 44 | 1 | 0.2742 | 0.7097 | REJECT |
| order NEAR transactions | near_pair | 129 | 38 | 91 | 0 | 0.2946 | 0.7054 | REJECT |
| chairman NEAR office | near_pair | 204 | 45 | 158 | 1 | 0.2206 | 0.7745 | REJECT |
| also NEAR south | near_pair | 130 | 45 | 82 | 3 | 0.3462 | 0.6308 | REJECT |
| intercompany NEAR material | near_pair | 199 | 42 | 155 | 2 | 0.2111 | 0.7789 | REJECT |
| amount NEAR uses | near_pair | 97 | 23 | 74 | 0 | 0.2371 | 0.7629 | REJECT |
