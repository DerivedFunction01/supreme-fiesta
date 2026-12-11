# S0/S1 re-audit — shard pricing: S1_LOCK ir (19 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of the union of runs
derivative-efts-hits-s01-s1lock-ir-20261204T232624Z (base) and
derivative-efts-hits-s01-s1lock-ir-rd4-20261205T022316Z (the
Colab cure), banked at pricing/s01-reaudit-fires-20261204/
s1lock-ir/ — hits.jsonl 93,531,617 B, sha256 2842e1eb…,
284,868 lines = hits_stored exact (verified first-hand at
this seat); counts.json sha256 bd53797f…, the shard's counts
of record. Banked exceeds counted by exactly 800 — the
+300 (ir_ch_aoci) and +500 (ir_ch_cpcr) pagination
duplicates on the cured cells, absorbed by the join dedupe
(822 duplicate pairs removed across the shard). The three
base-walk HTTP-500 error cells (ir_ch_aoci | 10-K | 2006,
ir_ch_aoci | 10-K | 2008, ir_ch_cpcr | 10-Q | 2007) stand
cured by rd4 and harvested; no live error cell stands on
the shard (account.json: hit_error_cells_total 0,
tranche_complete true). Instrument: the nineteen S1_LOCK
ir leaves of the re-audit population (4131ec9f), priced in
their cascade role — the s1 lock seat: a firing asserts ir
ACTIVE_YE. Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — the frame agrees with knowns on all 37,850
cells (0 disagreements, 0 missing; knowns is a grown
superset and carries a superseded state alongside the gold
state on 2,201 cells). Join accession-exact with dash
normalization on both sides; dedupe on (leaf,
accession:document) — 284,868 rows, 284,046 distinct
pairs. Accessions registered under two or more keys with
divergent ir states (8 accessions, 164 keys) are dropped
from the frame, as in the earlier fragments; recall and
coverage denominators are the full gold ir populations.
Era bands are accession-year bands, as commissioned: E1
pre-2008, E2 2008–2015, E3 2016+ (fiscal-year bandings are
carried in the companion JSON; no verdict differs between
them). Frame ir population: 7,570 keys — INACTIVE 5,455 /
ACTIVE_YE 1,932 / EXITED_YE 183. **These lock prices are
the re-audit's own, priced on the leaves' fired sets
against current gold; they are independent of the v29
demote verdicts that act on these seats, which are inputs
to the re-audit, not conclusions it prices from.**

## Findings

- **The lock seats price as working locks.** Eighteen of
  the nineteen leaves price P(ACTIVE_YE | firing) between
  .760 and 1.000 on their on-frame bases; the shard union
  fires on 1,173 decided keys at P(ACTIVE) .769 and reaches
  902 of 1,932 gold ir ACTIVE keys (recall .467). The s1
  ir lock stratum is not the refuse stratum's mirror: where
  the S1_REFUSE ir legs fired on users two-to-one over
  non-users by count, these seats fire on .467 of all
  ACTIVE keys against .036 of INACTIVE keys — a 12.9×
  rate in the lock's direction (902 of 1,932 ACTIVE
  against 197 of 5,455 INACTIVE).
- **One leaf fails: `ir_fin_mix` — REDO.** The vague
  three-term beacon (`mix NEAR(10) swap NEAR(8) rate`)
  prices .571 pooled and .455 in E3, recall .004; its
  firing population is Item 7A risk prose and
  clearing-house boilerplate. It is the shard's only form
  with no instrument content.
- **The bank-pipeline form prices positive at document
  level.** The IRLC pair — `ir_irlc_v25` (.938, n=176) and
  `ir_lock_irlc` (.936, n=171) — prices the mortgage
  pipeline book where the filer classes its rate locks as
  derivatives, exactly the register's bank-pipeline
  doctrine read from the lock side. The pair is one
  population in two phrasings (near-identical fired sets,
  identical FP specimens): the combination pricing must
  count them once. Their small FP set is the doctrine's
  own negative form — locks named in the documents of
  filers whose register reading does not class them as
  derivatives.
- **The beacon family prices its disclosure surface.**
  The six ch_*/near_* beacons (.758–.862) fire on the
  designated book's own accounting captions — AOCI,
  counterparty credit, hierarchy, ineffectiveness,
  netting, recurring fair value, collateral, designation.
  Their FP mass is structural and named per leaf: AOCI /
  translation residue of dead hedge books (the EXITED
  share, R-D2's form) and policy or exposure prose in
  non-users' Item 7A and policy notes (the INACTIVE
  share). No leaf-level condition cures residue prose;
  the causes are carried on the faces for the combination
  pricing.
- **`ir_tsy_fut_v25` prices entire in this delivery.**
  The leaf stood unwalked in the earlier reaped
  s1lock-ir partial; the delivery walks it complete
  (7,506 counted) and it prices P .885 on n=122, era
  .925/.875/.853.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr run
  4.7×–26.2× per leaf (shard mass 284,068 counted vs
  37,136 estimated, 7.6×) — the same failure as the refuse
  shards: the delta priced these leaves on its own
  corpus, and the register's expectation figures for this
  shard do not stand.
- **FN is the combination's question, not any leaf's.**
  The best single-leaf recall is .214 (ir_near_desig);
  1,030 of 1,932 gold ACTIVE keys are fired by no leaf in
  the shard. Under §7 these are leg prices, not
  derivations: the lock derivation is the stack, and its
  recall is answered there, not leaf by leaf. Unique
  ACTIVE contributions are concentrated — ir_near_desig
  53, ir_ch_aoci 49, ir_ch_cpcr 40, ir_rate_fut_v25 and
  ir_tsy_fut_v25 22 each — and two leaves contribute no
  unique ACTIVE key at all (ir_ch_netting, and
  ir_lock_irlc by construction as the IRLC pair's
  subset).

## Per-leaf prices

### ir_near_desig — `rate NEAR(0) swap NEAR(25) designated` (beacon, fas133)

61,437 rows = counted exact; 500 on-frame. Composition
(ir): ACTIVE_YE 414 / INACTIVE 53 / EXITED_YE 33 —
P(ACTIVE) **.828**, recall **.214**, the shard's recall
carrier among single leaves and its largest unique
contribution (53 ACTIVE keys no sibling fires on). Era:
.868 / .804 / .834 — era-stable. FP specimens: 3146_2015
(EXITED), 4962_2013, 6281_2022, 6955_2022, 31462_2012,
46080_2019 (debt-note issuance history — all 5 swap
mentions in the filing), 51253_2018 (EXITED — deal
contingent swaps passage), 54476_2020 — 86 FP keys in
all, the named forms being designation prose around dead
books and policy captions.
**Verdict: KEEP** — designation prose within swap
distance is the designated book's own surface, priced
.828 at the shard's largest single-leaf recall.

### ir_ch_cpcr — `rate NEAR(0) swap NEAR(40) counterparty` (beacon, fas133)

38,270 counted, 38,770 banked (the +500 cured-cell
duplicates; 501 pairs deduped); 424 on-frame. Composition:
ACTIVE_YE 340 / INACTIVE 62 / EXITED_YE 22 — P(ACTIVE)
**.802**, recall .176. Era: .909 / .753 / .788. FP
specimens: 3453_2022, 7323_2000, 8192_2008 (EXITED),
8504_2008, 15615_2011, 18926_2014, 58361_2011 (an
"Interest Rate Exchange Agreements" note the register
reads as non-use), 72741_2021 — 84 FP keys in all.
**Verdict: KEEP** — counterparty-credit prose within
swap distance is the designated book's own disclosure
surface; the FP side is exposure prose and residue,
named.

### ir_ch_aoci — `rate NEAR(0) swap NEAR(30) comprehensive` (beacon, fas133)

50,776 counted, 51,076 banked (the +300 cured-cell
duplicates; 311 pairs deduped); 413 on-frame. Composition:
ACTIVE_YE 313 / INACTIVE 63 / EXITED_YE 37 — P(ACTIVE)
**.758**, recall .162. Era: .867 / .719 / .737. The FP
side carries the family's named residue form at its
largest: 37 EXITED keys are AOCI balances of terminated
hedge books (R-D2 — residue is not use, and the leaf
cannot tell a live book's AOCI caption from a dead
book's), and the INACTIVE specimens are policy-caption
prose (8947_2014 and 8947_2019 — the derivative
instruments policy note; 6955_2022 — the AOCI components
table). FP specimens: 6955_2022, 8947_2014, 8947_2019,
14930_2023 (EXITED), 46080_2019, 51253_2018 (EXITED),
54476_2020, 54476_2021 — 100 FP keys in all.
**Verdict: KEEP** — .758 on n=413 clears the lock bar;
the residue cause is carried on the face for the
combination pricing, where a stack can price what a
caption cannot separate.

### ir_ch_ineff — `rate NEAR(0) swap NEAR(40) ineffectiveness` (beacon, fas133)

16,824 rows = counted exact; 167 on-frame. Composition:
ACTIVE_YE 144 / INACTIVE 15 / EXITED_YE 8 — P(ACTIVE)
**.862**, recall .075. Era: .875 / .844 / .897 — the
shard's most era-stable beacon. FP specimens: 4962_2013,
20947_2002, 31462_2012, 75208_2014 (risk-factor prose),
732485_2001, 739878_2011 (EXITED), 827054_2017,
883902_2011 (a swap agreement expired June 17, 2010,
narrated in a credit-agreement passage) — 23 FP keys.
**Verdict: KEEP** — ineffectiveness prose exists only
where hedge accounting is actually applied; the form
prices its own precondition.

### ir_near_collat — `rate NEAR(0) swap NEAR(25) collateral` (beacon, offsetting)

17,665 rows = counted exact; 206 on-frame. Composition:
ACTIVE_YE 170 / INACTIVE 29 / EXITED_YE 7 — P(ACTIVE)
**.825**, recall .088. Era: .875 / .787 / .850. FP
specimens: 8504_2008, 15615_2011, 49648_2011, 53456_2010,
57131_2007 (EXITED), 72741_2021, 75208_2014, 203527_2013
— 36 FP keys in all.
**Verdict: KEEP** — collateral prose within swap
distance prices live books' credit-support disclosures
in its offsetting era scope.

### ir_ch_netting — `rate NEAR(0) swap NEAR(40) netting` (beacon, offsetting)

10,103 rows = counted exact; 94 on-frame. Composition:
ACTIVE_YE 76 / INACTIVE 18 / EXITED_YE 0 — P(ACTIVE)
**.809**, recall .039. Era: .889 / .750 / .825. FP
specimens: 7323_2000, 8504_2008, 15615_2011, 57183_2012,
72741_2021, 203527_2013, 915913_2020, 1005276_2013 — 18
FP keys, all INACTIVE (debt-note and Item 7A prose; no
residue share). Unique ACTIVE contribution 0 — every
ACTIVE key it fires on is caught by a sibling.
**Verdict: KEEP** as a leg — it prices .809 on its own
firings; its redundancy is a combination-pricing fact,
carried here, not a defect of the leg.

### ir_ch_hier — `rate NEAR(0) swap NEAR(40) hierarchy` (beacon, fas161)

13,303 rows = counted exact; 107 on-frame. Composition:
ACTIVE_YE 84 / INACTIVE 13 / EXITED_YE 10 — P(ACTIVE)
**.785**, recall .043. Era: E1 empty by construction
(the leaf's fas161 scope postdates the band), E2 .833 /
E3 .736. FP specimens: 4962_2013, 72741_2021, 78890_2013
(pension plan asset category prose), 319458_2020,
739878_2011 (EXITED), 879101_2019, 894405_2024 (EXITED),
1052752_2012 — 23 FP keys in all.
**Verdict: KEEP** — the fair-value-hierarchy caption
complex prices the designated book's disclosure in its
own era scope.

### ir_ch_recurr — `rate NEAR(0) swap NEAR(40) recurring` (beacon, fas161)

15,250 rows = counted exact; 123 on-frame. Composition:
ACTIVE_YE 95 / INACTIVE 15 / EXITED_YE 13 — P(ACTIVE)
**.772**, recall .049. Era: E1 n=1 (P .000 — construction,
not signal), E2 .761 / E3 .800. FP specimens: 15615_2011,
63330_2011, 75208_2014, 77360_2012 (EXITED), 879101_2019,
1011290_2017, 1019542_2009, 1144980_2002 (EXITED) — 28 FP
keys in all.
**Verdict: KEEP** — the recurring-fair-value caption
complex prices the designated book in its era scope.

### ir_irlc_v25 — `"interest rate lock commitments" OR "interest rate lock commitment"` (inst)

10,720 rows = counted exact; 176 on-frame. Composition:
ACTIVE_YE 165 / INACTIVE 7 / EXITED_YE 4 — P(ACTIVE)
**.938**, recall .085. Era: .957 / .918 / .946 —
era-stable. FP specimens: 764038_2003 (asset-liability
management prose), 826154_2019 (loan swap referral fees),
855874_2013 (EXITED), 1010470_2021, 1109546_2014
(EXITED), 1127160_2014 (an IRLC Level 3 fair-value table
the register's reading does not class as a derivative
position — the doctrine's negative form, named),
1325670_2021, 1434621_2012 (EXITED) — 11 FP keys in all.
**Verdict: KEEP** — the bank-pipeline positive form at
document level: where the filer classes its rate locks
as derivatives, the phrase prices the pipeline book at
.938.

### ir_lock_irlc — `"interest rate lock commitments"` (inst)

10,409 rows = counted exact; 171 on-frame. Composition:
ACTIVE_YE 160 / INACTIVE 7 / EXITED_YE 4 — P(ACTIVE)
**.936**, recall .083. Era: .955 / .917 / .944. FP
specimens identical to ir_irlc_v25's eleven — the bare
phrase and the OR form fire on one population (the OR
form adds five keys, none divergent in kind). Unique
ACTIVE contribution 0 by construction.
**Verdict: KEEP** as a leg — it prices .936 on its own
firings; that the pair is one form in two phrasings is
carried on both faces for the combination pricing, which
must count the population once.

### ir_payfix_swp_v25 — `"pay-fixed interest rate swap" OR … OR "receive-fixed interest rate swaps"` (inst)

5,298 rows = counted exact; 70 on-frame. Composition:
ACTIVE_YE 69 / INACTIVE 1 — P(ACTIVE) **.986**, recall
.036, the shard's precision peak. Era: 1.000 / 1.000 /
.952. The single FP: 1130464_2021.
**Verdict: KEEP** — the exact pay/receive-fixed phrase
prices the filer's own swap book with one false firing
on the walked frame.

### ir_swaption_v25 — `"interest rate swaptions" OR "interest rate swaption" OR "payer swaptions" OR "receiver swaptions"` (inst)

2,862 rows = counted exact; 37 on-frame. Composition:
ACTIVE_YE 34 / INACTIVE 2 / EXITED_YE 1 — P(ACTIVE)
**.919**, recall .018 (thin — stated plainly). Era:
.857 / 1.000 / .818. FP specimens: 723531_2025 (EXITED —
a swaption note for a book the register reads as exited),
763901_2001, 1156375_2016.
**Verdict: KEEP** — the exact swaption phrase prices the
instrument's own book; the base is thin and the price is
a leg price.

### ir_tsy_fut_v25 — `"treasury futures" OR "eurodollar futures" OR "bond futures" OR "treasury note futures"` (inst)

7,506 rows = counted exact — walked entire in this
delivery; the leaf was the one hole in the earlier reaped
partial (75 cells unwalked there) and prices here on the
completed set. 122 on-frame. Composition: ACTIVE_YE 108 /
INACTIVE 11 / EXITED_YE 3 — P(ACTIVE) **.885**, recall
.056, and 22 ACTIVE keys unique to this leaf in the
shard. Era: .925 / .875 / .853. FP specimens: 18926_2014,
60549_2024 (risk-management prose including a
no-contracts statement), 75488_2022, 78890_2013,
859139_2004 (EXITED), 1010552_2009, 1033012_2000,
1045702_2000 — 14 FP keys in all.
**Verdict: KEEP** — the futures phrase prices held
futures books across all three eras.

### ir_rate_fut_v25 — `"interest rate futures" OR "interest-rate futures" OR "fed funds futures"` (inst)

6,378 rows = counted exact; 126 on-frame. Composition:
ACTIVE_YE 109 / INACTIVE 13 / EXITED_YE 4 — P(ACTIVE)
**.865**, recall .056, 22 unique ACTIVE keys. Era: .930 /
.857 / .741 — the E1 strength is fund and bank futures
books; the decay is carried on the face. FP specimens:
1045702_2000 (advisor descriptions), 1080657_2008,
1094831_2001, 1108134_2000, 1227265_2014, 1230245_2004,
1269190_2014 (EXITED), 1381197_2020 — 17 FP keys in all.
**Verdict: KEEP** — the futures-phrase family prices
from the instrument side in both its phrasings (this
leaf and ir_tsy_fut_v25), with distinct catches (22
unique ACTIVE keys each).

### ir_lock_dlc — `"derivative loan commitments" AND "interest rate"` (inst)

2,081 rows = counted exact; 30 on-frame. Composition:
ACTIVE_YE 26 / INACTIVE 4 — P(ACTIVE) **.867**, recall
.013 (thin — stated plainly). Era: E2 .826 on the mass,
E1 and E3 clean on n=1 and n=6. FP specimens: 1038773_2011
and 1038773_2013 (the filer's derivative-loan-commitments
policy caption in both years — the register reads the
commitments as non-derivative), 1408534_2007,
1449794_2008.
**Verdict: KEEP** — derivative-loan-commitment prose
prices the pipeline form at the register on its small
base; the policy-caption FP form is named.

### ir_lock_tlock — `"treasury lock agreements" AND "hedge"` (inst)

2,806 rows = counted exact; 47 on-frame. Composition:
ACTIVE_YE 37 / INACTIVE 8 / EXITED_YE 2 — P(ACTIVE)
**.787**, recall .019. Era: 1.000 / .846 / .667 — the E3
decay is the AOCI-reclassification form: locks settled in
earlier years reclassifying through later filings'
captions (949039_2017, 1090872_2023). FP specimens:
58492_2021 (EXITED), 58492_2023, 915913_2007, 949039_2017,
1090872_2023, 1158449_2012 (EXITED), 1158449_2015,
1562528_2016 (borrower interest rate caps in a loan
portfolio footnote) — 10 FP keys in all.
**Verdict: KEEP** — treasury-lock prose prices issuance
hedging; the decay and its cause are carried on the
face.

### ir_fwdstart_v25 — `"forward-starting interest rate swaps" OR "forward-starting interest rate swap" OR "forward starting interest rate swaps"` (inst)

10,505 rows = counted exact; 104 on-frame. Composition:
ACTIVE_YE 79 / INACTIVE 19 / EXITED_YE 6 — P(ACTIVE)
**.760**, recall .041. Era: .882 / .765 / .717 — a real
decay, carried on the face: the phrase increasingly
rides issuance-history and refinancing prose in later
filings (46080_2019 — the 2014 notes issuance history;
58492_2023). FP specimens: 14930_2009, 14930_2023
(EXITED), 31462_2012, 46080_2019, 56873_2021, 58492_2014
(EXITED), 58492_2023, 60549_2024 — 25 FP keys in all.
**Verdict: KEEP** — the exact instrument phrase prices
.760 on n=104; the decay is a property of the phrase's
later-era prose, priced here, not a defect the leaf
hides.

### ir_b2b_swp — `"back-to-back swaps" AND "interest rate"` (inst)

462 rows = counted exact; 7 on-frame, all ACTIVE_YE —
P(ACTIVE) **1.000**, recall .004 (thin — stated plainly;
no price beyond a leg price stands on n=7). Era: E2 and
E3 clean on n=3 and n=4. No FP on the walked frame. The
form is not its refuse-seat sibling (ir_b2b_swap,
`"back-to-back" AND "interest rate swap"`, priced in the
S1_REFUSE ir shard): the lock phrasing's fired population
is a different, smaller set, and on the register's frame
it is uniformly user keys.
**Verdict: KEEP** as a thin leg — the lock phrasing
prices clean on its small base; the seat is carried at
leg weight.

### ir_fin_mix — `mix NEAR(10) swap NEAR(8) rate` (positive)

1,413 rows = counted exact; 14 on-frame. Composition:
ACTIVE_YE 8 / INACTIVE 6 — P(ACTIVE) **.571**, recall
.004. Era: E2 1.000 on n=3, E3 **.455** on n=11 — the
modern-era firings are majority non-user. FP specimens:
26324_2017, 37785_2017, 1120193_2022 and 1120193_2023
(Nasdaq clearing-house prose), 1364479_2019 (an Item 7A
may-enter passage), 1396009_2016 — the firing population
is interest-rate-risk boilerplate in which "mix" binds
to portfolio or revenue mix, not to any instrument.
**Verdict: REDO** — the form has no instrument content
to bind a lock to: a three-term NEAR chain anchored on
"mix" prices the risk-section's vocabulary, not a book.
The redo's direction: retire the beacon, or re-express
it on an instrument term and fire-verify before it
takes a seat.

## Coverage account

Cells: 950 counted cells over the nineteen leaves; 914
positive walk cells harvested, cell-for-cell, the
remaining 36 carrying counts 0 and standing unwalked
under the zero-cell rule; EX-13 cells carry counts 0
throughout (account.json expected_ex13 0 on every leaf).
The three cured error cells stand in the harvested set,
verified in the fire account. Banked 284,868 = counted
284,068 + 800 pagination duplicates on the two cured
leaves, absorbed by the join dedupe. Shard verdicts:
keep 18 / redo 1 / augment 0.
