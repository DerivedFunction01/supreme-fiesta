# S0/S1 re-audit — shard pricing: S1_REFUSE shared (9 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of runs
derivative-efts-hits-s01-s1ref-shared-rd3-20261205T003208Z +
rd5-20261205T013243Z (the zero-work cure confirmation), banked
in-repo at pricing/s01-reaudit-fires-20261204/s1ref-shared/ —
hits.jsonl 29,398,942 B, sha256 a91bb3fe…, 88,988 lines =
hits_stored exact (verified first-hand at this seat);
counts.json sha256 b415b73b…, the shard's counts of record.
Instrument: the nine S1_REFUSE shared leaves of the re-audit
population (4131ec9f), priced in their cascade role — the s1
refuse seat in shared scope: a firing asserts non-usage
across all five classes and refuses the lock. A shared leaf
is therefore priced against the union state first (a key is
union ACTIVE_YE if any class is ACTIVE_YE, EXITED_YE if any
class is EXITED_YE and none active, else INACTIVE) and per
class alongside. Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows) alongside
— the frame agrees with knowns on all 37,850 cells (0
disagreements, 0 missing; knowns is a grown superset and
carries a superseded state alongside the gold state on 2,201
cells). Join accession-exact with dash normalization on both
sides; dedupe on (leaf, accession:document) — 88,988 rows,
86,994 distinct pairs (1,994 pagination-overlap duplicate
rows removed, on the two surplus leaves). Accessions
registered under two keys with divergent states are dropped
per priced scope (union 9, ir 8, fx 8, cp 5, cr 1, eq 3), as
in the sibling fragments; per-class frames can therefore
carry keys the union frame drops. Era bands are
accession-year bands, as commissioned: E1 pre-2008, E2
2008–2015, E3 2016+ (the fx sibling fragment used E1
2001–2008 / E2 2009–2016 / E3 2017–2025; both bandings are
carried in the companion JSON and no verdict differs between
them). Frame populations: union — INACTIVE 3,813 /
ACTIVE_YE 3,478 / EXITED_YE 279 (non-ACTIVE base rate .541);
per class (INACTIVE / ACTIVE_YE / EXITED_YE, base): ir
5,455 / 1,932 / 183 (.745), fx 5,836 / 1,597 / 137 (.789),
cp 6,514 / 994 / 62 (.869), cr 7,193 / 358 / 19 (.953), eq
6,517 / 912 / 141 (.880).

## Findings

- **The shard union is majority-wrong as a refusal
  instrument — the worst of the three refuse shards.** The
  nine leaves together fire on 1,344 decided keys: 831 with
  some class ACTIVE_YE against 513 non-ACTIVE (479 INACTIVE
  + 34 EXITED). The union fires on 23.9% of ALL gold
  union-ACTIVE keys against 12.5% of non-ACTIVE keys. Eight
  of the nine leaves price below the union non-ACTIVE base
  rate (.541): for those leaves a firing is evidence *for*
  use, in the union scope and — leaf by leaf below — in
  nearly every class they are asked to refuse.
- **`sh_exch_pool_pack0` — KEEP.** The shard's only
  serviceable leg: union P(non-ACTIVE) .690 on n=549, and
  the only leaf whose firing rate runs the refusal's way at
  scale (9.7% of gold INACTIVE keys against 4.9% of
  union-ACTIVE keys). Its pre-2008 era inverts (P .125,
  n=48) and is carried on the face.
- **The exclusion family fails on its premise, as in the ir
  sibling — in shared dress the premises are broader and
  fail broader.** The eight exclusion leaves fire on context
  the cascade treats as not the filer's own use: a customer
  swap book, clearing-system membership, exchange
  microstructure, hypothetical-derivative methodology,
  market-risk enumerations. At the register each context is
  a use correlate: the customer book is the filer's own
  position; clearing membership marks the dealers and
  exchanges who are the market's heaviest users; the
  hypothetical-derivative method exists only inside
  designated hedge books; the enumerations are the Item 7A
  lists of the largest users. The legs refuse the filer's
  own book wearing an exclusion's name.
- **`sh_hypo_ir` — REDO, the shard's mass leaf.** 51,431
  counted (5.9× its estimate); it fires on 18.1% of ALL gold
  union-ACTIVE keys against 1.9% of INACTIVE keys, and
  prices below the non-ACTIVE base rate in every one of the
  five classes — there is no class in which the leaf
  refuses the right way.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  sh_agency_cust 172 vs 37 (4.6×), sh_exch_cm 3,644 vs 680
  (5.4×), sh_exch_ml 51 vs 9 (5.7×), sh_exch_pool_pack0
  17,064 vs 5,342 (3.2×), sh_hypo_deriv 3,457 vs 499
  (6.9×), sh_hypo_ir 51,431 vs 8,761 (5.9×), sh_mc_list_1
  82 vs 11 (7.5×), sh_mc_list_2 4,326 vs 670 (6.5×),
  sh_nh_pack0 6,775 vs 913 (7.4×) — shard mass 87,002
  counted vs 16,922 estimated. The delta priced these
  leaves on its own corpus; the register's expectation
  figures for this shard do not stand.
- **FN is fragmentation, not absence.** The union reaches
  513 of 4,092 non-ACTIVE keys (12.5%) — a higher reach
  than the class shards, carried by the two mass leaves —
  but the small legs barely overlap in what they catch:
  each misses 420–513 non-ACTIVE keys that a sibling leaf
  fires on (sh_exch_pool_pack0: 134; sh_hypo_ir: 420). Under
  §7 these are leg prices, not derivations: the legs combine
  with the s1 lock seats they refuse against, and the
  combination — not any leg singly — is where the refusal's
  FN is answered.

## Per-leaf prices

### sh_exch_pool_pack0 — `"commodity pool" OR "futures commission merchant"` (exclusion)

17,464 rows banked of 17,064 counted (400 pagination-overlap
duplicate rows; 17,063 distinct pairs, reconciling to counts
within one identity); 15,596 distinct accessions, 549
on-frame keys. Union composition: INACTIVE 371 / ACTIVE_YE
170 / EXITED_YE 8 — P(non-ACTIVE) **.690**, leak .310.
Era: E1 **.125** (n=48 — inverted; the pre-2008 firing
population is the bank/broker complex of that era), E2 .797
(n=335), E3 .639 (n=166). Per class: ir .834 / fx .832 /
cp .842 / cr .914 / eq .803 — above the union base in every
class, though below the cr and eq class bases (.953 / .880),
which is the base-rate shadow of a shared-scope price.
Coverage (union): 371 of 3,813 gold INACTIVE keys fired
(9.7%) against 170 of 3,478 ACTIVE (4.9%) — the shard's only
leg whose rate asymmetry runs the refusal's way at scale.
The firing population is the fund complex the phrase names —
commodity pools, FCMs and their filers, predominantly
non-users in every class. FP specimens (fired, some class
ACTIVE_YE): 4962_2000 (American Express), 7084_2002 and
7084_2021 (ADM), 25890_2000 (Crown Cork & Seal), 29646_2005
(Credit Suisse First Boston), 38777_2005 (Franklin
Resources), 64782_2004 (Mellon Financial), 65100_2003 and
65100_2004 (Merrill Lynch) — 170 FP keys in all, the named
form being diversified financials whose documents carry
pool/FCM subsidiaries or counterparties alongside their own
books. FN: 3,442 of 3,813 INACTIVE keys unfired;
sibling-fired misses 134 — this leaf's catch overlaps its
siblings' least; its mass is its own population, and that
population is majority non-user.
**Verdict: KEEP** — the shard's only leg that prices as a
refusal at scale. The pre-2008 inversion and the
diversified-financial FP class are carried on the face for
the combination pricing; an era condition is a combination
act, not a leaf augment — no EFTS-form condition on the
phrase itself presents.

### sh_hypo_ir — `"hypothetical" AND "interest rate swap"` (exclusion)

53,017 rows banked of 51,431 counted (1,586
pagination-overlap duplicate rows; 51,424 distinct pairs,
reconciling to counts within seven identities); 50,238
distinct accessions, 722 on-frame keys. Union composition:
ACTIVE_YE 629 / INACTIVE 74 / EXITED_YE 19 — P(non-ACTIVE)
**.129**, leak **.871**. Era-flat: .127 / .124 / .134 —
inverted in every era. Per class: ir .258 (base .745) /
fx .548 (.789) / cp .796 (.869) / cr .826 (.953) / eq .803
(.880) — below the non-ACTIVE base rate in all five classes.
Coverage (union): 629 of 3,478 gold ACTIVE keys fired
(18.1%) against 74 of 3,813 INACTIVE (1.9%) — it refuses
users at 9.3× the rate it refuses non-users; on ir alone it
fires on 27.7% of all gold ir ACTIVE keys. The firing
population is hedge-accounting methodology prose — the
"hypothetical derivative" is the SFAS 133 / ASC 815
effectiveness-measurement construct, and it appears only in
the filings of filers who designate interest rate hedges;
the phrase presupposes the book it is asked to refuse. FP
specimens: 3197_2018 (CECO Environmental), 4962_2000 and
4962_2012 (American Express), 6281_2022 (Analog Devices),
6951_2024 (Applied Materials), 7039_2014 (Arabian American
Development), 7536_2007 (Arrow Electronics), 7694_2002
(Ashland), 9389_2014 (Ball), 9626_2003 and 9626_2004 (Bank
of New York) — 629 FP keys in all. FN: 3,739 of 3,813
INACTIVE keys unfired; sibling-fired misses 420.
**Verdict: REDO** — the form reads hedge-designation
methodology, not non-use; it prices as a use indicator in
every class. The redo's direction: retire the leg from the
refuse seat; the form prices, if anywhere, on the lock side
as a designated-book indicator, where its mass and precision
run the right way.

### sh_hypo_deriv — `"hypothetical derivative"` (exclusion)

3,457 rows = counted exact; 3,361 distinct accessions, 41
on-frame. Union composition: ACTIVE_YE 39 / INACTIVE 2 —
P(non-ACTIVE) **.049**, leak **.951**, the shard's worst.
Per class: ir .195 (leak .805) / fx .439 / cp .854 / cr .707
/ eq .683 — the ir and fx prices carry the same
hypothetical-method population as sh_hypo_ir, unbound to
swaps. FP specimens: 7536_2007 (Arrow Electronics),
25598_2010 (American General Finance), 36995_2005
(Wachovia), 45947_2003 (Hartford Life), 73124_2013
(Northern Trust), 110471_2007 (Wolverine World Wide),
715072_2014 (Renasant), 720005_2017 and 720005_2018
(Raymond James), 750556_2012 / 2016 / 2017 (SunTrust) — 39
FP keys in all; designated hedge books throughout. FN:
3,811 of 3,813 INACTIVE keys unfired; sibling-fired misses
511.
**Verdict: REDO** — same premise failure as sh_hypo_ir in
its general form: the methodology phrase exists only where
a designated book exists. Retire from the refuse seat.

### sh_exch_cm — `"clearing member" AND "derivatives"` (exclusion)

3,644 rows = counted exact; 3,549 distinct accessions, 66
on-frame. Union composition: ACTIVE_YE 59 / INACTIVE 6 /
EXITED_YE 1 — P(non-ACTIVE) **.106**, leak **.894**. Era:
E1 .000 (n=10) / E2 .037 (n=27) / E3 .207 (n=29) — majority
-user in every era. Per class: ir .470 / fx .379 / cp .379 /
cr .758 / eq .576 — below base in every class; even its
best class (cr, .758) sits under the .953 base.
Coverage (union): 59 of 3,478 ACTIVE keys fired (1.70%)
against 6 of 3,813 INACTIVE (.16%). The firing population
is the clearing system itself — dealers, clearing members
and their parents, whose membership is participation: FP
specimens 7084_2021 (ADM), 70858_2020 (Bank of America —
ACTIVE in all five classes), 83246_2021 (HSBC USA),
727920_2014 (AXA Equitable), 777001_2002 / 2004 / 2005
(Bear Stearns), 806085_2007 (Lehman Brothers), 823277_2005
/ 2016 / 2019 (CHS) — 59 FP keys in all. (The delta's
forensic account names this leaf a top single-FP in fx at
fp_share .2727; on the current register the form prices
worse — fx leak .621 — and the re-audit supersedes the
recorded share.) FN: 3,807 of 3,813 INACTIVE keys unfired;
sibling-fired misses 506.
**Verdict: REDO** — clearing membership is a use correlate,
not an exclusion context; the phrase marks the filer's
presence in the cleared market. Retire the leg, or
re-express it as what it prices — a dealer/clearing
indicator for the lock side.

### sh_mc_list_2 — `"interest rate, foreign currency" AND "commodity"` (exclusion)

4,326 rows = counted exact; 4,125 distinct accessions, 58
on-frame. Union composition: ACTIVE_YE 48 / INACTIVE 8 /
EXITED_YE 2 — P(non-ACTIVE) **.172**, leak **.828**. Era:
.143 / .333 / .103 — no era cure. Per class: ir .414 /
fx .310 / cp .345 / cr .810 / eq .776 — below base in every
class; the firing population is operating-company Item 7A
prose enumerating the risk classes the filer manages —
with derivatives: FP specimens 21665_2008 / 2017 / 2019 /
2023 (Colgate-Palmolive), 29915_2003 (Dow Chemical),
30554_2007 and 30554_2012 (DuPont), 37996_2011 and
37996_2023 (Ford), 40729_2018 (GMAC), 52827_2013 (Rayonier)
— 48 FP keys in all, their ir/fx/cp books standing at the
anchor in the register's own evidence. FN: 3,805 of 3,813
INACTIVE keys unfired; sibling-fired misses 503.
**Verdict: REDO** — an enumeration of managed risk classes
is a use correlate; the list's presence asserts the filer's
risk programme, not its absence. Retire the leg.

### sh_mc_list_1 — `"equity, credit, and commodity"` (exclusion)

82 rows = counted exact; 82 distinct accessions, 12
on-frame. Union composition: ACTIVE_YE 12 / INACTIVE 0 —
P(non-ACTIVE) **.000**, leak **1.000**: every on-frame
firing is a user, 11 of the 12 in all five classes. Per
class: fx .000; ir / cp / cr / eq .083 each. The firing
population is the five-class enumeration in the Item 7A
market-risk prose of the largest diversified financials:
FP specimens (all 12) 19617_2004 (JPMorgan Chase),
20405_2002 / 2003 / 2004 (Citicorp), 45012_2008
(Halliburton — fx only), 70858_2002 / 2003 / 2006 (Bank of
America), 831001_2002 / 2003 / 2007 / 2021 (Citigroup). FN:
3,813 of 3,813 INACTIVE keys unfired; sibling-fired misses
513 — the shard's entire non-ACTIVE catch is its siblings'.
**Verdict: REDO** — the enumeration is the heaviest users'
own list; no form of it can hold an exclusion seat. Retire
the leg.

### sh_nh_pack0 — `"natural hedge" OR "naturally hedged"` (persona)

6,775 rows = counted exact; 6,505 distinct accessions, 94
on-frame. Union composition: ACTIVE_YE 61 / INACTIVE 28 /
EXITED_YE 5 — P(non-ACTIVE) **.351**, leak **.649**.
Era-flat: .368 / .364 / .333. Per class: ir .564 / fx .585 /
cp .862 / cr .851 / eq .830 — below the non-ACTIVE base
rate in all five classes (the cp price, its best, sits at
the .869 base). The form asserts a hedging *style* — that
exposures offset naturally — and the assertion coexists
with derivative books in the same filers, whose market-risk
prose runs both programmes at once: FP specimens 7536_2007
(Arrow Electronics), 10427_2000 (Bausch & Lomb), 36146_2014
(Trustmark), 38009_2007 (Ford Motor Credit), 40729_2002
(GMAC), 64040_2020 (McGraw-Hill), 72971_2003 / 2007 / 2008
(Wells Fargo), 93676_2011 and 93676_2017 (Starrett) — 61 FP
keys in all. FN: 3,785 of 3,813 INACTIVE keys unfired;
sibling-fired misses 480.
**Verdict: REDO** — a persona form cannot refuse on a style
assertion that users themselves make. The redo's direction:
the leg can refuse only where the natural-hedge assertion
is the filer's whole risk content — a condition on the rest
of the document, not on the phrase; as a leaf it cannot
carry the seat (the ir_b2b_swap redo form, stated as
comparison).

### sh_agency_cust — `"customer-related interest rate swap"` (exclusion)

172 rows = counted exact; 158 distinct accessions, 2
on-frame. Union composition: ACTIVE_YE 2 / INACTIVE 0 —
P(non-ACTIVE) **.000** on n=2 (no price stands on n=2 —
stated plainly). Both firings are the same form: 737468_2009
(Washington Trust Bancorp — Note 13 carries its derivative
fair-value table at the anchor) and 913341_2024 (C&F
Financial — Note 21, Derivative Financial Instruments):
banks whose customer-related swap book is their own ir
position, ir ACTIVE_YE in both. Per class the leaf is clean
only where it does not aim (fx / cp / cr / eq 1.000 on the
same two keys). FN: 3,813 of 3,813 INACTIVE keys unfired;
sibling-fired misses 513.
**Verdict: REDO** — the exclusion's premise is false at the
register: a customer-related swap is the filer's position,
not a third party's (the ir sibling's ir_cust_swap verdict,
in the shared seat). The lineage-adopted combination
(sh_agency_cust AND sic_bank, adopted at v2.0 as the
agency_customer_book refusal) inherits the defect: its
named component prices inverted on the walked frame. Retire
the leg as a refusal, or re-express it as a bank-book
indicator for the lock side.

### sh_exch_ml — `"multiply-listed" AND "options"` (exclusion)

51 rows = counted exact; 51 distinct accessions, 3
on-frame. Union composition: INACTIVE 2 / ACTIVE_YE 1 —
P(non-ACTIVE) **.667** on n=3 (no price stands on n=3 —
stated plainly). The one FP is 1120193_2017 (Nasdaq — fx
ACTIVE_YE): the phrase's home population is the options
exchanges themselves, and the exchange operator is a user.
Per class the two non-FP keys are INACTIVE in every class.
FN: 3,811 of 3,813 INACTIVE keys unfired; sibling-fired
misses 511.
**Verdict: REDO** — as carried, the form has no non-use
content to price: multiply-listed is market-structure
vocabulary, and its walked firings reach the frame at n=3.
The redo's direction follows ir_ref_covdef's: retire the
leg, or bind it to a governing document role before it
takes any seat.

## Coverage account

Cells: 450 counted cells over the nine leaves (50 per
leaf); every positive walk cell harvested — the fire
account carries 391 harvested cells with the banked rows
reconciling to counts after dedupe of the two
pagination-overlap surpluses (sh_exch_pool_pack0 17,464
banked / 17,064 counted, 17,063 distinct identities;
sh_hypo_ir 53,017 / 51,431, 51,424 distinct); the remaining
cells carry counts 0 and stand unwalked under the zero-cell
rule, as do the 225 EX-13-grid cells (counts 0 entire).
sh_hypo_ir's named error entries (10-K 2004, 10-K 2021) are
stale — both cells stand harvested in the delivery set,
verified key-for-key by the fire account; no live error
cell stands on the shard. Banked 88,988 = 87,002 counted +
1,986 duplicate rows. Shard verdicts: keep 1 / redo 8 /
augment 0.
