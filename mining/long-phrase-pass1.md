# Long-phrase miner — pass 1 account

## Findings

1. **The long-phrase space is real and era-shaped.** 17,666 phrases emit at the floor over 68,939 anchor windows in 25 era x class cells; 1,795 are length >= 5. The dominant long constructions are era prose families, not instrument assertions: FAS 133 cells are headed by the SFAS 133 standards family ('accounting for derivative instruments and hedging activities', 7-8 tokens, docs 27-28 per cell) — the same standards-prose mass the suffix account priced as the era's FP mechanism; FAS 161 fx/eq windows carry the Black-Scholes option-pricing family; post-2013 cells head on fair-value frames ('change in fair value of', 'the fair value of the derivative') and ASC topic citations.
2. **Specimen 'interest rate swap agreements' is present in every cell** (total occ 896) and emitted in 24 of 25 — the one exception is no cell: it emits wherever counted, including cr and eq cells, because the phrase's own tokens anchor it in nearly every class's window set. Its per-cell counts are window counts, not class evidence — the cascade-leaf distinction applies to this material entire.
3. **Specimen 'designated as cash flow hedges'** totals occ 159 over 20 of 25 cells; it is absent from every pre-2001 cell (occ 0 — the designation construction is a FAS 133-era form, consistent with the pre-2001 pass-1 finding that the designated anchor collapses pre-133) and below floor in most post-2001 cells (emitted in fas161 cp/eq and all offsetting cells except ir).
4. **Specimen 'foreign currency hedge contracts' is nearly absent**: total occ 6 in 3 cells (fas161/fx 4, asu/fx 1, offsetting/fx 1), below floor everywhere — the contiguous form is not the corpus's construction; fx prose interrupts it (currency forwards / foreign currency contracts / hedge accounting insertions), which is the phrase-first rule's interrupted case, priced here as a counted absence.
5. **Specimen 'gains on settled hedges included in' occurs in no window in any cell (occ 0, 25/25)** — named absence with cause: the exact contiguous normalized sequence is not a construction of this corpus's gold bodies (the settled-hedge gain construction surfaces in other wordings); it is not a floor or window-edge effect (6 tokens, well inside the 13-token span).
6. **Counting form verified.** The suffix-array + LCP-interval counter reproduces brute-force substring counts exactly on randomized corpora (two seeds, zero mismatches); the suffix-automaton first form failed the same check (multi-sequence resets break its link-length invariant) and was replaced before any run — the departure named in the optimization form (point 3) is cured by this build.
7. **Venue split, as executed.** The commissioned split was local-main + coral-lantern-57. The coral leg (run derivative-mining-longphrase-colab-20261130T190730Z, session coral-lantern-57) launched and failed at payload setup (exit 2; no output or log pulled by the runner), so its partition (offsetting, asu) was re-fired on local-main (run derivative-mining-longphrase-b-20261130T221846Z) after the MSI leg had finished — no serialization cost remained by then. All 25 cells stand measured; the split's parallelism was lost to the coral failure, not to scheduling.

## Build record

- Window: exactly 6 tokens before + anchor + 6 after (13-token span), per anchor occurrence; anchors are the battery's per-class instrument/subject tokens (instrument tokens + derivat*/hedg* stems occurring in the class's battery phrases).
- Enumeration: all n-grams of length 2-13 inside the window, anchor-crossing included, on the normalized stream (tokenize_normalized; years/amounts collapsed).
- Counting: suffix array + LCP intervals over the concatenated window ids (suffixes truncated at window ends); occurrence count = LCP interval size. No materialization, no vocab cap.
- Support floor, stated before the run: occurrence >= 10 and documents >= 5 per era x class cell. Emission longest-first; a shorter phrase contained in a surviving longer one at equal occurrence support does not co-emit. Document counts split ACTIVE vs other resolved states in the dear step; PMI is against the token-independence baseline over window tokens.
- Runs: MSI leg derivative-mining-longphrase-20261130T190637Z (pre2001/fas133/fas161; instrument wall 67.3 s); b leg derivative-mining-longphrase-b-20261130T221846Z (offsetting/asu; 67.3 s); coral leg derivative-mining-longphrase-colab-20261130T190730Z failed exit 2 at setup. Script: mining/long_phrase_miner.py (0b9b756). Data: mining/long-phrases.json (all 25 cells, full emitted tables).
- Cross-check against the +-20 surrounding-token tables: the +-6 window's emitted neighbourhood is the concentrated core of those tables (notional / fair value / designated mass appears as the emitted frames 'the fair value of', 'designated as cash flow hedges', amt0000/yr0000 table frames); nothing in the +-20 tables' head contradicts the window's contents.
- Routing: candidates route to the owning class lanes for pricing; nothing is adopted into the battery from this build.

## Emitted tables — per era x class

Cell header: documents (ACTIVE among them), anchor windows, emitted phrases at the floor, and the length>=5 subset. Top length>=5 phrases by documents follow; the full tables are in mining/long-phrases.json.

### asu/cp — docs 41 (active 2), windows 1822, emitted 335, length>=5: 13
- [5] change in fair value of | occ 37 docs 9 act 0 pmi 22.034
- [5] the fair value of the | occ 35 docs 9 act 0 pmi 16.078
- [5] as of december amt0000 yr0000 | occ 18 docs 9 act 0 pmi 19.512
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 36 docs 8 act 1 pmi 9.341

### asu/cr — docs 41 (active 3), windows 905, emitted 149, length>=5: 4
- [5] topic amt0000 derivatives and hedging | occ 10 docs 7 act 1 pmi 20.011
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 15 docs 6 act 2 pmi 9.678
- [5] interest rate swaps amt0000 amt0000 | occ 27 docs 5 act 2 pmi 12.901
- [5] derivatives designated as hedging instruments | occ 10 docs 5 act 2 pmi 22.984

### asu/eq — docs 41 (active 8), windows 4930, emitted 1295, length>=5: 103
- [5] as of december amt0000 yr0000 | occ 42 docs 18 act 4 pmi 18.66
- [5] issued upon exercise of outstanding | occ 30 docs 17 act 2 pmi 26.268
- [5] stock options amt0000 amt0000 amt0000 | occ 42 docs 16 act 6 pmi 12.43
- [5] exercise price of outstanding options | occ 38 docs 16 act 1 pmi 22.262

### asu/fx — docs 41 (active 10), windows 2469, emitted 514, length>=5: 22
- [5] the black-scholes option pricing model | occ 23 docs 12 act 3 pmi 26.904
- [6] using the black-scholes option pricing model | occ 18 docs 12 act 3 pmi 35.848
- [5] as of december amt0000 yr0000 | occ 23 docs 11 act 4 pmi 19.379
- [5] the fair value of each | occ 11 docs 10 act 2 pmi 20.221

### asu/ir — docs 41 (active 13), windows 1126, emitted 141, length>=5: 5
- [5] as of december amt0000 yr0000 | occ 17 docs 9 act 3 pmi 20.404
- [5] amt0000 amt0000 amt0000 interest rate | occ 15 docs 6 act 6 pmi 11.33
- [5] interest rate swaps amt0000 amt0000 | occ 23 docs 5 act 5 pmi 13.038
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 16 docs 5 act 3 pmi 10.321

### fas133/cp — docs 54 (active 8), windows 1500, emitted 353, length>=5: 28
- [5] derivative instruments and hedging activities | occ 73 docs 28 act 5 pmi 21.474
- [5] accounting for derivative instruments and | occ 50 docs 28 act 5 pmi 19.627
- [6] amt0000 accounting for derivative instruments and | occ 48 docs 28 act 5 pmi 23.477
- [6] accounting for derivative instruments and hedging | occ 49 docs 27 act 5 pmi 26.794

### fas133/cr — docs 54 (active 0), windows 679, emitted 118, length>=5: 4
- [5] in the fair value of | occ 12 docs 9 act 0 pmi 18.623
- [5] an interest rate swap agreement | occ 18 docs 6 act 0 pmi 20.652
- [6] entered into an interest rate swap | occ 15 docs 5 act 0 pmi 27.342
- [5] of the interest rate swap | occ 14 docs 5 act 0 pmi 14.508

### fas133/eq — docs 54 (active 5), windows 5392, emitted 1654, length>=5: 164
- [5] derivative instruments and hedging activities | occ 73 docs 28 act 3 pmi 27.149
- [5] accounting for derivative instruments and | occ 50 docs 28 act 3 pmi 23.517
- [6] amt0000 accounting for derivative instruments and | occ 48 docs 28 act 3 pmi 27.175
- [6] accounting for derivative instruments and hedging | occ 49 docs 27 act 3 pmi 32.477

### fas133/fx — docs 54 (active 16), windows 2730, emitted 661, length>=5: 28
- [5] at the option of the | occ 34 docs 18 act 3 pmi 14.536
- [5] the black-scholes option pricing model | occ 27 docs 18 act 6 pmi 27.007
- [5] using the black-scholes option pricing | occ 19 docs 15 act 5 pmi 26.684
- [6] using the black-scholes option pricing model | occ 18 docs 15 act 5 pmi 36.078

### fas133/ir — docs 55 (active 21), windows 1199, emitted 181, length>=5: 4
- [5] an interest rate swap agreement | occ 18 docs 6 act 6 pmi 21.82
- [5] entered into an interest rate | occ 18 docs 5 act 5 pmi 22.881
- [6] entered into an interest rate swap | occ 15 docs 5 act 5 pmi 28.508
- [5] of the interest rate swap | occ 13 docs 5 act 4 pmi 14.872

### fas161/cp — docs 44 (active 9), windows 2711, emitted 626, length>=5: 42
- [5] in the fair value of | occ 36 docs 14 act 6 pmi 18.384
- [5] amt0000 derivatives not designated as | occ 27 docs 11 act 5 pmi 19.92
- [5] fair value of derivative instruments | occ 29 docs 10 act 4 pmi 18.636
- [5] not designated as hedging instruments | occ 40 docs 9 act 4 pmi 24.508

### fas161/cr — docs 44 (active 4), windows 1537, emitted 305, length>=5: 20
- [5] amt0000 derivatives not designated as | occ 27 docs 11 act 3 pmi 19.145
- [5] in the fair value of | occ 19 docs 10 act 0 pmi 18.899
- [5] not designated as hedging instruments | occ 40 docs 9 act 2 pmi 25.456
- [6] derivatives not designated as hedging instruments | occ 39 docs 9 act 2 pmi 29.788

### fas161/eq — docs 44 (active 2), windows 5989, emitted 1683, length>=5: 145
- [5] upon exercise of outstanding options | occ 48 docs 24 act 2 pmi 23.666
- [6] issued upon exercise of outstanding options | occ 47 docs 24 act 2 pmi 32.562
- [7] be issued upon exercise of outstanding options | occ 26 docs 24 act 2 pmi 40.242
- [5] exercise price of outstanding options | occ 48 docs 23 act 2 pmi 22.551

### fas161/fx — docs 44 (active 12), windows 3546, emitted 775, length>=5: 38
- [5] the black-scholes option pricing model | occ 22 docs 14 act 8 pmi 27.7
- [5] amt0000 derivatives not designated as | occ 27 docs 11 act 9 pmi 21.0
- [5] as of december amt0000 yr0000 | occ 11 docs 11 act 4 pmi 18.133
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 68 docs 10 act 5 pmi 9.482

### fas161/ir — docs 44 (active 13), windows 1492, emitted 197, length>=5: 3
- [5] interest rate swaps amt0000 amt0000 | occ 19 docs 9 act 8 pmi 12.154
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 34 docs 5 act 2 pmi 9.478
- [5] amt0000 amt0000 amt0000 interest rate | occ 18 docs 5 act 5 pmi 10.781

### offsetting/cp — docs 41 (active 8), windows 1888, emitted 363, length>=5: 10
- [6] derivatives not designated as hedging instruments | occ 23 docs 9 act 5 pmi 29.798
- [5] in the fair value of | occ 18 docs 9 act 5 pmi 18.453
- [5] the fair value of the | occ 10 docs 8 act 4 pmi 16.244
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 38 docs 6 act 3 pmi 9.463

### offsetting/cr — docs 41 (active 2), windows 892, emitted 155, length>=5: 8
- [6] derivatives not designated as hedging instruments | occ 23 docs 9 act 1 pmi 29.921
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 26 docs 5 act 1 pmi 8.105
- [5] amt0000 amt0000 amt0000 interest rate | occ 14 docs 5 act 1 pmi 10.765
- [5] derivatives designated as cash flow | occ 11 docs 5 act 1 pmi 23.195

### offsetting/eq — docs 41 (active 6), windows 4357, emitted 1094, length>=5: 62
- [5] stock options amt0000 amt0000 amt0000 | occ 36 docs 18 act 4 pmi 11.991
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 82 docs 17 act 6 pmi 9.635
- [6] issued upon exercise of outstanding options | occ 32 docs 17 act 3 pmi 32.678
- [7] be issued upon exercise of outstanding options | occ 18 docs 17 act 3 pmi 40.604

### offsetting/fx — docs 41 (active 9), windows 2439, emitted 484, length>=5: 16
- [5] the black-scholes option pricing model | occ 22 docs 12 act 5 pmi 26.994
- [5] not designated as hedging instruments | occ 25 docs 9 act 6 pmi 27.697
- [6] derivatives not designated as hedging instruments | occ 23 docs 9 act 6 pmi 33.127
- [5] using the black-scholes option pricing | occ 19 docs 9 act 4 pmi 27.088

### offsetting/ir — docs 41 (active 14), windows 836, emitted 100, length>=5: 2
- [5] such as interest rate swaps | occ 20 docs 5 act 1 pmi 21.043
- [5] interest rate swaps and caps | occ 13 docs 5 act 1 pmi 16.87

### pre2001/cp — docs 77 (active 44), windows 2892, emitted 957, length>=5: 192
- [5] derivative instruments and hedging activities | occ 72 docs 39 act 19 pmi 22.131
- [5] for derivative instruments and hedging | occ 71 docs 39 act 19 pmi 20.748
- [6] accounting for derivative instruments and hedging | occ 68 docs 39 act 19 pmi 28.674
- [7] accounting for derivative instruments and hedging activities | occ 66 docs 39 act 19 pmi 36.65

### pre2001/cr — docs 76 (active 5), windows 1370, emitted 411, length>=5: 77
- [5] interest rate and currency swaps | occ 140 docs 8 act 5 pmi 17.112
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 89 docs 8 act 5 pmi 12.715
- [6] interest rate and currency swaps and | occ 14 docs 8 act 5 pmi 17.91
- [6] and interest rate and currency swaps | occ 24 docs 7 act 5 pmi 18.688

### pre2001/eq — docs 76 (active 10), windows 8629, emitted 2880, length>=5: 439
- [5] derivative instruments and hedging activities | occ 72 docs 39 act 4 pmi 27.217
- [5] for derivative instruments and hedging | occ 71 docs 39 act 4 pmi 24.238
- [6] accounting for derivative instruments and hedging | occ 68 docs 39 act 4 pmi 33.443
- [7] accounting for derivative instruments and hedging activities | occ 66 docs 39 act 4 pmi 42.996

### pre2001/fx — docs 76 (active 30), windows 5149, emitted 1573, length>=5: 219
- [5] at the option of the | occ 93 docs 33 act 17 pmi 14.681
- [5] the fair value of each | occ 31 docs 27 act 11 pmi 22.913
- [6] the fair value of each option | occ 30 docs 26 act 10 pmi 27.255
- [5] stock option plan as amended | occ 45 docs 21 act 9 pmi 22.819

### pre2001/ir — docs 76 (active 29), windows 2460, emitted 662, length>=5: 147
- [5] amt0000 amt0000 amt0000 amt0000 amt0000 | occ 163 docs 10 act 8 pmi 11.315
- [5] can be carried forward indefinitely | occ 12 docs 10 act 5 pmi 34.061
- [5] interest rate and currency swaps | occ 140 docs 8 act 8 pmi 17.24
- [6] interest rate and currency swaps and | occ 14 docs 8 act 8 pmi 17.821

## Specimens — counted directly over the windows, per cell

occ / docs per cell; '—' = not in any window of the cell.

| cell | irs agreements | designated as cf hedges | fx hedge contracts | gains on settled hedges |
|---|---|---|---|---|
| asu/cp | 27 / 9 | 9 / 1 | — | — |
| asu/cr | 27 / 9 | 5 / 1 | — | — |
| asu/eq | 29 / 9 | 9 / 2 | — | — |
| asu/fx | 30 / 9 | 6 / 2 | 1 / 1 | — |
| asu/ir | 29 / 9 | 3 / 2 | — | — |
| fas133/cp | 40 / 16 | 7 / 4 | — | — |
| fas133/cr | 40 / 16 | 6 / 3 | — | — |
| fas133/eq | 40 / 16 | 7 / 4 | — | — |
| fas133/fx | 42 / 16 | 7 / 4 | — | — |
| fas133/ir | 40 / 16 | 7 / 4 | — | — |
| fas161/cp | 37 / 10 | 13 / 7 | — | — |
| fas161/cr | 37 / 10 | 9 / 5 | — | — |
| fas161/eq | 40 / 10 | 13 / 7 | — | — |
| fas161/fx | 40 / 10 | 9 / 5 | 4 / 2 | — |
| fas161/ir | 40 / 10 | 1 / 1 | — | — |
| offsetting/cp | 17 / 5 | 12 / 5 | — | — |
| offsetting/cr | 17 / 5 | 11 / 5 | — | — |
| offsetting/eq | 17 / 5 | 12 / 5 | — | — |
| offsetting/fx | 18 / 5 | 11 / 5 | 1 / 1 | — |
| offsetting/ir | 17 / 5 | 2 / 1 | — | — |
| pre2001/cp | 54 / 13 | — | — | — |
| pre2001/cr | 53 / 13 | — | — | — |
| pre2001/eq | 55 / 13 | — | — | — |
| pre2001/fx | 55 / 13 | — | — | — |
| pre2001/ir | 55 / 13 | — | — | — |
