# Exhibit targeting from the EDGAR uploads — seed test (lane 02)

Owner direction (coordinator, 2026-11-29): seed the exhibit
targeting from the uploads — the index-resolved EX-13 pairs —
draw candidate phrases from the held exhibit text itself, and
test on EFTS whether the phrases name the specific exhibit
document, counting phrases-to-catch per seed. Runs of record on
local-main: `derivative-exhibit-target-20261130T031704Z`
(round 1, superseded — its derivative class admitted
"forward-looking" / "going forward" as derivative phrases; the
catches stand but the phrase classes do not) and
`derivative-exhibit-target-20261130T032019Z` (round 2, the
record below; derivative class corrected to derivative / swap /
hedg / notional / futures / forward-contract forms). Full
per-phrase JSON in the round-2 run's `target-results.json`.

Query form, for re-derivation: `GET
efts.sec.gov/LATEST/search-index?q="<phrase>"&ciks=<padded>` —
CIK-pinned, no forms filter (the grain verdict's form: exhibit
text answers under the filing's form, never under EX-13).
A catch = a returned hit whose id is exactly
`<parent accession>:<exhibit filename>`. Phrases fire in order
(derivative class first, then exhibit-identifying), stopping at
the catch. Where the primary is held (39092, 1069533, 91419,
31462), candidate phrases are filtered against the primary's
text; the remaining seeds carry no absence filter (named per
seed in the run's rows).

## Results — phrases-to-catch

| seed (CIK) | parent 10-K accession | exhibit document | phrases-to-catch | catching phrase (class) |
|---|---|---|---|---|
| 1069533 | 0001193125-09-253667 | dex13.htm | **1** | "decatherm in September 2009. Currently, futures" (D) |
| 91419 | 0000950123-09-017972 | l36725aexv13.htm | **1** | "or specific customers' financial conditions. DERIVATIVE" (D) |
| 31462 (ADM) | 0001104659-04-006565 | a04-2967_2ex13.htm | **1** | "We enter into contractual arrangements (derivatives)" (D) |
| 49196 | 0000950152-06-001400 | l18143aexv13.htm | **1** | "at fair value, including securities, derivatives," (D) |
| 908255 | 0000950137-04-001801 | c82811exv13w1.txt | **1** | "the use of interest rate swap" (D) |
| 70858 | 0001021408-03-003673 | dex13.htm | **1** | "securities, loans, deposits, debt and derivative" (D) |
| 898171 | 0001193125-11-084958 | dex13.htm | **1** | "represent current mortgage production forward sales" (D) |
| 944745 | 0001193125-12-116392 | d284904dex131.htm | **1** | "has not invested in any derivative" (D, negative form) |
| 39092 | 0000950123-10-061549 | h73755exv13w1.htm | **3** | "FRIEDMAN INDUSTRIES, INCORPORATED 2010 ANNUAL REPORT" (X) |

Every catch hit names the exhibit document in EFTS's own
reporting: id `<accession>:<exhibit filename>`, form "10-K",
file_type "EX-13" / "EX-13.1". No phrase in the test was
inconclusive (every non-catch had total 0 or its full page
returned).

## Reading of the test

- **Every derivative-bearing seed catches at the first
  derivative phrase.** On this seed set the battery's real size
  is one phrase per seed under CIK-pinning — against the
  scoping expectation that many phrases might be needed. The
  bound on that reading: CIK-pinning restricts the field to one
  filer's filings, and the catching phrases recur across the
  filer's other filings (catch totals 1–41); the catch works
  because the hit's document id names the exhibit directly, so
  recurrence costs a page scan, not discrimination. What this
  prices is the seed form — one distinctive derivative phrase
  per exhibit, drawn from its own text, names it. A battery
  sized for unpinned or accession-wide discrimination is a
  larger instrument and is not what was measured.
- **The absence seed is the expensive one, and its cost is
  tokenization, not discrimination.** 39092's exhibit carries
  no derivative phrase (absence verified at capture); its first
  two exhibit-identifying phrases — drawn from the exhibit's
  own header — return total 0 (the header's phrase form does
  not survive EFTS's tokenization), and the third, the
  registrant-name + annual-report form, catches at total 1.
  Exhibit-identifying phrases are the fragile class: the name
  form carries what the exhibit-label form cannot.
- **The standing one-run existence check rides this set** as
  commissioned: its specimen is 1069533 and its phrase family
  is this table's first row's — that phrase returns no hit at
  all when the form dimension is queried with the exhibit type
  (forms=EX-13, a null by construction: EX-13 is a document
  type, not a form; run
  derivative-efts-exhibit-check-20261130T031035Z), while under
  the filing's form the hit names the exhibit document at
  once, tagged file_type EX-13. The existence result and the
  targeting result are the same fact read from the two sides
  of the forms filter.
- **The tenth seed is open, named**: the commission's Brinker
  capture is not among the store's nine exhibits and no Brinker
  text is held at this seat (CIK 703351 has no store capture),
  so no phrases could be drawn from held text for it. It prices
  in this same form when its capture text is supplied to this
  seat or captured under the standing index form.

## Supplement — the designation-words family (owner addition, 2026-11-29)

Run of record: `derivative-exhibit-target-20261130T033509Z`
(round 3; the content battery re-fired identically, catches
unchanged). The designation family fires per seed, CIK-pinned,
in order — "EX-13" then "Exhibit 13" for EX-13 exhibits;
"EX-13.1", "Exhibit 13.1", then "EX-13" for EX-13.1 exhibits —
until the exhibit is named on a returned page.

**Phrases-to-catch by family: content 1 for every
derivative-bearing seed (3 for 39092); designation 1 for all
nine seeds; combination 1 for all nine.** The families tie on
the count and separate entirely on what the catch is worth:

- **Designation words are a recall family, not a
  discrimination family.** Their pages run to totals of 1–47
  across the filer's history and name, beside the target
  exhibit: the filer's other years' exhibits, unrelated
  document types (LETTER and SC 13D/A pages head 31462's
  "Exhibit 13" results), and — the owner's predicted case —
  **the primary itself**: 39092's, 91419's, 908255's, and
  49196's designation pages name the parent 10-K document,
  which carries the designation words in its exhibit index and
  incorporation references. A designation hit therefore does
  not identify which document is the exhibit; it identifies
  the filing family that mentions one. The exhibit is caught
  as one named document among dozens, discriminated only by
  reading the hit's file_type — which is the index route's
  information arriving by another door.
- **The designation forms are individually unreliable.**
  The spelled form fails to name the specimen exhibit at all
  for 91419 and 70858 (their exhibits do not carry the spelled
  phrase "Exhibit 13" in EFTS's text — full pages returned,
  specimen absent, so these are misses, not pagination). The
  bare "EX-13" returns total 0 against 39092's EX-13.1
  exhibit — the hyphenated token does not prefix-match — while
  returning two unrelated EX-13 documents for 908255.
- **Content phrases remain the discriminating family**: they
  name the exhibit at totals of 1–41 with the exhibit itself
  as the hit's document, and for the derivative-bearing seeds
  the catching phrase is the exhibit's own derivative text —
  the battery's purpose. The combination adds nothing on this
  seed set beyond the designation family's rescue of the one
  absence seed (39092: content 3, designation 1), and even
  there the designation catch names the primary on the same
  page, so the rescue is a lead, not an identification.

Priced summary for the battery's design: designation words
belong in the battery as a cheap recall leg whose hits must be
discriminated by a second signal (the hit's file_type, or a
content phrase); standing alone they price at phrases-to-catch
1 with discrimination nil. Content phrases price at
phrases-to-catch 1 (derivative-bearing) with discrimination
carried by the hit's own document identity.

## Supplement 2 — the AND form (owner specification, 2026-11-29)

Run of record: `derivative-exhibit-target-20261130T040359Z`
(an earlier fire, …T035945Z, crashed on a mis-inserted helper
and produced nothing; its record shows the failure and it is
not evidence). The primary construction is now the conjunction:
per seed, pairings fire content-phrase-major — each content
phrase from the seed's battery, in order, ANDed with each of
the seed's designation phrases in order — CIK-pinned, under the
filing's form (forms=10-K), capped at 12 pairings, stopping at
the catch. The single-family results above stand as the
contrast.

**Pairings-to-catch on the AND: 1 for eight of nine seeds; 7
for 39092; no failures.** The conjunction does the work the
specification states — catch totals collapse against both
single families (49196: AND total 1, against content 3 and
designation-page 4; 1069533: AND total 1, against designation
pages of 24–36; 908255: AND total 2):

| seed | content alone | designation alone | AND pairing | AND catch total |
|---|---|---|---|---|
| 1069533 | 1 | 1 (page 24–36) | 1 | 1 |
| 91419 | 1 | 1 (page 33) | 1 | 5 |
| 31462 | 1 | 1 (page 11) | 1 | 8 |
| 49196 | 1 | 1 (page 4) | 1 | 1 |
| 908255 | 1 | 1 (page 9) | 1 | 2 |
| 70858 | 1 | 1 (page 3) | 1 | 3 |
| 898171 | 1 | 1 (page 21) | 1 | 10 |
| 944745 | 1 | 1 (page 25) | 1 | 16 |
| 39092 | 3 | 1 (page 29) | 7 | (name-form pairing) |

- **Why the AND discriminates where the families do not:**
  designation-alone names the exhibit inside a crowd that
  includes the primary (its exhibit index carries the words);
  content-alone names any document carrying the phrase. The
  conjunction requires one document carrying both — the
  primary's index carries the designation but not the exhibit's
  derivative sentences, and other documents carrying the
  content phrase do not carry the designation in the same
  document. The surviving hit is the exhibit, at totals of
  1–16 across the filer's whole history.
- **39092's AND catch is the absence seed locating itself:**
  pairings 1–6 conjoin the designations with the exhibit-label
  phrases and return 0 (the tokenization failure of the label
  forms, unchanged); pairing 7 conjoins the first designation
  with the registrant-name phrase and catches. Even an exhibit
  with no derivative content is AND-locatable when a
  non-derivative content phrase from its own text is in the
  battery — the battery's content family is not restricted to
  derivative phrases for the locating office.
- **The expected failure shape does not occur in this seed
  set.** An exhibit whose own text carries no designation
  words would fail every pairing; all nine seed exhibits carry
  their hyphenated designation token in their own text (that
  is also why designation-alone named each exhibit somewhere
  on its crowded page). The failure shape prices as a property
  of the exhibit population when it occurs, not as a battery
  defect, exactly as the specification holds — and the hit's
  file_type remains the after-the-fact discriminator the grain
  record establishes, for any hit the AND returns beside the
  target.

Priced summary, amended: **the locator is the AND** —
designation × content, under the filing's form — at
pairings-to-catch 1 for derivative-bearing exhibits carrying
their designation, with the single families retained as
contrast and as the battery's phrase sources. Neither family
alone is the locator.

Adoption of any EFTS-side exhibit form remains the register's
act via lane 13; this record prices the seed form only.

## Supplement 3 — result-set reporting (owner goal statement, 2026-11-29)

The deliverable restated: not hit/miss on the specimen, but the
composition of the result set — per seed and per series, every
entry EFTS returns (document identity as EFTS names it: id,
form, file_type), whether the exhibit is among them, and
whether the primary stands beside it as its own entry when a
series matches both. Three series per seed: the catching AND
pairing (Supplement 2's form), the first content phrase, the
first designation phrase. Run derivative-exhibit-resultsets-
20261130T074846Z (an earlier fire, …T040842Z, is void entire —
every request failed on a browser-style User-Agent with a
pinned Host header, totals null throughout; cured to the
battery's declared UA and re-fired).

**The exhibit stands as its own entry in 27 of 27 series.**
Every seed, every series: the exhibit document is present in
the returned set, at positions 1–34. AND-series totals run
1–16 with the exhibit at position 1–8; content-series totals
1–41, exhibit at 1–34; designation-series totals 3–33,
exhibit at 1–20.

**Beside the primary: EFTS result sets are document-grained
at the entry level — a series that matches both documents of
a filing returns both as distinct entries, never collapsed
into the filing.** In 2 of 27 series the seed filing's own
primary stands beside its exhibit: 91419's designation series
(own-accession entries: the EX-13 and the 10-K primary) and
39092's designation series (the EX-13.1 and the 10-K
primary). In the remaining 25 series the own-accession
entries number exactly one — the exhibit alone: the AND and
content series match the exhibit document and not the
primary, so the exhibit stands beside other filers' documents
and other years' exhibits (the designation series' sets run
to 24–33 entries of EX-13 / EX-13.1 / 10-K documents across
the filer's history), never beside a collapsed filing entry,
because no filing-level entry exists in the set to collapse
into.

Per-seed sets (total / returned / exhibit position; own-
accession entries):

- 1069533 — AND 1/1 @1 (EX-13); content 2/2 @1 (EX-13, ARS);
  designation 24/24 @14 (24× EX-13).
- 91419 — AND 5/5 @2 (5× EX-13); content 6/6 @4 (EX-99.2,
  5× EX-13); designation 33/33 @15 (15× 10-K, 18× EX-13;
  own accession: EX-13 + primary).
- 31462 — AND 8/8 @2 (8× EX-13); content 27/27 @2 (8× EX-13,
  4× EX-13.1, EX-99.1, 11× 10-K, 3× ARS); designation 11/11
  @3 (11× EX-13).
- 49196 — AND 1/1 @1 (EX-13); content 3/3 @2 (2× EX-13.1,
  EX-13); designation 4/4 @1 (4× EX-13).
- 908255 — AND 2/2 @2 (2× EX-13.1); content 3/3 @3 (EX-99,
  2× EX-13.1); designation 9/9 @6 (8× EX-13.1, 10-K).
- 70858 — AND 3/3 @2 (3× EX-13); content 34/34 @23 (24×
  10-Q, 5× 10-K, 3× EX-13, 2× EX-99.1); designation 3/3 @1
  (3× EX-13).
- 898171 — AND 10/10 @7 (10× EX-13); content 41/41 @34
  (31× 10-Q, 10× EX-13); designation 21/21 @20 (21× EX-13).
- 944745 — AND 16/16 @8 (16× EX-13.1); content 19/19 @14
  (3× EX-13, 16× EX-13.1); designation 25/25 @8 (18×
  EX-13.1, 6× 10-K, EX-13).
- 39092 — AND 1/1 @1 (EX-13.1); content 1/1 @1 (EX-13.1);
  designation 29/29 @5 (26× EX-13.1, 3× 10-K; own accession:
  EX-13.1 + primary).

Both questions the test posed are answered in the
affirmative, in the strong form: a phrase series can target
the exhibit — the AND series returns it at position 1–8 in
sets of 1–16 — and where a series matches both documents of
the filing, the exhibit stands as an entry beside the
primary's own entry, each under its own document id and
file_type.
