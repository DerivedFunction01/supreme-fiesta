# S0/S1 re-audit — shard pricing: S0_ELIM shared (6 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s0elim-shared-rd2-20261204T225302Z,
banked in the fire set at pricing/s01-reaudit-fires-20261204/
s0elim-shared/ — hits.jsonl 56,497,375 B, sha256 59be626f…,
172,622 lines = hits_stored exact (verified first-hand at
this seat); counts of record are the shard's counts.json
(counts run derivative-efts-counts-s01-s0elim-shared-
20261204T214625Z) with account.json's per-leaf accounting.
Instrument: the six S0_ELIM shared leaves of the re-audit
population (4131ec9f), priced in their cascade role — the
s0 elimination seat for shared/persona forms: all six are
persona leaves (role: persona), and a firing asserts the
filer is a kind of entity that does not use derivatives,
eliminating the key across all five classes before the
lock seats. Each leaf is therefore priced against the
union state (a fired key is a leak if ANY class is
ACTIVE_YE) and per class. Bar: current gold — lane 13's
key-cells scratch/lane13-gold-cells-20261204-1633.csv,
sha256 8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — all 37,850 stamped cells are present in the
live register view, 37,849 agree and 1 differs: knowns is
live and carries supersessions landed after the 16:33
stamp; the stamped key-cells file is the pricing basis.
Join accession-exact with dash normalization on both
sides; dedupe on (leaf, accession:document) — 172,622
rows, 171,797 distinct pairs after the sh_bank_fdic
surplus is absorbed (see its section). Eleven accessions
in the frame are registered under two keys with divergent
five-class state vectors; none is fired by this shard's
leaves, so no fired accession was dropped. Era bands are
accession-year bands: E1 ≤2007 (pre-2008), E2 2008–2015,
E3 2016–2025. Frame populations: ir ACTIVE 1,932 /
EXITED 183 / INACTIVE 5,455; fx 1,597 / 137 / 5,836;
cp 994 / 62 / 6,514; cr 358 / 19 / 7,193; eq 912 / 141 /
6,517. Union: 3,478 keys ACTIVE in at least one class,
279 EXITED-only, 3,813 INACTIVE in all five.

## Findings

- **The persona seat fails at union scope.** The six
  leaves together fire on 1,719 decided keys: 813
  all-INACTIVE and 63 EXITED-only against 843 ACTIVE in
  at least one class — union P(non-ACTIVE) **.510**, a
  coin flip. The union reaches 876 of 4,092 non-ACTIVE
  keys (21.4%) while firing on 843 of 3,478 ACTIVE keys
  (24.2%): at the scope these leaves assert, they fire
  on users at a slightly higher rate than on non-users.
- **The failure is concentrated, not general.** Per
  class, the persona forms discriminate almost
  everywhere (most class prices .82–1.000). Each failing
  leaf fails in exactly the class its persona names:
  banks in ir (and cr), REITs in ir, SPACs in eq. A
  persona leaf eliminates worst where the persona is
  itself a user class.
- **`sh_bank_fdic` — REDO.** The shard's mass (1,155 of
  the union's 1,719 fired keys) and its worst inversion:
  union precision .454, firing on 38.3% of ALL gold cr
  ACTIVE keys and 21.9% of ir ACTIVE keys. The FDIC
  persona selects the frame's heaviest derivative users.
- **`sh_reit` — REDO.** Union precision .319, era-flat:
  the REIT persona is a rate-hedging persona (ir .368).
- **`sh_spac_acq` — REDO** (union .379; eq .476) and
  **`sh_spac_blank` — REDO** (union .684, era-decaying
  1.000/.826/.615): both SPAC names fail on the same
  instrument — the liability-classified SPAC warrant.
- **`sh_src_305e` — KEEP.** The shard's best form:
  union precision .825 on n=245, four classes at
  .963–.996; the Item 305(e) exemption persona
  discriminates in every era band it fires in.
- **`sh_prerev` — KEEP.** Union precision .757 on
  n=107; the entire leak is the eq seat (dev-stage
  financing complex), named below and carried on the
  face for the combination pricing.
- **Register estimates understated every leaf.**
  Counted totals against the population's est_hits_10yr:
  sh_bank_fdic 79,314 vs 5,029 (15.8×), sh_prerev 9,733
  vs 2,990 (3.3×), sh_reit 33,790 vs 8,088 (4.2×),
  sh_spac_acq 9,095 vs 4,644 (2.0×), sh_spac_blank
  12,615 vs 4,852 (2.6×), sh_src_305e 27,275 vs 4,451
  (6.1×) — shard mass 171,822 counted vs 30,054
  estimated. As in the sibling shards, the register's
  expectation figures for this shard do not stand.
- **FN is fragmentation, as in the sibling shards.**
  Each leaf's coverage of the union non-ACTIVE
  population is 1.0%–12.8%, and each leaf misses
  353–837 non-ACTIVE keys a sibling leaf fires on.
  Under §7 these are leg prices, not derivations: the
  legs combine with the seats they eliminate against,
  and the combination — not any leg singly — is where
  the elimination's FN is answered.

## Per-leaf prices

### sh_bank_fdic — `"federal deposit insurance" AND "derivative"` (role: persona)

79,314 counted; 80,114 rows banked (the fire account's
+800 pagination surplus); 79,289 distinct pairs (825
duplicate rows removed — the fire account reconciles
distinct identities to counts within 25); 76,273 distinct
accessions, 1,150 on-frame (1,155 keys). Union
composition: ACTIVE-any 628 / EXITED-only 42 /
all-INACTIVE 480 — P(non-ACTIVE) **.454**, leak **.546**,
inverted in every era: E1 .369 (n=160), E2 .524 (n=458),
E3 .419 (n=532). Per class: ir **.634** (421 ACTIVE /
30 EXITED / 699 INACTIVE), eq .791 (240 / 30 / 880),
fx .819 (208 / 16 / 926), cr .883 (135 / 7 / 1,008),
cp .897 (118 / 5 / 1,027). Coverage: the leaf fires on
21.9% of all gold ir ACTIVE keys, 38.3% of cr ACTIVE,
26.6% of eq ACTIVE, 13.2% of fx ACTIVE, 11.9% of cp
ACTIVE, against 13.0%–15.8% coverage of each class's
non-ACTIVE population — in ir and cr it fires on users
at roughly twice the rate on non-users. FP specimens
(union scope): 1001614_2001, 1006459_2009, 1006637_2008,
1007019_2012, 1007273_2009, 1007273_2012, 1007273_2020,
1008586_2015 — 632 FP keys in all. The register names
the mechanism in each class: ir is the depository book
itself — interest rate swaps and mortgage-pipeline
instruments (1007273_2009/2012/2020: IRLCs and forward
sale contracts; 1013871_2024: Note 6 'Interest Rate
Swaps'); cr is actual credit-derivative books at the
large depositories (1025953_2007/2008 CDS passages,
1029786_2008 'Credit Derivatives' note with
outstanding-exposure table, 1047469_2010 selling
protection, 1049782_2024 risk participations); eq is
warrant liabilities carried on bank balance sheets
(1019034_2013, 1033012_2009) and dealer equity books
(1029786_2008 equity futures and total return swaps).
The population's forensic xref (combo sh_bs_pack0 AND
sh_bank_fdic, cr fp_share .3214 on the delta corpus) is
a combo price, not this leaf's; the leaf's own cr leak
is .117. FN: 3,569 of 4,092 union non-ACTIVE keys
unfired; sibling-fired misses 353 (specimens:
1011174_2011, 1012967_2003, 101538_2008, 1020475_2012,
1020569_2016, 1029730_2009, 1029744_2017, 1048566_2007).
**Verdict: REDO** — no added condition cures a persona
whose referent class is the user class; the seat
premise fails, and the leaf's mass makes it the union's
dominant error source.

### sh_prerev — `"have not generated any revenue" AND "derivative"` (role: persona)

9,733 counted = banked exact; 9,731 distinct pairs;
9,719 distinct accessions, 107 on-frame. Union
composition: ACTIVE-any 26 / EXITED-only 16 /
all-INACTIVE 65 — P(non-ACTIVE) **.757**, leak **.243**.
Era: E1 1.000 (n=3, thin — stated plainly), E2 .807
(n=31), E3 .726 (n=73). Per class: cp 1.000, cr 1.000
(106 INACTIVE / 1 EXITED), ir .991 (1 ACTIVE), fx .981
(2 ACTIVE), eq **.785** (23 ACTIVE / 13 EXITED / 71
INACTIVE) — the entire leak is the eq seat. Coverage:
2.0% of the union non-ACTIVE population against a 0.75%
firing rate on ACTIVE-any keys; in eq it fires on 2.5%
of ACTIVE keys against 1.3% of non-ACTIVE. FP
specimens: 1133416_2007, 1175680_2019, 1183765_2023,
1213037_2011, 1281895_2022, 1326110_2023, 1347613_2012,
1438943_2014 — 26 FP keys in all, 23 of them eq. The
register names the leak: the development-stage
financing complex — warrant liabilities and convertible
instruments carried as derivative liabilities by
pre-revenue issuers (1133416_2007 warrant liabilities +
convertible debt instrument; 1175680_2019 Note 5
'Derivative Liabilities'; 1213037_2011 derivative
financial instruments — warrants), with a further 13 eq
EXITED keys of the same complex settled in-year. The
population's forensic xref recorded this leaf as a top
single FP in eq at fp_share .4828 on the delta corpus;
on current gold the eq ACTIVE share of firings is .215
— the recorded share does not reproduce. FN: 4,011 of
4,092 union non-ACTIVE keys unfired; sibling-fired
misses 795 (specimens: 1000230_2004, 1000230_2012,
1000683_2009, 1005409_2003, 1005409_2011, 1005409_2013,
1006459_2012, 1006830_2003).
**Verdict: KEEP** — union elimination precision .757
on n=107, in the sibling shards' keep band; four
classes price .981–1.000 and the eq leak class is
named, bounded (23 ACTIVE keys), and carried on the
face for the combination pricing.

### sh_reit — `"real estate investment trust" AND "derivative"` (role: persona)

33,790 counted = banked exact; 33,788 distinct pairs;
31,280 distinct accessions, 351 on-frame (353 keys).
Union composition: ACTIVE-any 239 / EXITED-only 8 /
all-INACTIVE 104 — P(non-ACTIVE) **.319**, leak
**.681**, era-flat: E1 .351 (n=77), E2 .313 (n=144),
E3 .308 (n=130). Per class: ir **.368** (222 ACTIVE /
8 EXITED / 121 INACTIVE), fx .821 (63 / 4 / 284),
cr .841 (56 / 6 / 289), eq .855 (51 / 5 / 295), cp .940
(21 / 1 / 329). Coverage: the leaf fires on 11.5% of
all gold ir ACTIVE keys against 2.3% coverage of ir
non-ACTIVE — a 5× adverse rate in the class its persona
names; union firing rate on ACTIVE keys 6.9% against
2.8% coverage of non-ACTIVE. FP specimens: 1003201_2016,
1003410_2000, 1003410_2018, 1005210_2022, 1012271_2000,
1012967_2002, 1020569_2017, 1025953_2006 — 240 FP keys
in all, 223 of them ir. The register names the
mechanism: REITs hedge mortgage and debt rate exposure
as a matter of course — interest rate derivative
tables and notes at 1003410_2018 (Note 13 interest rate
derivatives), 1012271_2000 (Item 7A 'Interest Rate
Derivatives' table), 1025953_2006 (derivative
instruments and hedging activities note; derivative
instruments on the balance sheet). FN: 3,979 of 4,092
union non-ACTIVE keys unfired; sibling-fired misses
763 (specimens: 1000230_2004, 1000230_2012,
1000683_2009, 1006459_2012, 1006830_2003, 1010470_2021,
1011290_2011, 1011290_2017).
**Verdict: REDO** — a cross-class eliminator whose
dominant class inverts at .368 in every era cannot be
carried by its remaining classes (.82–.94); the
persona is a user persona in ir.

### sh_spac_acq — `"special purpose acquisition" AND "derivative"` (role: persona)

9,095 counted = banked exact; 9,093 distinct pairs;
8,819 distinct accessions, 103 on-frame. Union
composition: ACTIVE-any 64 / EXITED-only 2 /
all-INACTIVE 37 — P(non-ACTIVE) **.379**, leak
**.621**. Era: no E1 firings on-frame; E2 .500 (n=12),
E3 .363 (n=91) — worsening as the named cohort grows.
Per class: eq **.476** (54 ACTIVE / 2 EXITED / 47
INACTIVE), cp .971, cr .981, fx .942, ir .952.
Coverage: 1.0% of the union non-ACTIVE population
against a 1.8% firing rate on ACTIVE-any keys; in eq,
5.9% of ACTIVE keys fired against 0.7% of non-ACTIVE.
FP specimens: 1006459_2009, 1023844_2014, 1120193_2022,
1120193_2023, 1124198_2022, 1138118_2021, 1163739_2021,
1163739_2022 — 64 FP keys in all, 54 of them eq. The
register names the mechanism: the phrase is the
post-2016 SPAC cohort's own name for itself, and that
cohort's public and private warrants are
liability-classified as a matter of course — common
stock warrant notes and warrant liabilities at
1163739_2021/2022, 1338929_2008 (change in value of
warrants and derivative liabilities), 1006459_2009
(Warrants Payable — Series H). FN: 4,053 of 4,092
union non-ACTIVE keys unfired; sibling-fired misses
837 (specimens: 1000230_2004, 1000230_2012,
1000683_2009, 1005409_2003, 1005409_2011, 1005409_2013,
1006459_2012, 1006830_2003).
**Verdict: REDO** — the persona's referent population
carries the eq instrument the seat exists to eliminate
against; four clean classes (.94–.98) cannot carry a
seat whose named class prices .476.

### sh_spac_blank — `"blank check company" AND "derivative"` (role: persona)

12,615 counted = banked exact; 12,612 distinct pairs;
11,783 distinct accessions, 76 on-frame. Union
composition: ACTIVE-any 24 / EXITED-only 2 /
all-INACTIVE 50 — P(non-ACTIVE) **.684**, leak **.316**.
Era: E1 1.000 (n=1, thin), E2 .826 (n=23), E3 .615
(n=52) — the form decays as its population changes.
Per class: cp 1.000, cr 1.000, fx .987, ir .974,
eq **.711** (22 ACTIVE / 4 EXITED / 50 INACTIVE; E3 eq
.615). Coverage: 1.3% of the union non-ACTIVE
population against a 0.7% firing rate on ACTIVE-any
keys. FP specimens: 1006459_2009, 1337013_2010,
1361538_2008, 1419793_2023, 1429260_2015, 1465740_2009,
1750106_2021, 1812173_2022 — 24 FP keys in all, 22 of
them eq. The mechanism is the same instrument as its
sibling's, arriving later under the older name:
warrant liabilities and derivative-liability balance
sheet lines at 1337013_2010 (warrants and derivative
financial instruments — liability classification),
1419793_2023, 1812173_2022 (Note 2 'Warrant
Liabilities'), contingently issuable warrants at
1429260_2015. FN: 4,040 of 4,092 union non-ACTIVE keys
unfired; sibling-fired misses 824 (specimens:
1000230_2004, 1000230_2012, 1000683_2009, 1005409_2003,
1005409_2011, 1005409_2013, 1006459_2012, 1006830_2003).
**Verdict: REDO** — union precision .684 sits below
the keep band and the era structure is adverse: the
older name selects the pre-2016 blank-check cohort
where the form nearly works (.826), but the E3
population under the same name carries the identical
warrant-liability complex. The redo's direction:
era-lock the form to its working cohort or re-express
it with the warrant-liability carve-out — either is a
new leaf, fire-verified before it takes the seat.

### sh_src_305e — `"not required to provide the information required by this item" AND "market risk"` (role: persona; era scope fas161)

27,275 counted = banked exact; 27,264 distinct pairs;
27,197 distinct accessions, 245 on-frame. Union
composition: ACTIVE-any 43 / EXITED-only 5 /
all-INACTIVE 197 — P(non-ACTIVE) **.825**, leak
**.176**, the shard's best. Era: no E1 firings
on-frame (the smaller-reporting-company Item 305
exemption phrasing is a later-era form); E2 .891
(n=128), E3 .752 (n=117). Per class: cr .996 (1
ACTIVE), cp .988 (3), fx .980 (5), ir .963 (9),
eq **.882** (29 ACTIVE / 1 EXITED / 215 INACTIVE).
Coverage: 4.9% of the union non-ACTIVE population
against a 1.2% firing rate on ACTIVE-any keys — the
only leaf in the shard whose union firing rate on
non-users is a multiple (4×) of its rate on users.
FP specimens: 1025953_2008, 1067286_2011, 1128725_2012,
1134765_2015, 1176309_2011, 1233275_2012, 1233275_2013,
1340122_2020 — 43 FP keys in all, 29 of them eq. The
register names the eq leak: the small-cap financing
complex — conversion option liabilities and
price-protection warrants at 1067286_2011 (conversion
option liability $96,126; warrant liability fair
value), 1128725_2012 (embedded derivatives MD&A),
1134765_2015 (derivative liabilities $6,199,021;
Level 3 rollforward), 1353487_2018 (price-protection
warrants; ASC 815-40). FN: 3,890 of 4,092 union
non-ACTIVE keys unfired; sibling-fired misses 674
(specimens: 1000230_2004, 1000230_2012, 1000683_2009,
1005409_2003, 1005409_2011, 1005409_2013, 1006459_2012,
1006830_2003).
**Verdict: KEEP** — union elimination precision .825
on n=245; four classes price .963–.996 and the eq
leak class is named, bounded (29 keys), and carried
on the face for the combination pricing; the E3 decay
to .752 is stated on the face.

## Coverage account

Cells: 300 counted grid cells over the six leaves; 274
positive cells, all harvested exact (per leaf:
sh_bank_fdic 50, sh_prerev 50, sh_reit 50, sh_spac_acq
42, sh_spac_blank 46, sh_src_305e 36); the 26 zero
cells carry counts 0 and stand unwalked under the
zero-cell rule; EX-13 cells total 0 for every leaf.
Banked 172,622 = counted 171,822 + 800
pagination-surplus rows on sh_bank_fdic, absorbed by
the join dedupe (79,289 distinct pairs). Shard
verdicts: keep 2 / redo 4 / augment 0.
