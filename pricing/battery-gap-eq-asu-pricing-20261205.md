# Battery-gap adoption pricing — eq-asu (lane 14, successor 2, 2026-12-05)

Cell: eq/asu — 70 candidate entries priced (70 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1368; bodies held: 1305 ({'INACTIVE': 1089, 'ACTIVE_YE': 181, 'EXITED_YE': 35}); INACTIVE base rate on bodies: 0.8345.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 1 / HOLD-AS-STRATUM 0 / REJECT 69.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| fair value | phrase | 1296 | 181 | 1080 | 35 | 0.1397 | 0.8333 | REJECT |
| revolving credit | phrase | 660 | 66 | 577 | 17 | 0.1 | 0.8742 | REJECT |
| preferred stock | phrase | 1016 | 150 | 835 | 31 | 0.1476 | 0.8219 | REJECT |
| s common stock | phrase | 999 | 138 | 830 | 31 | 0.1381 | 0.8308 | REJECT |
| real estate | phrase | 905 | 115 | 767 | 23 | 0.1271 | 0.8475 | REJECT |
| item amt0000 f | ngram_phrase | 76 | 29 | 47 | 0 | 0.3816 | 0.6184 | REJECT |
| of warrant liabilities | ngram_phrase | 52 | 38 | 10 | 4 | 0.7308 | 0.1923 | REJECT |
| warrant liabilities amt0000 | ngram_phrase | 46 | 38 | 6 | 2 | 0.8261 | 0.1304 | REJECT |
| new products can | ngram_phrase | 51 | 14 | 32 | 5 | 0.2745 | 0.6275 | REJECT |
| like for | ngram_phrase | 38 | 21 | 16 | 1 | 0.5526 | 0.4211 | REJECT |
| the like for | ngram_phrase | 37 | 21 | 15 | 1 | 0.5676 | 0.4054 | REJECT |
| like for any | ngram_phrase | 37 | 21 | 15 | 1 | 0.5676 | 0.4054 | REJECT |
| warrant liabilities the | ngram_phrase | 28 | 25 | 2 | 1 | 0.8929 | 0.0714 | REJECT |
| amt0000 warrant liability | ngram_phrase | 45 | 36 | 5 | 4 | 0.8 | 0.1111 | REJECT |
| amt0000 exercise price | ngram_phrase | 66 | 30 | 33 | 3 | 0.4545 | 0.5 | REJECT |
| strategic partnership with | ngram_phrase | 34 | 16 | 16 | 2 | 0.4706 | 0.4706 | REJECT |
| amt0000 warrant liabilities | ngram_phrase | 36 | 27 | 6 | 3 | 0.75 | 0.1667 | REJECT |
| warrant liabilities of | ngram_phrase | 25 | 22 | 2 | 1 | 0.88 | 0.08 | REJECT |
| recall the | ngram_phrase | 47 | 14 | 26 | 7 | 0.2979 | 0.5532 | REJECT |
| biologics and medical | ngram_phrase | 69 | 16 | 48 | 5 | 0.2319 | 0.6957 | REJECT |
| reverse recapitalization | ngram_phrase | 37 | 22 | 12 | 3 | 0.5946 | 0.3243 | REJECT |
| authorities outside | ngram_phrase | 53 | 15 | 35 | 3 | 0.283 | 0.6604 | REJECT |
| through confidentiality | ngram_phrase | 27 | 11 | 15 | 1 | 0.4074 | 0.5556 | REJECT |
| the fda we | ngram_phrase | 77 | 24 | 46 | 7 | 0.3117 | 0.5974 | REJECT |
| and telecommunication and | ngram_phrase | 37 | 13 | 22 | 2 | 0.3514 | 0.5946 | REJECT |
| stock warrants in | ngram_phrase | 32 | 14 | 15 | 3 | 0.4375 | 0.4688 | REJECT |
| a reverse recapitalization | ngram_phrase | 35 | 22 | 10 | 3 | 0.6286 | 0.2857 | REJECT |
| warrants was amt0000 | ngram_phrase | 37 | 21 | 12 | 4 | 0.5676 | 0.3243 | REJECT |
| the warrant liabilities | ngram_phrase | 37 | 29 | 7 | 1 | 0.7838 | 0.1892 | REJECT |
| reporting which could | ngram_phrase | 30 | 13 | 16 | 1 | 0.4333 | 0.5333 | REJECT |
| to re-measurement | ngram_phrase | 31 | 23 | 6 | 2 | 0.7419 | 0.1935 | REJECT |
| subject to re-measurement | ngram_phrase | 27 | 21 | 4 | 2 | 0.7778 | 0.1481 | REJECT |
| to re-measurement at | ngram_phrase | 27 | 21 | 4 | 2 | 0.7778 | 0.1481 | REJECT |
| exercise price at | ngram_phrase | 33 | 11 | 18 | 4 | 0.3333 | 0.5455 | REJECT |
| necessary government | ngram_phrase | 51 | 12 | 36 | 3 | 0.2353 | 0.7059 | REJECT |
| are more convenient | ngram_phrase | 34 | 12 | 22 | 0 | 0.3529 | 0.6471 | REJECT |
| obtain necessary capital | ngram_phrase | 30 | 11 | 18 | 1 | 0.3667 | 0.6 | REJECT |
| necessary capital in | ngram_phrase | 25 | 10 | 14 | 1 | 0.4 | 0.56 | REJECT |
| political process which | ngram_phrase | 48 | 11 | 33 | 4 | 0.2292 | 0.6875 | REJECT |
| is inherently fluid | ngram_phrase | 48 | 11 | 33 | 4 | 0.2292 | 0.6875 | REJECT |
| by necessary government | ngram_phrase | 45 | 11 | 31 | 3 | 0.2444 | 0.6889 | REJECT |
| necessary government agencies | ngram_phrase | 43 | 11 | 29 | 3 | 0.2558 | 0.6744 | REJECT |
| fda to timely | ngram_phrase | 32 | 9 | 22 | 1 | 0.2812 | 0.6875 | REJECT |
| business arrangements with | ngram_phrase | 70 | 16 | 47 | 7 | 0.2286 | 0.6714 | REJECT |
| the special meeting | ngram_phrase | 29 | 13 | 15 | 1 | 0.4483 | 0.5172 | REJECT |
| estimates NEAR warrants | near_pair | 42 | 24 | 15 | 3 | 0.5714 | 0.3571 | REJECT |
| measurements NEAR warrants | near_pair | 36 | 24 | 11 | 1 | 0.6667 | 0.3056 | REJECT |
| model NEAR warrant | near_pair | 65 | 29 | 27 | 9 | 0.4462 | 0.4154 | REJECT |
| gain NEAR warrant | near_pair | 57 | 34 | 16 | 7 | 0.5965 | 0.2807 | REJECT |
| decrease NEAR warrant | near_pair | 21 | 19 | 1 | 1 | 0.9048 | 0.0476 | ADOPT |
| even NEAR smaller | near_pair | 61 | 19 | 39 | 3 | 0.3115 | 0.6393 | REJECT |
| simulation NEAR warrants | near_pair | 19 | 17 | 2 | 0 | 0.8947 | 0.1053 | REJECT |
| thousands NEAR warrant | near_pair | 29 | 17 | 8 | 4 | 0.5862 | 0.2759 | REJECT |
| historical NEAR warrants | near_pair | 26 | 18 | 5 | 3 | 0.6923 | 0.1923 | REJECT |
| exercised NEAR private | near_pair | 35 | 20 | 12 | 3 | 0.5714 | 0.3429 | REJECT |
| if NEAR non-affiliates | near_pair | 35 | 11 | 22 | 2 | 0.3143 | 0.6286 | REJECT |
| discount NEAR warrant | near_pair | 35 | 17 | 14 | 4 | 0.4857 | 0.4 | REJECT |
| recurring NEAR warrant | near_pair | 20 | 15 | 4 | 1 | 0.75 | 0.2 | REJECT |
| clinical NEAR dependent | near_pair | 52 | 13 | 33 | 6 | 0.25 | 0.6346 | REJECT |
| concluded NEAR warrants | near_pair | 20 | 16 | 3 | 1 | 0.8 | 0.15 | REJECT |
| is NEAR post-approval | near_pair | 36 | 7 | 27 | 2 | 0.1944 | 0.75 | REJECT |
| shutdown NEAR significantly | near_pair | 31 | 9 | 21 | 1 | 0.2903 | 0.6774 | REJECT |
| incur NEAR trials | near_pair | 25 | 8 | 15 | 2 | 0.32 | 0.6 | REJECT |
| timely NEAR trial | near_pair | 44 | 8 | 32 | 4 | 0.1818 | 0.7273 | REJECT |
| course NEAR identify | near_pair | 32 | 10 | 20 | 2 | 0.3125 | 0.625 | REJECT |
| new NEAR preclinical | near_pair | 35 | 8 | 26 | 1 | 0.2286 | 0.7429 | REJECT |
| able NEAR reforms | near_pair | 36 | 12 | 22 | 2 | 0.3333 | 0.6111 | REJECT |
| made NEAR submission | near_pair | 37 | 16 | 19 | 2 | 0.4324 | 0.5135 | REJECT |
| dropping NEAR with | near_pair | 18 | 8 | 8 | 2 | 0.4444 | 0.4444 | REJECT |
| event NEAR occurring | near_pair | 24 | 12 | 10 | 2 | 0.5 | 0.4167 | REJECT |
