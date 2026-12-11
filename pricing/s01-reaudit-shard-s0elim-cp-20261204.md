# S0/S1 re-audit — shard pricing: S0_ELIM cp (3 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s0elim-cp-20261204T220228Z, banked
in the fire set at pricing/s01-reaudit-fires-20261204/
s0elim-cp/ — hits.jsonl 3,895,593 B, sha256 70f8601f…,
11,141 lines = hits_stored exact (verified first-hand at
this seat); counts.json sha256 053331d6… alongside, and
the shard's account.json carries verdict EXACT on all
three leaves with no error cells. Instrument: the three
S0_ELIM cp leaves of the re-audit population (4131ec9f),
priced in their cascade role — the s0 elimination seat: a
firing asserts the filer's cp complex is non-usage
(physical-delivery / NPNS-elected / pass-through prose)
and eliminates the key before the lock seats. Bar:
current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — of 8,991 cp keys present in both, 8,534 agree
and 457 differ: knowns is the live register view and
carries supersessions landed after the 16:33 stamp; the
stamped key-cells file is the pricing basis. Join
accession-exact with dash normalization on both sides;
dedupe on (leaf, accession:document) — 11,141 rows,
11,141 distinct pairs (zero pagination duplicates in the
shard). Five accessions in the cp frame are registered
under two or more keys with divergent cp states; one was
fired by this shard's leaves (by cp_nh_fueladj — the
accession carrying 23426_2000 INACTIVE / 72741_2000
ACTIVE_YE / 106170_2000 INACTIVE) and dropped from
per-key pricing; the other four were not fired. Era
bands are accession-year bands: E1 pre-2008, E2
2008–2015, E3 2016+. Frame cp population: 7,570 keys —
INACTIVE 6,514 / ACTIVE_YE 994 / EXITED_YE 62.

## Findings

- **Two of the three leaves are inverted as elimination
  instruments, in every era.** `cp_nh_fueladj` prices
  P(non-ACTIVE) .233 (leak .767, n=43) and `cp_nh_ltsup`
  .175 (leak .825, n=80) — a firing of either leaf lands
  on a live financial commodity book three to five times
  out of six. The shard union is majority-wrong: 97
  ACTIVE against 61 non-ACTIVE over 158 fired keys
  (P .386).
- **`cp_nh_surchg` — KEEP.** The shard's only keep-band
  leaf: elimination precision .778 on n=54, no era
  inversion (1.000 thin / .667 / .824); its leak is
  named and bounded (12 keys).
- **`cp_nh_fueladj` — REDO.** "Fuel adjustment clause"
  is regulated-utility rate-recovery prose; it selects
  exactly the utility population that carries financial
  fuel and power books. The clause narration and the
  hedge book are the same filing's two faces.
- **`cp_nh_ltsup` — REDO.** The NPNS recital is ASC 815
  scope-exception prose, and it stands in the
  derivatives policy note of filers who have a
  derivative complex to scope. Under R-B9 the elected
  physical contracts are non-usage — but the recital's
  presence is derivative-existence prose, not its
  absence, and as an elimination instrument the leaf
  fires on 6.6% of ALL gold cp ACTIVE keys.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  cp_nh_fueladj 2,417 vs 224 (10.8×), cp_nh_ltsup 4,238
  vs 1,177 (3.6×), cp_nh_surchg 4,486 vs 496 (9.0×) —
  shard mass 11,141 counted vs 1,897 estimated. As in
  the sibling shards, the register's expectation figures
  for this shard do not stand.
- **FN is fragmentation, not absence.** The union
  reaches only 61 of 6,576 non-ACTIVE keys (0.9%), and
  each leaf misses 19–51 non-ACTIVE keys a sibling leaf
  fires on. Under §7 these are leg prices, not
  derivations: the legs combine with the seats they
  eliminate against, and the combination — not any leg
  singly — is where the elimination's FN is answered.

## Per-leaf prices

### cp_nh_fueladj — `"fuel adjustment clause" AND "electricity"` (role: negative)

2,417 rows = counted exact (50 positive cells); 2,417
distinct pairs (no duplicates); 2,011 distinct
accessions, 43 on-frame, plus 1 fired accession dropped
as divergent-state (named in the header). Composition
(cp): ACTIVE_YE 33 / INACTIVE 10 / EXITED_YE 0 —
P(non-ACTIVE) **.233**, leak **.767**. Era: E1 .091
(n=11) / E2 .200 (n=15) / E3 .353 (n=17) — inverted in
every era, improving only toward the present. Coverage:
3.32% of all gold ACTIVE keys against 0.15% of INACTIVE
and 0% of EXITED — the leaf fires on users at ~22× the
rate on non-users. FP specimens: 100122_2014,
1047862_2006, 1047862_2007, 1047862_2008, 1089819_2014,
1089819_2017, 1109357_2000, 1111711_2014 — 33 FP keys in
all. The register names the mechanism: the fuel
adjustment clause is the rate-recovery mechanism of
regulated electric utilities, narrated in the rate and
regulatory notes of the same 10-Ks that carry financial
commodity books — AEP (4904_2017) carries a power /
coal / natural gas mark-to-market book at the anchor
(gross assets $689.9M / gross liabilities $615.2M, with
designated commodity cash flow hedges outstanding);
Duke Energy Carolinas (30371_2006) carries commodity
cash flow hedges with deferred gains in AOCI at the
anchor; El Paso Electric (31978_2018) states its own
NPNS determination carves out non-NPNS gas contracts
with optionality outstanding at the anchor. The clause
does not mark the absence of a book; it marks the
regulated population that hedges. FN: 6,504 of 6,514
gold INACTIVE keys unfired; sibling-fired misses 51
(specimens: 1014041_2011, 1035216_2001, 1090727_2020,
1090727_2022, 1090727_2023, 1166003_2018, 1176334_2002,
1177702_2016).
**Verdict: REDO** — retire the form from the elimination
seat. No added EFTS condition separates the clause
narration from the hedge book, because both are carried
in the same notes of the same filings; the phrase
prices as a regulated-utility population marker, not an
eliminator.

### cp_nh_ltsup — `"normal purchases and normal sales" AND "electricity"` (role: negative)

4,238 rows = counted exact (50 positive cells); 4,238
distinct pairs (no duplicates); 4,028 distinct
accessions, 80 on-frame. Composition (cp): ACTIVE_YE 66
/ INACTIVE 13 / EXITED_YE 1 — P(non-ACTIVE) **.175**,
leak **.825**, the shard's most inverted leaf. Era: E1
.125 (n=8) / E2 .115 (n=26) / E3 .217 (n=46) — inverted
in every era. Coverage: 6.64% of all gold ACTIVE keys
against 0.20% of INACTIVE and 1.61% of EXITED — the
leaf fires on users at ~33× the rate on non-users. FP
specimens: 100122_2014, 100493_2014, 100548_2010,
1024401_2000, 1039684_2008, 1057877_2009, 1064728_2011,
1064728_2018 — 66 FP keys in all. The cause is the form
itself: the normal purchases and normal sales recital
is the ASC 815 scope exception, and a filer recites it
because it holds contracts the exception must scope
out. The register's own specimen states the structure
exactly — Ford (37996_2011): the NPNS election "covers
physical supply contracts for production, which sit
outside this carried derivative population," the carried
population being $2,396M notional of automotive
commodity forwards and options at the anchor. The
elected physical contracts are true non-usage under
R-B9 — a physical-delivery book firing this leaf is a
true negative — but the leaf cannot distinguish the
filer whose book is only that from the filer whose
policy note recites the election beside a financial
book, and the second population dominates the firings
five to one. FN: 6,501 of 6,514 INACTIVE keys unfired;
sibling-fired misses 47 (specimens: 1014041_2011,
1090727_2020, 1090727_2022, 1090727_2023, 1166003_2018,
1176334_2002, 1177702_2016, 1260828_2013).
**Verdict: REDO** — retire the form from the elimination
seat. The recital is derivative-existence prose; an
elimination leg built on it eliminates the users.

### cp_nh_surchg — `"fuel surcharges" AND "diesel"` (role: negative)

4,486 rows = counted exact (50 positive cells); 4,486
distinct pairs (no duplicates); 4,328 distinct
accessions, 54 on-frame. Composition (cp): ACTIVE_YE 12
/ INACTIVE 41 / EXITED_YE 1 — P(non-ACTIVE) **.778**,
leak **.222**, the shard's best precision. Era: E1
1.000 (n=2, thin — stated plainly) / E2 .667 (n=18) /
E3 .824 (n=34) — no inversion; the E2 dip is the small
cell. Coverage: 1.21% of ACTIVE keys against 0.63% of
INACTIVE and 1.61% of EXITED. FP specimens: 100493_2014,
1067983_2012, 107815_2007, 107832_2009, 1318742_2022,
1340122_2009, 1421461_2008, 1618673_2015 — 12 FP keys in
all. The leak class is named: diversified filers whose
diesel-surcharge pass-through prose rides in segment or
subsidiary MD&A while a financial commodity book stands
elsewhere in the group — Tyson Foods (100493_2014)
carries designated and undesignated commodity futures,
options and forwards at the anchor ($17M / $78M and
$42M / $80M assets / liabilities); Seaboard (88121_2021,
88121_2022) carries grain, soybean-oil and heating-oil
notionals at its anchors; Berkshire Hathaway
(1067983_2012) carries its subsidiaries' books under
group prose. The leaf's own population — carriers and
food distributors passing diesel costs through — is
otherwise what it asserts: physical-cost prose with no
financial book. FN: 6,473 of 6,514 INACTIVE keys
unfired; sibling-fired misses 19 (specimens:
1035216_2001, 1396633_2019, 1427437_2008, 1749723_2023,
277375_2010, 277375_2015, 46207_2011, 54476_2017).
**Verdict: KEEP** — elimination precision .778 on n=54,
era-stable outside the thin E1 cell; the leak class
(diversified-group MD&A prose over a book held
elsewhere in the group) is named, bounded at 12 keys,
and carried on the face for the combination pricing.

## Coverage account

Cells: 150 counted cells over the three leaves; 150 of
150 cells positive and harvested exact, cell-for-cell
(50 per leaf); the EX-13 cells carry counts 0 on every
leaf (expected_ex13 0) and stand unwalked under the
zero-cell rule. Banked 11,141 = counted 11,141 exact, no
remainder. Shard verdicts: keep 1 / redo 2 / augment 0.
