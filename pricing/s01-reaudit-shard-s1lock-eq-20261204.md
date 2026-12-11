# S0/S1 re-audit — shard pricing: S1_LOCK eq (16 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s1lock-eq-20261204T225106Z, banked
at pricing/s01-reaudit-fires-20261204/s1lock-eq/ —
hits.jsonl 46,859,201 B, sha256 a83b97e3…, 141,265 lines =
hits_stored exact (verified first-hand at this seat);
counts.json sha256 4141be6c…, the shard's counts of record
(grand total 141,265); the shard account.json carries all
sixteen leaves EXACT, zero hit-error cells, tranche
complete. Instrument: the sixteen S1_LOCK eq leaves of the
re-audit population (4131ec9f), priced in their cascade
role — the s1 lock seat: a firing asserts eq ACTIVE_YE at
the anchor. Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — the frame agrees with knowns on all 37,850
cells (0 disagreements, 0 missing; knowns is a grown
superset and carries a superseded state alongside the gold
state on 2,201 cells). Join accession-exact with dash
normalization on both sides; dedupe on (leaf,
accession:document) — 141,265 rows, 141,243 distinct pairs
(22 pagination duplicates removed). Accessions registered
under two keys with divergent eq states (3, one of them
the empty accession string the frame carries) are dropped
from the frame, as in the earlier fragments. Era bands are
accession-year bands, as commissioned: E1 pre-2008, E2
2008–2015, E3 2016+ (the fx sibling fragment used E1
2001–2008 / E2 2009–2016 / E3 2017–2025; both bandings are
carried in the companion JSON and no verdict differs
between them). Frame eq population: 7,570 keys — INACTIVE
6,517 / ACTIVE_YE 912 / EXITED_YE 141.

Verdict rule, stated once: KEEP at pooled P(ACTIVE) at or
above the sibling shards' keep line with no disqualifying
era collapse; AUGMENT where one named condition (era
scope, NEAR width, NEAR binding) answers the leaf's
dominant FP cause, the condition stated in EFTS form and
fire-verified before it takes the seat; REDO where the
pooled price is majority-wrong, the form's premise fails,
or the FP population is heterogeneous prose with no single
condition. Under §7 these are leg prices, not derivations.

## Findings

- **The lock function is carried by the specific forms;
  the generic and mass forms do not hold it.** Six leaves
  keep, and they are the narrow ones — a quoted instrument
  phrase (eq_idx_opt_v22, P 1.000; eq_trs_v22, .800), an
  exact arrangement phrase (eq_collar_v25, .875), and the
  specific contract forms (eq_contracts_v23 .782,
  eq_swp_opt_v25 .762, eq_writ_put_v25 .735). The shard
  union fires on 979 decided keys at precision .457
  (447 ACTIVE_YE against 465 INACTIVE and 67 EXITED_YE) —
  majority-wrong as a single instrument, reaching 49.0%
  of all gold eq ACTIVE keys. The union's mass is the
  warrant captions and "equity-linked", and that mass is
  where the precision dies.
- **The warrant-caption pair fails on the register's own
  doctrine, not on phrasing.** "warrant liability" /
  "warrant liabilities" fire wherever a filer's own
  warrant accounting is discussed (123 and 56 FP keys).
  The register splits that population by the
  liability-classification determination itself: a
  freestanding liability-classified own-share instrument
  grounds eq ACTIVE_YE under the R-B2 exception, while
  equity-classified issued warrants ride as eq.issuer
  payload on an INACTIVE row. The caption is present in
  both populations' documents, so no added phrase
  condition separates them — the separation is the
  determination, not a form. Both captions REDO.
- **Two era collapses price as augments, not redos.**
  eq_swaps_v23 (.880/1.000 pre-2016, .224 in E3) and
  eq_derivs_v23 (.837/.692/.457) price at lock grade
  before the modern taxonomy-prose era and collapse when
  the phrases become derivative-instrument list prose.
  The register's own form carries era scope per leaf;
  both leaves AUGMENT to a pre-2016 era scope (pooled
  pre-2016 prices .914 and .768).
- **Two loose-conjunction forms price as augments.**
  eq_warr_deriv_v22's NEAR(6) window lets the two stems
  sit in unrelated discussions; eq_trs_v25's
  document-level AND lets "total return swap" and
  "equity" fire in unrelated sections (whole-filing-census
  negatives among its FP specimens). Width and binding
  are the register's standing variant forms; both leaves
  AUGMENT to the tightened form, fire-verified.
- **eq_linked_v23 and eq_fwd_v24 are majority-wrong.**
  "equity-linked" fires predominantly on issuer-side
  content — equity-linked notes and units the filer
  issued, equity-linked product and compensation prose
  (P .404, era decaying .778 → .293). "equity forward"
  fires predominantly on the filer's own-share forwards —
  ATM forward sale agreements and forward purchase
  arrangements the register prices issuer-side even when
  outstanding at the anchor — and on anti-hedging policy
  prose (P .353). Both REDO.
- **EXITED-tense firings are a named FP class across the
  shard** (67 union keys): positions that stood in-year
  or at the prior anchor and were gone at this anchor —
  ASR books settled in-year (18230_2013, 18230_2014,
  78003_2019), prior-year hedge tables (73076_2002,
  recurring across four leaves), reclassified warrant
  books (22701_2024). A YE-anchored lock cannot price
  them as ACTIVE; they are carried per leaf, not smoothed
  into the INACTIVE mass.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  eq_warr_liab_v22 32,509 vs 5,999 (5.4×),
  eq_linked_v23 30,468 vs 7,974 (3.8×),
  eq_warr_deriv_v22 21,521 vs 4,062 (5.3×),
  eq_warr_liabs_v22 20,989 vs 4,232 (5.0×),
  eq_contracts_v23 6,694 vs 1,436 (4.7×),
  eq_derivs_v23 5,254 vs 838 (6.3×), eq_trs_v25 4,671 vs
  848 (5.5×), eq_swaps_v23 4,598 vs 1,151 (4.0×),
  eq_stk_idx_fut_v25 4,003 vs 455 (8.8×), eq_fwd_v24
  2,277 vs 269 (8.5×), eq_swp_opt_v25 2,321 vs 409
  (5.7×), eq_writ_put_v25 1,759 vs 230 (7.6×),
  eq_swap_v23 1,607 vs 175 (9.2×), eq_idx_opt_v22 1,257
  vs 190 (6.6×), eq_collar_v25 872 vs 49 (17.8×),
  eq_trs_v22 465 vs 86 (5.4×) — shard mass 141,265
  counted vs 28,403 estimated. The delta priced these
  leaves on its own corpus; the register's expectation
  figures for this shard do not stand.
- **FN is fragmentation, as in the sibling shards.**
  Each leaf's recall against gold eq ACTIVE_YE is small
  (.4%–16.9%); the forms barely overlap in what they
  catch — each leaf misses 293–443 ACTIVE keys that a
  sibling leaf fires on. The union reaches 447 of 912
  ACTIVE keys (49.0%). The lock's FN is answered by the
  combination, not by any leg singly.

## Per-leaf prices

### eq_idx_opt_v22 — `"equity index options"`

1,257 rows = counted exact; 1,171 distinct accessions, 17
on-frame. Composition (eq): ACTIVE_YE 17 — P(ACTIVE)
**1.000**, no FP keys in either era banding (E1 10/10, E2
7/7; no E3 firings on-frame). Recall .0197 (18 of 912
ACTIVE keys fired). The quoted phrase names held
index-option positions and nothing else on the walked
frame. FN: 894 ACTIVE keys unfired by this leaf;
sibling-fired misses 429.
**Verdict: KEEP** — the shard's cleanest form; the thin
base (n=17) is stated plainly and the verdict is a leg
price.

### eq_collar_v25 — `"equity collar" OR "equity collars" OR "equity collar arrangement"`

872 rows = counted exact; 16 on-frame accessions.
Composition: ACTIVE_YE 14 / INACTIVE 1 / EXITED_YE 1 —
P(ACTIVE) **.875**. Era: E1 .800, E2 1.000, no E3
firings. Recall .0154. FP specimens: 61478_2002 (ADC
Telecommunications, EXITED — the collar stood at the
prior anchor, Oct 31 2001, over shares held as
investments) and 917406_2002 (John Hancock, INACTIVE —
equity-price exposure named among capital-market risks,
no position attested). FN: sibling-fired misses 433.
**Verdict: KEEP** — a specific arrangement phrase at
.875; both FPs named, one of them tense, not population.

### eq_trs_v22 — `"equity total return swaps"`

465 rows = counted exact; 5 on-frame accessions.
Composition: ACTIVE_YE 4 / EXITED_YE 1 — P(ACTIVE)
**.800** on n=5 (thin — stated plainly; no price stands
far on n=5). Its only FP is 73076_2002 (Northwestern
Mutual, EXITED — equity futures/swaps carried at the
Dec 31 2001 anchor, none at 2002). Recall .0044.
**Verdict: KEEP** — the exact quoted phrase names the
instrument itself; the leaf's thinness is carried for the
combination pricing, where its sibling eq_trs_v25
carries the mass.

### eq_contracts_v23 — `"equity contracts" AND "derivative"`

6,694 rows = counted exact; 78 on-frame accessions.
Composition: ACTIVE_YE 61 / INACTIVE 17 — P(ACTIVE)
**.782**. Era: 1.000 / .952 / .610 — the E3 decay is
named: modern filings carry the phrase in may-include
instrument lists (40729_2024, Ally — equity options named
only in a "may include" list) and in nil-notional table
rows (37808_2019, FNB — the equity-contracts table
carries nil notional and nil fair value at the anchor;
the row exists, the position does not), plus embedded
insurance product features (744455_2017, GLWB). Recall
.068 (62 ACTIVE keys). FP keys 17, all INACTIVE.
**Verdict: KEEP** — pooled price stands at the sibling
shards' keep line and the early eras are clean; the E3
decay and its causes are carried on the face for the
combination pricing.

### eq_swp_opt_v25 — `"equity swap contracts" OR "equity swaps and options" OR "equity swap and option" OR "equity futures"`

2,321 rows = counted exact; 63 on-frame accessions.
Composition: ACTIVE_YE 48 / INACTIVE 11 / EXITED_YE 4 —
P(ACTIVE) **.762**, the swap family's strongest pooled
form. Era: .926 / .682 / .571. Recall .0526. FP
specimens: 78003_2019 (Pfizer, EXITED — the ASR forward
entered Feb 2019 and completed in-year), 88121_2022
(Seaboard, EXITED — "from time to time… enters into
equity futures contracts" practice language, R-B5/R-B8,
with no position attested), 18926_2014 (CenturyLink,
INACTIVE — open-market repurchase programmes, issuer
financing events). FP keys 15.
**Verdict: KEEP** — the disjunctive specific forms hold
the family; era decay carried on the face.

### eq_writ_put_v25 — `"written put options" AND "derivative" AND "equity"`

1,759 rows = counted exact; 34 on-frame accessions.
Composition: ACTIVE_YE 25 / INACTIVE 7 / EXITED_YE 2 —
P(ACTIVE) **.735**. Era: E1 1.000 (n=18) / E2 .308
(n=13) / E3 1.000 (n=3) — the E2 dip is two specimen
classes on a small cell: 1166036_2009 and 1166036_2010
(MarkWest — the embedded contingent written puts are
features of the filer's own issued notes, issuer-side)
and partnership boilerplate (1095007_2014, 1227265_2014
— fund filings whose only stems are definitional prose).
Recall .0274. FP keys 9.
**Verdict: KEEP** — the triple-AND form is specific and
its pooled price stands; the E2 cell and its causes are
named, not smoothed.

### eq_swaps_v23 — `"equity swaps"`

4,598 rows = counted exact; 120 on-frame accessions.
Composition: ACTIVE_YE 51 / INACTIVE 62 / EXITED_YE 7 —
P(ACTIVE) **.425** pooled, and the pooled figure is the
wrong summary: era E1 .880 / E2 1.000 / E3 .2235 (fx
bands .897 / .857 / .226). Pre-2016 the plural phrase
names held books (pooled .914, n=35); in E3 it rides
derivative-taxonomy enumerations, instrument lists and
practice statements (40729_2018, Ally — present-tense
practice prose with no anchor position; 7323_2018,
Entergy — the anti-hedging policy's prohibition list;
6176_2024, Ampco — issuer-warrant surfaces). FP keys 69
(62 INACTIVE, 7 EXITED).
**Verdict: AUGMENT** — era scope restricted to pre-2016
(year_lock_scope), the register's own per-leaf era form:
pooled pre-2016 P(ACTIVE) .914 on n=35. The E3 population
is refused to the stack, not locked; the augment is
fire-verified on its restricted scope before it takes
the seat in that form.

### eq_derivs_v23 — `"equity derivatives"`

5,254 rows = counted exact; 117 on-frame accessions.
Composition: ACTIVE_YE 79 / INACTIVE 35 / EXITED_YE 3 —
P(ACTIVE) **.675** pooled; era .837 / .692 / .457 —
monotone decay on the generic phrase. FP causes are the
modern prose population: taxonomy and policy surfaces,
a subsequent-event programme (10427_2000, Bausch & Lomb
— the forward purchase programme authorized after year
end), own-share forwards priced issuer-side (23426_2000,
Northeast Utilities), express non-issuance statements
(26780_2017, Dana). FP keys 41. Pre-2016 pooled price
.768 (n=82).
**Verdict: AUGMENT** — era scope restricted to pre-2016,
as with eq_swaps_v23: the generic phrase priced at lock
grade before the taxonomy-prose era; post-2015 it cannot
hold the seat in this form.

### eq_warr_deriv_v22 — `warrant NEAR(6) derivative`

21,521 rows = counted exact (1 pagination duplicate
removed at the join); 199 on-frame accessions.
Composition: ACTIVE_YE 118 / INACTIVE 60 / EXITED_YE 21
— P(ACTIVE) **.593**, era-flat .600 / .606 / .580. The
NEAR(6) window is the cause on the face: the two stems
co-occur inside a six-token window in unrelated
discussions — compensation and merger prose (24545_2004,
Molson — employee options and RSUs beside derivative
accounting prose), whole-filing-census negatives
(4962_2013, American Express — no contract of the class
named anywhere in the filing). Recall .1305, the shard's
second-largest. FP keys 82 (61 INACTIVE, 21 EXITED).
**Verdict: AUGMENT** — the added condition is the width:
`warrant NEAR(2) derivative`. Width variants are the
register's standing form for this family; the tightened
form is fire-verified before it takes the seat.

### eq_trs_v25 — `"total return swap" AND "equity"`

4,671 rows = counted exact; 97 on-frame accessions.
Composition: ACTIVE_YE 63 / INACTIVE 29 / EXITED_YE 5 —
P(ACTIVE) **.649**, era-stable .643 / .694 / .606. The
FP cause is the conjunction's grain: a document-level
AND lets the two phrases fire in unrelated sections —
4962_2013 (American Express) and 732717_2024 (AT&T) are
whole-filing-census negatives for the class; 45947_2003
(Hartford Life) is a GMWB embedded product feature;
99780_2020 (Trinity) is a historical-only ASR, settled
before the year. FP keys 34. Recall .0702.
**Verdict: AUGMENT** — the added condition binds the
conjunction: `equity NEAR(10) "total return swap"`
replaces the document-level AND, fire-verified before
it takes the seat. Its quoted-phrase sibling eq_trs_v22
keeps as fired.

### eq_warr_liabs_v22 — `"warrant liabilities"`

20,989 rows = counted exact (9 duplicates removed); 161
on-frame accessions. Composition: ACTIVE_YE 106 /
INACTIVE 40 / EXITED_YE 15 — P(ACTIVE) **.658**. Era:
E2 .607 / E3 .686 (no E1 firings on-frame). This is the
plural caption of the eq_warr_liab_v22 population and
its FP causes are the same: issuer warrants carried as
payload (318299_2009, Sparta — 6.4M issued warrants
outstanding, the own-share population issuer-side),
express non-existence statements carrying the caption
(709283_2019, Quantum — "no liability classified
warrants outstanding" at the anchor), EXITED-tense books
(22701_2024, SUNation). FP keys 56. Recall .1173.
**Verdict: REDO** — follows eq_warr_liab_v22's: the
caption prices the filer's warrant-accounting
discussion, and the register's split of that population
is the classification determination, not a form.

### eq_warr_liab_v22 — `"warrant liability"`

32,509 rows = counted exact (8 duplicates removed); 276
on-frame accessions, the shard's largest. Composition:
ACTIVE_YE 154 / INACTIVE 83 / EXITED_YE 39 — P(ACTIVE)
**.558**; era .000 (n=5) / .568 / .569 — no era cure.
FP keys 123 (84 INACTIVE, 39 EXITED), in three named
forms: (i) issued warrants riding as eq.issuer payload —
98222_2023 (Tidewater, creditor warrants outstanding at
the anchor, equity-classified), 319458_2020 (Enservco, a
warrant issued to its lender), 318299_2009 (Sparta);
(ii) the caption inside express non-existence statements
— 709283_2019 (Quantum); (iii) EXITED-tense liability
books — 22701_2024 (SUNation, PIPE warrants reclassified
to a liability in Q1 2024 and gone at the anchor on the
register's read). Recall .1689, the shard's largest —
the leaf catches more ACTIVE keys than any sibling and
still fires on non-users at .442.
**Verdict: REDO** — the form cannot carry the lock seat:
where it fires, the register's own determination
(R-B2's freestanding exception against the issuer
payload) decides the state, and the phrase is present
on both sides of that determination. The redo's
direction: the seat is taken, if anywhere, by a form
bound to the liability's carrying surface (a
fair-value-table or derivative-liability caption
context), stated as a new leaf and fire-verified.

### eq_stk_idx_fut_v25 — `"stock index futures" OR "equity index futures"`

4,003 rows = counted exact; 69 on-frame accessions.
Composition: ACTIVE_YE 46 / INACTIVE 19 / EXITED_YE 4 —
P(ACTIVE) **.667**; era .826 / .567 / .625, no clean
era. FP causes are heterogeneous: prior-year comparative
tables (73076_2002, Northwestern — the futures book
stood at the 2001 anchor, none at 2002), practice
language, whole-census negatives (86521_2021, Sempra),
issuer surfaces (75488_2022, PG&E). FP keys 23. Recall
.0515.
**Verdict: REDO** — no single added condition answers
practice prose, prior-year tables and census negatives
at once; the form needs an anchor-tense carrying context
the phrase cannot supply. The redo is a new leaf or
retirement, not a width change.

### eq_swap_v23 — `"equity swap"`

1,607 rows = counted exact; 30 on-frame accessions.
Composition: ACTIVE_YE 19 / INACTIVE 10 / EXITED_YE 1 —
P(ACTIVE) **.633**; era .765 / .400 / .500 on small
cells. The FP specimens are whole-filing-census
negatives — 97349_2000 (Texaco), 723612_2024 (Avis
Budget), 1038363_2000 (Metals USA): no equity contract
appears anywhere in the filing at whole coverage; the
singular phrase rides policy and risk prose. FP keys 11.
Recall .0208.
**Verdict: REDO** — the singular form's firings cannot
be separated from prose presence by width or era; its
plural sibling carries the population under an era
augment, and the singular form adds no priced coverage
beyond it (sibling-fired misses 428 are the family's,
not this leaf's catch).

### eq_linked_v23 — `"equity-linked" AND "derivative"`

30,468 rows = counted exact (4 duplicates removed); 354
on-frame accessions, the shard's largest base.
Composition: ACTIVE_YE 143 / INACTIVE 191 / EXITED_YE 20
— P(ACTIVE) **.404**, majority-wrong; era .778 / .387 /
.293, decaying in both bandings. The firing population
is issuer-side and product-side content: equity-linked
notes and units the filer itself issued (structured-note
issuance is the filer's own financing, R-B2 issuer-side),
equity-linked compensation and benefit prose, and
embedded product features; the EXITED firings are ASR
books settled in-year (18230_2013 and 18230_2014,
Caterpillar — ASRs entered and settled within the year,
none at the anchor). FP specimens: 7286_2008 (Arizona
Public Service — issuer surfaces only), 18926_2014
(CenturyLink — repurchase programmes), 20520_2023
(Frontier — no contract of the class named anywhere),
22767_2010 (Texas New Mexico Power — equity-linked
units' forward purchase contracts settled in 2008). FP
keys 212, the shard's most. Recall .1590.
**Verdict: REDO** — the phrase cannot separate held
from issued at phrase level: the same words name the
bank's product and the holder's position. The redo's
direction: bind the form to a held-position surface
(fair-value carrying context over another issuer's
shares) as a new leaf, or retire the form; as fired it
refuses more users than it locks.

### eq_fwd_v24 — `"equity forward"`

2,277 rows = counted exact; 34 on-frame accessions.
Composition: ACTIVE_YE 12 / INACTIVE 21 / EXITED_YE 1 —
P(ACTIVE) **.353**, majority-wrong; era .714 / .364 /
.188, collapsing in both bandings. The phrase's
population is the filer's own-share forwards: ATM
forward sale agreements outstanding at the anchor and
equity-classified as issuer transactions (49648_2024,
IDACORP — 801,914 shares under forward sale agreements
at Dec 31 2024; 72741_2021, Eversource — the 2019
forward sale agreement over its own shares), forward
purchase arrangements priced issuer-side (23426_2000
and 72741_2000, Northeast Utilities — the parent's
own-share forward purchase arrangement, temporary
equity), and anti-hedging policy prose (7323_2018,
Entergy — the sole hit is the policy prohibiting
insiders from hedging their own stock). FP keys 25.
Recall .0132.
**Verdict: REDO** — the premise fails: at the register,
an own-share forward is an issuer instrument whether or
not it stands at the anchor, and the phrase's remaining
population is policy prose. No condition on the phrase
reaches the held-forward population the seat wants;
that population is carried by the ASR/forward forms in
the stack, not by this leaf.

## Coverage account

Cells: 800 counted walk cells over the sixteen leaves
(50 per leaf), 790 of them positive and every positive
cell harvested exact, cell-for-cell (banked 141,265 =
counted 141,265, zero error cells); the 10 zero-total
walk cells (all eq_trs_v22) and the 400 EX-13-grid cells
carry counts 0 and stand unwalked under the zero-cell
rule. 22 pagination duplicates removed at the join,
leaving 141,243 distinct (leaf, accession:document)
pairs. Shard verdicts: keep 6 / augment 4 / redo 6.
