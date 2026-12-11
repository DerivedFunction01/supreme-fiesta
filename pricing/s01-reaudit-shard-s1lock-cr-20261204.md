# S0/S1 re-audit — shard pricing: S1_LOCK cr (12 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: the banked fire set at
pricing/s01-reaudit-fires-20261204/s1lock-cr/ — hits.jsonl
19,698,804 B, sha256 c6ed0fa1…, 58,628 lines = hits_stored
exact (verified first-hand at this seat); counts of record
carried in the hits run derivative-efts-hits-s01-s1lock-cr-
rd4-20261205T011058Z's results (counts.json sha256
49291118…); account.json reconciles per leaf. Instrument:
the twelve S1_LOCK cr leaves of the re-audit population
(4131ec9f), priced in their cascade role — the s1 lock
seat: a firing asserts cr ACTIVE_YE. Bar: current gold —
lane 13's key-cells scratch/lane13-gold-cells-20261204-
1633.csv, sha256 8f198764…, 37,850 cells (7,570 keys × 5
classes); register/knowns.csv sha256 a0ac6558… (47,539
rows) alongside — the frame agrees with knowns on all
37,850 cells (0 disagreements, 0 missing; knowns is a
grown superset and carries a superseded state alongside
the gold state on 2,201 cells). Join accession-exact with
dash normalization on both sides; dedupe on (leaf,
accession:document) — 58,628 rows, 58,330 distinct pairs
(298 pagination duplicates removed). Accessions registered
under two keys with divergent cr states: none; the one
dropped pseudo-accession is the empty accession string
carried by gold cells that name no accession, unjoinable
by construction. Era bands are accession-year bands, as
commissioned: E1 pre-2008, E2 2008–2015, E3 2016+ (the fx
sibling fragment's bands are carried per leaf in the
companion JSON and no verdict differs between them).
Frame cr population: 7,570 keys — INACTIVE 7,193 /
ACTIVE_YE 358 / EXITED_YE 19.

## Findings

- **The shard's centre of mass is the tightened forms;
  the bare forms price the disclosure, not the position.**
  The twelve leaves together fire on 515 decided keys:
  249 cr ACTIVE_YE against 253 INACTIVE and 13 EXITED —
  union P(ACTIVE) .484 at recall .696. But the union's
  recall is carried by its worst-priced mass leaf: the
  five tightened siblings (cr_cds_not, cr_credit_swap_v26,
  cr_deriv_not, cr_cln_v25, cr_cds_maxexp_v25) fire on 355
  keys at P(ACTIVE) .634 with recall .629 — nearly the
  whole shard's reach at a different precision class.
- **Every leaf decays across eras, and the decay is one
  mechanism.** In E1 the family prices .71–1.00; by E3
  the CDS/generic leaves sit at .35–.64. Pre-2008, the
  vocabulary is position-dense — FAS 133-era notes name
  held books in notional tables. Post-2015 the same
  phrases diffuse into three non-position habitats:
  CDS spreads as fair-value / nonperformance **valuation
  inputs**, CDS held inside **defined-benefit pension
  plan portfolios** (plan assets under R-B13, not
  registrant positions), and **regulatory / definitional
  recitals**. The FP specimens below are these three
  forms, leaf after leaf. No era re-scoping cures a lock
  seat — the cascade fires all eras — so the decay
  prices into the verdicts.
- **`cr_credit_deriv_v26` — REDO: the bare generic term
  is redundant as well as diffuse.** The shard's second
  mass leaf (16,064 counted) prices P(ACTIVE) .542, and
  151 of its 154 gold ACTIVE keys are also fired by the
  tightened siblings. The unqualified phrase adds three
  ACTIVE keys to the union and 122 INACTIVE firings.
- **`cr_embed_cd_v25` — REDO: the phrase prices the
  accounting literature.** P(ACTIVE) .273 on n=33; its
  population is pronouncement-scope prose (FSP FAS 133-1
  / FIN 45-4 / ASU 2010-11 adoption and scope statements,
  including express no-impact determinations). The phrase
  is a post-2008 coinage — zero E1 on-frame firings.
- **The RPA family splits on one leg: notional.** The
  two document-level AND forms (cr_rpa_der_v23,
  cr_rpa_swp_v23) price .568/.580 — their FP population
  is cross-section collisions, policy-form prose, and
  participations in dealer banks' rate swaps carried in
  the filer's ir book. The notional-bound sibling
  (cr_rpa_notional_v25) prices .805 on the same
  population: carried RPAs disclose notionals, the false
  forms mostly do not. The augment for both AND forms is
  that leg.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  cr_cds_maxexp_v25 3,233 vs 550 (5.9×), cr_cds_not
  10,422 vs 1,933 (5.4×), cr_cln_v25 2,076 vs 330 (6.3×),
  cr_credit_deriv_v26 16,064 vs 2,099 (7.7×),
  cr_credit_swap_v26 1,927 vs 260 (7.4×), cr_deriv_not
  6,950 vs 974 (7.1×), cr_embed_cd_v25 3,383 vs 81
  (41.8×), cr_fwd_v22 226 vs 65 (3.5×), cr_rpa_der_v23
  5,443 vs 904 (6.0×), cr_rpa_notional_v25 2,651 vs 492
  (5.4×), cr_rpa_swp_v23 5,395 vs 872 (6.2×),
  cr_rpa_v22 562 vs 103 (5.5×) — shard mass 58,332
  counted vs 8,663 estimated. The delta priced these
  leaves on its own corpus; the register's expectation
  figures for this shard do not stand.
- **FN is the lock side's ordinary shape.** cr's gold
  ACTIVE population is the register's smallest (358
  keys); the shard union reaches 249 of them (.696).
  Per leaf, recall runs .003–.548, and each leaf misses
  ACTIVE keys its siblings fire on (companion JSON,
  fn_active_sibling_fired) — under §7 these are leg
  prices, not derivations: the leaves combine at the
  lock seat, and the combination's recall (.696) is the
  shard's FN answer, not any leg's.

## Per-leaf prices

### cr_cln_v25 — `"credit-linked note" OR "credit-linked notes" OR "credit linked note"`

2,076 rows = counted exact; 2,006 distinct accessions, 62
on-frame. Composition (cr): ACTIVE_YE 51 / INACTIVE 11 —
P(ACTIVE) **.823**, the shard's best on a non-thin base.
Era: E1 .931 (n=29) / E2 .824 (n=17) / E3 .625 (n=16) —
decaying, majority-ACTIVE in every era. Recall: 51 of 358
gold ACTIVE keys (.143). The true form is a held
instrument: a credit-linked note (or a security with an
attached CDS) carried in the filer's investment book
grounds cr by its credit underlying — 15615_2011 /
15615_2012 (structured-finance ARS with an attached
credit default swap, principal contingent on the
reference credit — R-B15 trigger substance). FP
specimens (11 INACTIVE keys): 40729_2024, 723612_2024,
732717_2024 (whole-census negatives — the phrase fires in
investment-policy / counterparty prose the register's
read found no contract behind), 1276520_2005 and
1276520_2006 (Genworth — programme-description prose in
an insurer's Item 1; its Note 18 inventory carries no
credit class). No dominant false subclass.
**Verdict: KEEP** — the phrase names a held instrument
class and prices at the lock grade in every era; its FP
set is thin and causeless beyond prose co-occurrence,
carried on the face for the combination pricing.

### cr_deriv_not — `"credit derivatives" AND "notional"`

6,950 rows banked of 6,950 counted (96 pagination
duplicates in the 10-Q 2018 cell absorbed by dedupe —
distinct identities = counted exact); 6,724 distinct
accessions, 164 on-frame. Composition (cr): ACTIVE_YE
132 / INACTIVE 28 / EXITED_YE 4 — P(ACTIVE) **.805**.
Era: E1 .930 (n=71) / E2 .750 (n=60) / E3 .636 (n=33) —
majority-ACTIVE in every era. Recall .383 (137 of 358) —
the shard's second recall carrier. The notional binding
is what separates this form from its bare sibling
(cr_credit_deriv_v26, .542): a notional context is a
position table's habitat (19617_2002 / 19617_2003 —
JPMorgan's derivative contracts note, credit derivatives
$366B / $578B notional standing at the anchor). FP
specimens (28 INACTIVE keys): 25598_2010 (Springleaf —
CDS content is valuation input only), 60086_2018 (Loews
— generic definition list plus permission language),
40211_2008 and 40729_2024 (whole-census negatives) — the
shared diffusion subclasses at a density the binding
keeps subordinate.
**Verdict: KEEP** — era-stable at the lock grade with
the family's second recall; the FP subclasses are named
and carried for the combination pricing.

### cr_rpa_notional_v25 — `"risk participation agreements" AND "notional"`

2,651 rows = counted exact; 2,624 distinct accessions,
41 on-frame. Composition (cr): ACTIVE_YE 33 / INACTIVE
8 — P(ACTIVE) **.805**. Era: E1 1.000 (n=5) / E2 .909
(n=11) / E3 .720 (n=25) — the family's only form whose
modern era holds above .7. Recall .095 (34 of 358). The
true form is the carried RPA book in the bank's
derivative note (36146_2014 / 36146_2016 — Trustmark,
beneficiary and guarantor under RPAs at stated notionals;
37808_2015 — FNB, RPAs purchased and sold in Note 13's
table): the filer takes or writes credit protection on
the underlying loans by trigger substance (R-B15), and a
TRS-form participation classes by the same underlyings.
FP specimens (8): 351569_2023 (Ameris — policy-form
"may enter into" prose, R-B5/R-B8, carrying a notional
context), 1157647_2018 (Western New England — three RPAs
stand at the anchor but the filer guarantee-accounts
them and its derivatives note excludes them; the
register classes no cr position), 743367_2020 (Bar
Harbor — boundary stated plainly: the bank assumes a pro
rata share of credit exposure under customer-swap RPAs,
gold INACTIVE; the exposure runs to the participant
structure and no cr position is carried).
**Verdict: KEEP** — the notional leg is the family's
separating condition and this leaf carries it; the FP
subclasses are named on the face.

### cr_credit_swap_v26 — `"credit swap" OR "credit swaps" OR "credit default swap contracts"`

1,927 rows = counted exact; 1,797 distinct accessions,
56 on-frame. Composition (cr): ACTIVE_YE 44 / INACTIVE
10 / EXITED_YE 2 — P(ACTIVE) **.786**. Era: E1 .900
(n=30) / E2 .722 (n=18) / E3 .500 (n=8, thin — stated).
Recall .123 (44 of 358). The tightened phrase set prices
a full grade above its generic sibling
(cr_credit_deriv_v26, .542) on the same population — the
tightening works. FP specimens (10 INACTIVE + 2 EXITED
keys): 1156375_2010 and 1156375_2016 (CME — every
credit-default hit belongs to the cleared-CDS business,
products cleared for customers under the safeguard
package; a business mechanism, not a firm position,
R-B13), 1051379_2004 (EXITED-form on the refuse side of
the anchor: two stand-alone credit swaps terminated
October 2003 — no FY2004 use and none held at the
anchor, gold INACTIVE; the leaf cannot see the
termination date), 894405_2024, 1111938_2002, 1350593_
2017 (whole-census / looked-and-absent negatives).
**Verdict: KEEP** — the tightened form stands at the
lock grade; the E3 cell is thin (n=8) and the CME
subclass is named for the combination pricing.

### cr_rpa_v22 — `"credit risk participation agreements" AND "derivative"`

562 rows = counted exact; 545 distinct accessions, 7
on-frame. Composition (cr): ACTIVE_YE 6 / INACTIVE 1 —
P(ACTIVE) **.857** on n=7 (thin — stated plainly; the
verdict is a leg price). Era: E2 1.000 (n=2) / E3 .800
(n=5); no E1 firings. Recall .017 (6 of 358). The full
"credit risk participation agreements" phrase is the
family's tightest form — it names the bank-book
instrument in its own words (the 36146 form). Its single
FP is 750556_2017 (SunTrust), a whole-census negative —
no contract of the class named anywhere in the filing on
the register's read.
**Verdict: KEEP** — the form's premise is sound and its
one firing class is the carried book; on n=7 the price
is a leg price, carried as such, not a derivation.

### cr_cds_not — `"credit default swaps" AND "notional"`

10,422 rows = counted exact; 10,043 distinct accessions,
291 on-frame (296 keys). Composition (cr): ACTIVE_YE
191 / INACTIVE 88 / EXITED_YE 12 — P(ACTIVE) **.656**.
Era: E1 .905 (n=116) / E2 .543 (n=127) / E3 .354 (n=48)
— the era collapse is the shard's steepest, and the leaf
carries era_scope fas133 in the register: the form was
built for the era where it prices .905. Recall **.548**
(196 of 358) — the shard's recall carrier; no sibling
combination reaches its ACTIVE catch without it (the
tightened-sibling union including it recalls .629).
FP specimens (88 INACTIVE + 12 EXITED keys) in the three
named subclasses: valuation inputs — 4904_2017 (AEP —
CDS prices used to calculate a fair-value adjustment),
37996_2011 (Ford — CDS spreads in the nonperformance
adjustment), 25598_2010 (Springleaf); pension-plan
assets — 18926_2014 (CenturyLink — $382M CDS notional
inside the pension plans, Note 7), 24545_2009 (Molson
Coors), 26172_2010 (Cummins), all R-B13; regulatory /
definitional recitals — 4962_2013 (Amex — Basel advanced
approaches prose), 60086_2018 (Loews — definition list
plus "may be entered into" permission, R-B5/R-B8).
**Verdict: AUGMENT** — the added condition in EFTS form:
`"credit default swaps" AND "notional" AND NOT
"credit default swap spreads"`. The NOT leg excludes the
valuation-input phrase form, the largest named FP
subclass; it does not cure the pension-asset subclass,
which is carried on the face for the combination
pricing. The augmented form is fire-verified before it
takes the seat; as carried, the leaf's E3 inversion
(.354) is below the lock grade and the pooled .656
stands only with the condition.

### cr_cds_maxexp_v25 — `"credit default swap" AND "maximum potential"`

3,233 rows = counted exact; 3,144 distinct accessions,
77 on-frame. Composition (cr): ACTIVE_YE 52 / INACTIVE
25 — P(ACTIVE) **.675**. Era: E1 .957 (n=23) / E2 .575
(n=40) / E3 .500 (n=14). Recall .145 (52 of 358). The
conjunction's intent is the FIN 45 maximum-exposure
disclosure of a written CDS book; its FP form is that
the two phrases bind to different instruments in the
same filing — the maximum-potential leg belongs to the
filer's guarantee tables while the CDS leg is a
valuation input or a recital. FP specimens (25):
4962_2012 (Amex — CDS spreads an observable input in
valuing its own debt; the maximum-exposure tables are
its card / guarantee apparatus), 4962_2013 (Basel
recital), 37996_2011 (Ford — valuation inputs),
21665_2008 (Colgate — counterparty-nonperformance
review prose), 38009_2006 (Ford Motor Credit — exposure
managed through underwriting; Note 12's book carries no
credit line).
**Verdict: AUGMENT** — the added condition in EFTS
form: `"credit default swap" NEAR(25) "maximum
potential"` — the distance binding replaces the
document-level AND, so the exposure phrase must attach
to the CDS disclosure itself. Fire-verified before it
takes the seat; the E1 price (.957) shows the
conjunction's intent is sound where the two phrases
co-locate.

### cr_rpa_der_v23 — `"risk participation" AND "derivative"`

5,443 rows = counted exact; 5,277 distinct accessions,
81 on-frame. Composition (cr): ACTIVE_YE 46 / INACTIVE
35 — P(ACTIVE) **.568**. Era: E1 .909 (n=11) / E2 .500
(n=28) / E3 .524 (n=42). Recall .131 (47 of 358 keys).
FP specimens (35) in three subclasses: cross-section
AND collisions — 3453_2022 (Matson — the two stems land
in unrelated sections; no credit instrument named
anywhere), 72741_2021 (Eversource — parent performance
guarantees of subsidiaries' obligations, R-B13);
policy-form prose — 351569_2023 (Ameris — "may enter
into risk participation agreements", R-B5/R-B8);
participations in dealer banks' rate swaps —
1108134_2014 (Berkshire Hills — the RPAs ride inside
Note 16's economic-hedge book; the carried position
classes ir and no cr position is carried).
**Verdict: AUGMENT** — the added condition in EFTS
form: `"risk participation" AND "derivative" AND
"notional"` — the notional leg its sibling
cr_rpa_notional_v25 carries and prices .805 with.
Carried RPAs disclose notionals; policy prose and
cross-section collisions mostly do not. Fire-verified
before it takes the seat.

### cr_rpa_swp_v23 — `"risk participation" AND "swap"`

5,395 rows = counted exact; 5,223 distinct accessions,
81 on-frame. Composition (cr): ACTIVE_YE 47 / INACTIVE
34 — P(ACTIVE) **.580**. Era: E1 .714 (n=14) / E2 .556
(n=27) / E3 .550 (n=40). Recall .134 (48 of 358 keys).
FP specimens (34): the cr_rpa_der_v23 subclasses on the
swap leg — collisions (3453_2022, 72741_2021, 85812_
2001 — Russell, completion read: every swap context is
the Note 4 interest rate swap), policy-form prose
(351569_2023), and 707179_2019 (Old National — the sole
credit-default occurrence concerns pooled trust
preferred securities in the investment portfolio that
experienced credit defaults; an investment holding,
R-B15 not engaged).
**Verdict: AUGMENT** — the added condition in EFTS
form: `"risk participation" AND "swap" AND "notional"`,
on the same sibling evidence as cr_rpa_der_v23.
Fire-verified before it takes the seat.

### cr_credit_deriv_v26 — `"credit derivative" OR "credit derivatives"`

16,264 rows banked of 16,064 counted (+200 pagination
duplicates in the cured cell cr_credit_deriv_v26 |
10-Q | 2008, absorbed by dedupe; 16,063 distinct pairs);
14,677 distinct accessions, 275 on-frame. Composition
(cr): ACTIVE_YE 149 / INACTIVE 122 / EXITED_YE 4 —
P(ACTIVE) **.542**. Era: E1 .852 (n=88) / E2 .405
(n=126) / E3 .377 (n=61) — majority-wrong in both modern
eras. Recall .430 (154 of 358 keys) — and 151 of those
154 keys are also fired by the tightened siblings
(cr_cds_not, cr_credit_swap_v26, cr_deriv_not,
cr_cln_v25, cr_cds_maxexp_v25): the bare form's
marginal contribution to the union is 3 ACTIVE keys
against 122 INACTIVE firings of its own. FP specimens:
8192_2008 (Atlantic City Electric — the FSP FAS 133-1 /
FIN 45-4 scope statement itself: "has not provided
credit protection to others through the credit
derivatives within the scope of SFAS No. 133" — the
leaf fires on an express non-provision), 25598_2010
(valuation inputs), 23194_2003 (Comstock — counterparty
credit-standing policy prose), 3453_2022 and 7789_2014
(looked-and-absent whole reads), 8504_2008 (own-debt
guarantee apparatus, R-B13).
**Verdict: REDO** — the unqualified phrase names the
disclosure category, not the position, and its recall
is already carried by the tightened siblings. The
redo's direction: retire the bare form from the lock
seat; nothing in its population is lost to the union
beyond the 3 named keys, which the combination pricing
carries as the form's residue.

### cr_embed_cd_v25 — `"embedded credit derivative" OR "embedded credit derivatives"`

3,383 rows banked of 3,383 counted (1 duplicate pair);
3,222 distinct accessions, 33 on-frame. Composition
(cr): ACTIVE_YE 9 / INACTIVE 23 / EXITED_YE 1 —
P(ACTIVE) **.273**. Era: E1 — (no on-frame firings;
the phrase is a post-2008 coinage) / E2 .226 (n=31) /
E3 1.000 (n=2, no price). Recall .031 (11 of 358). The
phrase's population is the accounting literature about
the instrument: FSP FAS 133-1 and FIN 45-4 created the
disclosure, ASU 2010-11 the adoption statement, and
filers recite both whether or not they carry a
bifurcated feature. FP specimens (23): 729986_2011
(United Bankshares — ASU 2010-11 adoption "had no
material impact", a looked-and-absent determination),
36270_2010 (M&T — pronouncement scope discussion over
transferred financial assets, not a position), 8192_
2008 (express non-provision scope statement), 910679_
2010 (WVS Financial — the bank's own lending
commitments, not a credit derivative).
**Verdict: REDO** — as carried, the form prices
pronouncement prose at .273 and cannot hold the seat.
The redo's direction: bind the phrase to a bifurcated
carrying assertion (a fair-value line for the embedded
feature itself, R-D1 form); that is a new leaf,
fire-verified. The register's own doctrine is not the
obstacle — a bifurcated embedded credit derivative in a
held instrument classes cr by underlying under R-B7 —
the phrase simply does not reach it.

### cr_fwd_v22 — `"credit forwards"`

226 rows = counted exact; 225 distinct accessions, 3
on-frame. Composition (cr): ACTIVE_YE 1 / INACTIVE 2 —
P(ACTIVE) .333 on n=3 (no price stands on n=3 — stated
plainly). Recall .003 (1 of 358). FP specimens:
1326732_2019 (Xencor — FIN 45 indemnification
apparatus), 1585608_2019 (Jaguar Health — no credit
instrument stated anywhere). Over 25 years the phrase
produces 226 counted hits and three
frame firings: "credit forwards" is not the corpus's
vocabulary for the position — where a credit forward
exists it speaks in the filer's derivative note classed
by underlying, not under this name.
**Verdict: REDO** — the form cannot carry a seat at any
price; the redo retires the phrase and leaves the
position to the note-level forms. No augment condition
exists for a vocabulary the corpus does not use.

## Coverage account

Cells: 600 counted grid cells over the twelve leaves
(50 per leaf: 10-K + 10-Q × 2001–2025), 560 positive —
all 560 harvested, reconciling banked = counted on every
positive cell except the two named surplus cells
(cr_credit_deriv_v26 | 10-Q | 2008: 588 counted, 788
banked; cr_deriv_not | 10-Q | 2018: 223 counted, 319
banked), which reconcile after dedupe (cr_deriv_not
distinct = counted exact; cr_credit_deriv_v26 one
counted identity not re-banked in the cured cell walk).
The named error entry for cr_credit_deriv_v26 | 10-Q |
2008 is STALE — the cell stands harvested in the
delivery set (fire account's stale_error_entries_cured),
verified key-for-key at the fire seat. The 40 zero-total
walk cells and all 300 EX-13-grid cells carry counts 0
and stand unwalked under the zero-cell rule. Banked
58,628 = 58,332 counted + 296 surplus rows in the two
named cells; distinct pairs 58,330. Shard verdicts:
keep 5 / augment 4 / redo 3.
