# Battery-gap adoption pricing — fx-pre2001 (lane 14, successor 2, 2026-12-05)

Cell: fx/pre2001 — 149 candidate entries priced (93 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1714; bodies held: 1638 ({'INACTIVE': 1248, 'ACTIVE_YE': 368, 'EXITED_YE': 22}); INACTIVE base rate on bodies: 0.7619.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 2 / HOLD-AS-STRATUM 0 / REJECT 147.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| foreign currency | phrase | 831 | 358 | 454 | 19 | 0.4308 | 0.5463 | REJECT |
| herein by reference | phrase | 1187 | 277 | 894 | 16 | 0.2334 | 0.7532 | REJECT |
| incorporated herein | phrase | 1229 | 284 | 929 | 16 | 0.2311 | 0.7559 | REJECT |
| report on form | phrase | 1450 | 341 | 1089 | 20 | 0.2352 | 0.751 | REJECT |
| option price | phrase | 515 | 133 | 376 | 6 | 0.2583 | 0.7301 | REJECT |
| net earnings | phrase | 495 | 133 | 354 | 8 | 0.2687 | 0.7152 | REJECT |
| exercised canceled outstanding | phrase | 8 | 4 | 4 | 0 | 0.5 | 0.5 | REJECT |
| under the plan | phrase | 900 | 247 | 642 | 11 | 0.2744 | 0.7133 | REJECT |
| ended june | phrase | 614 | 154 | 451 | 9 | 0.2508 | 0.7345 | REJECT |
| income per common | phrase | 344 | 98 | 242 | 4 | 0.2849 | 0.7035 | REJECT |
| income loss | phrase | 1014 | 242 | 757 | 15 | 0.2387 | 0.7465 | REJECT |
| income per | phrase | 703 | 167 | 525 | 11 | 0.2376 | 0.7468 | REJECT |
| corporation and subsidiaries | phrase | 409 | 105 | 298 | 6 | 0.2567 | 0.7286 | REJECT |
| dollars at | ngram_phrase | 287 | 133 | 147 | 7 | 0.4634 | 0.5122 | REJECT |
| the currency | ngram_phrase | 300 | 154 | 142 | 4 | 0.5133 | 0.4733 | REJECT |
| currency and | ngram_phrase | 269 | 151 | 111 | 7 | 0.5613 | 0.4126 | REJECT |
| of foreign subsidiaries | ngram_phrase | 232 | 135 | 93 | 4 | 0.5819 | 0.4009 | REJECT |
| the consolidation of | ngram_phrase | 249 | 90 | 154 | 5 | 0.3614 | 0.6185 | REJECT |
| and foreign currency | ngram_phrase | 241 | 160 | 73 | 8 | 0.6639 | 0.3029 | REJECT |
| earnings of foreign | ngram_phrase | 157 | 95 | 60 | 2 | 0.6051 | 0.3822 | REJECT |
| are translated at | ngram_phrase | 301 | 147 | 145 | 9 | 0.4884 | 0.4817 | REJECT |
| colombia | ngram_phrase | 120 | 78 | 41 | 1 | 0.65 | 0.3417 | REJECT |
| exchange gains | ngram_phrase | 167 | 111 | 51 | 5 | 0.6647 | 0.3054 | REJECT |
| foreign operations are | ngram_phrase | 95 | 51 | 43 | 1 | 0.5368 | 0.4526 | REJECT |
| euro | ngram_phrase | 153 | 104 | 45 | 4 | 0.6797 | 0.2941 | REJECT |
| czech | ngram_phrase | 81 | 56 | 24 | 1 | 0.6914 | 0.2963 | REJECT |
| the leading | ngram_phrase | 337 | 132 | 196 | 9 | 0.3917 | 0.5816 | REJECT |
| czech republic | ngram_phrase | 77 | 54 | 23 | 0 | 0.7013 | 0.2987 | REJECT |
| are not significant | ngram_phrase | 173 | 68 | 103 | 2 | 0.3931 | 0.5954 | REJECT |
| are conducted in | ngram_phrase | 142 | 56 | 83 | 3 | 0.3944 | 0.5845 | REJECT |
| currency contracts | ngram_phrase | 103 | 92 | 7 | 4 | 0.8932 | 0.068 | REJECT |
| currency the | ngram_phrase | 214 | 115 | 91 | 8 | 0.5374 | 0.4252 | REJECT |
| of market risk | ngram_phrase | 85 | 47 | 36 | 2 | 0.5529 | 0.4235 | REJECT |
| translation adjustments are | ngram_phrase | 156 | 75 | 75 | 6 | 0.4808 | 0.4808 | REJECT |
| the czech | ngram_phrase | 37 | 23 | 14 | 0 | 0.6216 | 0.3784 | REJECT |
| and thailand | ngram_phrase | 41 | 34 | 5 | 2 | 0.8293 | 0.122 | REJECT |
| certain commodities | ngram_phrase | 33 | 20 | 13 | 0 | 0.6061 | 0.3939 | REJECT |
| the czech republic | ngram_phrase | 36 | 22 | 14 | 0 | 0.6111 | 0.3889 | REJECT |
| translated at the | ngram_phrase | 183 | 86 | 92 | 5 | 0.4699 | 0.5027 | REJECT |
| than offset by | ngram_phrase | 167 | 73 | 88 | 6 | 0.4371 | 0.5269 | REJECT |
| in europe and | ngram_phrase | 235 | 134 | 97 | 4 | 0.5702 | 0.4128 | REJECT |
| in japan and | ngram_phrase | 109 | 60 | 44 | 5 | 0.5505 | 0.4037 | REJECT |
| cost of shares | ngram_phrase | 48 | 20 | 25 | 3 | 0.4167 | 0.5208 | REJECT |
| foreign currency and | ngram_phrase | 103 | 63 | 36 | 4 | 0.6117 | 0.3495 | REJECT |
| when deemed | ngram_phrase | 72 | 36 | 35 | 1 | 0.5 | 0.4861 | REJECT |
| and when deemed | ngram_phrase | 6 | 5 | 1 | 0 | 0.8333 | 0.1667 | REJECT |
| the euro | ngram_phrase | 117 | 83 | 32 | 2 | 0.7094 | 0.2735 | REJECT |
| currencies and | ngram_phrase | 167 | 121 | 43 | 3 | 0.7246 | 0.2575 | REJECT |
| or current | ngram_phrase | 139 | 42 | 96 | 1 | 0.3022 | 0.6906 | REJECT |
| yr0000 the notional | ngram_phrase | 74 | 52 | 22 | 0 | 0.7027 | 0.2973 | REJECT |
| pound amt0000 | ngram_phrase | 67 | 52 | 13 | 2 | 0.7761 | 0.194 | REJECT |
| credit exposure | ngram_phrase | 203 | 89 | 114 | 0 | 0.4384 | 0.5616 | REJECT |
| philippines | ngram_phrase | 146 | 95 | 48 | 3 | 0.6507 | 0.3288 | REJECT |
| currency NEAR recorded | near_pair | 107 | 72 | 31 | 4 | 0.6729 | 0.2897 | REJECT |
| currency NEAR used | near_pair | 173 | 125 | 44 | 4 | 0.7225 | 0.2543 | REJECT |
| foreign NEAR swaps | near_pair | 146 | 116 | 30 | 0 | 0.7945 | 0.2055 | REJECT |
| a NEAR overseas | near_pair | 125 | 70 | 50 | 5 | 0.56 | 0.4 | REJECT |
| remitted NEAR tax | near_pair | 60 | 46 | 12 | 2 | 0.7667 | 0.2 | REJECT |
| asia NEAR for | near_pair | 177 | 102 | 67 | 8 | 0.5763 | 0.3785 | REJECT |
| currency NEAR swaps | near_pair | 150 | 121 | 29 | 0 | 0.8067 | 0.1933 | REJECT |
| a NEAR india | near_pair | 92 | 60 | 30 | 2 | 0.6522 | 0.3261 | REJECT |
| currencies NEAR rate | near_pair | 157 | 112 | 40 | 5 | 0.7134 | 0.2548 | REJECT |
| expense NEAR translation | near_pair | 74 | 55 | 16 | 3 | 0.7432 | 0.2162 | REJECT |
| european NEAR on | near_pair | 178 | 103 | 70 | 5 | 0.5787 | 0.3933 | REJECT |
| asset NEAR currency | near_pair | 65 | 47 | 17 | 1 | 0.7231 | 0.2615 | REJECT |
| countries NEAR located | near_pair | 170 | 85 | 78 | 7 | 0.5 | 0.4588 | REJECT |
| compared NEAR foreign | near_pair | 91 | 48 | 38 | 5 | 0.5275 | 0.4176 | REJECT |
| foreign NEAR segments | near_pair | 69 | 46 | 23 | 0 | 0.6667 | 0.3333 | REJECT |
| currencies NEAR statements | near_pair | 42 | 27 | 14 | 1 | 0.6429 | 0.3333 | REJECT |
| amt0000 NEAR overseas | near_pair | 146 | 80 | 62 | 4 | 0.5479 | 0.4247 | REJECT |
| currency NEAR recognized | near_pair | 135 | 102 | 27 | 6 | 0.7556 | 0.2 | REJECT |
| forward NEAR through | near_pair | 120 | 73 | 45 | 2 | 0.6083 | 0.375 | REJECT |
| forward NEAR recognized | near_pair | 65 | 48 | 17 | 0 | 0.7385 | 0.2615 | REJECT |
| currency NEAR reduce | near_pair | 117 | 91 | 22 | 4 | 0.7778 | 0.188 | REJECT |
| currencies NEAR forward | near_pair | 110 | 99 | 9 | 2 | 0.9 | 0.0818 | ADOPT |
| benefits NEAR currency | near_pair | 74 | 56 | 16 | 2 | 0.7568 | 0.2162 | REJECT |
| charges NEAR representative | near_pair | 21 | 13 | 7 | 1 | 0.619 | 0.3333 | REJECT |
| commitments NEAR currency | near_pair | 133 | 107 | 20 | 6 | 0.8045 | 0.1504 | REJECT |
| foreign currency | phrase | 831 | 358 | 454 | 19 | 0.4308 | 0.5463 | REJECT |
| common stock | phrase | 1592 | 355 | 1216 | 21 | 0.223 | 0.7638 | REJECT |
| income per common | phrase | 344 | 98 | 242 | 4 | 0.2849 | 0.7035 | REJECT |
| income per | phrase | 703 | 167 | 525 | 11 | 0.2376 | 0.7468 | REJECT |
| non-qualified stock | phrase | 367 | 78 | 283 | 6 | 0.2125 | 0.7711 | REJECT |
| stock ownership | phrase | 552 | 145 | 401 | 6 | 0.2627 | 0.7264 | REJECT |
| the currency | ngram_phrase | 300 | 154 | 142 | 4 | 0.5133 | 0.4733 | REJECT |
| currency and | ngram_phrase | 269 | 151 | 111 | 7 | 0.5613 | 0.4126 | REJECT |
| of foreign subsidiaries | ngram_phrase | 232 | 135 | 93 | 4 | 0.5819 | 0.4009 | REJECT |
| dollars at | ngram_phrase | 287 | 133 | 147 | 7 | 0.4634 | 0.5122 | REJECT |
| and foreign currency | ngram_phrase | 241 | 160 | 73 | 8 | 0.6639 | 0.3029 | REJECT |
| the consolidation of | ngram_phrase | 249 | 90 | 154 | 5 | 0.3614 | 0.6185 | REJECT |
| earnings of foreign | ngram_phrase | 157 | 95 | 60 | 2 | 0.6051 | 0.3822 | REJECT |
| colombia | ngram_phrase | 120 | 78 | 41 | 1 | 0.65 | 0.3417 | REJECT |
| euro | ngram_phrase | 153 | 104 | 45 | 4 | 0.6797 | 0.2941 | REJECT |
| the leading | ngram_phrase | 337 | 132 | 196 | 9 | 0.3917 | 0.5816 | REJECT |
| exchange gains | ngram_phrase | 167 | 111 | 51 | 5 | 0.6647 | 0.3054 | REJECT |
| in europe and | ngram_phrase | 235 | 134 | 97 | 4 | 0.5702 | 0.4128 | REJECT |
| foreign operations are | ngram_phrase | 95 | 51 | 43 | 1 | 0.5368 | 0.4526 | REJECT |
| the euro | ngram_phrase | 117 | 83 | 32 | 2 | 0.7094 | 0.2735 | REJECT |
| of market risk | ngram_phrase | 85 | 47 | 36 | 2 | 0.5529 | 0.4235 | REJECT |
| czech | ngram_phrase | 81 | 56 | 24 | 1 | 0.6914 | 0.2963 | REJECT |
| czech republic | ngram_phrase | 77 | 54 | 23 | 0 | 0.7013 | 0.2987 | REJECT |
| and thailand | ngram_phrase | 41 | 34 | 5 | 2 | 0.8293 | 0.122 | REJECT |
| are not significant | ngram_phrase | 173 | 68 | 103 | 2 | 0.3931 | 0.5954 | REJECT |
| are conducted in | ngram_phrase | 142 | 56 | 83 | 3 | 0.3944 | 0.5845 | REJECT |
| currency contracts | ngram_phrase | 103 | 92 | 7 | 4 | 0.8932 | 0.068 | REJECT |
| foreign currency and | ngram_phrase | 103 | 63 | 36 | 4 | 0.6117 | 0.3495 | REJECT |
| currency the | ngram_phrase | 214 | 115 | 91 | 8 | 0.5374 | 0.4252 | REJECT |
| translation adjustments are | ngram_phrase | 156 | 75 | 75 | 6 | 0.4808 | 0.4808 | REJECT |
| philippines | ngram_phrase | 146 | 95 | 48 | 3 | 0.6507 | 0.3288 | REJECT |
| the czech | ngram_phrase | 37 | 23 | 14 | 0 | 0.6216 | 0.3784 | REJECT |
| in germany | ngram_phrase | 156 | 79 | 73 | 4 | 0.5064 | 0.4679 | REJECT |
| equity basis | ngram_phrase | 71 | 42 | 29 | 0 | 0.5915 | 0.4085 | REJECT |
| currency swaps | ngram_phrase | 88 | 74 | 14 | 0 | 0.8409 | 0.1591 | REJECT |
| certain commodities | ngram_phrase | 33 | 20 | 13 | 0 | 0.6061 | 0.3939 | REJECT |
| the czech republic | ngram_phrase | 36 | 22 | 14 | 0 | 0.6111 | 0.3889 | REJECT |
| than offset by | ngram_phrase | 167 | 73 | 88 | 6 | 0.4371 | 0.5269 | REJECT |
| rate swaps are | ngram_phrase | 71 | 41 | 29 | 1 | 0.5775 | 0.4085 | REJECT |
| foreign subsidiaries and | ngram_phrase | 93 | 58 | 33 | 2 | 0.6237 | 0.3548 | REJECT |
| in japan and | ngram_phrase | 109 | 60 | 44 | 5 | 0.5505 | 0.4037 | REJECT |
| cost of shares | ngram_phrase | 48 | 20 | 25 | 3 | 0.4167 | 0.5208 | REJECT |
| s dollars at | ngram_phrase | 168 | 90 | 72 | 6 | 0.5357 | 0.4286 | REJECT |
| credit risk associated | ngram_phrase | 73 | 36 | 37 | 0 | 0.4932 | 0.5068 | REJECT |
| when deemed | ngram_phrase | 72 | 36 | 35 | 1 | 0.5 | 0.4861 | REJECT |
| and when deemed | ngram_phrase | 6 | 5 | 1 | 0 | 0.8333 | 0.1667 | REJECT |
| currency NEAR used | near_pair | 173 | 125 | 44 | 4 | 0.7225 | 0.2543 | REJECT |
| foreign NEAR swaps | near_pair | 146 | 116 | 30 | 0 | 0.7945 | 0.2055 | REJECT |
| a NEAR overseas | near_pair | 125 | 70 | 50 | 5 | 0.56 | 0.4 | REJECT |
| currencies NEAR rate | near_pair | 157 | 112 | 40 | 5 | 0.7134 | 0.2548 | REJECT |
| currency NEAR swaps | near_pair | 150 | 121 | 29 | 0 | 0.8067 | 0.1933 | REJECT |
| remitted NEAR tax | near_pair | 60 | 46 | 12 | 2 | 0.7667 | 0.2 | REJECT |
| a NEAR india | near_pair | 92 | 60 | 30 | 2 | 0.6522 | 0.3261 | REJECT |
| currencies NEAR statements | near_pair | 42 | 27 | 14 | 1 | 0.6429 | 0.3333 | REJECT |
| amt0000 NEAR overseas | near_pair | 146 | 80 | 62 | 4 | 0.5479 | 0.4247 | REJECT |
| asset NEAR currency | near_pair | 65 | 47 | 17 | 1 | 0.7231 | 0.2615 | REJECT |
| foreign NEAR segments | near_pair | 69 | 46 | 23 | 0 | 0.6667 | 0.3333 | REJECT |
| countries NEAR located | near_pair | 170 | 85 | 78 | 7 | 0.5 | 0.4588 | REJECT |
| currency NEAR recognized | near_pair | 135 | 102 | 27 | 6 | 0.7556 | 0.2 | REJECT |
| currency NEAR reduce | near_pair | 117 | 91 | 22 | 4 | 0.7778 | 0.188 | REJECT |
| foreign NEAR loans | near_pair | 138 | 72 | 63 | 3 | 0.5217 | 0.4565 | REJECT |
| instruments NEAR notional | near_pair | 138 | 78 | 56 | 4 | 0.5652 | 0.4058 | REJECT |
| expense NEAR translation | near_pair | 74 | 55 | 16 | 3 | 0.7432 | 0.2162 | REJECT |
| compared NEAR foreign | near_pair | 91 | 48 | 38 | 5 | 0.5275 | 0.4176 | REJECT |
| commitments NEAR currency | near_pair | 133 | 107 | 20 | 6 | 0.8045 | 0.1504 | REJECT |
| currency NEAR effects | near_pair | 158 | 111 | 42 | 5 | 0.7025 | 0.2658 | REJECT |
| currency NEAR hedges | near_pair | 118 | 98 | 16 | 4 | 0.8305 | 0.1356 | REJECT |
| forward NEAR recognized | near_pair | 65 | 48 | 17 | 0 | 0.7385 | 0.2615 | REJECT |
| currencies NEAR forward | near_pair | 110 | 99 | 9 | 2 | 0.9 | 0.0818 | ADOPT |
| charges NEAR representative | near_pair | 21 | 13 | 7 | 1 | 0.619 | 0.3333 | REJECT |
| currency NEAR years | near_pair | 101 | 62 | 35 | 4 | 0.6139 | 0.3465 | REJECT |
