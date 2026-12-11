# Battery-gap adoption pricing — eq-fas133 (lane 14, successor 2, 2026-12-05)

Cell: eq/fas133 — 71 candidate entries priced (71 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1626; bodies held: 1448 ({'INACTIVE': 1221, 'ACTIVE_YE': 198, 'EXITED_YE': 29}); INACTIVE base rate on bodies: 0.8432.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 1 / HOLD-AS-STRATUM 0 / REJECT 70.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| common stock | phrase | 1323 | 178 | 1117 | 28 | 0.1345 | 0.8443 | REJECT |
| u s dollars | phrase | 602 | 108 | 476 | 18 | 0.1794 | 0.7907 | REJECT |
| s dollars | phrase | 602 | 108 | 476 | 18 | 0.1794 | 0.7907 | REJECT |
| mortgage loans | phrase | 262 | 77 | 179 | 6 | 0.2939 | 0.6832 | REJECT |
| u s | phrase | 1331 | 178 | 1125 | 28 | 0.1337 | 0.8452 | REJECT |
| required to pay | phrase | 652 | 110 | 531 | 11 | 0.1687 | 0.8144 | REJECT |
| equity derivatives | ngram_phrase | 47 | 40 | 7 | 0 | 0.8511 | 0.1489 | REJECT |
| industry groups | ngram_phrase | 44 | 25 | 18 | 1 | 0.5682 | 0.4091 | REJECT |
| underwriter of | ngram_phrase | 44 | 25 | 19 | 0 | 0.5682 | 0.4318 | REJECT |
| initial public offerings | ngram_phrase | 59 | 27 | 30 | 2 | 0.4576 | 0.5085 | REJECT |
| foreign securities | ngram_phrase | 48 | 33 | 15 | 0 | 0.6875 | 0.3125 | REJECT |
| in other investments | ngram_phrase | 49 | 34 | 15 | 0 | 0.6939 | 0.3061 | REJECT |
| collateralized financing | ngram_phrase | 40 | 33 | 7 | 0 | 0.825 | 0.175 | REJECT |
| they do business | ngram_phrase | 43 | 26 | 15 | 2 | 0.6047 | 0.3488 | REJECT |
| rate equity | ngram_phrase | 40 | 33 | 6 | 1 | 0.825 | 0.15 | REJECT |
| and exposures | ngram_phrase | 59 | 34 | 24 | 1 | 0.5763 | 0.4068 | REJECT |
| interest rate equity | ngram_phrase | 35 | 31 | 3 | 1 | 0.8857 | 0.0857 | REJECT |
| nasd and | ngram_phrase | 36 | 27 | 8 | 1 | 0.75 | 0.2222 | REJECT |
| adversary proceeding | ngram_phrase | 21 | 17 | 3 | 1 | 0.8095 | 0.1429 | REJECT |
| or repledged | ngram_phrase | 44 | 39 | 4 | 1 | 0.8864 | 0.0909 | REJECT |
| equity and other | ngram_phrase | 60 | 32 | 28 | 0 | 0.5333 | 0.4667 | REJECT |
| sold or repledged | ngram_phrase | 41 | 36 | 4 | 1 | 0.878 | 0.0976 | REJECT |
| equity and credit | ngram_phrase | 28 | 25 | 3 | 0 | 0.8929 | 0.1071 | REJECT |
| trading purposes and | ngram_phrase | 60 | 31 | 28 | 1 | 0.5167 | 0.4667 | REJECT |
| an adversary | ngram_phrase | 21 | 17 | 3 | 1 | 0.8095 | 0.1429 | REJECT |
| options and futures | ngram_phrase | 32 | 27 | 5 | 0 | 0.8438 | 0.1562 | REJECT |
| behalf of purchasers | ngram_phrase | 29 | 18 | 9 | 2 | 0.6207 | 0.3103 | REJECT |
| an adversary proceeding | ngram_phrase | 20 | 17 | 2 | 1 | 0.85 | 0.1 | REJECT |
| cash and securities | ngram_phrase | 38 | 28 | 10 | 0 | 0.7368 | 0.2632 | REJECT |
| equity indices | ngram_phrase | 30 | 24 | 5 | 1 | 0.8 | 0.1667 | REJECT |
| over-the-counter derivatives | ngram_phrase | 32 | 23 | 9 | 0 | 0.7188 | 0.2812 | REJECT |
| former officers and | ngram_phrase | 44 | 14 | 30 | 0 | 0.3182 | 0.6818 | REJECT |
| subpoenas and | ngram_phrase | 26 | 20 | 5 | 1 | 0.7692 | 0.1923 | REJECT |
| securities lending transactions | ngram_phrase | 31 | 26 | 5 | 0 | 0.8387 | 0.1613 | REJECT |
| of insurers and | ngram_phrase | 37 | 25 | 11 | 1 | 0.6757 | 0.2973 | REJECT |
| annuity company | ngram_phrase | 30 | 25 | 4 | 1 | 0.8333 | 0.1333 | REJECT |
| public offerings and | ngram_phrase | 61 | 14 | 45 | 2 | 0.2295 | 0.7377 | REJECT |
| high-net-worth | ngram_phrase | 22 | 22 | 0 | 0 | 1.0 | 0.0 | ADOPT |
| depositary receipts | ngram_phrase | 78 | 29 | 46 | 3 | 0.3718 | 0.5897 | REJECT |
| securities administrators | ngram_phrase | 30 | 19 | 10 | 1 | 0.6333 | 0.3333 | REJECT |
| principal transactions | ngram_phrase | 34 | 24 | 10 | 0 | 0.7059 | 0.2941 | REJECT |
| civil conspiracy | ngram_phrase | 20 | 13 | 7 | 0 | 0.65 | 0.35 | REJECT |
| reflecting an | ngram_phrase | 84 | 29 | 54 | 1 | 0.3452 | 0.6429 | REJECT |
| risk committee | ngram_phrase | 49 | 38 | 9 | 2 | 0.7755 | 0.1837 | REJECT |
| agreements and securities | ngram_phrase | 27 | 23 | 4 | 0 | 0.8519 | 0.1481 | REJECT |
| a changing | ngram_phrase | 50 | 24 | 25 | 1 | 0.48 | 0.5 | REJECT |
| equities NEAR markets | near_pair | 49 | 33 | 15 | 1 | 0.6735 | 0.3061 | REJECT |
| measure NEAR monitor | near_pair | 65 | 40 | 24 | 1 | 0.6154 | 0.3692 | REJECT |
| derivatives NEAR equities | near_pair | 34 | 30 | 4 | 0 | 0.8824 | 0.1176 | REJECT |
| exchanges NEAR through | near_pair | 61 | 29 | 31 | 1 | 0.4754 | 0.5082 | REJECT |
| firms NEAR officers | near_pair | 14 | 7 | 7 | 0 | 0.5 | 0.5 | REJECT |
| engages NEAR securities | near_pair | 31 | 24 | 6 | 1 | 0.7742 | 0.1935 | REJECT |
| amount NEAR punitive | near_pair | 43 | 18 | 24 | 1 | 0.4186 | 0.5581 | REJECT |
| derivatives NEAR lending | near_pair | 30 | 25 | 5 | 0 | 0.8333 | 0.1667 | REJECT |
| investigations NEAR securities | near_pair | 38 | 22 | 16 | 0 | 0.5789 | 0.4211 | REJECT |
| investigations NEAR sec | near_pair | 42 | 20 | 21 | 1 | 0.4762 | 0.5 | REJECT |
| cumulative NEAR reserves | near_pair | 47 | 24 | 21 | 2 | 0.5106 | 0.4468 | REJECT |
| adequacy NEAR subsidiaries | near_pair | 31 | 24 | 6 | 1 | 0.7742 | 0.1935 | REJECT |
| offerings NEAR underwriter | near_pair | 27 | 21 | 5 | 1 | 0.7778 | 0.1852 | REJECT |
| january NEAR re | near_pair | 28 | 16 | 11 | 1 | 0.5714 | 0.3929 | REJECT |
| banking NEAR countries | near_pair | 22 | 15 | 7 | 0 | 0.6818 | 0.3182 | REJECT |
| sec NEAR self-regulatory | near_pair | 27 | 20 | 7 | 0 | 0.7407 | 0.2593 | REJECT |
| punitive NEAR some | near_pair | 34 | 17 | 14 | 3 | 0.5 | 0.4118 | REJECT |
| repledged NEAR sold | near_pair | 43 | 37 | 5 | 1 | 0.8605 | 0.1163 | REJECT |
| strategies NEAR yield | near_pair | 26 | 17 | 8 | 1 | 0.6538 | 0.3077 | REJECT |
| exposures NEAR industry | near_pair | 38 | 30 | 7 | 1 | 0.7895 | 0.1842 | REJECT |
| december NEAR resale | near_pair | 44 | 18 | 25 | 1 | 0.4091 | 0.5682 | REJECT |
| equities NEAR risk | near_pair | 24 | 19 | 5 | 0 | 0.7917 | 0.2083 | REJECT |
| liquidity NEAR product | near_pair | 50 | 21 | 29 | 0 | 0.42 | 0.58 | REJECT |
| appropriate NEAR monitoring | near_pair | 43 | 20 | 21 | 2 | 0.4651 | 0.4884 | REJECT |
| adversary NEAR bankruptcy | near_pair | 20 | 17 | 3 | 0 | 0.85 | 0.15 | REJECT |
