# Lane 11 — Pass 4: the non-use extraction basis for ML / n-gram derivation

Per the owner direction (SPEC §7): with enough gold rows, ML and n-gram
analysis derive the EFTS sets from the gold, features kept as a model or
compiled into control flow. INACTIVE is the register's well-populated
state (818 chain heads, 763 whole-coverage), so this lane's extraction
basis is the programme's deepest. Everything below is priced at class
scope under the lane charter — a pooled price is not a claim. This pass
builds the basis and prices what it can and cannot carry; it adopts no
new form.

## A. The counts frame as numeric features (`pricing/nonuse_mlbasis.py`)

Per-class battery-hit medians over counted filings (INACTIVE vs
ACTIVE_YE heads): ir 865 vs 2,044 · fx 345 vs 861 · cp 5,025 vs 6,212 ·
**cr 0 vs 45** · eq 1,513 vs 2,557. Hit volume separates weakly
everywhere except **cr**, where a near-zero class battery is itself the
spot: cr vocabulary is rare and specific, so an INACTIVE cr row's filing
typically carries no cr hits at all, while every ACTIVE cr filing
carries dozens. For ir/fx/cp/eq the distributions overlap too much for a
count threshold to spot anything — counts are a feature for a model,
not a form. The frame's 20 candidate n-grams price the same way (full
table in `pricing/nonuse-mlbasis-data.json`): presence is common in both
states for every stem except the cr-specific phrases (`credit default`,
`credit derivative`, `credit-linked`), which are near-absent in INACTIVE
cr filings and present in ACTIVE ones.

## B. Mined n-grams from the held bodies (venue)

Run `derivative-nonuse-ngram-20261129-20261129T130344Z` (local-main,
exit 0; readback `…T130629Z`; data
`pricing/nonuse-ngram-probe-data.json`). Method: stem-sentences per
filing, filtered to each class's term window; word n-grams (2–5) priced
by filing presence against the class row's register state. Population:
ir 133 INACTIVE / 74 ACTIVE filings, fx 147/64, cp 151/60, cr 200/13,
eq 183/27.

What the mining shows, class by class:

- **It rediscovers the NU forms.** The purest INACTIVE n-grams are the
  hand-built forms' own vocabulary, fragmented: ir "does not currently
  use" (4 filings, 0 ACTIVE), fx "to date we have not" (4/0), cp "such
  as forward contracts" + "the company may" (4/0 — the NU-4/NU-5
  potential-only and permission families). Extraction over gold
  therefore validates the form set rather than extending it, at this
  corpus size.
- **One candidate family the forms do not name**: fx "to date we have
  not [used]" — a cumulative-history non-use statement (stronger than
  NU-1's present-tense form: it denies any use *ever*, not only in-year).
  Support 4 filings, 0 ACTIVE. Named here as a candidate for the NU-1
  family, not adopted — adoption is a read-level act, and 4 filings is a
  specimen price.
- **cr's basis is absence itself.** Almost no cr-term sentence exists in
  an INACTIVE cr filing; the class's "top" mined n-grams are cross-class
  co-mentions (interest-rate phrases inside sentences that also carry a
  cr term). There is nothing to extract on the cr INACTIVE side because
  the spot is the empty window — consistent with §A's median-0 battery.
  A model learns cr INACTIVE from the *absence* features (class battery
  ≈ 0, no cr n-gram present), which is exactly an absence feature in the
  owner's sense.
- **eq's top n-grams are accounting boilerplate, not non-use**:
  "component of stockholders' equity" (6/0), "cash flow hedges are"
  (5/0) — AOCI language that co-occurs with eq-INACTIVE rows because
  those filings discuss other classes' hedges in the equity statement.
  Priced here as extraction noise: an unguarded miner adopts them, a
  class-scope price exposes them (they fire in the eq *window* of
  filings whose eq row is INACTIVE for unrelated reasons). This is the
  charter's point in mined form — window scope is not class scope
  unless the n-gram's subject is the class.
- **Support is thin for exact n-grams.** The strongest pure feature
  anywhere reaches 6 filings; the NU forms, as regex families over
  stems, carry 35–92 rows. Exact n-grams fragment what the families
  unify ("does not currently use" / "do not currently use" / "not
  currently use" are one form, three n-grams).

## The basis, stated for the derivation step

1. **Feature set**: the NU forms themselves (stemmed pattern families,
   class-scoped, anchor-read) as the categorical features; per-class
   battery-hit counts and the 20 frame n-grams as numeric features;
   cr's absence features (battery ≈ 0, no cr-term sentence) as a
   first-class feature, not a missing value.
2. **Candidate generation**: mined n-grams serve to propose new form
   vocabulary (the "to date we have not" family is this pass's one
   proposal), each candidate then read-priced like a form before it can
   spot anything. Mining proposes; reads dispose.
3. **What a model may not learn from this basis**: pooled features
   (charter), eq-window boilerplate (§B), and any n-gram whose support
   rests on fewer than 3 INACTIVE filings (below the specimen floor the
   probe itself enforced).
4. **Corpus limit**: the held-body corpus is 222 filings; the counts
   frame covers 259. The basis deepens mechanically as lanes deposit
   bodies — the extraction scripts (`pricing/nonuse_mlbasis.py`,
   `pricing/nonuse_ngram_probe.py`) rerun unchanged over a larger store.
