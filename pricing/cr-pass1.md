# Lane 14 (CR cascade) — pass 1: credit-class phrase pricing on the prose population

Findings first. Execution of record: venue job `derivative-cr-pass1b-20261128`,
run `derivative-cr-pass1b-20261128-20261129T021521Z` (local-main / msi-hx18,
caller `derivative-user:cr-pass1`, exit 0), script `pricing/cr_census.py`.
Readbacks: runs `…rb1-20261128-20261129T021918Z`, `…rb2-20261128-20261129T022001Z`,
`…rb3-20261128-20261129T022023Z`.

## Headline

- Credit-derivative evidence is genuinely sparse in 10-K prose: the strict
  phrase core ("credit default swap(s)") fires in 34 of 1,000 fixture bodies
  (40 for the wider "credit default" form); snippet-classified
  position-bearing documents number ~8–10 (~1%). The class is not absent —
  it is concentrated in insurers, banks, and mortgage names.
- Noise ratio ~100:1: bare "credit" occurs 55,516 times in prose across 908
  documents; the whole strict family totals ~460 prose occurrences. Every
  false-friend family individually out-fires the entire true family
  (credit risk 732 docs, credit facility 572, credit loss 500, letter of
  credit 496, credit agreement 466).
- Register agreement: the staged register snapshot carried **20 CR rows
  (18 INACTIVE, 2 UNRESOLVED, 0 ACTIVE_YE)**. No battery-strict or mined
  positive pattern fired in any of the 20 — specimen false-positive rate
  0/18 on verified negatives. Bare soft forms fired in 6/18 INACTIVE
  specimens, exactly their false-friend shapes.
- Recall cannot be priced in this pass: the register holds zero positive CR
  specimens and the oracle panel has no credit flag. What would price it is
  named at the end.

## Venue failure and fix (records)

First fire (`derivative-cr-pass1-20261128-20261129T015741Z`) failed at upload
of the first file: the local forwarder on 127.0.0.1:2222 closed the
connection — the forwarder process had died and was relaunched at 01:58Z.
Pin verified correct (port 3130; not the pin-corruption class). A gap re-fire
(`…T020251Z`) then failed warmup on all 3 attempts: four lanes were pushing
concurrent 151 MB fixture uploads through the single forwarder, and new
connections closed intermittently fleet-wide (the IR lane's second fire
failed identically at 02:06Z; EQ's earlier fire and CP's readback got
through between failures — the venue itself stayed up, EQ's run executing).
Payload fix: the re-fire of record (`derivative-cr-pass1b`) uploads only the
script and register snapshot (13 KB + 93 KB) and adopts a venue-side copy of
the fixture store from a sibling lane's run dir — the shared programme input,
byte-identical by construction — gated by an integrity assertion
(`integrity_check` ok, 1,000 cases / 1,000 blobs). The assertion rejected one
truncated sibling copy (malformed image) and accepted the EQ lane's verified
copy. The slim fire dispatched in ~30 s and completed exit 0.

## Census (1,000 fixture bodies; prose/table split by `<table>` segmentation)

Era denominators (by report year): pre-133 = 1, FAS 133 = 212, FAS 161 = 157,
offsetting = 225, ASU 2017-12 = 405. The population is recent-skewed and
carries effectively no pre-133 documents; no era claim is made for pre-133.

| form | docs | prose docs | table docs | eras (docs) |
|---|---|---|---|---|
| credit default (bare, strict) | 40 | 33 | 15 | 133:3, 161:13, off:8, asu:16 |
| "credit default swap(s)" (= cds_phrase = default swap = credit swap bare) | 34 | 28 | 14 | 133:3, 161:12, off:6, asu:13 |
| credit derivatives (bare) | 19 | 15 | 10 | 133:2, 161:7, off:4, asu:6 |
| CDS acronym (bare) | 10 | 9 | 3 | 133:1, 161:3, off:2, asu:4 |
| CDX (bare) | 5 | 5 | 1 | 161:2, off:2, asu:1 |
| reference entity/obligation | 4 | 3 | 2 | 133:1, 161:2, off:1 |
| credit-linked note(s) | 3 | 1 | 3 | 161:1, off:2 |
| protection buyer/seller/sold/bought | 3 | 3 | 1 | 161:2, asu:1 |
| basket default | 1 | 1 | 0 | 161:1 |
| first-to-default | 1 | 1 | 1 | 161:1 |
| iTraxx | 1 | 1 | 0 | off:1 |
| Markit CDX / nth-to-default / credit tranche / LCDS | 0 | — | — | — |
| credit protection (soft) | 18 | 17 | 2 | 133:3, 161:4, off:5, asu:6 |
| credit event (soft) | 18 | 14 | 5 | 133:2, 161:6, off:5, asu:5 |
| total return swap (soft, phrase) | 11 | 11 | 5 | 133:1, 161:3, off:1, asu:6 |
| single name (mined) | 10 | 9 | 4 | 133:1, 161:3, off:4, asu:2 |
| synthetic CDO (mined) | 3 | 3 | 1 | 161:3 |
| credit-linked (bare, mined) | 3 | 1 | 3 | 161:1, off:2 |
| default protection (mined) | 2 | 2 | 0 | 161:2 |
| credit index (soft) | 2 | 1 | 1 | 161:1, off:1 |
| recovery rate (soft) | 37 | 35 | 9 | 133:1, 161:9, off:9, asu:18 |
| credit spread (ambiguous) | 124 | 121 | 17 | 133:14, 161:24, off:32, asu:54 |
| total return (bare, soft) | 315 | 301 | 49 | 133:40, 161:56, off:94, asu:125 |
| CDO phrase (adjacent class) | 52 | 50 | 21 | 133:7, 161:18, off:18, asu:9 |

The four 34-doc rows have identical counts on every split and era — read as
the same document set (inference from identical marginals, flagged as such);
"credit default" bare adds 6 documents where the swap word is not adjacent
(counterparty-default and definitional contexts among them).

## Snippet classification (first-snippet samples, read in full)

Position-bearing specimens found in the fixture population (accessions;
candidates for lane-13 adjudication into the register — none is a register
row today):

- `0001047469-11-001286` (FY2010): the population's richest CR filer —
  "In selling protection with CDS, the Company sells credit protection on an
  identified single name, a basket of names in a first-to-default ("FTD")
  structure or a specific tranche of a basket, or credit derivative index",
  plus a CDS notional-by-credit-rating table. Carries nearly every strict
  form.
- `0001193125-11-050049` (FY2010): definitional credit-derivatives section
  ("a contract between a seller (guarantor) and buyer (beneficiary) of
  protection against the risk of a credit event occurring on a set of debt
  obligations issued by a specified [reference entity]") and "sold unfunded
  protection in synthetic collateralized debt obligations, typically for the
  most senior tranche".
- `0000950149-04-000152` (FY2002, FAS-133 era): "default swaps. At
  December 31, 2002, the gross carrying amount of the contracts sold was a
  $52 million liability… those swaps in which it sold protection" — earliest
  position specimen.
- `0000874766-14-000007` (FY2013): insurer — "credit default swaps that
  reference [single names]… notional amounts of $190 and $384" inside its
  derivative positions; also carries the iTraxx hit (European sovereign
  exposure discussion — mention-grade).
- `0001193125-11-045404` (FY2010): bank — "CREDIT DERIVATIVES. [The bank]
  has both bought and sold [credit derivatives]" section heading form.
- `0001193125-14-080397` (FY2013): financial guarantor — insurance of credit
  default swap contracts, CDS commutations, payments "due to the occurrence
  of a [credit event]" under CDS contracts. Position-bearing in guarantor
  form.
- `0001628280-19-000598` and `0001628280-21-002510` (FY2018 / FY2020):
  mortgage name — "buying protection within the CMBX", "long position
  (referred to as selling protection) or short position (referred to as
  purchasing protection) on the respective basket of commercial
  mortgage-backed securities… 'pay-as-you-go' contract". **CMBX protection
  is a mined CR form the battery does not carry.**
- `0000037808-20-000004` (FY2019): "Credit Risk Contracts. We purchase and
  sell [credit risk contracts]" — mortgage-banking credit-risk-transfer
  form; single specimen, carried as a probe.
- Risk participation agreements: `0001140361-18-011238`,
  `0001504008-24-000006` — banks purchasing/selling credit protection on
  loan participations via RPAs. A bank CR form absent from the battery;
  class boundary noted (credit-risk transfer, disclosed alongside
  derivatives) — candidate, priced on two specimens only.

Non-position shapes priced in the samples: CFTC/regulatory discussion of
credit default swaps (`0000950170-22-002013`, `0000950170-25-023983`);
pension plan-asset footnotes listing credit default swaps among derivative
types (`0000026172-17-000007`, `0001047469-04-007369`,
`0001047469-10-001435`); accounting-standard citations (FSP FAS 133-1 /
FAS 161's own "sellers of credit derivatives" title language);
counterparty-default risk prose.

## Per-form verdicts

Build-ready candidate set (doc-level CANDIDATE leaves + priced conjunctions):

- LEAF: phrase "credit default swap(s)" — 34 docs, register FP 0/18.
  Population precision is mixed (positions, plan-asset lists, regulatory
  mentions all present in sample), so the leaf alone is a candidate tier,
  not a position verdict.
- CONJUNCTION (NEAR): the CDS phrase NEAR {sold protection, bought/
  purchased protection, protection sold} — every sampled doc carrying a
  protection-role form is position-bearing (3/3 docs, incl. the CMBX pair
  under the mined form below).
- CONJUNCTION (NEAR): CDS phrase NEAR notional — the position tables'
  shape (1047469, 874766 specimens).
- LEAF: "reference entity / reference obligation" NEAR credit — 4 docs,
  2 confirmed position docs in sample, 1 guarantor-adjacent, 1 generic.
- MINED LEAF: CMBX NEAR protection — 2 docs, both position-bearing;
  battery-absent.
- MINED CANDIDATE: "risk participation agreement" NEAR credit protection —
  2 bank specimens; boundary-noted.
- COUNT-tier only: "credit derivatives" bare (19 docs) — standard-citation
  and definitional contexts dominate its sample; usable as accumulation
  input, never a standalone leaf.

Priced and rejected as bare forms: total return bare (315 docs — the
Item 5 stock-performance graph, "cumulative total shareholder return", is a
structural false friend in nearly every 10-K); total return swap for CR
(11 docs — sampled underlyings are equity/deferred-compensation; CR use
requires a credit-reference conjunction not yet priced); credit spread
(124 — valuation inputs, loan pricing grids); recovery rate (37 — OTTI /
IBNR / CLO-test assumptions; one valuation-input use of CDS spreads);
credit event bare (18 — ~3/18 position-grade; contingent-feature and
legal-trigger contexts dominate); credit protection bare (18 — ~1/3
position-grade, ECOA/consumer-credit boilerplate a named false class; the
NEAR-verb form is the carry-forward); CDS acronym standalone (≥6/10 false:
Canadian Depository for Securities, Corporate Development Services,
clinical decision support, Cellular Distribution System); CDX bare
(substring falses in sample); single name bare (branding/compensation
contexts dominate; its true shape is NEAR(single name, credit default
swap)); default protection (0/2 — mortgage insurance and tranche
subordination); CDO phrase (52 — cash holdings and "no exposure"
statements, not derivative positions; the synthetic subset is captured by
the protection conjunction); synthetic CDO bare (1/3 position).

Zero-fire battery forms (no population evidence either way): Markit CDX,
nth-to-default, credit tranche, LCDS. They stay untested probes for a
financial-heavy population, not priced leaves.

## Table-transfer test

Table-shaped caption compounds do fire in prose, and the traffic runs both
ways: the strict phrases appear inside tables as row captions (credit
default bare: 15/40 docs carry table hits; credit-linked notes are
table-dominant, 3/3 docs; the archetype CDS notional-by-rating table sits
in `0001047469-11-001286`), and the same literal phrases appear in prose
definitions and position statements (28/34 CDS-phrase docs in prose). A
prose-priced phrase set therefore transfers to table captions without
re-form, and table captions add documents prose alone misses
(credit-linked notes: 2 of 3 docs are table-only).

EFTS-expressibility: every build-ready form above is a literal PHRASE leaf
or a binary NEAR(phrase, anchor) with anchors {protection sold/bought,
notional, credit} — all expressible as flat EFTS leaves. What does not
transfer is acct-cik's generated regex machinery itself: lookbehind forms
(e.g. single-name's credit-after-single-name construction) and verb-object
patterns with unbounded intervening material have no EFTS form and must be
decomposed — the census prices the decomposed forms, and they price
differently (single-name bare is mostly false; its priced form is the
NEAR conjunction).

## "Other"-class specimens (explicit derivative usage outside the five classes)

- Weather derivatives: `0001193125-06-043961` (FY2005) — a reinsurer whose
  product prose offers "weather derivatives and credit protection…
  structured reinsurance of property and casualty risks, weather
  derivatives". Confirmed other-class specimen.
- Variance swaps: `0001376986-25-000056` (FY2024) — valuation prose listing
  "other swaps such as equity index swaps and [variance swaps]" among
  instruments priced from the swap curve; mention-grade (fund valuation
  policy), recorded as a weak specimen.
- Inflation swaps: `0001628280-23-005839` (FY2022) — interdealer broker
  product table; product-line evidence, not own positions. Weak specimen.
  A second hit (`0000029644-26-000085`) could not be confirmed from its
  first snippet.
- Freight derivatives: 2 documents hit (`0000823277-16-000065`,
  `0001193125-12-304472`); neither first snippet evidences freight
  derivative usage — unverified hits, not specimens.
- Zero hits: longevity, volatility swap, emission, dividend swap, property
  derivatives, catastrophe derivatives.

No catch-all set is proposed; the weather specimen is a single-firm
reinsurance product line, priced as a specimen only.

## What this pass cannot price, and the population that would

Recall is unpriced: zero positive CR specimens exist in the register
(20 rows: 18 INACTIVE, 2 UNRESOLVED), and the panel carries no credit flag,
so no instrument can be measured against CR truth for misses. The fixture
population's positives concentrate in financial names that the renderer
sample happens to hold. To price recall: (1) lane-13 adjudication of the
nine position-bearing accessions named above into the register (deposited
here as candidates); (2) the lane-02 EFTS harvest population with
financial-sector strata (banks, insurers, mortgage names), where the
zero-fire battery forms also get their first real test; (3) the pre-2001
fixture draw for the FAS-133-era leg — this population holds one pre-133
document, so the era where the `0000950149-04-000152` specimen sits is
otherwise unmeasured.
