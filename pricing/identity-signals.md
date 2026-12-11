# EFTS identity signals — priced sets (lane 02)

Owner ruling (coordinator, 2026-11-29): the EFTS strategy
relies entirely on EFTS for document identity — a primary
counts as a Form 10-K on EFTS-text evidence in two forms:
(a) cover words NEAR "10-K"; (b) Item words in combination.
Priced here against the capture manifests' labelled population.
Runs of record on local-main:
`derivative-signal-price-20261130T025959Z`,
`-20261130T030134Z`, `-20261130T030311Z` (signal variants), and
the EFTS-side cover spot check in
`derivative-efts-grain-20261130T030510Z`. Per-document rows
stand in the runs' `signal-rows.json`.

## Population (manifest labels)

Genuine 10-K primaries **274** (pre-2001 9, 2001–10 21,
2011–20 46, 2021+ 198). Negatives: EX-13 6, EX-13.1 3,
10-Q 29, 10-K/A 5, 10-K405 3, 8-K 1, plus the three delegating
stub primaries (1069533, 91419, 39092; captured primaries,
2001–10) as their own class. **The certification-only
amendment shells are not in this population** — their bodies
stand in lane 13's packets; the shell leg prices when those
specimens are named (asked of lane 13 in the coordination
account). The 10-K/A class here is full-body amendment
primaries, not shells.

Signals are text predicates over the documents' cleaned text
(tag-strip form). The cover leg's head window is the first
6,000 cleaned characters.

## Cover leg — precise everywhere, recall era-split on cleaner text

| signal | genuine recall | exhibits | 10-Q | 10-K/A | stubs |
|---|---|---|---|---|---|
| C1 "FORM 10-K" in head | 140/274 (.511) | 0/9 | 0/29 | 4/5 | 3/3 |
| C2 "10-K" NEAR(12w) COMMISSION | 152/274 (.555) | 0/9 | 0/29 | 4/5 | 3/3 |
| C3 "10-K" NEAR(30w) FISCAL | 148/274 (.540) | 0/9 | 0/29 | 4/5 | 3/3 |

Era split (C1): pre-2001 9/9, 2001–10 21/21, 2011–20 40/46,
**2021+ 70/198**. The modern collapse is an artifact of the
measurement text, not of the signal: inline-XBRL covers
fragment under tag-strip cleaning and the hidden ix:header
mass crowds the head window. The EFTS-side spot check settles
the direction — the exact phrase `"FORM 10-K"`, CIK-pinned
under forms=10-K, returns 95–213 hits per modern CIK with 10-K
documents on the returned page for every one of five 2021+
filers: the phrase tokenizes in EFTS's own text for the modern
population. **Cover-leg recall on cleaner text is a lower
bound; the leg's precision is exact on every negative class
held** (its only fires outside genuine primaries are amendment
primaries and stubs — both genuinely 10-K documents). A full
EFTS-text cover pricing (the leg run as per-accession EFTS
queries over the labelled population) is the follow-on if the
cover leg needs its EFTS-side recall number.

## Item leg — the combination carries identity; the bare form is the trap

Heading form = a line beginning `ITEM n` in the cleaned text.

| signal | genuine recall | exhibits | 10-Q | 10-K/A | stubs |
|---|---|---|---|---|---|
| I0 bare "Item 8" string | 256/274 (.934) | 0/9 | **2/29** | 4/5 | 3/3 |
| I1 ≥3 of {1,7,8,15} headings | 273/274 (.996) | 0/9 | 0/29 | 4/5 | 3/3 |
| **I2 ≥4 of {1,1A,2,7,8,9A,15} headings** | **274/274 (1.000)** | 0/9 | 0/29 | 4/5 | 3/3 |
| I3 ITEM 8 ∧ ITEM 15 | 265/274 (.967) | 0/9 | 0/29 | 4/5 | 0/3 (10-K405) |
| I2c I2 + occurrence-span ≥1,000 chars | 246/274 (.898) | 0/9 | 0/29 | 4/5 | 1/3 |

- **I2 is the priced Item signal**: perfect recall in every era
  (9/9, 21/21, 46/46, 198/198), zero fire on exhibits, 10-Qs,
  and the 8-K. The bare-string form (I0) is worse on both sides
  — lower recall and the only form that fires on 10-Qs — the
  ruling's trap in measured form.
- Era note: pre-2001 documents carry no ITEM 15 heading form
  (I3/I4 recall 0/9 pre-2001); combinations must not require
  Item 15 of the early era. I2's pool survives because it draws
  four from seven.
- The stub class fires every unspanned Item form: a delegating
  stub's exhibit index lists the Item headings, so heading
  presence alone cannot refuse it. The span variant (I2c:
  each counted heading's first-to-last occurrence span ≥1,000
  chars) refuses 2 of 3 stubs but costs 28 genuine documents
  (.898) — plain-text-era primaries whose headings occur once.
  **No Item form on this population separates stubs at full
  recall, and none needs to**: a delegating stub *is* a genuine
  10-K primary as a document — its cover and Item-index
  evidence is true identity evidence. Delegation is a content
  fact (the deciding text stands in the exhibit), handled by
  the exhibit route, not an identity failure. The signal set's
  office under the ruling is identity, and on identity the
  stubs are positives.
- The 10-K/A fires (4/5 on both legs) are full-body amendments:
  identity-true as 10-K documents, amendment-flagged by the
  filing's form — the two evidences compose, neither replaces
  the other. The certification-only shell — cover present,
  body absent — is the class the Item leg exists to refuse,
  and it prices on lane 13's specimens when named.

## Supplement — the shell leg, priced on the guard's specimens

Lane 13 supplied the guard's exact legs and the nine shell
specimens (accessions + filenames); the shells were captured
under the standing index form (runs derivative-audit-<cik>,
2026-11-30T0332–0350Z; bodies stand in those run dirs,
re-capturable from the accessions of record) and priced with
the guard's own predicates, in the pricing's tag-strip text
form (run derivative-shell-price-20261130T034031Z; per-document
rows in its `shell-rows.json`). The guard's calibration over
its packet texts blocks exactly these 9 with zero false
blocks; where my text form and its packet form diverge, the
difference is named, not averaged.

- **Cover leg against shells: fires on 9 of 9.** Every shell
  carries a full form cover in the guard's cover zone (first
  1,500 chars; FORM 10-K / Commission / fiscal-year /
  file-number patterns). **Lane 13's calibrated disposition is
  confirmed exactly: the cover leg prices at zero as a
  positive identity signal against the shell class** — cover
  NEAR "10-K" cannot separate shells from genuine primaries.
  In the same form the cover zone fires on only 110 of 274
  genuine primaries, so in this population the cover leg is
  weak on both sides: it certifies nothing about shells and
  misses most genuine bodies. Its priced use remains the
  mismatch alarm lane 13 named, nothing more.
- **The guard's heading leg (G_a) is a perfect discriminator
  on this population**: genuine 274/274 in every era, shells
  0/9, 10-Q 0/29, exhibits 0/9. Three patterns over Items
  7/7A/8 match my I2's verdicts everywhere and are the sharper
  form. (The guard's FY2001+ boundary stands as its own
  calibration: the pre-2001 exception it priced, 97854 FY1996,
  is a packet-stock body not in this population; my nine
  pre-2001 genuine bodies all fire G_a.)
- **The statements-surface leg (G_b) is a content leg, not an
  identity leg**: it fires on 10-Q 29/29, exhibits 9/9, the
  8-K, and **3 of the 9 shells** (1309402, 811830, 96869).
  Priced as the shell leg's first variant in the guard's exact
  combination form — heading leg ∨ statements leg, with the
  context list in its full form (Exhibit / filed as part /
  See Note / Original Filing / Original Report / incorporated
  by reference; run derivative-shell-price-20261130T035807Z) —
  the combination fires on **274/274 genuine** bodies and
  refuses **6 of 9 shells** in my text form, against 9 of 9 in
  the guard's packet form. The added context words change
  nothing (identical fires), and the leakage's mechanism is
  localized, not a generic text-form sensitivity: the three
  shells' clean-context statements matches are
  **financial-statements contents-listing lines** — "Consolidated
  Balance Sheets as of December 31, 2010 and 2009 F-3",
  numbered contents entries ("1.2 Consolidated Balance
  Sheets – December 31, 2012 and 2011"), bulleted contents
  lists (diagnostic run derivative-ix-probe-20261130T0359Z;
  4–5 clean matches per shell). These lines are the filing's
  own statements index, standing outside every context the
  exclusion list names — the list covers exhibit-index and
  reference language, not contents-listing language — so in
  my text form they pass the context test, while in the
  guard's packet form the same lines evidently sit within
  reach of excluded context or a different contents zone.
  Both measurements stand in their forms, with the delta
  carried by this named class. For identity pricing, G_b
  carries no weight; for the guard's office (packet content
  sufficiency) it is the leg that sees statement content
  wherever it stands, which is a different question.
- **The partial-part form catches most of what G_b lets
  through**: Part III/IV headings with Part II absent fires on
  7 of 9 shells, including two of the three G_b shells. The
  full three-form system in my text form flags **8 of 9**
  shells (¬G_item ∨ partial); the named escape is **96869
  FY2012** (trc-2012123110ka.htm), whose amendment carries
  statements-surface text clean of reference contexts and no
  partial-part pattern.
- **Stubs under the guard's forms**: the heading leg fires on
  3 of 3 delegating stubs (their exhibit indexes list Item
  7/8 headings in line-initial form) — consistent with the I2
  finding in the main record: heading presence does not
  refuse stubs, and under the ruling it need not, since a stub
  is identity-true.

The shell row of the identity table is therefore filled:
**cover 9/9 fire (no discrimination), heading leg 0/9 fire
(full discrimination), statements leg 3/9 fire (content
only), partial-part 7/9 fire.** The priced recommendation
below stands with the cover leg demoted in the shell direction
exactly as lane 13's calibration held: identity rests on the
Item leg; the cover leg is an alarm, not a signal.

## Priced recommendation

Identity = **cover ∨ I2** (recall 274/274 on this population,
zero false fires on exhibits / 10-Q / 8-K), with the cover
leg's modern-era recall understood as EFTS-text-supported
(spot check) and cleaner-text-undermeasured. The forms filter
alone is not identity (the grain verdict); the text signals
are, at these prices. Open legs, named: the shell class
(lane 13's specimens) and an EFTS-text cover-leg recall pass
if the coordinator wants that number at full precision.
