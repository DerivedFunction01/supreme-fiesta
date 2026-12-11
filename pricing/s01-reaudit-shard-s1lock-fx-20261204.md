# S0/S1 re-audit — shard pricing: S1_LOCK fx (12 fired leaves + 1 banked)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s1lock-fx-rd2-20261204T225458Z,
banked in-repo at pricing/s01-reaudit-fires-20261204/s1lock-fx/
— hits.jsonl 55,051,000 B, sha256 edd0bc5d…, 169,267 lines =
hits_stored exact (verified first-hand at this seat);
counts.json sha256 72a733d9…, the shard's counts of record
(counts run derivative-efts-counts-s01-s1lock-fx-20261204T214643Z).
Instrument: the fx S1_LOCK leaves of the re-audit population
(4131ec9f), priced in their cascade role — the s1 lock seat:
a firing asserts fx ACTIVE_YE. Twelve leaves were FIRE-NEEDED
and fired for this re-audit; the thirteenth fx S1_LOCK leaf,
fx_curr_not_near20_v27, was BANKED (v27 shard-A store) and is
priced on that store below — its register verdict, stated
against its local fragment disposition on its face. Bar:
current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows) alongside —
the frame agrees with knowns on all 7,570 fx cells (0
disagreements, 0 missing; knowns is a grown superset and
carries a superseded state alongside the gold state on 440
fx cells). Join accession-exact with dash normalization on
both sides; dedupe on (leaf, accession:document) — 169,267
rows over the 12 fired leaves, 168,753 distinct pairs (514
pagination duplicates removed, 500 of them in fx_ch_aoci).
Accessions registered under two or more keys with divergent
fx states (8) are dropped from the frame: 7 are
multi-registrant accessions (21 keys) and one is the
blank-accession bucket (138 keys — 86 INACTIVE / 49
ACTIVE_YE / 3 EXITED_YE — carrying no accession, which no
hit can join by construction). Era bands are accession-year
bands, as commissioned: E1 pre-2008, E2 2008–2015, E3 2016+
(the fx sibling fragment used E1 2001–2008 / E2 2009–2016 /
E3 2017–2025; both bandings are carried in the companion
JSON and no verdict differs between them). Frame fx
population: 7,411 keys — INACTIVE 5,742 / ACTIVE_YE 1,535 /
EXITED_YE 134 (gold: 7,570 — 5,836 / 1,597 / 137).

## Findings

- **The lock seat's beacon family carries the shard; the
  bare instrument phrases do not.** Six of the seven
  `currency NEAR(2) forward NEAR(n) <beacon>` leaves price
  P(ACTIVE) .82–.90 — the FAS 133/161 disclosure furniture
  (designation, counterparty, hierarchy, ineffectiveness,
  netting, recurring) exists in a filing because a
  designated fx book is being reported. The two leaves that
  fire on the bare quoted instrument name price worst:
  fx_inst_fwdexch_v24 ("forward exchange contracts") at
  .620 on the shard's second-largest key base, and
  fx_curr_fut_v25 ("currency futures") at .686 with an era
  collapse. The phrase names the programme; the beacon
  names the book.
- **fx_curr_not_near20_v27 — the register price confirms
  the local verdict in both its halves.** Priced here on
  its banked store against current gold: P(ACTIVE) **.877**,
  recall **.344**, n=602 — against the local fragment price
  (725e5412) of P .878 / n=572 on the earlier frame. The
  local disposition — adopt-as-stratum / reject-as-lock —
  stands: 74 wrong-state keys (57 INACTIVE + 17 EXITED)
  stand among its firings, so the delta's lock claim does
  not reproduce at the register either, and a lock leg
  firing 12.3% wrong-state cannot carry the seat's
  assertion; its recall (.344, more than the other twelve
  leaves' best two combined) is exactly the stratum value
  the local adoption recorded. This document-level price is
  its register verdict: REDO as the S1_LOCK leg, stratum
  adoption confirmed on the same face.
- **fx_inst_fwdexch_v24 — REDO.** The mass leaf (28,983
  counted) is the shard's worst precision: it fires on 368
  frame keys at P .620, era-flat (.66/.64/.58 — no era
  cure), and its FP population is named: standing
  stated-practice prose ("Periodically, the Company enters
  into forward exchange contracts to reduce the earnings
  and cash flow impact…" — 100378, INACTIVE in six serial
  years 2011–2016), programme prose with no contract
  standing at the anchor, and express non-use statements
  (1012967_2002: "we have not entered into any significant
  foreign currency forward exchange contracts"). A bare
  quoted phrase cannot distinguish a position from the
  practice that describes it.
- **The two AUGMENT leaves share one named cause.**
  fx_ch_aoci (.741, era .897→.700) and fx_ch_recurr (.767,
  E2 dip .682) fire inside policy-note and fair-value prose
  that names the instrument class beside AOCI/translation
  or recurring-measurement content in filers with no fx
  position at the anchor — including express non-position
  statements (1022652_2017: "the Company had no outstanding
  foreign currency exchange forward contracts" at both
  balance dates; 1036188_2012, the same form in Item 7A).
  AOCI carries translation residue, which is not use
  (R-D2); the window cannot tell residue from a hedge
  book. The augment condition is stated per leaf in EFTS
  form (a non-position exclusion), fire-verified before it
  takes the seat.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  fx_ccirs_v25 11,856 vs 1,795 (6.6×), fx_ch_aoci 23,376
  vs 3,266 (7.2×), fx_ch_cpcr 16,970 vs 2,830 (6.0×),
  fx_ch_hier 11,799 vs 2,184 (5.4×), fx_ch_ineff 7,160 vs
  866 (8.3×), fx_ch_netting 6,467 vs 1,088 (5.9×),
  fx_ch_recurr 9,925 vs 1,672 (5.9×), fx_curr_fut_v25
  3,375 vs 614 (5.5×), fx_fwd_agree_v25 960 vs 139 (6.9×),
  fx_inst_fwdexch_v24 28,983 vs 2,627 (11.0×),
  fx_lock_netinv 11,145 vs 2,167 (5.1×), fx_near_desig
  36,752 vs 5,381 (6.8×) — shard mass 168,768 counted vs
  24,629 estimated. The delta priced these leaves on its
  own corpus; the register's expectation figures for this
  shard do not stand.
- **FN is the stack's, not any leg's.** Each leaf's recall
  is small (.007–.194 among the fired leaves) — lock legs
  are precision instruments and are priced as such. The 12
  fired leaves together fire 978 frame keys (684 ACTIVE /
  247 INACTIVE / 47 EXITED), P .699, recall .446; with
  fx_curr_not_near20_v27 the union reaches 1,153 keys (830
  ACTIVE), P .720, recall .541 — and 705 gold ACTIVE keys
  are fired by no leaf in the shard. Per leaf, the ACTIVE
  keys a sibling catches and the leaf misses run 302
  (fx_curr_not_near20_v27) to 820 (fx_fwd_agree_v25).
  Under §7 these are leg prices, not derivations: the
  lock's FN is answered by the combination, not by widening
  any leg singly.
- **EXITED firings are carried, not hidden.** Several
  leaves fire on EXITED_YE keys above the EXITED base rate
  (fx_ch_aoci covers 10.5% of frame EXITED keys,
  fx_inst_fwdexch_v24 18.7%, fx_curr_not_near20_v27 12.7%):
  a closed fx book leaves the same disclosure furniture
  behind for a year or two. The lock asserts ACTIVE_YE at
  the anchor, so those firings count wrong-state in every
  price here; they are named in each leaf's composition
  rather than folded into ACTIVE.

## Per-leaf prices

### fx_ch_ineff — `currency NEAR(2) forward NEAR(40) ineffectiveness`

7,160 rows = counted exact; 89 on-frame keys. Composition
(fx): ACTIVE_YE 80 / INACTIVE 6 / EXITED_YE 3 —
P(ACTIVE) **.899**, the shard's best precision. Era: E1
1.000 (n=28) / E2 .818 / E3 .941. Recall .052. Ineffectiveness
is measured only where a designated fx hedge exists; the
prose has no non-user population of size. FP specimens:
104207_2013, 31462_2012, 319201_2016, 70502_2011,
74303_2013, 945436_2010 (INACTIVE); 1029318_2010,
1067701_2010, 944695_2011 (EXITED).
**Verdict: KEEP.**

### fx_ch_netting — `currency NEAR(2) forward NEAR(40) netting`

6,467 rows = counted exact; 67 on-frame keys. Composition:
ACTIVE_YE 59 / INACTIVE 5 / EXITED_YE 3 — P(ACTIVE)
**.881**, era-flat (.917/.870/.875). Recall .038.
Offsetting-era netting disclosure beside currency forwards
is position furniture. FP specimens: 1227265_2014,
1468910_2016, 1611110_2015, 20290_2000, 913142_2008
(INACTIVE); 1403256_2007, 1533932_2018, 54480_2020
(EXITED).
**Verdict: KEEP.**

### fx_ccirs_v25 — `"cross-currency interest rate swap" OR "cross-currency interest rate swaps" OR "cross currency swap"`

11,856 rows banked, 11,855 distinct pairs (1 duplicate);
127 on-frame keys. Composition: ACTIVE_YE 110 / INACTIVE
12 / EXITED_YE 5 — P(ACTIVE) **.866**, era .912/.906/.820.
Recall .072. The instrument's own name: a CCIRS
double-grounds fx under R-B1 unless defeated, and the
register price is what an undefeated naming is worth. The
wrong-state firings have two named forms: closed-history
narration (1520697_2022 and 1520697_2023 — the swaps were
settled in January 2021 in conjunction with the U.K. Sale
and are narrated as history two years on) and
class-unspecified mentions (1163668_2020 — no cross-currency
swap attested anywhere in the filing; the filer's derivative
population is interest-rate only, and its MD&A denies fx
exposure outright). FP specimens: 1163668_2020, 1370755_2017,
1520697_2022, 1520697_2023, 1726978_2020, 1748790_2024
(INACTIVE); 10427_2000, 1749723_2023, 51253_2018,
732712_2005 (EXITED).
**Verdict: KEEP** — lock-grade in the stack, with the
closed-history narration share carried on the face.

### fx_lock_netinv — `"net investment hedge" AND "currency"`

11,145 rows banked, 11,144 distinct pairs; 127 on-frame
keys. Composition: ACTIVE_YE 108 / INACTIVE 16 / EXITED_YE
3 — P(ACTIVE) **.850**, era-flat (.857/.818/.863). Recall
.070. A net investment hedge is a designated fx position
by construction; the form names the designation and the
class in one breath. FP specimens: 1020569_2016,
1040426_2015, 1163668_2020, 1326160_2006, 1420800_2012,
1679688_2016, 1748790_2024, 310142_2016, 31462_2012,
4962_2013 (INACTIVE, of 16).
**Verdict: KEEP.**

### fx_ch_cpcr — `currency NEAR(2) forward NEAR(40) counterparty`

16,970 rows banked, 16,969 distinct pairs; 203 on-frame
keys. Composition: ACTIVE_YE 171 / INACTIVE 24 /
EXITED_YE 8 — P(ACTIVE) **.842**, era .837/.792/.886.
Recall .111. Counterparty-credit prose rides in the
derivative note of a designated book. FP specimens:
1018164_2008, 1040829_2001, 104207_2013, 1095007_2014,
1101302_2019, 1101302_2020, 1101302_2021, 1227265_2014,
1348952_2005, 1369628_2014 (INACTIVE, of 24).
**Verdict: KEEP.**

### fx_fwd_agree_v25 — `"foreign exchange forward agreements" OR "currency forward agreements" OR "foreign currency forward positions"`

960 rows = counted exact; 12 on-frame keys. Composition:
ACTIVE_YE 10 / INACTIVE 1 / EXITED_YE 1 — P(ACTIVE)
**.833** on n=12 (thin — stated plainly; the verdict is a
leg price). Recall .007. The formal instrument name in its
agreement/positions dress is nearly as clean as the CCIRS
name; the population is simply small. FP specimens:
4962_2013 (INACTIVE), 1381272_2010 (EXITED).
**Verdict: KEEP.**

### fx_near_desig — `currency NEAR(2) forward NEAR(25) designated`

36,752 counted, 36,747 distinct pairs; 360 on-frame keys —
the fired leaves' largest key base. Composition: ACTIVE_YE
297 / INACTIVE 45 / EXITED_YE 18 — P(ACTIVE) **.825**, era
.918/.820/.803; recall **.194**, the fired leaves' best.
Designation proximity is the lock's own context. FP
specimens: 1020569_2016, 1031028_2013, 1039399_2021,
104207_2013, 107263_2011, 107832_2009 (INACTIVE — designation
prose over closed or other-class books); EXITED specimens
in the companion JSON (18 keys).
**Verdict: KEEP.**

### fx_ch_hier — `currency NEAR(2) forward NEAR(40) hierarchy`

11,799 rows = counted exact; 113 on-frame keys.
Composition: ACTIVE_YE 93 / INACTIVE 17 / EXITED_YE 3 —
P(ACTIVE) **.823** (E2 .837 / E3 .813; no pre-2008
population — era_scope fas161). Recall .061. The FAS 161
fair-value hierarchy table is designated-book furniture.
FP specimens: 107263_2011, 1095007_2014, 1318605_2017,
1359931_2017, 1369628_2014, 1412408_2021, 1468910_2016,
1481792_2013, 1506932_2012, 1666138_2022 (INACTIVE, of 17).
**Verdict: KEEP.**

### fx_ch_aoci — `currency NEAR(2) forward NEAR(30) comprehensive`

23,875 rows banked of 23,376 counted (500 pagination
duplicates; 23,375 distinct identities — one short of the
counts total, the fire account's specimen-checked
reconciliation); 278 on-frame keys. Composition: ACTIVE_YE
206 / INACTIVE 58 / EXITED_YE 14 — P(ACTIVE) **.741**, era
.897/.700/.700. Recall .134. The window spans the policy
note's instrument naming and the AOCI section in one
breath: it fires on express non-position statements
(1022652_2017 — "no outstanding foreign currency exchange
forward contracts" at both balance dates, the filing's
only other fx content being translation and risk-factor
prose; 1036188_2012 — the same express form in Item 7A)
and on translation residue, which is not use (R-D2). FP
specimens: 1020569_2016, 1022652_2017, 1022652_2018,
1022652_2019, 1036188_2012, 1036188_2015 (INACTIVE);
1022652_2011, 1029318_2010, 10427_2000, 1121484_2018
(EXITED).
**Verdict: AUGMENT** — added condition, in EFTS form:
`AND NOT ("no outstanding" NEAR(8) forward OR "have not
entered into" NEAR(8) forward OR "did not have any"
NEAR(8) forward)`. The condition names the FP cause
exactly (express non-position statements inside the
window); it is fire-verified before the augmented form
takes the seat.

### fx_ch_recurr — `currency NEAR(2) forward NEAR(40) recurring`

9,925 rows = counted exact; 120 on-frame keys. Composition:
ACTIVE_YE 92 / INACTIVE 22 / EXITED_YE 6 — P(ACTIVE)
**.767**, era .833/.682/.814. Recall .060. Recurring
fair-value measurement prose is one step removed from the
book: it rides in filers whose fx book is closed
(EXITED specimens 1029318_2010, 107140_2014) or absent
(107140_2016 — whole-filing census: no contract of this
class named anywhere) and in the same serial non-position
family as fx_ch_aoci (1022652_2018). FP specimens:
1022652_2018, 1031028_2013, 1035748_2008, 104207_2013,
107140_2016, 1287032_2011 (INACTIVE).
**Verdict: AUGMENT** — the same added condition as
fx_ch_aoci, in EFTS form: `AND NOT ("no outstanding"
NEAR(8) forward OR "have not entered into" NEAR(8)
forward OR "did not have any" NEAR(8) forward)`,
fire-verified before it takes the seat. The two leaves'
FP cause is one cause; the condition is one condition.

### fx_curr_fut_v25 — `"currency futures" OR "foreign currency futures" OR "foreign exchange futures"`

3,375 rows = counted exact; 86 on-frame keys. Composition:
ACTIVE_YE 59 / INACTIVE 25 / EXITED_YE 2 — P(ACTIVE)
**.686**, era .861/.516/.632 — the pre-2008 price does not
survive FAS 161. FP specimens: 1156375_2010 (the note's FX
row is dashed for both years — programme prose, no contract
at the anchor), 1327068_2006 (the fund's futures are WTI
crude oil contracts; foreign-currency content is generic
risk-factor prose about non-U.S. exchanges), 1372813_2010,
1376227_2007, 1392972_2021, 1396878_2008 (INACTIVE).
**Verdict: REDO** — no era cure exists and the quoted name
no longer selects the class. The redo's direction: bind
the instrument name to an fx position context
(notional/outstanding proximity) as a new leaf,
fire-verified before it takes the seat.

### fx_inst_fwdexch_v24 — `"forward exchange contracts"`

28,983 counted, 28,977 distinct pairs; 368 on-frame keys.
Composition: ACTIVE_YE 228 / INACTIVE 115 / EXITED_YE 25 —
P(ACTIVE) **.620**, era .656/.641/.576. Recall .149 — the
fired leaves' second-best recall buys the shard's worst
precision. The FP population is standing stated-practice
prose (100378 INACTIVE in 2011, 2013, 2014, 2015, 2016 on
the same "Periodically, the Company enters into forward
exchange contracts…" sentence, with no position at any of
those anchors), programme prose, and express non-use
(1012967_2002). FP specimens: 100378_2011, 100378_2013,
100378_2014, 100378_2015, 100378_2016, 1012967_2002
(INACTIVE); 1007587_2008, 1022652_2011, 1029318_2010,
10427_2000 (EXITED).
**Verdict: REDO** — the bare phrase reads the programme,
not the position, at every era. The redo's direction: a
new NEAR form binding the phrase to a position context
(notional, outstanding, or fair-value proximity),
fire-verified before it takes the seat; as carried, the
leaf cannot hold the lock seat.

### fx_curr_not_near20_v27 — `currency NEAR(20) notional` (banked store; register verdict)

Not in the commission's fire shard — evidence BANKED in
the population: v27 shard-A store, run
derivative-efts-counts-v27-a-rd2-20261203T195408Z
hits.jsonl (805,636 lines, sha256 c61c6e9c…, verified
first-hand), leaf walked 50/50 cells; 51,838 rows carry
this leaf, 51,834 distinct pairs; 602 on-frame keys.
Composition: ACTIVE_YE 528 / INACTIVE 57 / EXITED_YE 17 —
P(ACTIVE) **.877**, era-flat (.871/.871/.885), recall
**.344** — the widest recall of any fx S1_LOCK leaf, more
than the fired leaves' best two combined. Local
disposition (pricing/v27-scoring-20261203.md, 725e5412):
adopt-as-stratum / reject-as-lock, on P(ACTIVE) .878 /
P(usage) .907 / R .481, n=572 — the delta's lock claim (0
Gold FPs on its own corpus) did not reproduce locally: 53
INACTIVE and 17 EXITED specimens stood among its hits.
**Relationship, stated on the face:** this document-level
price on current gold reproduces the local price almost
exactly (.877 vs .878; the frame grew, n 572 → 602, the
INACTIVE count 53 → 57, EXITED 17 → 17) and confirms the
local verdict in both its halves. As a stratum/feature the
leaf is adopted and its price here is the adoption's
register basis. As the S1_LOCK leg it is rejected: a lock
asserts ACTIVE_YE, and 74 wrong-state keys (12.3% of its
firings) is stratum-grade evidence, not lock-grade.
**Verdict: REDO** (as the lock leg) — the redo's direction
is the stratum role the leaf already holds; a lock-grade
form must exclude the wrong-state population by
construction, and no width adjustment to NEAR(20) is
priced here that does so.

## Coverage account

Cells: 600 counted cells over the 12 fired leaves
(fx_ch_hier 37 walk cells — its grid starts at FAS 161);
every positive walk cell harvested, zero live error cells
on any leaf (account.json hit_error_cells empty entire;
tranche_complete true). Banked 169,267 = 168,768 counted +
499 net pagination surplus on fx_ch_aoci (500 duplicate
rows; 23,375 distinct identities against 23,376 counted).
The EX-13 grid carries counts 0 for every leaf and stands
unwalked under the zero-cell rule. Shard verdicts over the
12 fired leaves: keep 8 / augment 2 / redo 2; with the
banked thirteenth leaf priced on the same face: keep 8 /
augment 2 / redo 3.
