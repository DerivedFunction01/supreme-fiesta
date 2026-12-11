# EQ anchor hypothesis — pricing of record (lane 14, 2026-12-05)

Findings first. **The anchor hypothesis fails on the full gold frame: of 246 material eq inventory rows, no row reaches the ADOPT bar under any leg — bare, prose-anchored, citation-anchored, or either issuer-unfenced variant.** Anchoring helps where it helps at all only modestly, and for the inventory's mass rows it does nothing: the largest rows (industry groups, amt0000 exercise price, agreements and securities) move by .00–.11. The best anchored row in the population, "mortality morbidity" NEAR prose anchors, lifts .423 → .821 on 28 hits and still rejects. Three rows hold as strata, all ngram artifacts (equitably, new york, revolving credit). Machine detail: battery-gap-eq-anchor-pricing-20261205.json; hit sets: scratch/battery-gap-pricing/eq-anchor-hitsets.json.

## Frame and method

Gold eq pool of record (lane 13 extract): 7,570 cells; 7,128 bodies reachable in the token cache; 442 cells without a locally reachable body count as non-hits. Pool non-INACTIVE rate .1391. Every inventory phrase and ngram phrase from the pre-2001 and all-era eq battery-gap inventories (deduplicated by expression + form) is priced five ways: bare; NEAR the prose anchor set at window 10; NEAR the citation anchor set at window 10; and both anchored legs with issuer-marked occurrences fenced out (an occurrence is issuer-marked when "our" or "company's" appears within the 5 tokens before the span, or "issued" within 3 tokens either side). Bar, as commissioned: ADOPT at P(ACTIVE_YE | hit) ≥ .90 on ≥ 3 ACTIVE_YE hits; HOLD-AS-STRATUM at ≥ 5 INACTIVE hits with contamination at most half the pool's non-INACTIVE rate; else REJECT. Spans are half-open in the shard implementation, widening the NEAR right edge by one token against the inclusive convention — immaterial at window 10 and uniform across this program's pricings.

## Where anchoring does not help

- The inventory's center of mass is generic business prose. "industry groups" fires on 4,002 bodies bare (.136) and 629 anchored (.246); "amt0000 exercise price" fires on 6,498 bare (.116) and stays .116 anchored. No anchor set rescues a phrase whose hits are mostly not about instruments at all.
- The rows anchoring lifts most are small and still short of the bar: mortality morbidity +.398 to .821 (28 hits), high-net-worth +.169 to .714 (7 anchored hits), annuity product +.154 to .336, stressed conditions +.132 to .495.
- The issuer fence changes almost nothing anywhere in this population (fenced and unfenced legs agree to the third decimal on the material rows): the confusion in eq prose is not primarily issuer-side at phrase level. The fence earns its keep only in the chain population, and even there barely (see the chain account).

## Citation anchors

Citation-anchored legs price at citation-form level. **The mining tokenizer does not stem and normalizes all numerals to amt0000/yr0000, so section-level citations are indistinguishable in this token space**: "815-40", "815-15", "470-20" and "480" all realize as asc + amt0000 sequences, and no row in this pricing can express section-level citation precision. Within that limit, citation anchoring is the weaker leg: its best material rows are the same repledged family (.707) and adversary family (.559) as the prose leg, and it produces two of the three strata (new york, revolving credit — citation-adjacent boilerplate in INACTIVE cells). Per-era counts for every row are in the JSON companion.

## Basis note

Lane 11's trace frame (7,992 deduplicated eq cells from register/knowns.csv) differs from this frame (7,570 cells, lane 13 extract of record). Prices here are on the extract of record; the trace's chain observations were folded into the chain population, not re-based. Thirteen of the thirty rated eq leaves in the trace fire zero times on the trace's own frame — the dead verb family — and the corresponding inventory rows here are likewise inert; they are identifiable in the JSON by zero or near-zero bare hits.

## Verdict census

246 material rows. Bare: 246 REJECT. Prose-anchored: 245 REJECT, 1 HOLD-AS-STRATUM. Citation-anchored: 244 REJECT, 2 HOLD-AS-STRATUM. Unfenced legs mirror their fenced counterparts exactly on verdicts. ADOPT: none, on any leg.
