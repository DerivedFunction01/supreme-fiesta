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
  is this table's first row's — under forms=EX-13 that phrase
  returns no hit at all (run
  derivative-efts-exhibit-check-20261130T031035Z), while the
  unfiltered form names the exhibit document at once. The
  existence result and the targeting result are the same fact
  read from the two sides of the forms filter.
- **The tenth seed is open, named**: the commission's Brinker
  capture is not among the store's nine exhibits and no Brinker
  text is held at this seat (CIK 703351 has no store capture),
  so no phrases could be drawn from held text for it. It prices
  in this same form when its capture text is supplied to this
  seat or captured under the standing index form.

Adoption of any EFTS-side exhibit form remains the register's
act via lane 13; this record prices the seed form only.
