# Derived EFTS query shapes — lane 03 deliverable for lane 02's harvest

**Live-home pointer (duplication-census candidate 4, consolidated
2026-11-29).** The battery (`harvest/` leaf battery, built by
`build_leaves.py`) was built from these shapes and is the shapes'
**live definitional home**: where a shape stands in the battery, the
battery's leaf is the definition of record and this file is its
provenance — the mining evidence the leaf was earned from. New or
changed definitions land in the battery; this file records why a
shape was proposed and what the corpus priced it at. The 21
battery↔shapes duplicate clusters the census counted close on this
pointer: one home, cited from the other side.

Every shape below is traced to a mined distribution in
`mining/full-1000.json` / `verbs-1000.json` / `glue-1000.json`
(1,000 held 10-K bodies, venue runs of record in `mining/full-1000.md`)
or to a priced pass report. Nothing is asserted. Source tags:

- **mined** — the corpus's own n-grams / co-occurrence distributions
- **tag-template** — battery/structures.md's acct-cik sentence
  templates, priced by corpus occurrence
- **generator** — acct-cik's combinatorial generators (BASE×SUFFIX;
  shared_context risk-phrase generator), sampled and priced
- **old** — acct-cik defs/old + BERT-era residue; evidence, not
  authority; earns only by the occurrence printed beside it
- **verb** — the verb family mined by tense/aspect class (owner
  addition); its own sourced family
- **glue** — the context layer for generic hits (owner addition)

Conventions: `docs` = bodies of 1,000 the form fires in; register
splits are register filings fired, own class, A=ACTIVE_YE / I=INACTIVE
/ E=EXITED_YE. NEAR widths are mined per-occurrence distributions;
doc-level precision/recall is the cascade lanes' pricing (cited where
it exists). Hyphenated compounds must be harvested in their hyphenated
surface form — the corpus writes them hyphenated and unhyphenated
phrase forms undercount (`zero cost collars` 0 docs unhyphenated).

## Cross-class (generic) shapes

| shape | source | evidence |
|---|---|---|
| PHRASE `derivative instruments` | mined | 452 docs; subject gate, never a class form |
| PHRASE `derivative financial instruments` | mined | 386 docs |
| PHRASE `derivative contracts` | mined | 197 docs |
| PHRASE `hedging instruments` | mined | 205 docs |
| PHRASE `designated as hedging instruments` | mined | 120 docs |
| PHRASE `not designated as hedging instruments` | mined | 96 docs — fires inside non-designation prose; a form, not a negation |
| PHRASE `cash flow hedges` / `cash flow hedge` | mined | 225 / 165 docs |
| PHRASE `derivative liabilities` / `derivative assets` | mined | 145 / 115 docs; caption-shaped, fires in prose (EQ pass 1 table-transfer) |
| NEAR(instrument, `fair value`, 20) | mined | closest anchor pair family: swap 22% of occ within 20, p50 27; least discriminating — gate, never evidence alone (CP pass 1 P .210 at NEAR25) |
| NEAR(instrument, `notional`, 20) | mined | swap 16% within 20, p50 28; NVY template: notional occ concentrated in 250 docs |
| NEAR(instrument, `designated`, 20) | mined | swap 12% within 20, p50 31 |
| NEAR(instrument, `outstanding`, 20) | mined | tight only for option/warrant (17–18% within 20); diffuse for swap (6%) — do not generalize the pilot's closeness |
| ZERO: zero-lexicon NEAR10 `fair value` | tag-template | 551 docs / 3,061 occ — the common stated-zero shape; NOT guards (`not zero`, `non-zero`) unpriced |
| ZERO: zero-lexicon NEAR10 `notional` | tag-template | 107 docs / 279 occ |
| Template NVY/NVNY (one probe, split at year read) | tag-template | 1,813 occ / 250 docs / 1,379 year-near |
| Template ACT_NV_YEAR, ACT_FV_YEAR | tag-template | 551 / 546 occ, year-dense (465 / 219) — precision shapes |
| Template MAT_FUT_NV, MAT_FUT_FV | tag-template | 429 / 225 occ, 395 / 127 year-near |
| Template BS_LOC | tag-template | 24,076 occ / 935 docs at window scale — ambient; local-read stage only, no EFTS leaf |
| `entered into` (phrase leaf) | verb | 95% of `entered` (14,281 occ / 916 docs) is `entered into`; the leaf is the phrase, not the lemma |
| `designated` present-perfect (`has/have designated`) | verb | register 12 A / 2 I — the strongest verb-class state skew measured |
| `are/is designated` (state form) | verb | 368+149 occ; register 10 A / 3 I |
| `entered into` simple-past | verb | register 25 A / 10 I — ambient across states; does NOT separate current from historical (owner caution confirmed) |
| exit verbs past-passive (`were terminated` class) | verb | register 14 A / 3 I / 2 E — termination language lives inside active filings; Tier-3/ratio-rule material only |
| modal+base (`may enter`, `may use`) | verb | POT marker at sentence level; present in active filings' policy prose (enter modal 6 A / 4 I) — a killer, not a filing read |
| `risk management` | mined | section signature (64% of occ outside Item 7/notes spans); 4% within 20 of swap — never a NEAR operand |

## IR

| shape | source | evidence |
|---|---|---|
| NEAR(`"interest rate"`, `swap`, 6) + flat phrase `interest rate swap(s)` | mined | the carrier family (IR pass 1: NEAR w6 dominates the phrase; register 12/12 ACTIVE + 1/1 EXITED at pass 1) |
| PHRASE `interest rate swaps` / `interest rate swap` | mined | 240 / 223 docs; register A10/I7, A11/I3/E1 |
| PHRASE `swap agreements` | mined | 152 docs; A8/I3/E1 |
| PHRASE `interest rate swap agreements` | mined | 127 docs; A7/I2/E1 |
| Anchor gates: carrier & any-anchor NEAR20; carrier & ≥2 anchors NEAR20 | mined | IR pass 2 frontier: P .973/R .849 and P 1.000/R .779 on the register — anchors earn as gates only |
| PHRASE `forward starting` + forward-starting NEAR | generator/mined | 23 docs unhyphenated + hyphenated mass; IR pass 1 fp 0 — but pass 2: marginal over carrier exactly zero (subset); keep as leaf, expect no frontier gain |
| PHRASE `treasury lock(s)` | mined | 5+6 docs; IR pass 1 zero-fp niche carrier |
| PHRASE `pay fixed` / `receive fixed` | generator | 25 / 22 docs; register-quiet (A0–1) — generator-proposed, occurrence thin |
| Cap/floor leaves (`interest rate cap(s)`, `interest rate floor(s)`, `interest rate collars`) | mined | 45 / 21 / 3 docs — leaves on the instrument terms alone per the owner ruling; separation is cascade combination pricing (IR pass 2: separated cap/floor NOT earns in floor-space only; no separated form adopted as IR evidence) |
| Glue assigner: `interest rate` (phrase) | glue | 62% of accompanied mentions IR-attached — strong assigner at tight width |
| Glue rejected for IR: `rates`, `debt`, `loans`, `borrowings` | glue | 12% / 12% / 7% / 16% IR-attached — promiscuous |

## FX

| shape | source | evidence |
|---|---|---|
| PHRASE `foreign currency forward contracts` | mined | 91 docs; A5/I0 |
| PHRASE `foreign exchange contracts` | mined | 86 docs; A7/I0 |
| PHRASE `foreign currency exchange contracts` | mined | 49 docs; A4/I0 |
| PHRASE `forward currency exchange contracts` | mined | 9 docs; A3/I0 — rare, clean (the register's Stryker phrase) |
| PHRASE `currency swaps` | mined | 28 docs |
| PHRASE `foreign currency derivatives` | mined | 32 docs; A3/I0 |
| PHRASE `foreign currency hedge contracts` | mined | 6 docs; A2/I0 |
| Class-risk phrases `foreign currency risk` / `exchange rate risk` | generator | 150 / 130 docs; A8/I3, A4/I2 — context gates, not evidence |
| Glue assigners: `foreign currency`, `currency` | glue | 55% / 54% FX-attached — strong at tight width |
| Glue rejected for FX: `exchange rate` alone, `euro`, `yen`, `functional`, `translation` | glue | 26–34% FX-attached with heavy generic mass — context only |

## CP

| shape | source | evidence |
|---|---|---|
| NEAR(`commod*`, `designated`, 20) | mined | CP pass 1 panel P .889, 0 register false fires; pass 2 anchor union register-clean in every era |
| NEAR(`commod*`, `notional`, 20) | mined | CP pass 1 P .818, 0 false fires |
| NEAR(`commod*`, `fair value`, 20) | mined | in the pass-2 anchor union (A: 8/11 positives, 0/27 INACTIVE); operand expressibility of the fair-value phrase in EFTS still open |
| Recall pair: `derivative` NEAR15 `commod*`; `commod*` NEAR10 `contract` | mined | CP pass 1 panel R .917 each; A∩R filtered = precision tier P .792/R .792 (pass 2) |
| PHRASE `commodity contracts` | mined | 46 docs; A6/I1; exact phrases P .78–.86 as seeds (pass 1) |
| PHRASE `commodity futures` / `commodity derivatives` / `commodity swaps` / `commodity forwards` | mined | 101 / 26 / 14 / 3 docs |
| PHRASE `zero-cost collar(s)` — **hyphenated form** | mined | unhyphenated 0 docs; the Cummins specimen's form is hyphenated; harvest both, expect the hyphenated to carry |
| PHRASE `forward freight agreements` | mined | 1 doc in this store; the FFA specimen family (12 accessions) is deposited in CP pass 1 — an other-class family, not CP |
| PHRASE `weather derivatives` | mined | 1 doc; other-class specimen (passes, three confirmations) |
| Class-risk phrase `commodity price risk` | generator | 99 docs; A7/I0 — the cleanest CP context phrase |
| Glue assigner: `commodity` | glue | 53% CP-attached — usable at tight width |
| Glue rejected for CP: `gas`, `oil`, `natural gas`, `energy`, `fuel`, `power`, `crude oil` | glue | 3–7% CP-attached, 89–94% generic — business-prose nouns; never assign class from them |

## CR

| shape | source | evidence |
|---|---|---|
| PHRASE `credit default swap(s)` | mined | 28+15 docs; CR pass 1: strict family 34/1,000 bodies, 0/18 register specimen false fires. Register holds **zero positive CR specimens — recall unpriced** |
| PHRASE `credit default` | mined | 41 docs; wider form (40 bodies in pass 1) |
| PHRASE `credit derivatives` | mined | 16 docs / 179 occ |
| PHRASE `basket default swap` | old | old-core material; occurrence inside the strict family's mass — provenance candidate, earns with the family |
| PHRASE `protection contract` | old | old-core material; price with CDS × protection NEAR conjunctions (CR pass 1 candidate set) |
| NEAR(CDS phrase, {`protection sold`, `protection bought`, `notional`}) | mined | CR pass 1 candidate build-ready set |
| NEAR(`reference entity`/`reference obligation`, `credit`) | mined | CR pass 1 candidate |
| PHRASE `credit linked notes` | mined | 1 doc here; CR pass 1: caption compounds DO transfer for CR (table-dominant 3/3) — opposite of CP |
| Class-risk phrase `credit risk` | generator | 716 docs — risk prose, not class evidence (glue: 21% CR-attached, 69% generic) |
| Glue rejected for CR: `credit`, `default`, `counterparty`, `creditworthiness` | glue | 21% / 23% / 2% / 3% CR-attached — the CR glue layer is the weakest of the five classes; class comes from the CDS phrase family or nothing |

## EQ (contracts only — warrants/convertibles are issuer instruments, `eq.issuer` payload, per the boundary ruling)

| shape | source | evidence |
|---|---|---|
| PHRASE family: `equity swaps`, `total return swap(s)`, `equity derivatives`, `equity forwards` | mined | 11 / 5+9 / 14 docs — rare, phrase-tight (EQ pass 1: contract forms fire on 0.1–2.0% of bodies, no INACTIVE specimen fires except through priced mechanisms) |
| PHRASE `warrant liability` / `warrant liabilities` | mined | 57 / 42 docs; A2/I1, A2/I0 — **issuer-instrument** leaves (`eq.issuer`), never EQ keeps |
| PHRASE `warrants outstanding` | mined | 134 docs; caption-shaped (EQ pass 1: fires in prose at 13.0% of bodies) |
| NEAR(`warrant`, `derivative`, mined width 20) / NEAR(`warrant`, level-3 language) | mined | EQ pass 1: separates the issuer specimens cleanly (2/2 vs 0/8) |
| Contamination leaves — never evidence: `stock options` (819 docs, EQ A5/I26), `option pricing model` (350), `monte carlo` (163), `black scholes` (85) | mined/tag-template | VAL_MODEL phrases price as comp/valuation prose; EQ pass 1: every contamination form fires on ACTIVE and INACTIVE alike |
| Class-risk phrase `equity price risk` | generator | 37 docs; 77% of its occurrences sit in Item 7A — a section signature for EQ |
| Glue: `stock` | glue | 69% EQ-attached but 51k accompanied occurrences — assigns EQ to generic `option` mentions 50% of the time by sheer mass; use only with a derivative-context requirement |

## Verb family — cascade pricing notes (pass-3 frontier)

Verbs are diffuse at NEAR widths (best: `hedge` present × swap 22%
within 20; `enter`/`designate` simple-past 8–9%; all else ≤6%) —
they enter the tree as **filing/sentence-scale tense gates**, not
NEAR operands, on the same frontier as the anchor gates:

- KEEP-side skew: designate present-perfect, be-designated state
  forms (register A:I ≈ 12:2, 10:3).
- No verb class eliminates: simple-past entry is ambient (25 A / 10 I);
  exit past-passive sits inside active filings (14 A / 2 E);
  modal+base marks POT sentences inside active filings too.
- Surface-form cost: lemmas use 2–4 live forms each in this corpus
  (entered/enters/enter/entering; designated dominates designate
  4,380:697); `unwind` is corpus-absent (86 occ) — drop it from leaf
  lists, keep in local-read vocabulary only.

## Glue layer — standing verdict

Generic mentions: 179,682; 58% carry no class context within 25
words and stay generic. Nearest-context assignment validates at
11–25% correct on single-active register filings. The only assigners
strong enough to attach class to a generic, at tight width (≤10):
the class phrases themselves — `interest rate` (IR), `foreign
currency`/`currency` (FX), `commodity` (CP), and for EQ `stock` only
under a derivative-context requirement. CR has no trustworthy glue
assigner. Everything else in the glue lists is context colour. This
layer is where panel-vs-EFTS disagreement will concentrate; the
register's disagreement rows should be sampled here first.

## Pre-133 addendum (pass-1 mining over the 487-body pre-2001 store)

Priced in full in `mining/pre2001-pass1.md` (data
`mining/pre2001-pass1.json`); the shapes above are post-2001 shapes
and do not carry into pre-133 unpriced. Era deltas, in brief:

- NEAR 20 stands for notional / fair value anchors (w80 33 / 36);
  the **designated anchor collapses pre-133** (swap × designated
  1.5% within 20, vs 12% post-2001) — designated gates are
  FAS 133+ forms only.
- Era-earned candidate leaves (not yet in the 182): `forward
  contracts`, `futures contracts`, `derivative transactions`,
  `interest rate and currency swaps`, `hedging transactions`.
- Documentation-context family (never evidence): `isda`, `isda
  master agreement`, `master agreement`, `master netting
  agreement`, `netting agreement`; exchange context: `nymex`,
  `cftc`.
- 56 of the 182 leaves never fire pre-2001 (all crypto, the
  dedesignation and AOCI-reclassification families, the CDS
  conjunction family, treasury locks, warrant-liability forms) —
  the full grouped list is the pass-1 report's §3.
