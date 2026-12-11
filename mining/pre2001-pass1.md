# Lane 03 — pass-1 mining over the pre-2001 fixture store (487 bodies)

Findings first. This is the era pass the full-store run could not make:
the 1,000-doc store held **1 pre-133 doc**, so every pre-2001 number in
`mining/full-1000.md` was unmined. This pass mines lane 02's pre-2001
store (487 captured bodies, FY1996–2000) with the same machinery, plus
era forms that machinery cannot carry, and prices the current battery
— all **182 lane-02 leaves** — against the era. Data:
`mining/pre2001-pass1.json`, `mining/verbs-pre2001.json`,
`mining/glue-pre2001.json`; script `mining/mine_pre2001.py`.

**Headline results.**

- The era's tight anchor is **notional, not designated**: swap ×
  notional runs 20.2% of occurrences within 20 words (w80 33), while
  swap × designated runs **1.5%** within 20 — against 12% in the
  post-2001 store. Designation language is a FAS 133 artefact; every
  designated-anchor gate and NEAR form priced post-2001 **loses its
  recall pre-133** (leaf `ir.near_swap_designated`: panel-IR recall
  .05). NEAR 20 stands as the default width for the anchors that exist
  in the era (notional w80 33, fair value w80 36).
- **126 of 182 leaves fire** in the era; the 56 that never fire are
  named in §3 and are almost all later-era forms (all 19 crypto, the
  dedesignation family, the AOCI-reclassification family, the CDS
  conjunction family) — the battery's era boundary is now measured,
  not assumed.
- The era has its own subject vocabulary: `financial instruments`
  (454/487 docs), `forward contracts` (157 docs, panel agreement .79),
  `futures contracts` (181, .68), `derivative transactions` (68, .81),
  `interest rate and currency swaps` (29, .86). None of these is a
  lane-02 leaf today; §7 lists the promotion candidates.
- Campbell's ≥20 line does not transfer, measured: on a
  deriv-/hedg-/swap-token density, panel users sit at p50 52 while
  panel non-users sit at p50 10 — but 52 of 268 panel-0 docs also pass
  a ≥20 density and 47 panel-0 docs carry **zero** subject tokens.
  The era calibrates from its own distribution (§1).
- ISDA / master-agreement vocabulary is **documentation context** in
  this era exactly as the owner's doctrine states: `master netting
  agreement` fires in 21 docs (19 panel-user), `isda` in 13 (11
  panel-user), `netting agreement` in 26 (23) — strongly associated,
  never a position statement. Context role, not evidence (§5).

## Execution of record (venue rule held; no local execution)

Store: `store/pre2001/fixture.sqlite`, sha256 `306e5868…eaec`
(post-correction store, lane 02's re-pointings landed), 487 cases /
464 blobs, verified venue-side before mining.

| run | run id | venue | wall | result |
|---|---|---|---|---|
| pass-1 (anchors/n-grams/templates/leaves/raw forms) + verbs + glue | `derivative-mining-pre2001-20261129-20261129T122440Z` | hp-envy (shape local-hp) | 233 s + 6 s + 47 s | 487 docs, 0 failures, 26.4M tokens |

Two MSI (local-main) dispatches failed at upload before this fire
(`…T121113Z` fixture upload, `…T121336Z` small-file upload — SSH
connection closed at the forwarder, port 2222; pin verified :3130):
the transport was down, so the job spilled to hp-envy per the
commission's route order and completed whole there. First hp fire
(`…T121425Z`, also complete) carried a leaf-parser defect — TERM
operands split on ` OR ` tokenized the word `or` itself, firing every
OR-term leaf in every doc; caught against the crypto leaves (bitcoin
in FY1997 filings), fixed in `mine_pre2001.py`, re-fired as the run
of record above. Only the second run's outputs are deposited.

## 1. Corpus and its own density calibration

487 docs by manifest fiscal year: 1996: 97, 1997: 101, 1998: 96,
1999: 99, 2000: 94. Strata: continuity_panel0 224, continuity_panel1
121, era_user 98, panel_nonuser 44. Panel flags (458 distinct
accessions; §8 caveats): user 199/259, IR 164, FX 115, CP 183 among
flagged rows. Subject tokens (derivat-/hedg-) appear in 436/487 docs.

Density (deriv-/hedg- stems + swap tokens per doc), split by panel
user: users p50 52 / p90 157 / max 348, 195/219 at ≥20, 2 at zero;
non-users p50 10 / p90 40, 52/268 at ≥20, 47 at zero. A ≥3 density
catches 217/219 users and 200/268 non-users — density alone separates
nothing in this era; it is a sampling stratum, not a threshold, and
the imported ≥20 calibration is discharged for pre-133.

An era-internal ramp is visible in the vocabulary itself:
`derivative instruments` fires in 22 docs in FY1996, 28 in FY1997,
then 69 / 87 / 88 in FY1998–2000 — the phrase is a late-era form
(SFAS 133 issued June 1998, early-adoption and anticipation prose),
and FY1996–97 must be mined on the era's earlier forms
(`financial instruments`, `forward/futures contracts`), not on it.

## 2. NEAR widths and anchors, pre-133

Per-occurrence nearest-anchor distances, whole document (the era's
segmentation is notes-dominated, §6, so sections are not pooled
separately here):

| pair | n | % within 20 | width for 80% of ≤50 mass |
|---|---|---|---|
| swap × notional | 4,720 | 20.2% | 33 |
| swap × fair value | 5,420 | 12.0% | 36 |
| swap × matured-family | 5,420 | 10.9% | 38 |
| swap × outstanding | 5,420 | 8.2% | 38 |
| swap × counterparty | 4,184 | 7.7% | 38 |
| swap × settled-family | 5,332 | 3.4% | 39 |
| swap × designated | 5,226 | **1.5%** | 39 |
| option × outstanding | 36,826 | 13.4% | 34 |
| future × fair value | 19,254 | 3.2% | 38 |
| future × notional | 11,764 | 2.0% | 39 |

`designated` occurs in 397 docs — the word exists pre-133 — but it
does not sit near instruments: it lives in policy and
future-standard prose. The anchor is present as vocabulary and
absent as a proximity form; both halves are the finding.

## 3. The 182-leaf battery priced in the era

Doc counts over 487 bodies; panel agreement = share of flagged docs
fired that the panel flags for the leaf's own class; panel recall =
panel-positive docs fired / panel-positive docs flagged. The panel
is the loose 20-hit oracle — agreement is reported as agreement,
never as precision (pre-133 panel-0 is weak evidence by the era
brief). The adjudicated split (§4) is the ground-truth read where it
exists.

Strongest carriers, by class:

| leaf | docs | panel agree | panel recall |
|---|---|---|---|
| ir.near_ir_swap | 203 | .73 | .79 |
| ir.irs_pl (`interest rate swaps`) | 168 | .78 | .70 |
| ir.near_swap_notional | 140 | .76 | .56 |
| fx.near_currency_forward | 169 | .67 | .86 |
| fx.currency_swaps | 70 | .83 | .44 |
| fx.cross_currency | 10 | 1.00 | .08 |
| cp.near_comm_fv | 145 | .87 | .62 |
| cp.commodity_derivatives | 47 | 1.00 | .23 |
| cp.near_comm_notional | 60 | .93 | .28 |
| cp.commodity_futures | 101 | .84 | .42 |
| gen.hedging (term) | 368 | .54 (user) | .90 |
| gen.notional (anchor) | 243 | .72 (user) | .80 |

**56 leaves never fire.** Grouped, with the era reading:

- **All 19 crypto leaves** — the era predates the vocabulary;
  expected, now measured (0 docs, every form).
- **Dedesignation family (5)**: `dedesignated`, `dedesignation`,
  `discontinued hedge accounting`, `no longer designated`,
  `dedesignated NEAR hedge` — a FAS 133-accounting family; the
  concept does not exist pre-133.
- **AOCI-reclassification family (3 of its leaves)**: the
  `reclassified(s) out of accumulated other comprehensive income`
  hard forms — 0 docs (the generic `accumulated other comprehensive
  income` phrase does fire, 137 docs, as pension/translation prose
  as often as not).
- **CR conjunction family (11)**: CDS NEAR notional/protection/
  reference-entity forms, `credit-linked note(s)`, `basket default
  swap`, `protection contract`, `cds index` — the CDS market's
  disclosure vocabulary postdates the era. The CDS phrase family
  itself barely fires: `credit default swaps` 3 docs,
  `credit default swap` 1, `credit derivatives` 10.
- **Later-era single forms**: `treasury lock(s)` (0 — against 11
  docs post-2001), `forward-starting swap` hyphenated (0;
  unhyphenated 1), `non-deliverable forward` (0), `foreign currency
  hedge contracts` (0), `zero-cost collar` in all three forms (0
  hyphenated docs; 2 docs for the plural hyphenated leaf — CP's
  Cummins-era form is not a pre-133 form), `total return swap(s)`
  (0), `equity forwards` (0), `warrant liability/ies` and
  `warrant NEAR derivative` (0 — the issuer-instrument vocabulary
  is a later era's), `forward freight agreements` (0), the two
  `gen.zero_*_nil/none` NEAR forms (0–1 docs; the era writes its
  zeros differently, §6), CR participation plurals (0; singular
  `risk participation` fires in 2).

Leaves that fire but carry the era badly: `gen.designated` (397
docs, panel-user agreement .51 — ambient), `gen.cash_flow_hedges`
(15 docs, recall .05 — the hedge-accounting phrase family is
post-133), `ir.near_swap_designated` (16 docs, §2).

## 4. Adjudicated-subset pricing (the ground-truth slice)

71 of the 487 filings are already in the register with adjudicated
rows (356 rows, all five classes — lane 13's pre-2001 build). On
that subset the carriers price against adjudication, not the panel:

- IR: `ir.near_ir_swap` fires in 42 adjudicated IR filings — 35
  ACTIVE_YE / 4 INACTIVE / 1 EXITED_YE / 2 UNRESOLVED (the Heinz
  FY1996 anchor case). `ir.irs` 35 A / 3 I. `ir.near_swap_notional`
  24 A / 2 I.
- CP: `cp.near_deriv_comm` 34 A / 3 I / 1 E; `cp.near_comm_fv` 20 A /
  1 E; `cp.commodity_derivatives` 11 A / 0 I.
- FX: `fx.near_currency_forward` 30 A / 1 I; `fx.near_currency_swap`
  22 A / 2 I; `fx.currency_swaps` 14 A / 0 I.
- CR: `cr.credit_derivatives` fires on 5 adjudicated CR ACTIVE_YE
  filings and no INACTIVE one in the subset — the era's only CR
  carrier with an adjudicated price; `cr.cds_acronym` fires on 9
  CR-INACTIVE filings against 1 ACTIVE (the acronym is bank/counter-
  party prose in this era, a stripper candidate, not a carrier).
- EQ: `eq.equity_swaps` 6 A / 0 I; contamination holds its shape —
  `eq.stock_options` fires on 64 EQ-INACTIVE filings against 8
  ACTIVE.

Small-n throughout (positives per class 27–46): these splits rank
forms; they do not close any form at the bar.

## 5. Era vocabulary earned (not in the battery)

Candidate census, token-form phrases plus the raw-text census for
digit/hyphen forms the alpha tokenizer drops (labelled raw):

| form | source | docs | occ | panel-user split |
|---|---|---|---|---|
| `financial instruments` | era | 454 | 3,564 | 218 user / 236 non |
| `futures contracts` | era | 181 | 903 | 123 / 58 |
| `forward contracts` | era | 157 | 999 | 124 / 33 |
| `derivative transactions` | era | 68 | 220 | 55 / 13 |
| `hedging transactions` | era | 64 | 98 | 45 / 19 |
| `interest rate and currency swaps` | era | 29 | 195 | 25 / 4 |
| `swap transactions` | era | 24 | 61 | 19 / 5 |
| `foreign currency contracts` | era | 37 | 124 | 22 / 15 |
| `commodity futures contracts` | era | 39 | 124 | 22 / 17 |
| raw: `off-balance-sheet` | raw | 112 | 382 | 78 / 34 |
| raw: `off-balance-sheet risk` | raw | 52 | 80 | 36 / 16 |
| raw: `notional amount(s)` | raw | 154 | 681 | 111 / 43 |
| raw: `master netting agreement` | raw | 21 | 49 | 19 / 2 |
| raw: `netting agreement` | raw | 26 | 72 | 23 / 3 |
| raw: `master agreement` | raw | 18 | 58 | 11 / 7 |
| raw: `isda` | raw | 13 | 37 | 11 / 2 |
| raw: `isda master agreement` | raw | 5 | 8 | 4 / 1 |
| raw: `financial accounting standards board` | raw | 273 | 470 | 128 / 145 |
| raw: `sfas 133` | raw | 86 | 310 | 41 / 45 |
| raw: `sfas 107` | raw | 9 | 15 | 5 / 4 |
| raw: `sfas 119` | raw | 3 | 3 | 3 / 0 |
| raw: `nymex` | raw | 48 | 207 | 31 / 17 |
| raw: `cftc` | raw | 21 | 192 | 10 / 11 |

Readings: `financial instruments` is the era's subject phrase —
SFAS 107's title language — ambient across states (a subject gate,
never class evidence). The SFAS cites are context, not use: SFAS 133
is *discussed* in 86 pre-2001 filings (adoption prose) while SFAS
119, the era's own derivative-disclosure standard, is named in only
3 — filers cite the incoming standard, not the governing one, so no
cite form earns as evidence in either direction. Exchange/entity
forms (NYMEX 48 docs, CFTC 21, CME 6, CBOT 7) are the
exchange-context family the owner's caution names: they mark
futures-market context, and CFTC splits evenly across panel states
(10/11) — context words for the CP stripper layer, sourced here and
from acct-cik, never usage evidence.

Subject-window n-grams confirm the era's frame: `sfas no` (764 occ
inside subject windows), `accounting for derivative instruments`
(448), `derivative financial instruments` (712) — the disclosure is
framed as an accounting-policy note, which is where §6 finds it.

## 6. Sections, templates, false friends, glue, verbs

**Sections.** A notes heading (`notes to … financial statements`)
is found in 484/487 docs; the notes span carries 22.3M of 26.4M
tokens (84%) and subject mentions in 426 of the 436 subject docs.
Item 7A spans exist (the market-risk item predates FAS 133) but
carry 1.8M tokens (7%) and no signature concentration — the era
fact stands, now measured: pre-133 evidence lives in the notes,
and no 7A probe, signature, or expectation is valid for the era.
Header/section seeds for the era are therefore: the notes heading
itself, `financial statements` captions, and the SFAS-policy note
(the `sfas no` / `accounting for` window above).

**Templates** (occ / docs / panel-user split of docs fired):
NVY is the era's sharpest value template — 1,788 occ in 220 docs,
167 panel-user against 53 (agreement .76) — notional language is
concentrated exactly as post-2001. The composites price best:
ACT_NV_YEAR 108 docs (87/21, .81), MAT_FUT_NV 101 (83/18, .82).
FVY is weaker here (306 docs, 185/121, .60) — fair-value language
is SFAS 107 disclosure prose, ambient in a way the FAS 133 era's
is not. Weak-subject duals are ambient as ever (ASAIY 479 docs,
ACT_AMB_YEAR 479) — the dual rule stays load-bearing. ZERO: the
fair-value zero proxy fires in 156 docs, the notional zero in 48 —
stated zeros exist in the era, at lower density than post-2001.

**False friends** (occurrences, pattern-classified senses):
`option` 36,831 — compensation context 9,762 (27%), option-to-
purchase 1,060; `future` 19,597 — temporal 2,293, futures-context
1,347, the rest other/ambient; `credit` 30,568 — credit agreement
7,722, facility 2,362, loss 598 (the CR stripper mass is an order
larger than the CR carrier mass); `floor` 2,719 — floor space 537,
floor-plan 55, IR context only 27; `cap` 978 — IR context 173 +
cap-derivative 135, cap rate 10; `hedge` 2,592 — hedge fund only
30 (against 637 post-2001: the hedge-fund sense is a later era's
contamination); `forward` 3,820 — FX-derivative context 1,430,
forward-looking 294.

**Glue.** 91,979 of 114,259 instrument mentions are generic (no
class word within ±3) — 80%, worse than post-2001's share.
Nearest-context assignment within 25 words still fails as a
mechanism: on the 57 single-active adjudicated filings in the
store, correct-class assignment runs IR 390 vs 2,550 unassigned,
CP 393 vs 776, FX 33 vs 140 — the class phrases are the only
assigners (purity: `interest rate` 61% IR-attached, `currency` 64%
FX, `commodity` 66% CP), and the commodity noun field is as
promiscuous here as post-2001 (`gas` 3% CP-attached, `natural gas`
4%, `energy` 3%). The disagreement concentration prediction holds
in the era: generic-strong hits are where panel and tree will
diverge, and assignment stays a filing-level mechanism.

**Verbs.** No era variant is earned. `entered` fires in 461 docs,
`designated` forms in 397 — both ambient across adjudicated states
in the register subset, and the tense classes separate no better
here than post-2001. `unwind` remains near-absent. Verbs stay
filing/sentence-scale gates, not NEAR operands, in this era too.

## 7. EX-13 bodies (held exhibits, n = 2)

Both held exhibits were run through the same candidate/leaf
evaluation. ADM FY2002 (FAS 133 era): 21 leaves fire, including
`cp.near_comm_fv` and `gen.cash_flow_hedges` — consistent with the
register's exhibit-read ADM rows (cp + fx ACTIVE_YE). Brinker
FY2013 (offsetting era): 15 leaves fire, every one a term/anchor/
context or contamination form, **no evidence leaf** — consistent
with its all-INACTIVE exhibit read. n = 2 is a consistency check,
not a price: EX-13 mining at scale still waits on lane 02's
document-set capture beyond these two.

## 8. Gaps — what the held fixtures cannot speak for

- **CR pre-133 is effectively unvoiced in the fixtures.** The panel
  carries no CR flag; the CDS vocabulary barely exists in the era
  (10 docs for `credit derivatives`, 3 for `credit default swaps`);
  the only adjudicated price is the 71-filing subset (5 CR ACTIVE
  filings, all caught by `credit derivatives`). CR's pre-133 recall
  is unpriced and cannot be priced from this store — it waits on
  adjudicated volume, not on more mining of the same bodies.
- **EQ pre-133 is thin in the same way.** No panel flag; contract
  phrases fire (`equity swaps` 13 docs, `equity derivatives` 15)
  and price clean on the subset (6 A / 0 I), but the subset holds
  only 10 EQ ACTIVE filings. EQ's era price is a ranking, not a
  verdict.
- **FY1996–97 vocabulary is thinner than the era average.** The
  ramp in §1 means pooled pre-133 numbers are dominated by
  FY1998–2000 prose; forms priced on the pooled era (e.g.
  `derivative instruments`) must not be read back into 1996–97.
  Per-fiscal-year splits are in the JSON (`cand_fy`, `leaf_fy`)
  for every form, so class lanes can price the sub-era split.
- **The adjudicated subset is 71 filings.** Every ground-truth
  split in §4 is small-n; the wide measure is panel agreement
  against a loose oracle whose pre-133 negative is weak. Promotion
  (§9) is therefore per-form and provisional until lane 13's
  pre-2001 register volume grows.
- **Panel join caveat.** 487 cases carry 458 distinct accessions:
  29 cases share an accession with another case (the body-label
  chain), and their panel/fiscal-year assignment follows the
  manifest's last row for that accession. Vocabulary aggregates
  are unaffected (they are body-level); per-filing panel splits
  for those 29 are approximate. 37 manifest rows carry no class
  flags, so class denominators are IR 465 / FX 335 / CP 382 docs,
  not 487.
- **Eight held bodies are another year's filing.** Of the 27
  body-label determinations (19 wrong), 9 slots were re-pointed
  from held bodies and 8 chain-head slots still hold the wrong
  year's body pending lane 02's staged captures. Mining over
  8/487 mislabelled bodies does not move any aggregate in this
  report; per-CIK readings for those filers (ConAgra FY1996,
  Access FY1996, Darden FY1999, Cherry FY1998, Smithfield FY1998,
  CSC FY2000, Cascade FY2000, Heinz FY1996) are not this store's
  to give until the captures land.
- **Numbered-standard forms are raw-census only.** SFAS/FAS
  numbers are priced by regex over raw text (§5); the token-stream
  machinery drops digits, so no NEAR/template price exists for
  cite forms — the same limit the full-store run recorded, and an
  EFTS-side question (phrase leaves carry digits natively) rather
  than a mining gap.
- **Post-2001 eras are not this pass's subject** — they stand on
  `mining/full-1000.md`. What this pass adds about them is only
  the contrast: designated-anchor forms, cash-flow-hedge phrases,
  dedesignation and AOCI-reclassification vocabulary are all
  era-bound to FAS 133 and later, and no cascade may carry them
  into pre-133 as evidence or as gates.

## 9. Promotion candidates (per term × class × era = pre-133)

For lane 13's register coordination; everything below enters as a
candidate priced on this pass's counts + the §4 specimens, not as
an adopted leaf:

- **New leaves**: `forward contracts` (gen), `futures contracts`
  (cp context/evidence pair), `derivative transactions` (gen),
  `interest rate and currency swaps` (ir + fx — the era's CCIRS
  surface form, carrying the R-B1 double-grounding in era prose),
  `hedging transactions` (gen).
- **Context family (documentation, never evidence)**: `isda`,
  `isda master agreement`, `master agreement`, `master netting
  agreement`, `netting agreement` — plus the exchange/entity
  context forms `nymex`, `cftc`, `commodity futures trading
  commission` for the CP stripper layer. The ISDA forms are
  prose-side only: the classifier side priced ISDA-mention as a
  table-geometry question (fire
  `edgar-dtag-riskprice-20261129T080227Z`, exit 0) and read
  0/0/0/0 across the content/substance/member/NONE-control
  universes — the string occurs in no table window anywhere,
  including the 24,068-row control side; verdict there: named
  zero, no context class built. There is no table-side carrier
  for this family to price.
- **Era gates to drop pre-133**: designated NEAR gates in every
  class, `cash flow hedge(s)` phrase evidence, dedesignation
  leaves, AOCI-reclassification leaves — retained for FAS 133+
  eras only, with this pass as their era-boundary price.
- **Stripper candidate**: `cds` acronym pre-133 (9 INACTIVE vs 1
  ACTIVE on the adjudicated subset) — the opposite of its
  post-2001 behaviour, recorded per era as the rules require.
- **Width**: NEAR 20 confirmed for notional/fair-value anchors in
  the era; no era-specific width variant is earned (w80 33–39,
  same band as post-2001).

## 10. Next steps (named, in lane order)

1. Lane 02: land the 8 staged chain-head captures; a re-run of
   this pass over the corrected store is a 5-minute venue fire
   and should be taken then, so the per-CIK caveat in §8 retires.
2. Lane 13: register the §9 candidates in the feature/leaf
   register with this pass as their price of record; grow the
   pre-2001 adjudicated volume (the 71-filing subset is the
   binding constraint on every pre-133 verdict, CR/EQ first).
3. Class lanes (04/05/06/14/15): price your pre-133 cascade
   passes against `mining/pre2001-pass1.json` per-fiscal-year
   splits, not the pooled era, for FY1996–97.

## Update — pass 3 figures (2026-12-03, lane 03 successor 2)

The figures above are pass 1's, over the superseded store
(`306e5868…`). The chain-head re-run over the corrected
store (`f2ce82b5…`, the store pass 2 introduced) is now
priced against the current register in pass 3
(`mining/pre2001-pass3.md`; run
`derivative-mining-pre2001-pass3-20261203T163647Z`,
local-main, ran-green). Updated figures: 487 docs, 0
failures, 26,446,727 tokens; FY split {1996: 100, 1997: 98,
1998: 98, 1999: 98, 2000: 93}; panel user split 218/269.
Carrier docs / panel agreement, pass 1 → pass 3 basis (the
corrected store): `ir.near_ir_swap` 202 / .733, `ir.irs_pl`
167 / .778, `ir.near_swap_notional` 140 / .750,
`fx.near_currency_forward` 168 / .661, `fx.currency_swaps`
70 / .829, `fx.cross_currency` 10 / 1.00, `cp.near_comm_fv`
145 / .855, `cp.commodity_derivatives` 47 / 1.00,
`cp.near_comm_notional` 59 / .915, `cp.commodity_futures`
101 / .842, `gen.hedging` (user) 368 / .535, `gen.notional`
(user) 242 / .715 — identical to pass 2's table, as an
unchanged store requires; the era readings in the body
above stand. What pass 3 adds over pass 2 is register-side:
211 leaves priced against the current register (35,520-line
census; 1,662 single-active register cells), per-leaf states
in `mining/pre2001-pass3.json`.
