# Fixture mining pilot — 60 10-K documents

Source store: `fix-renderer-10k-htm/fixture.sqlite` (1,000 cases). Sample: 60 documents processed, stratified across filing years (2000–2026); 0 failed (listed at the end).

Sample by filing year: 2000:1, 2001:1, 2002:1, 2003:2, 2004:2, 2005:2, 2006:1, 2007:2, 2008:1, 2009:2, 2010:2, 2011:2, 2012:2, 2013:2, 2014:2, 2015:2, 2016:3, 2017:2, 2018:3, 2019:2, 2020:2, 2021:3, 2022:3, 2023:4, 2024:3, 2025:4, 2026:4.

Documents with at least one derivative subject-lemma mention (derivat*/hedg*): 47 of 60. Total subject mentions: 2014 (Item 7: 296, Item 7A: 690, notes: 707, other: 321).

Instrument mentions (all sections): future:3660, options:1971, option:1249, futures:871, swap:448, forward:364, swaps:346, cap:65, forwards:32, caps:21, collar:11, collars:2.

Section sizes (tokens): Item 7 (MD&A): 449,914, Item 7A (market risk): 266,025, Item 8 / notes: 611,895, other: 1,153,376. Documents where each heading was located: Item 7 (MD&A): 56, Item 7A (market risk): 52, Item 8 / notes: 58.

## Co-occurrence distances: instrument word -> nearest anchor (words)

One observation per instrument occurrence that has the anchor anywhere in the same section; distance is to the *nearest* anchor occurrence in that section. Percentile columns are computed over the occurrences whose nearest anchor is within 100 words (the 'n <=100' column) — a section-wide nearest anchor mostly measures section length, not proximity. The 'within N' columns are shares of all observations, and are the direct NEAR-width evidence.

| anchor | n obs | n <=100 | p25 (<=100) | p50 (<=100) | p75 (<=100) | p90 (<=100) | within 10 | within 20 | within 25 |
|---|---|---|---|---|---|---|---|---|---|
| fair value | 7792 | 2141 | 13 | 32 | 60 | 83 | 6% | 10% | 12% |
| notional | 3461 | 425 | 12 | 31 | 61 | 81 | 3% | 4% | 5% |
| designated | 6105 | 478 | 11 | 30 | 62 | 82 | 2% | 3% | 3% |
| outstanding | 8835 | 1982 | 10 | 33 | 62 | 85 | 6% | 9% | 10% |
| counterparty | 4417 | 358 | 16 | 43 | 68 | 87 | 1% | 2% | 3% |
| risk management | 4175 | 192 | 16 | 42 | 66 | 83 | 1% | 1% | 1% |

Per-instrument medians (p50, conditional on nearest anchor within 100 words) for the main instruments:

| instrument | fair value | notional | designated | outstanding | counterparty | risk management |
|---|---|---|---|---|---|---|
| swap | 27 (n=205) | 26 (n=167) | 30 (n=144) | 38 (n=80) | 42 (n=76) | 32 (n=50) |
| swaps | 26 (n=164) | 28 (n=116) | 16 (n=114) | 53 (n=56) | 42 (n=53) | 46 (n=54) |
| forward | 28 (n=107) | 35 (n=23) | 31 (n=61) | 47 (n=80) | 47 (n=39) | 60 (n=11) |
| forwards | 52 (n=7) | 45 (n=7) | 9 (n=3) | 38 (n=2) | 48 (n=6) | 9 (n=1) |
| option | 28 (n=379) | 46 (n=7) | 59 (n=17) | 36 (n=362) | 30 (n=29) | 32 (n=8) |
| options | 34 (n=700) | 66 (n=17) | 45 (n=27) | 21 (n=1056) | 43 (n=36) | 49 (n=15) |
| cap | 34 (n=18) | 4 (n=1) | 16 (n=6) | 65 (n=11) | 42 (n=7) | – |
| caps | 68 (n=9) | 47 (n=7) | 50 (n=2) | – | 34 (n=9) | 22 (n=2) |

Caution on the raw instrument counts: bare `future` and `option(s)` are known ambiguous forms (future periods/operations; stock compensation) — their counts are vocabulary volume, not derivative evidence, and are exactly the loose forms the cascade must rescue with anchors or not at all.

## Top n-grams within 15 words of a derivative mention — Item 7 (MD&A)

2-grams: fair value (61); interest rate (48); the company (40); cash flow (34); value of (33); changes in (24); loss on (24); financial instruments (23); designated as (23); derivative instruments (22); rate swap (21); derivative financial (20); the fair (20); foreign currency (19); swap agreements (19).

3-grams: fair value of (30); interest rate swap (21); derivative financial instruments (20); cash flow hedge (16); cash flow hedges (15); real estate loans (14); the fair value (14); rate swap agreements (14); residential real estate (13); in the fair (13); interest rate swaps (13); in fair value (12); changes in the (12); recognized in recognized (12); in recognized in (12).

4-grams: the fair value of (14); interest rate swap agreements (14); residential real estate loans (13); recognized in recognized in (12); changes in the fair (11); designated as cash flow (10); as cash flow hedges (10); in recognized in recognized (10); in fair value of (9); in the fair value (9).

## Top n-grams within 15 words of a derivative mention — Item 7A (market risk)

2-grams: the company (147); interest rate (115); fair value (110); cash flow (90); derivative instruments (73); designated as (73); foreign currency (72); value of (57); flow hedges (51); rate swaps (45); company s (43); the fair (42); changes in (42); to hedge (39); comprehensive income (38).

3-grams: cash flow hedges (51); fair value of (50); interest rate swaps (45); the company s (43); the fair value (37); as cash flow (29); derivative financial instruments (28); other comprehensive income (28); designated as cash (25); as of december (22); not designated as (22); gains and losses (22); foreign currency hedge (22); currency hedge contracts (22); gain or loss (21).

4-grams: the fair value of (31); as cash flow hedges (26); designated as cash flow (25); foreign currency hedge contracts (22); in the fair value (17); unrealized gain loss on (15); gain or loss on (13); designated as hedging instruments (13); of the company s (13); foreign currency forward contracts (12).

## Top n-grams within 15 words of a derivative mention — Item 8 / notes

2-grams: the company (124); fair value (122); derivative instruments (73); interest rate (64); value of (61); financial instruments (49); cash flow (47); the fair (46); designated as (43); changes in (43); foreign currency (43); derivative financial (40); flow hedges (34); derivative instrument (33); of derivative (28).

3-grams: fair value of (43); derivative financial instruments (39); the fair value (38); cash flow hedges (34); as of december (23); the company s (23); of derivative instruments (22); as hedging instruments (22); changes in the (21); in the fair (20); other comprehensive income (20); value of the (19); in fair value (17); designated as hedging (16); and hedging activities (15).

4-grams: the fair value of (29); changes in the fair (18); in the fair value (16); designated as hedging instruments (16); septe septe septe septe (13); as cash flow hedges (12); loss on debt extinguishment (12); and termination of derivative (12); termination of derivative instruments (12); changes in fair value (10).

## Top n-grams within 15 words of a derivative mention — other

2-grams: interest rate (32); fair value (26); hedge fund (24); the company (22); to hedge (21); included in (20); financial instruments (19); changes in (18); trust series (18); value of (17); and other (16); fuel expense (16); the fair (15); private equity (15); hedge funds (15).

3-grams: fair value of (14); hedge fund and (14); the fair value (12); gains on settled (12); on settled hedges (12); settled hedges included (12); hedges included in (12); derivative financial instruments (11); fund administration services (11); included in nonoperating (10); in nonoperating income (10); nonoperating income expense (10); expanded fund administration (10); a trust series (10); interest rate swap (9).

4-grams: gains on settled hedges (12); on settled hedges included (12); settled hedges included in (12); the fair value of (10); included in nonoperating income (10); in nonoperating income expense (10); expanded fund administration services (10); changes in the fair (9); fund administration services in (9); administration services in hedge (9).

## Failures

None — every sampled body decompressed and stripped to usable text.

Method notes: headings located by regex on stripped text, last occurrence taken as the body heading (crude pilot segmentation; TOC hits sit early). Distances are within-section only. N-grams are counted over windows of +/-15 words around each subject-lemma mention; all-stopword n-grams excluded. Script: `mining/mine_pilot.py`.
