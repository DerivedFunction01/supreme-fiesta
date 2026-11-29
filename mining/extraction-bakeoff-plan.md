# Lane 03 — extraction bake-off plan (commissioned 2026-11-29)

**The call (lane 03, recorded per the commission's either/or): merged.**
The extraction programme is one programme with one pricing harness and
several instruments, not a KMeans pass followed by a separate bake-off:
the bases and the price are identical across instruments, so a merged
programme is what makes the yields comparable. KMeans is instrument 1
(pass 1, `mining/kmeans-pass1.md`); the legs below are passes 2 and 3 of
the same programme. Every instrument emits candidates in the same form
and every candidate prices the same way; the report line per method is
**candidates emitted / candidates surviving price / wall seconds /
cost per surviving candidate**.

## Shared bases

Identical to the KMeans pass. Supervised legs: the two at-floor ACTIVE
cells as full cells (pre-2001 fx 71 gold rows, pre-2001 cp 72) and the
INACTIVE side per class (886 register rows; held-body subset priced,
drops counted). Sub-floor ACTIVE cells stay out of the supervised legs
(specimens, not features — SPEC §7). Unsupervised legs run on the
hit-store spans where they sit, regardless of gold.

**Named dependency (inherited from pass 1):** post-2001 bodies and the
EFTS hit sets are venue-resident — the EQ fixture copy on local-main
(transport down at plan time) and hit shards on both local venues,
with bulk return to `store/efts/` an open coordinator/venue item.
Passes therefore execute where the data sits and return candidates
only; a leg's coverage states which bodies/spans it actually read.

## Shared price (identical for every candidate)

- A candidate is a single leaf (term/phrase), a combination (AND of
  leaves, or a NEAR pair with a width), or a tree path (conjunction of
  leaf firings/negations), targeted at one class and one state.
- Supervised pricing splits each basis, stratified by state, into a
  derivation half and a pricing half (fixed seed, recorded). Candidates
  are derived on the derivation half only and priced on the pricing
  half: per class, precision toward the target state and firing
  support. **Survival cut for this programme's tables: held-out
  precision ≥ .80 with ≥ 3 pricing-half firings** — raw numbers are
  always reported alongside, so class lanes can re-cut at the §4 bar.
- INACTIVE-side (context/absence) candidates price by separation on
  the class's full held register: INACTIVE firings vs ACTIVE firings
  per class; a context shape that fires as often on ACTIVE filings is
  not spotting absence, whatever its cluster said.
- Specimen-emitting legs (PU ordering, isolation forest) have no
  candidate price until lane 13's blind reads land; their table rows
  carry emitted count and cost with survival marked pending-reads, and
  the verified-positive rate joins the table when the reads land.

## Pass 2 — gold legs (one venue job, sklearn venv)

1. **Necessity ranking** — which n-grams are necessary, per class.
   L1-penalized logistic regression and complement Naive Bayes on the
   same TF-IDF n-gram space as pass 1 (identical features, not just
   identical bases); chi-square / mutual-information selection as the
   cheap baseline. Output: ranked term lists per class; top phrases
   (content-edged, not already in the 182-leaf battery) are candidates.
2. **Combination discovery** — which leaves fire together. The 182
   leaves evaluated over the gold units' held bodies (the pass-1 leaf
   evaluator's grammar), then FP-Growth / association rules over the
   firing sets (support / confidence / lift per combination) and a
   depth-limited decision tree (depth ≤ 4) per class on the firing
   features — tree paths are combination candidates in literal
   control-flow form (the owner's keep-or-compile choice, priced).
3. **Window derivation** — PMI collocations over the gold spans:
   term-pair PMI by distance band (≤5 / ≤10 / ≤20 / ≤40 / ≤80), so
   NEAR widths are measured per pair, not fitted by hand. A pair whose
   PMI peaks in a band is emitted as a NEAR candidate at that width.

## Pass 3 — venue-resident legs (run where the hit shards sit)

4. **Vocabulary discovery over the unlabeled store** — NMF topics on
   hit-span TF-IDF (term lists per topic as candidates); HDBSCAN on
   SVD-reduced span vectors for dense families, with the noise share
   reported (noise is a result, not a failure); corpus-trained
   fastText/word2vec nearest neighbours of the per-class seed terms
   (variant/synonym expansion — where the currency/commodity specifics
   grow). No gold needed to discover; the shared price decides.
5. **Draw prioritization for the hunt** — PU learning (gold positives
   + unlabeled hits; Elkan–Noto bagging over a logistic base) and
   uncertainty-ranked active learning, emitting lane 13's draw order
   so readers see the most informative specimens first.
6. **Tail finding** — isolation-forest outliers over hit spans: the
   specimens no vocabulary names (the FTR shape), emitted to lane 13
   as a named anomaly draw.

Named combos the programme expects to price: NMF topics → per-topic
supervised ranking (leg 4 into leg 1's harness); PU ranking → reader
verification → gold growth → L1 extraction on the enlarged basis (the
loop that grows its own basis); leaf-feature tree → compiled cascade
form (leg 2's paths handed to the class lanes as control flow).

## Standing constraints

Venue execution throughout (SPEC §7); decision models only at the
decision stage — every instrument here is an extraction/pricing
instrument over stored text, none decides a filing. Nothing is adopted
from any instrument: candidates go to the owning class lanes (context
families to lanes 09/11, CP frame-vs-instrument material to lane 06)
and are priced again on the lanes' own samples before any register
entry. Mixed/impure structure is reported as a finding about the
vocabulary, never laundered into a candidate.
