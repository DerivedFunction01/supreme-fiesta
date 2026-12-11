# CP cascade — pass 1 on the enlarged register (lane 06)

Findings first:

- **The pass-1/2 tree survives the enlarged base, and its frontier is now
  priced per era.** On 222 register accessions (62 positives), the
  negation-filtered frontier runs: precision tier **A∩R P .917 / R .532** →
  **A+P P .808 / R .677** → **U (pass-2 kept union) P .675 / R .839**. No
  priced point reaches .90 jointly; the class is not closed.
- **The two miss families price separately, as commissioned.**
  *Threshold/sparse-prose misses* are the panel's failure, not the tree's:
  the Campbell threshold flag misses 20 of 62 gold positives (R .677),
  concentrated pre-2001 (12 of 45). The tree's own residue after the full
  union is 8 positives — 5 sparse-prose, 2 vocabulary (broad net fires,
  no kept form), 1 vocabulary (no net). *Vocabulary misses* split by
  leaf: the VaR and total-return leaves earn their place (below); the
  SFAS 133 transition leaves are **rejected** — they are boilerplate
  forms, not position forms.
- **Bonanza Goldfields FY2012 is priced as named:** panel cp=1, gold
  INACTIVE; the only form that fires on it is `commodity futures` — the
  phrase pass 1 already rejected standalone for its genre signature. No
  kept form fires, raw or filtered. Its mass is mining vocabulary +
  CFTC disciplinary boilerplate (CFTC form fires; 2 derivative-subject
  mentions in 34K tokens) against an express Item 7A non-use statement.
  A commodity-futures hit is a hit; it is not usage, and the tree does
  not keep it.
- **Crypto separation is clean on this base:** zero register CP
  documents carry a crypto-derivative context form; no CP leaf depends
  on a crypto token. CP remains the physical-commodity complex only.

Pass of record: venue run `derivative-cp-pass3-20261129-20261129T121420Z`
on local-main (msi-hx18), caller `derivative-user`, exit 0, 222/222
bodies read, 0 failures (readback run `…T121718Z`; data:
`pricing/cp-pass3-results.json`). Script: `pricing/cp_pass3.py`. Two
earlier fires stand in the record: `…T121051Z` failed on a script defect
(extractor end-tag signature, fixed) and `…T121322Z` failed at upload
(transport reset) before executing. Population: the captured bodies of
every register CP accession, packed verbatim from the held stores
(renderer fixtures, pre-2001 capture, gold-stream shards) — the document
set as captured, subsidiary/exhibit statements included. Base note:
the register holds 244 CP rows over 222 accessions; pricing is
accession-keyed (latest row per accession): **62 positives
(ACTIVE_YE + EXITED_YE), 151 INACTIVE, 9 UNRESOLVED** (excluded from
P/R). Passes 1–2 priced a 37–40-doc, post-2001-only slice of this base;
their single-form counts are not restated here.

## Tree form

Cascade order (QUERY-TREE-PLAN passes; every stage priced raw and
negation-filtered):

1. **Leaf pass** — no-hit units eliminated (commodityword alone is a
   gate, never a form).
2. **A — anchors:** `commod* NEAR20 designated / notional / fair value`.
3. **P — phrases:** `commodity contracts / derivatives / swaps`,
   `natural gas swaps / futures`.
4. **R — recall pair:** `derivative NEAR15 commod*`,
   `commod* NEAR10 contract`.
5. **V — new vocabulary leaves** (this pass): VaR forms
   (`value-at-risk NEAR25 commod*`, `commod* NEAR10 var`); SFAS 133
   transition forms (`transition / cumulative-effect / sfas NEAR20
   deriv/commod*`); total-return forms (`total return agreements`
   phrase, `total return NEAR15 instrument`).
6. **Negation stage** — explicit-non-use occurrence filter (pass 2's
   form), priced over every combination.
7. **Precision tier** — A∩R. CFTC and crypto forms are counted as
   context diagnostics only and can never keep a unit.

Kept / carried through the cascade (negation-filtered, gold base):
A keeps 33 positives / 6 INACTIVE, carries 29 → +P keeps 42 / 10,
carries 20 → +R keeps 51 / 20, carries 11 → U keeps 52 / 25, carries
10 → U+V keeps 54 / 53, carries 8. The V stage's exchange rate is the
finding: **+2 positives for +28 INACTIVE** — the union is not adopted;
its leaves are adopted or rejected individually below.

## Per-era pricing against gold (negation-filtered)

| combo | era | P | R | tp | fp | fn | tn |
|---|---|---|---|---|---|---|---|
| A anchors | pre-FAS133 | .958 | .511 | 23 | 1 | 22 | 25 |
| A anchors | FAS133 | 1.000 | .250 | 1 | 0 | 3 | 34 |
| A anchors | FAS161 | .750 | .600 | 3 | 1 | 2 | 26 |
| A anchors | offsetting | .833 | .714 | 5 | 1 | 2 | 27 |
| A anchors | ASU2017-12 | .250 | 1.000 | 1 | 3 | 0 | 33 |
| A+P | pre-FAS133 | .935 | .644 | 29 | 2 | 16 | 24 |
| A+P | FAS133 | 1.000 | .250 | 1 | 0 | 3 | 34 |
| A+P | FAS161 | .714 | 1.000 | 5 | 2 | 0 | 25 |
| A+P | offsetting | .857 | .857 | 6 | 1 | 1 | 27 |
| A+P | ASU2017-12 | .167 | 1.000 | 1 | 5 | 0 | 31 |
| U (kept union) | pre-FAS133 | .905 | .844 | 38 | 4 | 7 | 22 |
| U | FAS133 | .333 | .500 | 2 | 4 | 2 | 30 |
| U | FAS161 | .556 | 1.000 | 5 | 4 | 0 | 23 |
| U | offsetting | .600 | .857 | 6 | 4 | 1 | 24 |
| U | ASU2017-12 | .100 | 1.000 | 1 | 9 | 0 | 27 |
| U+V | pre-FAS133 | .780 | .867 | 39 | 11 | 6 | 15 |
| U+V | FAS133 | .143 | .750 | 3 | 18 | 1 | 16 |
| U+V | FAS161 | .357 | 1.000 | 5 | 9 | 0 | 18 |
| U+V | offsetting | .600 | .857 | 6 | 4 | 1 | 24 |
| U+V | ASU2017-12 | .083 | 1.000 | 1 | 11 | 0 | 25 |

Thin cells, named: FAS133-era gold positives are **4 accessions** and
ASU2017-12 positives **1** — those two eras' recall figures are
specimen readings, not era prices. The era with a real base is
pre-FAS133 (45 positives): anchors alone hold P .958 there — the
pre-133 era does **not** break the anchor forms; it breaks the panel's
thresholds (next section) and the recall tier's precision less than
feared (U pre-133 P .905).

## Family 1 — threshold misses on sparse prose (the panel's family)

Panel cp flag vs gold, accession-keyed: pooled **P .913 / R .677**
(tp 42, fp 4, fn 20, tn 146). Per era: pre-FAS133 P 1.000 / R .733
(12 missed); FAS133 P .500 / R .250 (3 missed, 1 FP); FAS161 P .600 /
R .600 (2 missed, 2 FP — Titan and Bonanza); offsetting P 1.000 /
R .571 (3 missed); ASU2017-12 P .500 / R 1.000 (1 FP — A.O. Smith,
standing programme). The 20 missed positives are named in
`cp-pass3-results.json` (`panel_threshold_vs_gold.ALL.missed`); the
named shapes: Dean Witter FY1998 (8 subject mentions), Cabot FY1997,
Southern Union FY2000, ConEd FY1996, LSB FY2004 (2 subject mentions),
Comstock FY2001, Cheniere FY2011, Rayonier FY2013, Cummins FY2016.
**The tree recovers 12 of the panel's 20 misses** (U+V filtered keeps
54 of 62; the panel keeps 42) — sparse prose is a threshold artifact,
not a tree artifact: a single anchored sentence keeps a unit the
≥20/≥3 counting rule cannot see. The counts frame cannot re-derive
this family's price: `register/counts.csv` covers 129 CP rows but
**zero pre-2001 filings and none of the named specimens** — that
backfill is lane 13's standing debt, recorded here as the family's
open item.

## Family 2 — vocabulary misses on non-hedging statement forms

Priced leaf by leaf (raw, gold base):

| leaf | P | R | tp | fp | verdict |
|---|---|---|---|---|---|
| value-at-risk NEAR25 commod* | .818 | .145 | 9 | 2 | **adopt** — supporting leaf |
| commod* NEAR10 var | 1.000 | .048 | 3 | 0 | **adopt** — precision leaf |
| total return agreements (phrase) | 1.000 | .032 | 2 | 0 | **adopt** — era-form leaf |
| total return NEAR15 instrument | .000 | .000 | 0 | 3 | reject — the NEAR form loses what the phrase holds |
| transition NEAR20 deriv/commod* | .364 | .065 | 4 | 7 | **reject** — boilerplate |
| cumulative-effect NEAR20 deriv/commod* | .250 | .016 | 1 | 3 | **reject** — boilerplate |
| sfas NEAR20 deriv/commod* | .333 | .242 | 15 | 30 | **reject as a keep** — standards-discussion mass; routed as a candidate NOT-context to lane 09, verdict: does not strip (see §SFAS 133 transition adjustments) |

- **VaR-by-category tables (Dean Witter FY1998, CIK 737000).** Panel
  cp=0; gold ACTIVE_YE on commodity VaR by category at Dec 31, 1998.
  Both VaR leaves fire, as do the contract NEAR and `commodity swap`;
  no anchor fires. The VaR statement form is a genuine non-hedging
  statement of a position — it enters the tree as a supporting leaf
  behind the negation stage, not as an anchor replacement (R .145
  pooled: it is a financial-firm statement form, rare outside that
  population).
- **Subsidiary-statement positions (Newmont FY2000, CIK 71824).** Not
  a leaf: the captured body is the document set, and the PTNNT
  subsidiary statements are inside it. Newmont is kept by A (fair-value
  anchor), P (`commodity contracts`) and the contract NEAR — the
  document-set union does the work the panel's parent-level reading
  misses (panel fx=0 on the same filing, per the register note). No
  new mechanism is priced or needed; the family closes on the
  document-set form already in the tree's population definition.
- **SFAS 133 transition adjustments.** The transition forms fire on
  Newmont (its $2.8M adoption liability for the commodity book) — and
  on Graco FY2002, Sanmina FY2011, Darden FY2001 and 40+ other
  INACTIVE filings whose SFAS 133 text is standards-update boilerplate
  (lane 13's named pre-2001 false-friend shape, here priced in the
  tree's own forms). A transition mention states that the standard
  changed, not that a position is held; where it does carry a position
  (Newmont), the position is independently kept by anchored forms.
  Rejected as keeps in every era; `sfas NEAR` was recorded as a
  candidate NOT-context for the boilerplate lane (09), not adopted
  here — subtracting it would also subtract Newmont-class specimens,
  and that price belongs to lane 09's set.
  **Verdict on the routed candidate (lane 09 pass 1,
  `pricing/boil-pass1.md`, coordinator 2026-11-29): priced, and it
  does not strip.** Comstock (CIK 23194) FY2001 verified against
  the priced body: the adoption language sits inside the note
  carrying the live swap + gas book; register-wide the transition
  form fires 22 active vs 2 non-active filings. Transition
  language rode in on live books — it is not a NOT-context for
  the CP tree, and the form is named in lane 09's residue
  (transition/adoption language over live positions) rather than
  in any strip set. The candidate is closed: rejected as a keep
  here, rejected as a strip there.
- **Total-return agreements (SunAmerica, in AIG CIK 5272 FY1999 /
  FY2000).** The commission's claim verifies exactly: the battery's
  `total return swap` n-gram reads **0 occurrences in both filings**;
  the era form `total return agreements` reads **2 in each**, and the
  phrase leaf fires on both at P 1.000. Register classification note:
  lane 13 classes the SunAmerica agreements **cr**, not cp (the filing
  names credit risk on the underlying bonds as the exposure); the CP
  rows for these filings stand ACTIVE_YE on AIGTG's commodity book and
  are kept by anchors regardless. The leaf is adopted as an era-form
  leaf for the programme's vocabulary (its class assignment is the
  register's, per filing), and the n-gram lesson is general: a swap-
  suffixed n-gram is blind to agreement-named forms.

## Residue, named by shape and family (U+V, negation-filtered)

Missed positives — 8 of 62:

| accession | CIK FY | family | shape |
|---|---|---|---|
| 0000950135-97-005172 | 16040 FY1997 | threshold/sparse | 4 subject mentions; no net |
| 0000950144-98-003315 | 57528 FY1997 | threshold/sparse | 6 mentions; net fires |
| 0000023632-97-000005 | 23632 FY1996 | threshold/sparse | 5 mentions; net fires. ConEd — beside its explicit non-use statement for other classes (R-B8 specimen filing) |
| 0000950144-97-003040 | 57528 FY1996 | threshold/sparse | 6 mentions; no net |
| 0000007084-02-000017 | 7084 FY2002 | threshold/sparse | 0 subject mentions in the captured primary — ADM; the register row itself was later superseded by the EX-13 adjudication, so this "miss" prices the primary-only body, not the document set |
| 0000203248-00-000027 | 203248 FY2000 | vocabulary (net-only) | Southern Union: 58 mentions, broad net fires, no kept form — the authorized-fund era form (R-B8 permissive specimen) stated as practice |
| 0000054480-97-000004 | 54480 FY1996 | vocabulary (net-only) | 12 mentions, net fires, no kept form |
| 0000763744-17-000049 | 763744 FY2016 | vocabulary (no net) | 11 mentions; no broad net — the only fully out-of-vocabulary positive in the residue |

Carried specimen from passes 1–2: **Comstock FY2001**
(0000023194-02-000012) remains missed by every kept form — its only
fire in this pass is the rejected `sfas NEAR` boilerplate form. Its
tabled undesignated gas swaps/floors/collars stay the tree's named
vocabulary residue, now with the enlarged base confirming no kept
form reaches it.

Fired INACTIVE — 53 under U+V, of which the V stage contributes 28:
the SFAS/transition boilerplate mass (30 `sfas NEAR` fires pooled,
concentrated FAS133 era: U+V FAS133 fp 18 vs U fp 4). Under U alone
the 25 fired INACTIVE are the passes 1–2 residue re-priced: recall-pair
programme descriptions (A.O. Smith form), price-risk prose, and
fair-value-anchor business prose — each named with its fired forms in
`cp-pass3-results.json` (`residue_UplusV_filtered.fired_inactive`).

Negation stage on this base: it removes Titan from every combination
that fires it (its filtered fire set is empty). Its cost is not zero:
it removes 2 gold positives in the anchor-bearing combinations (A tp
35 raw → 33 filtered; A+P 44 → 42) — anchored statements sitting
inside non-use windows — while P and R alone are cost-free (tp
unchanged) and it buys 3–5 INACTIVE removals in the R/U combinations.
The stage stays, priced as a trade, not as free.

## Specimens (kept-form verdicts)

| specimen | gold | panel cp | kept by | note |
|---|---|---|---|---|
| Dean Witter FY1998 | ACTIVE_YE | 0 | R + VaR leaves | threshold miss recovered |
| Newmont FY2000 | ACTIVE_YE | 1 | A + P + R | subsidiary statements via document set |
| AIG FY1999 / FY2000 | ACTIVE_YE | 1 | A + P + R + TR phrase | `total return swap` occ 0; `agreements` occ 2 |
| Bonanza FY2012 | INACTIVE | 1 | **nothing kept** | only rejected `commodity futures` fires; CFTC context fires |
| Titan FY2011 | INACTIVE | 1 | nothing after filter | negation stage's specimen |
| A.O. Smith FY2020 | INACTIVE | 1 | R raw, survives filter | anchor gate is its separator (fires no anchor) |
| Comstock FY2001 | ACTIVE_YE | 0 | nothing kept | carried residue (above) |
| LSB FY2004 | ACTIVE_YE | 0 | U via `commodity price risk` | pass-1/2 miss recovered |
| Cheniere FY2011 | ACTIVE_YE | 0 | R + gas phrases + VaR leaf | |
| Rayonier FY2013 | ACTIVE_YE | 0 | A + P + R | de minimis kept at every stage |
| Cummins FY2016 | ACTIVE_YE | 0 | all stages + collar conjunction | |

## What this pass could not price

- **FAS133-era and ASU-era recall** — gold positives per era are 4 and
  1 accessions; the register's build, not this tree, is what prices
  those eras. CP positives remain the scarce class; the draw order
  (CP positives first) is the binding constraint on the next pass.
- **EFTS expressibility of the VaR NEAR** (phrase operand
  `value at risk`) — priced locally like pass 1's fair-value NEAR;
  the `commod* NEAR10 var` form is single-token and expressible as-is.
- **The counts-frame threshold re-derivation** (the owner's "derive
  the correct parameters") — blocked on lane 13's counts backfill for
  pre-2001 (zero counted filings); the panel-vs-gold price above is
  the imported thresholds' price, not a fitted one.
- **EXITED_YE separation** — 2 gold EXITED rows in the base; Tier 3
  is unpriced for CP, as in passes 1–2.
