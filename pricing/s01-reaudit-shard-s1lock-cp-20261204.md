# S0/S1 re-audit — shard pricing: S1_LOCK cp (17 fired leaves + cp_fuel_swap_near20_v27)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits banked at pricing/s01-reaudit-fires-20261204/
s1lock-cp/ — hits.jsonl 10,968,351 B, sha256 05d609d2…,
32,441 lines = hits_stored exact (verified first-hand at
this seat; the cure run derivative-efts-hits-s01-s1lock-cp-
rd2-20261205T005800Z's full-seed union, counts.json sha256
d4abc209…). Instrument: the S1_LOCK cp leaves of the
re-audit population (4131ec9f), priced in their cascade
role — the s1 lock seat: a firing asserts cp ACTIVE_YE.
Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — the frame agrees with knowns on all 37,850
cells (0 disagreements, 0 missing; knowns is a grown
superset and carries a superseded state alongside the gold
state on 2,201 cells). Join accession-exact with dash
normalization on both sides; dedupe on (leaf,
accession:document) — 32,441 rows, 32,341 distinct pairs
(100 pagination duplicates removed, all in
cp_en_fut_v25's cured cell). Accessions registered under
two keys with divergent cp states (5, one of them the
blank accession) are dropped from the frame, as in the
earlier fragments. Era bands are accession-year bands, as
commissioned: E1 pre-2008, E2 2008–2015, E3 2016+. Frame
cp population: 7,570 keys — INACTIVE 6,514 / ACTIVE_YE
994 / EXITED_YE 62.

Shard boundary, stated plainly: the population carries
20 S1_LOCK cp leaves. Seventeen were FIRE-NEEDED and are
priced here from the shard's banked fire. The eighteenth
price in this fragment is cp_fuel_swap_near20_v27, priced
from its banked v27 shard-A store (below) — it holds a
local fragment verdict (HOLD, slim-register frame) and
this is its first register verdict. The two remaining
banked leaves, cp_jet_diesel_v27 and cp_natgas_swap_v27,
carry standing local adopt-as-stratum verdicts and are
not re-priced in this fragment.

## Findings

- **The shard union prices as a lock.** The seventeen
  fired leaves together fire on 234 decided keys: 195 cp
  ACTIVE_YE against 30 INACTIVE and 9 EXITED — P(ACTIVE)
  .833, recall .196 against the gold cp ACTIVE population.
  With cp_fuel_swap_near20_v27 the union fires on 262
  keys at P(ACTIVE) .809, recall .213. These are the seats
  the v29 cp demote triggers act on; priced at document
  level on current gold, the seats carry lock-grade
  precision in fifteen of eighteen leaves. The demote's
  premise — that a lock firing at these rates is a
  population feature wearing a lock's name — does not
  survive these prices for this shard; the lock prices
  here are the re-audit's own and govern over the forensic
  inputs.
- **`cp_en_fut_v25` is the shard's carrier.** P(ACTIVE)
  .948 on n=97, era 1.000 / .932 / .943, recall .093 —
  nearly five times the next leaf's recall. Its five FPs
  are named non-position forms (below), not a premise
  failure.
- **The beacon chain links price as locks, not only as
  links.** cp_ch_cpcr .962 (n=26), cp_ch_desig .944
  (n=18) — the counterparty and designated links bind to
  designated commodity hedge books at register scale. Two
  of the four links are thin on-frame (cp_ch_hier n=3,
  cp_ch_ineff n=2); their prices are leg prices and are
  stated as such.
- **One measured failure: `cp_met_ag_v25` — REDO.**
  P(ACTIVE) .619 on n=21, the shard's lowest on a real
  base, with an E2 collapse to .417. Its phrase pack mixes
  financial futures with physical own-production forward
  sales and feeder-fund surfaces; no single added
  condition cures the mixture.
- **Two forms are unproven, not falsified — AUGMENT.**
  cp_ch_hier and cp_cu_fut each land only 3 on-frame
  accessions (2 ACTIVE / 1 EXITED apiece) out of 601 and
  204 counted hits: their firing populations sit almost
  entirely off the decided frame. Each carries a named
  added condition in EFTS form, fire-verified before the
  augmented form takes the seat.
- **`cp_fuel_swap_near20_v27` — KEEP, superseding the
  local HOLD.** The local fragment (725e5412) priced
  P(ACTIVE) .684 on thin n=38 against the slim register.
  On current gold, from its banked store entire (4,986
  rows = its counts face exact, 50/50 cells), it prices
  P(ACTIVE) .707 on n=41 — the same band on a fuller
  frame; the register verdict is KEEP. Its E3 decay
  (.467, against E1 1.000 and E2 .810) is carried on the
  face for the combination pricing.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr: shard
  mass 32,341 counted vs 6,210 estimated (5.2×), ranging
  from cp_ch_cpcr 1,802 vs 851 (2.1×) to cp_fuel_swp_v25
  823 vs 75 (11.0×); cp_fuel_swap_near20_v27 counted 4,986
  against its register estimate of 514 (9.7×). The delta
  priced these leaves on its own corpus; the register's
  expectation figures for this shard do not stand.
- **FN is fragmentation, not absence.** Each leaf's
  recall against the gold cp ACTIVE population is small
  (.002–.093) — lock legs are precision instruments and
  are priced as such. But the forms barely overlap in
  what they catch: each leaf misses 120–210 ACTIVE keys
  that a sibling leaf fires on (cp_en_fut_v25: 120, the
  fewest). The union still reaches only 212 of 994 ACTIVE
  keys (21.3%). Under §7 these are leg prices, not
  derivations: the legs combine — across instrument
  phrases and with the refuse seats — and the combination,
  not any leg singly, is where the lock family's FN is
  answered.
- **The FP population has four recurring forms, none of
  them a premise failure in the KEEP leaves:** exited
  books narrated at the anchor filing (in-year use, none
  held at year-end — the standing leak form for a lock
  leaf); attribution under R-B13 (combined-filing books
  belonging to other registrants; feeder funds whose
  contracts sit at master funds); venue and broker prose
  (the exchange or broker names the instrument without
  holding it); and programme/permission prose with an
  express non-use or empty-anchor statement. The forms are
  named per leaf below.

## Per-leaf prices

### cp_en_fut_v25 — `"electricity futures contracts" OR "gasoline futures" OR "natural gas price swap" OR "oil swaps" OR "natural gas derivatives"`

8,337 rows banked of 8,237 counted distinct (the cured
cell below); 8,237 distinct pairs; 7,786 distinct
accessions, 97 on-frame. Composition (cp): ACTIVE_YE 92 /
INACTIVE 5 — P(ACTIVE) **.948**. Era: P(ACTIVE) E1 1.000
(n=18) / E2 .932 (n=44) / E3 .943 (n=35) — era-stable.
Coverage: 92 of 994 gold ACTIVE keys fired (recall
.093), against 5 of 6,514 INACTIVE (.08%) and 0 of 62
EXITED. FP specimens: 1303433_2007 and 1303433_2008
(Optionable — an energy-derivatives broker and platform
operator, not a principal; every futures passage is
market taxonomy or client business), 1452583_2009
(Crownbutte Wind Power — forward-looking hedging intent
for future electricity sales, R-B5/R-B8), 890447_2023
(Vertex Energy) and 1694617_2018 (Royale Energy) — no
commodity contract of the filer's attested on the gold
read. FN: 902 of 994 ACTIVE keys unfired; sibling-fired
misses 120, the shard's fewest.
**Verdict: KEEP** — the shard's carrier leg: best
precision on the largest on-frame base, era-stable, and
its recall is five times any sibling's.

### cp_ch_cpcr — `oil NEAR(2) swap NEAR(40) counterparty` (beacon)

1,802 rows = counted exact; 1,728 distinct accessions,
26 on-frame. Composition (cp): ACTIVE_YE 25 / INACTIVE 1
— P(ACTIVE) **.962**. Era: E1 1.000 (n=2) / E2 .941
(n=17) / E3 1.000 (n=7). Coverage: recall .025 (25 of
994 ACTIVE) against 1 of 6,514 INACTIVE. The single FP:
1505413_2011 (VOC Energy Trust) — the fixed-price crude
oil swaps in the combined filing are VOC Brazos Energy
Partners, L.P.'s own contracts; the trust's gold state is
INACTIVE under the R-B13 attribution boundary, and the
chain's counterparty link fires on the partnership's
prose inside the trust's filing. FN: 969 ACTIVE keys
unfired; sibling-fired misses 187.
**Verdict: KEEP** — the counterparty link binds to real
swap books; its one FP is an attribution specimen, not a
form failure.

### cp_ch_desig — `gas NEAR(2) swap NEAR(25) designated` (beacon)

2,401 rows = counted exact; 2,286 distinct accessions,
18 on-frame. Composition (cp): ACTIVE_YE 17 / EXITED_YE
1 — P(ACTIVE) **.944**. Era: E1 1.000 (n=2) / E2 1.000
(n=10) / E3 .833 (n=6). Coverage: recall .017 against 0
INACTIVE and 1 of 62 EXITED. The single FP: 1691303_2022
(Warrior Met Coal) — EXITED: the gas swaps stood
outstanding at December 31, 2021 and the FY2022 filing
narrates them in its comparative presentation; the leaf
fires on designation prose carried over from the
prior-anchor book. FN: 977 ACTIVE keys unfired;
sibling-fired misses 195.
**Verdict: KEEP** — the designated link prices at lock
grade; the exited-narration leak is the standing form and
is carried on the face.

### cp_elec_near_swp — `electricity NEAR(15) swaps`

2,555 rows = counted exact; 2,412 distinct accessions,
35 on-frame. Composition (cp): ACTIVE_YE 31 / INACTIVE 3
/ EXITED_YE 1 — P(ACTIVE) **.886**. Era: E1 .909 (n=11) /
E2 .818 (n=11) / E3 .923 (n=13) — era-stable. Coverage:
recall .031 against 3 of 6,514 INACTIVE and 1 of 62
EXITED. FP specimens: 7323_2000, 7323_2018 and
1427437_2008 (Entergy — the combined-filing attribution
complex: the commodity book in the combined 10-K belongs
to other Entergy registrants, and the gold reads price
these keys INACTIVE under R-B13), 12400_2010 (Black
Hills Power — EXITED, in-year book closed at the anchor).
FN: 963 ACTIVE keys unfired; sibling-fired misses 181.
**Verdict: KEEP** — a precise, era-stable lock; its FP
population is one attribution complex plus one exited
book.

### cp_natgas_fut_v25 — `"natural gas futures contracts" OR "crude oil futures contracts" OR "heating oil futures contracts"`

3,473 rows = counted exact; 3,264 distinct accessions,
34 on-frame. Composition (cp): ACTIVE_YE 30 / INACTIVE 4
— P(ACTIVE) **.882**. Era: E1 .833 (n=6) / E2 .950
(n=20) / E3 .750 (n=8). Coverage: 32 ACTIVE keys fired
(recall .032) against 4 of 6,514 INACTIVE. FP specimens:
3000_2000 (Airborne — programme prose; the filing states
no fuel contract hedges outstanding at the anchor,
R-B5), 65350_2000 and 77227_2000 (GPU — the combined
filing's commodity complex is the GPU Energy companies'
joint programme, not attributable to these registrants
under R-B13), 1336047_2018 (Boardwalk Pipeline — Item 7A
states expressly the pipelines take no title to the gas
they transport and assume no commodity price risk),
1368265_2007 (Clean Energy Fuels — the register prices
its book INACTIVE on its own read), 1381197_2020
(Interactive Brokers — the April 2020 WTI event passage
concerns customers' positions, not the firm's). FN: 962
ACTIVE keys unfired; sibling-fired misses 180.
**Verdict: KEEP** — lock-grade precision, era-stable;
every FP is a named non-position form.

### cp_natgas_opt_v25 — `"natural gas option" OR "natural gas options" OR "crude oil options" OR "crude oil option"`

1,874 rows = counted exact; 1,731 distinct accessions,
29 on-frame. Composition (cp): ACTIVE_YE 24 / INACTIVE 5
— P(ACTIVE) **.828**. Era: E1 1.000 (n=3) / E2 .789
(n=19) / E3 .857 (n=7). Coverage: recall .024 against 5
of 6,514 INACTIVE. FP specimens: 1303433_2007,
1303433_2008, 1303433_2011 (Optionable — broker taxonomy
prose, as under cp_en_fut_v25), 890447_2023 (Vertex
Energy — no contract of this class named on the gold
read), 1045543_2015 (Vulcan Asphalt Refining — the
filing states expressly it had no derivative instruments
outstanding at its anchor). FN: 970 ACTIVE keys unfired;
sibling-fired misses 188.
**Verdict: KEEP** — the options phrases bind to real
books at .828; the leak is broker prose and
express-statement firings, named above.

### cp_metal_fwd_v25 — `"aluminum forward contracts" OR "precious metal forward" OR "precious metals forward" OR "copper forward contracts"`

672 rows = counted exact; 667 distinct accessions, 11
on-frame. Composition (cp): ACTIVE_YE 9 / INACTIVE 1 /
EXITED_YE 1 — P(ACTIVE) **.818**. Era: E1 .667 (n=3) /
E2 .750 (n=4) / E3 1.000 (n=4). Coverage: recall .009
against 1 INACTIVE and 1 EXITED. FP specimens:
751085_2002 (Magnetek — no commodity position attested
on the gold read; the phrase fires outside a position
context), 811830_2010 (Santander Holdings USA — EXITED:
precious-metal forward agreements outstanding at the
prior anchor, nil at this one, narrated in the
comparative fair-value table). FN: 985 ACTIVE keys
unfired; sibling-fired misses 203.
**Verdict: KEEP** — a precise small leg; its two FPs are
the no-position and prior-anchor-narration forms.

### cp_elec_fwd_v25 — `"electricity forward contracts" OR "power forward contracts" OR "natural gas forward contracts" OR "crude oil forward contracts"`

1,064 rows = counted exact; 980 distinct accessions, 16
on-frame. Composition (cp): ACTIVE_YE 13 / INACTIVE 1 /
EXITED_YE 2 — P(ACTIVE) **.813**. Era: E1 .667 (n=3) /
E2 .833 (n=6) / E3 .857 (n=7). Coverage: recall .013
against 1 INACTIVE and 2 of 62 EXITED. FP specimens:
1298341_2009 (Nalco — EXITED: commodity forwards
designated as cash flow hedges live in-year, closed at
the anchor), 1306830_2004 (Celanese — EXITED on the
held-and-closed form), 1481792_2022 (Quad/Graphics —
INACTIVE: the only commodity contracts are natural gas
forward purchase contracts that qualified for the
normal-purchase exception — NPNS non-usage under R-B9).
FN: 981 ACTIVE keys unfired; sibling-fired misses 199.
**Verdict: KEEP** — the forward phrases price at .813;
the leak is the exited-book and NPNS forms, both named.

### cp_coffee_opt_v25 — `"coffee futures" OR "cocoa futures" OR "sugar futures" OR "cotton futures"`

2,108 rows = counted exact; 2,086 distinct accessions,
23 on-frame. Composition (cp): ACTIVE_YE 17 / INACTIVE 4
/ EXITED_YE 2 — P(ACTIVE) **.739**. Era: E1 .833 (n=6) /
E2 .600 (n=10) / E3 .857 (n=7). Coverage: recall .017
against 4 INACTIVE and 2 EXITED. FP specimens:
1095007_2014 (Diversified 2000 Futures Fund) and
1369628_2014 (Commodity Advisors Fund) — feeder funds:
all commodity activity sits at the master funds, and the
gold reads price the registrants INACTIVE under R-B13;
1571949_2018 (Intercontinental Exchange — the venue
operates the commodity exchanges and holds no position of
its own); 1101396_2011 (Delta Apparel — cotton option
programme language only, with an express statement that
it owned no cotton options contracts at either anchor,
R-B5/R-B8); 914384_2002 (Dan River) and 1269190_2014
(Emerging CTA Portfolio) — EXITED books. FN: 977 ACTIVE
keys unfired; sibling-fired misses 195.
**Verdict: KEEP** — .739 sits inside the re-audit's keep
band; the FP population is attribution, venue, and
permission forms plus exited books, each named.

### cp_grain_fut_v25 — `"wheat futures" OR "soybean futures" OR "copper futures" OR "aluminum futures" OR "gold futures"`

2,925 rows = counted exact; 2,879 distinct accessions,
31 on-frame. Composition (cp): ACTIVE_YE 22 / INACTIVE 7
/ EXITED_YE 2 — P(ACTIVE) **.710**. Era: E1 1.000 (n=2)
/ E2 .647 (n=17) / E3 .750 (n=12). Coverage: recall .022
against 7 INACTIVE and 2 EXITED. FP specimens:
1156375_2016 (CME Group — venue and clearing house, no
principal position), 1222333_2011 (SPDR Gold Trust —
physical allocated bullion, express non-use),
1095007_2014, 1227265_2014 (Orion Futures Fund) and
1369628_2014 (feeder/master-fund attribution, R-B13),
91142_2020 (A.O. Smith) and 1269190_2014 — EXITED books;
1386164_2014 and 1690437_2022 complete the nine FP keys.
FN: 972 ACTIVE keys unfired; sibling-fired misses 190.
**Verdict: KEEP** — at the keep band's floor on the
shard's second-largest base; the E2 dip (.647) is carried
on the face, and the FP forms are the standing four.

### cp_fuel_swap_near20_v27 — `fuel NEAR(20) swap` (pos_prox; priced from its banked v27 store)

4,986 rows = its counts face exact (banked v27 shard-A
store, run derivative-efts-counts-v27-a-rd2-20261203T195408Z;
50/50 cells walked, zero cell diffs); 4,727 distinct
accessions, 41 on-frame. Composition (cp): ACTIVE_YE 29
/ INACTIVE 11 / EXITED_YE 1 — P(ACTIVE) **.707**. Era:
E1 1.000 (n=5) / E2 .810 (n=21) / E3 **.467** (n=15) —
the shard's one era-decaying KEEP, named as such.
Coverage: recall .029 against 11 of 6,514 INACTIVE and 1
EXITED. Relationship to the local verdict: the v27
fragment (725e5412) held this leaf — P(ACTIVE) .684 on
thin n=38, priced on the slim register before this
re-audit's frame existed. The register price on current
gold is .707 on n=41: the same band, a fuller frame, and
the verdict that follows from it is KEEP. FP specimens:
12400_2010 (Black Hills — EXITED), 46207_2011 (Hawaiian
Electric — Item 7A states the company currently has no
hedges against its commodity price risk; its fuel
commitments are physical purchase contracts), 75208_2014
(Overseas Shipholding — the contracts are named only in
the counterparty-risk factor's historical framing around
the Chapter 11 emergence), 230557_2015 (Selective
Insurance — an express sentence denying derivative or
commodity holdings; the NEAR window binds across the
denial's own prose field), 766421_2023 (Alaska Air) and
884887_2019 (Royal Caribbean) — no commodity contract
attested on the gold reads; 886128_2024, 896159_2022,
1318742_2018, 1378718_2014, 1665918_2016 and 1826600_2024
complete the twelve FP keys. FN: 965 ACTIVE keys
unfired; sibling-fired misses 183.
**Verdict: KEEP** — the register verdict supersedes the
local HOLD. The NEAR(20) window's modern-era decay is
real (E3 .467: incidental fuel/swap co-occurrence in
carrier and cruise filings with no programme) and is
carried on the face for the §7 combination pricing; the
pooled price holds the keep band on the full frame.

### cp_gold_fut_v25 — `"gold futures contracts" OR "silver futures contracts" OR "copper futures contracts" OR "aluminum futures contracts"`

718 rows = counted exact; 713 distinct accessions, 7
on-frame. Composition (cp): ACTIVE_YE 5 / INACTIVE 1 /
EXITED_YE 1 — P(ACTIVE) **.714** (thin — stated plainly;
the verdict is a leg price). Era: E2 .750 (n=4) / E3
.667 (n=3). Coverage: recall .005. FP specimens:
91142_2020 (A.O. Smith — EXITED: the steel futures
programme is narrated in the Note 14 policy prose and
the book is closed at the anchor; the leaf's "copper
futures contracts" disjunct, shared with cp_cu_fut, is
the firing form), 1222333_2011 (SPDR Gold Trust —
physical bullion, express non-use). FN: 989 ACTIVE keys
unfired; sibling-fired misses 207.
**Verdict: KEEP** — a thin leg price at .714; both FPs
are named standing forms.

### cp_ag_fut_v25 — `"corn futures contracts" OR "wheat futures contracts" OR "soybean futures contracts" OR "soybean oil futures"`

622 rows = counted exact; 598 distinct accessions, 9
on-frame. Composition (cp): ACTIVE_YE 9 — P(ACTIVE)
**1.000** (thin — stated plainly; a leg price). Era:
1.000 in every band (n=2/3/4). Coverage: recall .009
against 0 INACTIVE and 0 EXITED. No FP on the walked
frame. FN: 985 ACTIVE keys unfired; sibling-fired misses
203.
**Verdict: KEEP** — the agricultural phrase set fires
only on real books in the frame; its seat is a leg seat
and its thinness is on the face.

### cp_fuel_swp_v25 — `"jet fuel hedges" OR "jet fuel swaps" OR "heating oil swaps" OR "diesel fuel swaps"`

823 rows = counted exact; 752 distinct accessions, 8
on-frame. Composition (cp): ACTIVE_YE 8 — P(ACTIVE)
**1.000** (thin — stated plainly; a leg price). Era: E1
1.000 (n=1) / E2 1.000 (n=7). Coverage: recall .008, no
FP on the walked frame. FN: 986 ACTIVE keys unfired;
sibling-fired misses 204.
**Verdict: KEEP** — the fuel phrase set is exact on the
frame; a leg price on n=8.

### cp_ch_ineff — `gas NEAR(2) swap NEAR(40) ineffectiveness` (beacon)

651 rows = counted exact; 625 distinct accessions, 2
on-frame. Composition (cp): ACTIVE_YE 2 — P(ACTIVE)
**1.000** on n=2 (no price stands on n=2 alone — stated
plainly; the verdict is a leg price). Era: E2 1.000
(n=1) / E3 1.000 (n=1). Coverage: recall .002. FN: 992
ACTIVE keys unfired; sibling-fired misses 210.
**Verdict: KEEP** — as a leg: ineffectiveness prose
exists only inside a designated cash-flow hedge book's
own accounting, so the link's firing population is
structurally bound to designated books; both walked
firings are ACTIVE and there is no FP cause to name. The
seat it carries is the chain link's, under §7.

### cp_ch_hier — `gas NEAR(2) swap NEAR(40) hierarchy` (beacon)

601 rows = counted exact; 590 distinct accessions, 3
on-frame. Composition (cp): ACTIVE_YE 2 / EXITED_YE 1 —
P(ACTIVE) **.667** on n=3 (thin — stated plainly). The
one FP is 1691303_2022 (Warrior Met Coal), the same
prior-anchor-narration specimen as cp_ch_desig's. FN:
992 ACTIVE keys unfired; sibling-fired misses 210.
**Verdict: AUGMENT** — the form is unproven at register
scale, not falsified: 587 of its 590 distinct accessions
sit off the decided frame, so the register cannot price
the standalone lock. The added condition, in EFTS form:
the leaf takes the seat only in conjunction with the
chain's designated-book link — `(gas NEAR(2) swap
NEAR(40) hierarchy) AND (gas NEAR(2) swap NEAR(25)
designated)` — the §7 form for a beacon link, whose
price is the combination's. The augmented form is
fire-verified before it takes the seat.

### cp_cu_fut — `"copper futures contracts"`

204 rows = counted exact; 201 distinct accessions, 3
on-frame. Composition (cp): ACTIVE_YE 2 / EXITED_YE 1 —
P(ACTIVE) **.667** on n=3 (thin — stated plainly). The
one FP is 91142_2020 (A.O. Smith), the exited
steel-futures programme narrated in policy prose — the
same specimen that fires cp_gold_fut_v25 through this
shared phrase. FN: 992 ACTIVE keys unfired;
sibling-fired misses 210.
**Verdict: AUGMENT** — unproven at register scale on the
same terms as cp_ch_hier. The added condition, in EFTS
form: a carrying term in the same document —
`"copper futures contracts" AND outstanding` — so the
phrase must ride with a present-tense carrying assertion
rather than programme narration. The augmented form is
fire-verified before it takes the seat; as carried, the
phrase's content is already inside cp_gold_fut_v25's and
cp_grain_fut_v25's unions.

### cp_met_ag_v25 — `"metals forward contracts" OR "zinc futures" OR "lean hog futures" OR "gold forward" OR "petrochemical derivatives"`

1,611 rows = counted exact; 1,470 distinct accessions,
21 on-frame. Composition (cp): ACTIVE_YE 13 / INACTIVE 6
/ EXITED_YE 2 — P(ACTIVE) **.619**, the shard's lowest on
a real base. Era: E1 1.000 (n=1) / E2 **.417** (n=12) /
E3 .875 (n=8) — the failure is an era collapse, not a
flat leak. Coverage: recall .013 against 6 INACTIVE and
2 EXITED. FP specimens: 840489_2018 (FirstCash — the
only commodity contracts are forward sale agreements with
a bullion bank for expected scrap gold and silver
production: physical-delivery sales of the filer's own
output, the NPNS form, not a financial forward),
1095007_2014, 1227265_2014 and 1369628_2014
(feeder/master-fund attribution, R-B13), 903571_2009
(Golden Star Resources) and 1269190_2014 — EXITED books
(in-year gold derivative use, none at the anchor);
1386164_2014 and 1450923_2009 complete the eight FP
keys. FN: 981 ACTIVE keys unfired; sibling-fired misses
199.
**Verdict: REDO** — the pack as carried cannot hold the
seat: its disjuncts mix three unlike surfaces (financial
futures phrases; a "gold forward" phrase that cannot
distinguish a financial forward from a physical sale of
own production; fund-structure surfaces whose contracts
sit elsewhere under R-B13), and no single added condition
cures the mixture. The redo's direction: split the pack
— the futures phrases and the forward phrases price as
separate leaves, and the forward leg binds to a financial
carrying context before it takes any seat; each is a new
leaf, fire-verified.

## Coverage account

Cells: 850 walk cells over the seventeen fired leaves;
831 positive, 830 exact cell-for-cell. The one surplus
cell is the shard's cured error cell — cp_en_fut_v25 |
10-K | 2011 (HTTP 500 in the base walk, cured by the rd2
resume): banked 249 against counted 149, the +100 being
pagination duplicates that the join's dedupe absorbs
(8,237 distinct pairs from 8,337 rows). The 425 EX-13-grid
cells carry counts 0 and stand unwalked under the
zero-cell rule. Banked 32,441 = 32,341 + 100 exact.
cp_fuel_swap_near20_v27, from its banked store: 50/50
cells, 4,986 rows = counted exact, zero cell diffs.
Shard verdicts: keep 15 / augment 2 / redo 1 (18 leaves
priced: 17 fired + cp_fuel_swap_near20_v27 from its
banked store). The population shard's remaining two
leaves (cp_jet_diesel_v27, cp_natgas_swap_v27) carry
standing local adopt-as-stratum verdicts and are not
re-priced here.
