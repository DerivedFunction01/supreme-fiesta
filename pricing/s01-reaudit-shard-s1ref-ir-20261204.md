# S0/S1 re-audit — shard pricing: S1_REFUSE ir (7 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s1ref-ir-20261204T221009Z, banked at
the venue results dir — hits.jsonl 19,543,057 B, sha256
2f1bab27…, 59,424 lines = hits_stored exact (verified
first-hand at this seat); counts.json sha256 e544f31d…, the
shard's counts of record — byte-identical to the standalone
counts run derivative-efts-counts-s01-s1ref-ir-20261204T214718Z's
counts.json (sha256 verified both). Instrument: the seven
S1_REFUSE ir leaves of the re-audit population (4131ec9f),
priced in their cascade role — the s1 refuse seat: a firing
asserts ir non-use (negative leaves) or excluded context
(exclusion leaves) and refuses the lock. Bar: current gold —
lane 13's key-cells scratch/lane13-gold-cells-20261204-1633.csv,
sha256 8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 cb1a68a9… (46,729 rows) alongside —
the frame agrees with knowns on all 37,850 cells (0
disagreements, 0 missing; knowns is a grown superset and
carries a superseded state alongside the gold state on 2,201
cells). Join accession-exact with dash normalization on both
sides; dedupe on (leaf, accession:document) — 59,424 rows,
59,416 distinct pairs (8 pagination duplicates removed, all
in ir_dnm_tight). Accessions registered under two keys with
divergent ir states (8) are dropped from the frame, as in
the earlier fragments. Era bands are accession-year bands,
as commissioned: E1 pre-2008, E2 2008–2015, E3 2016+ (the fx
sibling fragment used E1 2001–2008 / E2 2009–2016 / E3
2017–2025; both bandings are carried in the companion JSON
and no verdict differs between them). Frame ir population:
7,570 keys — INACTIVE 5,455 / ACTIVE_YE 1,932 / EXITED_YE 183.

## Findings

- **The shard union is majority-wrong as a refusal
  instrument — more so than its fx sibling.** The seven
  leaves together fire on 726 decided keys: 487 ir ACTIVE_YE
  against 239 non-ACTIVE (204 INACTIVE + 35 EXITED). The
  union fires on 25.2% of ALL gold ir ACTIVE keys against
  3.7% of INACTIVE keys. A refuse seat whose combined
  firings land on users two-to-one over non-users is
  inverted; the inversion is carried by six of the seven
  leaves (below), not by one bad form.
- **`ir_ref_pack0` — KEEP.** The shard's only serviceable
  leg: P(non-ACTIVE | firing) .923 on the walked frame, and
  the only leaf that fires on non-users at a higher rate
  than on users.
- **The exclusion family fails on its premise, not its
  phrasing.** Five of the seven leaves carry the exclusion
  role — they fire on context the cascade treats as not the
  filer's own use (a matched back-to-back book, a customer
  swap programme, ISDA/credit-agreement definitions, the
  fixed-to-fixed CCIRS description). At the register that
  premise is false in each form: the matched book and the
  customer book are the filer's own positions and ground ir
  ACTIVE_YE; a definition's presence asserts nothing about
  use; and the fixed-to-fixed CCIRS itself grounds ir under
  R-B1 where framed in interest-rate terms. The legs refuse
  the filer's own book wearing an exclusion's name.
- **`ir_dnm_tight` — REDO.** Leak .681 on the shard's mass
  leaf (49,459 counted); it fires on 23.0% of ALL gold ir
  ACTIVE keys against 3.3% of INACTIVE keys — it refuses
  users at 7.0× the rate it refuses non-users. The 318-hit
  remainder cannot move the verdict (bound below).
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  ir_b2b_swap 2,716 vs 516 (5.3×), ir_cust_swap 4,699 vs 918
  (5.1×), ir_dnm_tight 49,459 vs 8,090 (6.1×),
  ir_ref_covdef 321 vs 37 (8.7×), ir_ref_f2f_ccirs 609 vs
  167 (3.6×), ir_ref_optno 599 vs 96 (6.2×), ir_ref_pack0
  1,339 vs 86 (15.6×) — shard mass 59,742 counted vs 9,910
  estimated. The delta priced these leaves on its own
  corpus; the register's expectation figures for this shard
  do not stand.
- **FN is fragmentation, not absence.** Each leaf's
  coverage of the gold non-use population is small
  (INACTIVE coverage .02%–3.3%) — refuse legs are precision
  instruments and are priced as such. But the forms barely
  overlap in what they catch: each small leg misses
  227–238 non-ACTIVE keys that a sibling leaf fires on
  (ir_dnm_tight: 31). The refusal function for ir is
  fragmented across phrasings; no single leg carries it,
  and the union still reaches only 239 of 5,638 non-ACTIVE
  keys (4.2%). Under §7 these are leg prices, not
  derivations: the legs combine with the s1 lock seats they
  refuse against, and the combination — not any leg singly —
  is where the refusal's FN is answered.

## Per-leaf prices

### ir_ref_pack0 — `"not a party to any interest rate" OR "not currently anticipate entering into" OR "or entering into interest rate"`

1,339 rows = counted exact (1,339/1,339 cells harvested
entire); 1,333 distinct accessions, 13 on-frame.
Composition of on-frame firings (ir): INACTIVE 12 /
ACTIVE_YE 1 / EXITED_YE 0 — P(non-ACTIVE) **.923**, leak
.077, on n=13 (thin — stated plainly; the verdict is a leg
price). Era: E1 5/5 non-ACTIVE; E2 P(non-ACTIVE) .857
(n=7); E3 1/1. Coverage: 12 of 5,455 gold INACTIVE keys
fired (.22%) against 1 of 1,932 ACTIVE (.05%) — the
shard's only leg whose firing rate runs the refusal's way.
FP specimen (fired, gold ir ACTIVE_YE): 1574085_2014
(Ashford Hospitality Prime) — the "not a party to any
interest rate" sentence is swap-scoped and coexists with
purchased interest rate caps of $297.5M aggregate notional
held at the anchor; the negation names swaps, the class
state covers caps. That is the instrument-narrow negation
form — the fx sibling's fx_ref_nothold cause, stated as
comparison — here a single specimen on n=13, not a
population. FN: 5,443 of 5,455 gold INACTIVE keys unfired;
sibling-fired misses 227 (specimens: 3146_2015, 4962_2013,
6951_2024, 8192_2008, 16040_2013, 20947_2002, 23194_2003,
23194_2004).
**Verdict: KEEP** — the shard's only express class-scoped
non-use form, best refuse precision, its one FP named with
its cause. The swap-scoped leak is carried on the face for
the combination pricing; on n=13 it does not carry an
augment condition.

### ir_dnm_tight — `not NEAR(2) hedge NEAR(6) rate`

49,141 rows banked of 49,459 counted (the remainder
below); 49,133 distinct pairs; 47,414 distinct accessions,
645 on-frame (652 keys). Composition (ir): ACTIVE_YE 439 /
INACTIVE 176 / EXITED_YE 30 — P(non-ACTIVE) **.319**, leak
**.681**. Era: P(non-ACTIVE) E1 .189 / E2 .339 / E3 .379 —
inverted in every era (the fx sibling's bands read
.175 / .363 / .388, the same). Coverage: 444 of 1,932 gold
ACTIVE keys fired (23.0%) against 178 of 5,455 INACTIVE
(3.3%) and 30 of 183 EXITED (16.4%). The firing population
is hedge-designation prose — "not designated as hedges"
over interest rate contracts inside users' derivative
notes; the leading token is the negation word, and it binds
to designation, not to non-use (the fx sibling leaf
fx_dnm_tight's cause, in the same construction, stated as
comparison). FP specimens: 4904_2017 (American Electric
Power), 4962_2003 and 4962_2012 (American Express),
13239_2000 (Borden), 18230_2013 (Caterpillar), 18349_2005
and 18349_2014 (Synovus), 19617_2002 (JPMorgan Chase) —
444 FP keys in all. FN: 5,277 of 5,455 INACTIVE keys
unfired; sibling-fired misses only 31 — this leaf's catch
barely overlaps its siblings'; its mass is its own
population, and that population is majority-user.
**Verdict: REDO** — the form reads designation prose, not
non-use statements. The redo's direction: the negation
must bind to a non-use verb phrase, or the designation
construction must be excluded by construction; either is
a new leaf, fire-verified before it takes the seat.

**The 318 bound.** The single partially harvested cell
(ir_dnm_tight | 10-Q | 2017: counts 1,318, 1,000 rows
banked and included above, shortfall 318, HTTP 500) bounds
P(non-ACTIVE) to [.214, .544] over all compositions of the
missing hits — all-ACTIVE at one end, all-INACTIVE at the
other. The verdict does not move inside the bound: under
the composition most favourable to the leaf (all 318 on
INACTIVE keys), its ACTIVE coverage stays .230 against an
INACTIVE coverage of at most .091 — it still fires on
users at a higher rate than on non-users. Under the
adverse composition ACTIVE coverage rises further. The
anti-correlation the redo rests on holds under every
composition of the remainder; no re-walk is commissioned
from this pricing. **The verdict is bound-proof.**

### ir_b2b_swap — `"back-to-back" AND "interest rate swap"` (exclusion)

2,716 rows = counted exact; 2,563 distinct accessions, 36
on-frame. Composition (ir): ACTIVE_YE 28 / INACTIVE 5 /
EXITED_YE 3 — P(non-ACTIVE) **.222**, leak **.778**.
Era-flat: P(non-ACTIVE) E1 .333 / E2 .200 / E3 .200 — no
era cure exists. Coverage: 28 of 1,932 gold ACTIVE keys
fired (1.45%) against 5 of 5,455 INACTIVE (.09%) — it
refuses users at 16× the rate it refuses non-users. The
FP population has two named forms: matched-book banks,
whose back-to-back customer book is itself the filer's own
ir use at the register (740971_2024, Old Point Financial —
matched customer loan swaps carried at fair value at the
anchor), and operating filers whose outright own book
coexists with the phrase in the same notes (72162_2016, NL
Industries — its own swap carried in AOCI; 717605_2017,
Hexcel — own swaps outstanding at the anchor, $50M USD and
€56.4M EUR notionals). FP specimens: 72162_2016,
717605_2017, 740971_2024, 750686_2021 (Camden National),
814585_2003 (MBIA), 846901_2013 (Lakeland Bancorp),
867773_2021 (SunPower), 874238_2003 (Sterling
Construction) — 28 FP keys in all. FN: 5,450 of 5,455
INACTIVE keys unfired; sibling-fired misses 231.
**Verdict: REDO** — the exclusion's premise is false at
the register in both its forms: a matched book is the
filer's own use, and the phrase's presence does not bound
the filer's book to the matched programme. The redo's
direction: the leg can refuse only where the matched book
is the filer's whole ir content — a condition on the rest
of the document, not on the phrase; as a leaf it cannot
carry the seat.

### ir_cust_swap — `customer NEAR(6) swap` (exclusion)

4,699 rows = counted exact; 4,587 distinct accessions, 56
on-frame (60 keys). Composition (ir): ACTIVE_YE 48 /
INACTIVE 7 / EXITED_YE 1 — P(non-ACTIVE) **.143**, leak
**.857**, the shard's worst. Era: P(non-ACTIVE) E1 .000
(n=3) / E2 .267 / E3 .105 — majority-user in every era.
Coverage: 50 of 1,932 gold ACTIVE keys fired (2.59%)
against 9 of 5,455 INACTIVE (.16%) — 16× the rate on
users. The firing population is bank customer-swap
programmes, and at the register those swaps are the
filer's own positions: 18349_2014 (Synovus — customer
swaps with offsetting dealer swaps, $1.09B notional,
outstanding at the anchor and grounding its ACTIVE state;
18349_2005 the same bank with its own fair-value-hedge
book besides), 25598_2000 (American General Finance — own
outright pay-fixed book, $2.45B notional), 37808_2015 /
2019 / 2021 (FNB), 46195_2018 (Bank of Hawaii),
72741_2000 (Northeast Utilities) — 50 FP keys in all. FN:
5,446 of 5,455 INACTIVE keys unfired; sibling-fired misses
229.
**Verdict: REDO** — a customer swap is the filer's
position, not a third party's; the exclusion refuses the
bank's own book. No width adjustment cures a premise
error: the redo retires the leg as a refusal, or
re-expresses it as what it prices — a bank-book indicator
for the lock side, not the refuse seat.

### ir_ref_covdef — `"shall mean any agreement" AND "interest rate swap"` (exclusion)

321 rows = counted exact; 292 distinct accessions, 5
on-frame. Composition (ir): ACTIVE_YE 3 / INACTIVE 2 —
P(non-ACTIVE) **.400**, leak **.600**, on n=5 (thin —
stated plainly). FP specimens: 921738_2003 (Penn National
Gaming), 1013871_2024 (NRG Energy), 1391390_2010 (Boise)
— ISDA and credit-agreement definitional prose inside the
documents of filers carrying their own ir books; the
definition's presence asserts nothing about the filer's
use in either direction. FN: 5,453 of 5,455 INACTIVE keys
unfired; sibling-fired misses 237.
**Verdict: REDO** — as carried, the leg's firings are
majority-user on the walked frame, and the form has no
non-use content to price: definitional presence is not a
refusal. The redo's direction: retire the leg, or bind it
to a governing-agreement-only document role before it
takes any seat.

### ir_ref_f2f_ccirs — `"fixed-to-fixed cross-currency" AND "swap"` (exclusion)

609 rows = counted exact; 555 distinct accessions, 2
on-frame. Composition (ir): ACTIVE_YE 1 / INACTIVE 1 —
P(non-ACTIVE) **.500** on n=2 (no price stands on n=2 —
stated plainly). The one FP is doctrinal: 1877322_2022
(ESAB) — the two fixed-to-fixed cross-currency swaps
outstanding at its anchor themselves ground ir under R-B1
(framed in interest-rate terms), with two outright rate
swaps designated as cash flow hedges besides. The
exclusion assumed the phrase marks prose about an
instrument; at the register the instrument is a position.
FN: 5,454 of 5,455 INACTIVE keys unfired; sibling-fired
misses 238.
**Verdict: REDO** — the form cannot refuse the instrument
that grounds the class: where the phrase fires on a held
fixed-to-fixed CCIRS, the register's own doctrine puts the
key on the lock side. The redo's direction: retire the
leg from the refuse seat; the form prices, if anywhere, as
an ir indicator under R-B1's terms.

### ir_ref_optno — `"option, but not the obligation" AND "interest rate swap"` (exclusion)

599 rows = counted exact; 583 distinct accessions, 5
on-frame. Composition (ir): ACTIVE_YE 3 / INACTIVE 1 /
EXITED_YE 1 — P(non-ACTIVE) **.400**, leak **.600**, on
n=5 (thin — stated plainly). FP specimens: 1057706_2020
(First Bancorp Puerto Rico), 1253986_2006 (Arbor Realty
Trust), 1381272_2008 (Sensata Technologies) — the
definitional option formula rides in the ISDA and
agreement prose of filers with their own books, as with
ir_ref_covdef. FN: 5,454 of 5,455 INACTIVE keys unfired;
sibling-fired misses 237.
**Verdict: REDO** — definitional presence carries no
non-use assertion and the walked firings are majority-user;
the leg cannot hold the refuse seat in this form. The
redo's direction follows ir_ref_covdef's: retire, or bind
to a governing-agreement-only document role.

## Coverage account

Cells: 525 counted cells over the seven leaves; 328 of
329 positive walk cells harvested exact, cell-for-cell
(ir_dnm_tight 49,141/49,459 with the one named remainder;
every other leaf exact entire); the 21 zero-total walk
cells and the 175 EX-13-grid cells carry counts 0 and
stand unwalked under the zero-cell rule. Banked 59,424 =
59,742 − 318 exact. Shard verdicts: keep 1 / redo 6 /
augment 0.
