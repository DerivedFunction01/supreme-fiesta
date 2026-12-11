# CP cascade — pass 2 on the enlarged register (lane 06)

Findings first:

- **Fitted thresholds: there are none.** On the discharged counts
  frame (212 of the 222 register accessions counted, 61 positives),
  a 195-point grid over (total_hits ≥ T, cp_hits ≥ C) reaches a
  maximum precision of **.444** (at T=60, R .393). No point reaches
  P .70 at any recall; the cp_hits axis never binds — every frontier
  point sits at C=0, because this battery's cp_hits are token mass
  (thousands per filing), not position counts. A threshold cascade
  over these counts cannot separate CP, fitted or imported. The
  tree is the separator; counts are a counting-level record, exactly
  where the hit≠usage doctrine puts them.
- **The imported Campbell point (20, 3) on this battery:** pooled
  P .382 / R .689 — but the era split is the story: pre-FAS133
  **P .800 / R .636**, FAS133 P .111, FAS161 P .357, offsetting
  P .333, ASU2017-12 P .040. The imported thresholds are a pre-2001
  instrument; post-2001 they fire on the era's boilerplate mass.
  (This prices the battery's counts, not Campbell's own counts —
  the panel flag's price against gold, P .913 / R .677, is pass 1's
  table and stands.)
- **The futures stance discriminator works, and it is the form the
  FEATURES.md accounting note directed.** Raw `commodity futures`:
  P .679 / R .306 (tp 19, fp 9) — the pass-1 rejection. Occurrences
  classed by the filer's stance within ±25 tokens (party markers:
  we/our, entered, bought, sold, trades, positions, outstanding,
  margin, gains/losses, hedging; frame markers: CFTC, trading
  commission, registration, clearinghouse, disciplinary, contract
  market, exchange membership): the **stance form prices P .875 /
  R .226 (tp 14, fp 2)** — precision-grade, adoptable as a leaf.
  The stance+contested variant prices worse (P .739) and is
  rejected: contested occurrences are frame-contaminated by
  construction. Bonanza separates exactly as directed: 3 futures
  occurrences, **all frame, zero stance** — the discriminator, not
  an exclusion, keeps it out.
- **Specific-commodity forms beat the generic phrase on recall by
  2.4×.** `specific NEAR8 instrument` (a named commodity — natural
  gas, crude oil, gold, corn — within 8 tokens of an instrument
  noun): P .661 / R .629 against generic `commodity contracts`
  P .762 / R .258 (filtered P .889 at the same recall). Per group:
  metals P .786 / R .177, agriculture P 1.000 / R .048 (3 tp, thin),
  energy P .622 / R .452. The list form (≥2 distinct specifics at
  an instrument) prices P .690 / R .323 and earns a union seat:
  **U + specific-list: R .839 → .887 (fn 10 → 7) at P .675 → .632.**
  U + futures stance adds nothing over U — every stance-kept
  positive is already kept by an anchored form; the stance leaf's
  value is standalone (panel-base separation, Tier pricing), not
  union recall.

Passes of record (all MSI / local-main, caller `derivative-user`,
exit 0, 222/222 bodies, 0 failures): `derivative-cp-pass5-20261129-
20261129T132323Z` (tree re-price + counts grid + stance + specific
forms; data `pricing/cp-pass5-results.json`, script
`pricing/cp_pass5.py`) and `derivative-cp-pass6-20261129-
20261129T133334Z` (combination completion + stance+contested
variant; data `pricing/cp-pass6-results.json`). The first pass-2
fire, `derivative-cp-pass4-20261129-20261129T122230Z`, never
settled: its record sat in `starting`/`running` past its 3600s
timeout with no terminal event and is treated as a lost fire; its
content is reproduced entire in pass 5. Pass 5's script wall was
18s — the pass-4 loss was venue-side, not a script defect.
**Terminal disposition (restart-reconcile, coordinator
2026-11-29):** the timeout lapsed at 13:22:30Z with the record
still in `starting` and zero output; collector-sweep evidence
was still refreshing at 13:11:07Z, and the re-fire (pass 5,
13:23:23Z) followed the lapse. At final check (14:12Z) the
record remains unsettled — a runner-side non-settlement, noted
as such. The fire stands as this pass's lost first fire; pass 5
is the pass of record.

## Fitted thresholds, in full

Counted subset: 212 of the 213 priced accessions (61 of 62
positives, all 151 INACTIVE) — one priced accession and the 9
UNRESOLVED rows sit outside the frame; counts growth rides
lane 13's shard collections in the same join.

Grid verdicts: best recall at any precision is (T=3, C=0): R 1.000
at P .311 (fp 135). Best precision at R ≥ .5 is (T=40, C=0):
P .410. At R ≥ .9: (T=8, C=0) P .329. **No (T, C) with C > 0 ever
improves on its C=0 counterpart** — cp_hits in this battery counts
stem tokens (Bonanza carries 4,062), so a per-class floor of 3 is
not a filter and a fitted floor in the thousands would be a
vocabulary census, not a threshold. The owner's "derive the correct
parameters" question is answered for this battery: the correct
parameters do not exist; the quantity that separates is not in the
counts. A differently-built count (position-denominated, e.g.
distinct tabled contracts) is a different battery and a lane-13 /
battery question, not a fit.

Tree × counts combinations (counted subset, negation-filtered U):

| combination | P | R | reading |
|---|---|---|---|
| counts (20,3) alone | .382 | .689 | |
| U alone (counted subset) | .671 | .836 | |
| U OR counts (20,3) | .411 | .869 | +2 tp for +51 fp — rejected |
| U AND counts (20,3) | .702 | .656 | −10 tp for −8 fp — rejected |
| A+P+R AND counts (20,3) | .755 | .656 | the AND's best price; still −10 tp |
| counts (3,0) alone | .311 | 1.000 | a census, not a filter |
| U OR counts (3,0) | .311 | 1.000 | identical — counts swallow the tree |

No combination dominates U alone. Counts enter the cascade
nowhere; this closes the threshold branch of the CP tree design.

## The stance discriminator, priced

Occurrence census over the 28 register documents carrying
`commodity futures` (78 occurrences): stance 41, frame 15,
contested 12, unmarked 10. Doc-level: 16 documents carry a stance
occurrence (14 gold positives, 2 INACTIVE); 12 are frame-only
(5 positives, 7 INACTIVE).

| form | P | R | tp | fp | verdict |
|---|---|---|---|---|---|
| commodity futures (raw phrase) | .679 | .306 | 19 | 9 | rejected (pass 1) |
| futures stance | .875 | .226 | 14 | 2 | **adopt — leaf** |
| futures stance+contested | .739 | .274 | 17 | 6 | rejected |

Specimens: **Bonanza** — 3 occurrences, 3 frame, 0 stance: out,
by the filer's own text. **Dean Witter** — 12 occurrences, 0
stance, 3 frame, 4 contested, 5 unmarked: a registered commodity
pool's futures mass is frame-saturated (its advisor/CPO frame
surrounds every mention), and the discriminator honestly does not
recover it — it does not need to: the VaR leaves and the recall
pair keep Dean Witter (pass 1). The stance leaf is for the
ordinary operating filer, whose futures sentences are first-person
position statements; pool-frame filings are the VaR family's
population, and the two leaves are complementary by population,
not redundant. The 2 stance INACTIVE fires and the 5 frame-only
positives are named in `cp-pass5-results.json` (`stance_summary`,
`diag` per accession).

This price is the promotion evidence the FEATURES.md note asked
for: the stance/frame distinction is a priced form (P .875 as a
standalone leaf on the enlarged base), ready to be stated as a
RULES.md rule by the register lane.

## Specific-commodity forms, priced

The generic-phrase weakness is a vocabulary fact: filers name
their commodities. `commodity contracts` fires on programme
prose; `natural gas … contracts`, `gold … forwards` fire on
positions. Prices (raw = filtered for these forms; the negation
stage does not touch them):

| form | P | R | tp | fp |
|---|---|---|---|
| commodity contracts (generic phrase) | .762 | .258 | 16 | 5 |
| specific NEAR8 instrument (any) | .661 | .629 | 39 | 20 |
| energy-specific NEAR8 | .622 | .452 | 28 | 17 |
| metals-specific NEAR8 | .786 | .177 | 11 | 3 |
| ags-specific NEAR8 | 1.000 | .048 | 3 | 0 |
| specific-list(≥2) at instrument | .690 | .323 | 20 | 9 |

Adoption: the **list form** joins the union (U + list above);
the any-specific NEAR8 form does not (its 20 fp are programme
prose with named commodities — the same mass the recall pair
already carries, at worse precision). Per-group forms are
recorded as priced leaves for the decision stage: metals and ags
are precision-grade, energy is recall-grade. The list form's
+3 positives over U are the multi-commodity statement shape —
a filer enumerating two or more named commodities at an
instrument is stating a book, not a programme.

## Updated frontier (enlarged base, negation-filtered, gold)

A∩R P .917 / R .532 → A+P P .808 / R .677 → U P .675 / R .839 →
**U + specific-list P .632 / R .887** → U+V P .505 / R .871
(rejected). The list form extends the frontier's recall end
past every V-leaf combination pass 1 priced, and it closes
pass 1's named carried residue: **Comstock FY2001 is recovered**
— its tabled gas position enumerates named commodities at
instruments, and the list form (with the energy-specific form)
fires on it where every pass-1 form missed. Residue under
U + list: 7 of U's 10 missed positives, all from pass 1's
sparse/vocabulary families.

## What remains unpriced

- Decision stage (Jev form C, p ≥ .80) over the kept set — the
  next pass; its input frontier is now U + list with the stance,
  VaR, total-return, metals and ags leaves as priced features.
- FAS133 / ASU era recall (4 and 1 gold positives — register
  build, CP positives first, remains the binding constraint).
- EXITED_YE tier (2 rows).
- The 10 uncounted register accessions (counts growth, lane 13).
