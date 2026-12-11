# Battery-gap adoption pricing — cr-pre2001 (lane 14, successor 2, 2026-12-05)

Cell: cr/pre2001 — 76 candidate entries priced (76 distinct leaf forms; duplicate entries from the two mining rounds carry identical prices).
Assembly: gold = lane 13 key-cells extract 2026-12-04-1633 (scratch/lane13-gold-cells-20261204-1633.csv); bodies = locally held bodies per gold key (staged packets, else store/filings largest file); match in the mining token space (kmeans_extract.tokenize_normalized: in-window years -> yr0000, non-zero amounts -> amt0000), case-folded as a query property only; NEAR window 10 tokens.
Gold cells in cell: 1714; bodies held: 1638 ({'INACTIVE': 1623, 'ACTIVE_YE': 15}); INACTIVE base rate on bodies: 0.9908.
Verdict rule: ADOPT: P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits. HOLD-AS-STRATUM (INACTIVE-leaning): non-INACTIVE contamination <= half the cell's body-basis non-INACTIVE rate, on >= 5 INACTIVE hits. REJECT: all else, incl. zero-fire. EXITED_YE hits are counted and reported, never pooled into ACTIVE.
Outcomes: ADOPT 0 / HOLD-AS-STRATUM 3 / REJECT 73.

| leaf | form | hits | ACTIVE_YE | INACTIVE | EXITED_YE | P(ACTIVE) | P(INACTIVE) | outcome |
|---|---|---|---|---|---|---|---|---|
| foreign currency | phrase | 831 | 12 | 819 | 0 | 0.0144 | 0.9856 | REJECT |
| reference to exhibit | phrase | 539 | 8 | 531 | 0 | 0.0148 | 0.9852 | REJECT |
| herein by reference | phrase | 1187 | 8 | 1179 | 0 | 0.0067 | 0.9933 | REJECT |
| incorporated herein | phrase | 1229 | 8 | 1221 | 0 | 0.0065 | 0.9935 | REJECT |
| stock option | phrase | 1333 | 13 | 1320 | 0 | 0.0098 | 0.9902 | REJECT |
| stock option plan | phrase | 1083 | 8 | 1075 | 0 | 0.0074 | 0.9926 | REJECT |
| common stock | phrase | 1592 | 15 | 1577 | 0 | 0.0094 | 0.9906 | REJECT |
| income per common | phrase | 344 | 6 | 338 | 0 | 0.0174 | 0.9826 | REJECT |
| income per | phrase | 703 | 9 | 694 | 0 | 0.0128 | 0.9872 | REJECT |
| non-qualified stock | phrase | 367 | 3 | 364 | 0 | 0.0082 | 0.9918 | REJECT |
| stock ownership | phrase | 552 | 4 | 548 | 0 | 0.0072 | 0.9928 | REJECT |
| holding company which | ngram_phrase | 92 | 2 | 90 | 0 | 0.0217 | 0.9783 | REJECT |
| strong capital | ngram_phrase | 65 | 3 | 62 | 0 | 0.0462 | 0.9538 | REJECT |
| residential mortgage | ngram_phrase | 126 | 5 | 121 | 0 | 0.0397 | 0.9603 | REJECT |
| large corporate | ngram_phrase | 28 | 2 | 26 | 0 | 0.0714 | 0.9286 | REJECT |
| by security | ngram_phrase | 31 | 1 | 30 | 0 | 0.0323 | 0.9677 | REJECT |
| and municipalities | ngram_phrase | 63 | 2 | 61 | 0 | 0.0317 | 0.9683 | REJECT |
| departments of | ngram_phrase | 97 | 2 | 95 | 0 | 0.0206 | 0.9794 | REJECT |
| branch and | ngram_phrase | 81 | 2 | 79 | 0 | 0.0247 | 0.9753 | REJECT |
| are substantial | ngram_phrase | 52 | 2 | 50 | 0 | 0.0385 | 0.9615 | REJECT |
| the fund | ngram_phrase | 170 | 7 | 163 | 0 | 0.0412 | 0.9588 | REJECT |
| and listed | ngram_phrase | 84 | 3 | 81 | 0 | 0.0357 | 0.9643 | REJECT |
| and insurance companies | ngram_phrase | 77 | 6 | 71 | 0 | 0.0779 | 0.9221 | REJECT |
| s howard | ngram_phrase | 55 | 1 | 54 | 0 | 0.0182 | 0.9818 | REJECT |
| income as defined | ngram_phrase | 70 | 1 | 69 | 0 | 0.0143 | 0.9857 | REJECT |
| this line | ngram_phrase | 190 | 5 | 185 | 0 | 0.0263 | 0.9737 | REJECT |
| in that state | ngram_phrase | 88 | 2 | 86 | 0 | 0.0227 | 0.9773 | REJECT |
| amt0000 and over | ngram_phrase | 96 | 2 | 94 | 0 | 0.0208 | 0.9792 | REJECT |
| security holder | ngram_phrase | 188 | 2 | 186 | 0 | 0.0106 | 0.9894 | REJECT |
| had total | ngram_phrase | 135 | 3 | 132 | 0 | 0.0222 | 0.9778 | REJECT |
| related security holder | ngram_phrase | 131 | 1 | 130 | 0 | 0.0076 | 0.9924 | REJECT |
| security holder matters | ngram_phrase | 132 | 1 | 131 | 0 | 0.0076 | 0.9924 | REJECT |
| underwriting and | ngram_phrase | 125 | 9 | 116 | 0 | 0.072 | 0.928 | REJECT |
| insurance services inc | ngram_phrase | 20 | 0 | 20 | 0 | 0.0 | 1.0 | HOLD-AS-STRATUM |
| subsidiaries pay | ngram_phrase | 8 | 1 | 7 | 0 | 0.125 | 0.875 | REJECT |
| mortgage loans | ngram_phrase | 232 | 8 | 224 | 0 | 0.0345 | 0.9655 | REJECT |
| jr vice | ngram_phrase | 94 | 2 | 92 | 0 | 0.0213 | 0.9787 | REJECT |
| are also provided | ngram_phrase | 49 | 2 | 47 | 0 | 0.0408 | 0.9592 | REJECT |
| by companies | ngram_phrase | 146 | 4 | 142 | 0 | 0.0274 | 0.9726 | REJECT |
| jurisdictions the | ngram_phrase | 92 | 1 | 91 | 0 | 0.0109 | 0.9891 | REJECT |
| protects | ngram_phrase | 89 | 3 | 86 | 0 | 0.0337 | 0.9663 | REJECT |
| factors described | ngram_phrase | 98 | 2 | 96 | 0 | 0.0204 | 0.9796 | REJECT |
| securities options | ngram_phrase | 71 | 4 | 67 | 0 | 0.0563 | 0.9437 | REJECT |
| of reasons | ngram_phrase | 108 | 1 | 107 | 0 | 0.0093 | 0.9907 | REJECT |
| which market | ngram_phrase | 30 | 1 | 29 | 0 | 0.0333 | 0.9667 | REJECT |
| benefits derived | ngram_phrase | 52 | 1 | 51 | 0 | 0.0192 | 0.9808 | REJECT |
| defines the | ngram_phrase | 82 | 3 | 79 | 0 | 0.0366 | 0.9634 | REJECT |
| losses was | ngram_phrase | 126 | 5 | 121 | 0 | 0.0397 | 0.9603 | REJECT |
| raise additional | ngram_phrase | 120 | 1 | 119 | 0 | 0.0083 | 0.9917 | REJECT |
| amt0000 ten | ngram_phrase | 57 | 1 | 56 | 0 | 0.0175 | 0.9825 | REJECT |
| adjustment is | ngram_phrase | 159 | 7 | 152 | 0 | 0.044 | 0.956 | REJECT |
| equity NEAR residential | near_pair | 51 | 4 | 47 | 0 | 0.0784 | 0.9216 | REJECT |
| adequately NEAR do | near_pair | 18 | 1 | 17 | 0 | 0.0556 | 0.9444 | REJECT |
| deposits NEAR terms | near_pair | 48 | 1 | 47 | 0 | 0.0208 | 0.9792 | REJECT |
| primary NEAR quality | near_pair | 68 | 1 | 67 | 0 | 0.0147 | 0.9853 | REJECT |
| appropriate NEAR different | near_pair | 24 | 1 | 23 | 0 | 0.0417 | 0.9583 | REJECT |
| agency NEAR companies | near_pair | 50 | 1 | 49 | 0 | 0.02 | 0.98 | REJECT |
| based NEAR things | near_pair | 59 | 1 | 58 | 0 | 0.0169 | 0.9831 | REJECT |
| 1973 NEAR financial | near_pair | 18 | 1 | 17 | 0 | 0.0556 | 0.9444 | REJECT |
| institutions NEAR types | near_pair | 34 | 1 | 33 | 0 | 0.0294 | 0.9706 | REJECT |
| division NEAR insurance | near_pair | 50 | 1 | 49 | 0 | 0.02 | 0.98 | REJECT |
| occupy NEAR subsidiaries | near_pair | 11 | 1 | 10 | 0 | 0.0909 | 0.9091 | REJECT |
| levels NEAR whose | near_pair | 18 | 1 | 17 | 0 | 0.0556 | 0.9444 | REJECT |
| annuity NEAR products | near_pair | 29 | 5 | 24 | 0 | 0.1724 | 0.8276 | REJECT |
| annuity NEAR investment | near_pair | 33 | 4 | 29 | 0 | 0.1212 | 0.8788 | REJECT |
| exchange NEAR insurance | near_pair | 56 | 5 | 51 | 0 | 0.0893 | 0.9107 | REJECT |
| measure NEAR ratio | near_pair | 30 | 1 | 29 | 0 | 0.0333 | 0.9667 | REJECT |
| investment NEAR underwriting | near_pair | 62 | 6 | 56 | 0 | 0.0968 | 0.9032 | REJECT |
| mortgage NEAR residential | near_pair | 158 | 7 | 151 | 0 | 0.0443 | 0.9557 | REJECT |
| banks NEAR governmental | near_pair | 33 | 3 | 30 | 0 | 0.0909 | 0.9091 | REJECT |
| insured NEAR total | near_pair | 38 | 0 | 38 | 0 | 0.0 | 1.0 | HOLD-AS-STRATUM |
| agency NEAR ratio | near_pair | 6 | 1 | 5 | 0 | 0.1667 | 0.8333 | REJECT |
| home NEAR loans | near_pair | 120 | 5 | 115 | 0 | 0.0417 | 0.9583 | REJECT |
| banking NEAR leasing | near_pair | 19 | 0 | 19 | 0 | 0.0 | 1.0 | HOLD-AS-STRATUM |
| generally NEAR insured | near_pair | 47 | 1 | 46 | 0 | 0.0213 | 0.9787 | REJECT |
| among NEAR specific | near_pair | 42 | 2 | 40 | 0 | 0.0476 | 0.9524 | REJECT |
