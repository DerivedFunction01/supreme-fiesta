# S0/S1 re-audit — shard pricing: S1_LOCK gen (4 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of runs
derivative-efts-hits-s01-s1lock-gen-rd3-20261205T002948Z with
the rd5 zero-work cure confirmation, banked at
pricing/s01-reaudit-fires-20261204/s1lock-gen/ — hits.jsonl
55,032,761 B, sha256 49bdadee…, 164,718 lines = hits_stored
exact (verified first-hand at this seat); counts.json sha256
f19e4f86…, the shard's counts of record. This delivery
supersedes the killed original fire and the rd2 partial
collection of this shard entire; only this banked set is
priced. Instrument: the four S1_LOCK gen leaves of the
re-audit population (4131ec9f), priced in their cascade
role — the s1 lock seat: a firing asserts derivative usage.
The gen leaves are class-generic, so each leaf is priced
against the union state (the key ACTIVE_YE in at least one
of the five classes — what the gen seat asserts) and per
class (five rows per leaf) for the combination pricing.
Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — the frame agrees with knowns on all 37,850
cells (0 disagreements, 0 missing; knowns is a grown
superset). Join accession-exact with dash normalization on
both sides; dedupe on (leaf, accession:document) — 164,518
priced rows, 160,136 distinct pairs (4,382 pagination
duplicates removed, 4,378 of them in gen_hedge_acct_v22).
Accessions registered under two keys with divergent states
are dropped per measure (union 9; per class ir 8 / fx 8 /
cp 5 / eq 3 / cr 1), as in the sibling fragments. Era bands
are accession-year bands, as commissioned: E1 pre-2008,
E2 2008–2015, E3 2016+. Frame populations: per class —
ir INACTIVE 5,455 / ACTIVE_YE 1,932 / EXITED_YE 183;
fx 5,836 / 1,597 / 137; cp 6,514 / 994 / 62; cr 7,193 /
358 / 19; eq 6,517 / 912 / 141. Union — ACTIVE in any
class 3,478 keys / EXITED-only 279 / INACTIVE in all five
classes 3,813.

**Assembly caveat (runner seat's closed reconciliation,
carried on the face).** (1) Identity-face remainder: the
priced face holds 160,136 distinct (leaf,
accession:document) pairs against counts 160,222 — 86
documents stand unheld on the priced face
(gen_hedge_acct_v22 82 over 26 cells, gen_netting_v22 4
over 4 cells; gen_deriv_not_v22 and gen_isda_v22 are
cell-exact). Across all banked faces the unheld remainder
is 46 documents over 23 cells (gen_hedge_acct_v22 42 over
19 cells, gen_netting_v22 4) — pagination-overlap
displacement, the instrument's standing property, present
in both deliveries. It moves no price at this shard's
scale: the remainder sits only in the two mass leaves'
cells (on-frame n=1,390 and n=302, where the shard's
document-to-key rate is ~0.9%), and the thin leaves —
gen_deriv_not_v22 (n=11) and gen_isda_v22 (n=30), the
only leaves whose prices 46 documents could in principle
move — are cell-exact and carry no remainder. (2) The one
cell where the duplicate face differs on identity,
gen_hedge_acct_v22 | 10-K | 2017, is priced on rd7's clean
walk (derivative-efts-hits-s01-s1lock-gen-rd7-20261205T015924Z):
rd7 holds 1,601 distinct documents on the cell against the
rd3 faces' 1,600, a strict superset — the one rd7-only
document (accession 0001533932-17-000015) is not a
gold-frame accession, so no price moves; the substitution
is in the assembly and stated here. (3) The three
gen_hedge_acct_v22 error entries on earlier faces (10-K
2009 / 2013 / 2017) are stale, mechanism-confirmed: the
harvester never clears a hit_errors entry after a
successful re-walk (write-only register), the entries rode
in from the rd2 seed, and rd7's clean walks of the same
three cells (raw = distinct = counts, hit_errors {}) settle
it directly. All three cells stand harvested in the priced
set.

## Findings

- **All four leaves keep.** The gen lock seat prices as
  asserted: every leaf's firings land on any-class users at
  .830–1.000, era-stable in every band. The shard union
  fires on 1,479 decided keys — 1,236 ACTIVE in some class
  against 200 INACTIVE in all five (43 EXITED-only) —
  P(any-ACTIVE) .836, recall .355 against the 3,478-key
  any-ACTIVE population. This is the first s1 shard priced
  in this re-audit whose union runs the seat's way on every
  leaf; the refuse shards' inversion does not repeat here.
- **`gen_hedge_acct_v22` is the shard's mass and its
  recall.** It alone fires on 1,390 keys (P(any-ACTIVE)
  .830, recall .332 — 93% of the union's recall) and misses
  only 83 any-ACTIVE keys that a sibling leaf fires on. Its
  per-class prices are low (ir .572 / fx .429 / cp .253 /
  eq .177 / cr .147): the phrase marks a derivative book
  somewhere in the filing, not the class of it. As a gen
  leaf that is the assertion it carries, and it prices on
  it; as a class signal it is a context leg, and the
  per-class rows are carried on the face for the
  combination pricing.
- **The three small legs are precision instruments.**
  gen_deriv_not_v22 fires on 11 keys, all any-ACTIVE
  (P 1.000, zero FP keys); gen_isda_v22 on 30 keys at
  P(any-ACTIVE) .967 (one FP); gen_netting_v22 on 302 keys
  at .960 with recall .083. Their FN is the mirror of the
  mass leg's: each misses 946–1,225 sibling-fired
  any-ACTIVE keys — they catch specimens, not populations.
  Under §7 these are leg prices, not derivations; the legs
  combine at the lock seat, and the combination — not any
  leg singly — is where the seat's FN is answered (the
  union still leaves 2,242 of 3,478 any-ACTIVE keys
  unfired).
- **The FP populations are policy prose, named per leaf.**
  The mass leg's 195 all-INACTIVE firings are filings whose
  only "hedge accounting" content is the ASC 815 policy
  note — the policy recital (including express
  non-application) carried by non-users. gen_netting_v22's
  11 FPs are offsetting/netting policy prose of the same
  form. Neither population carries an era cure: the mass
  leg's P(any-ACTIVE) is .839 / .806 / .848 across
  E1 / E2 / E3, gen_netting_v22's .972 / .982 / .942.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  gen_deriv_not_v22 647 vs 121 (5.3×), gen_hedge_acct_v22
  128,310 vs 10,000 (12.8×), gen_isda_v22 2,953 vs 539
  (5.5×), gen_netting_v22 28,312 vs 4,977 (5.7×) — shard
  mass 160,222 counted vs 15,637 estimated. The delta
  priced these leaves on its own corpus; the register's
  expectation figures for this shard do not stand.

## Per-leaf prices

### gen_deriv_not_v22 — `"derivative notional amounts"`

647 rows = counted exact (647/647 cells harvested entire);
647 distinct pairs, 647 distinct accessions, 11 on-frame,
all 11 fired keys. Composition (union): ACTIVE_ANY 11 /
EXITED_ONLY 0 / INACTIVE_ALL 0 — P(any-ACTIVE) **1.000**,
recall .0032. Era: 1.000 in every band (E1 n=4 / E2 n=2 /
E3 n=5). Per class: ir P .909 (10/1), fx .818 (9/2),
cr .636 (7/4), eq .545 (6/5), cp .455 (5/6) — the phrase
sits in the notional-amounts disclosure of filers whose
books are rate- and currency-led. FP specimens: none — the
leaf fires on no all-INACTIVE key. FN: 3,467 of 3,478
any-ACTIVE keys unfired; sibling-fired misses 1,225.
**Verdict: KEEP** — a perfect precision leg on the walked
frame; n=11 is thin and stated plainly — the verdict is a
leg price under §7, not a derivation.

### gen_hedge_acct_v22 — `"hedge accounting"`

132,606 priced rows (delivery file with the rd7 one-cell
substitution) of 128,310 counted; 128,228 distinct pairs
(4,378 pagination duplicates removed); 1,390 fired keys on
the union measure. Composition (union): ACTIVE_ANY 1,153 /
EXITED_ONLY 42 / INACTIVE_ALL 195 — P(any-ACTIVE)
**.830**, recall **.332**. Era: P(any-ACTIVE) E1 .839
(n=305) / E2 .806 (n=546) / E3 .848 (n=539) — era-stable.
Per class (fired keys per class measure): ir P .572
(ACTIVE 795 / INACTIVE 527 / EXITED 68, n=1,390);
fx .429 (597 / 767 / 29, n=1,393); cp .253 (352 / 1,020 /
18, n=1,390); eq .177 (247 / 1,123 / 27, n=1,397);
cr .147 (205 / 1,182 / 10, n=1,397). Coverage: 5.11% of
all all-INACTIVE keys fired against 15.05% of EXITED-only
keys — the phrase also reaches past users, as a designated-
hedge vocabulary would. FP specimens (fired, gold INACTIVE
in all five classes): 1923_2002 (Abrams Industries),
4127_2017 (Skyworks Solutions), 4310_2000 (ALZA),
4962_2013 (American Express), 7323_2000 and 7323_2018
(Entergy), 8947_2014 (AZZ), 16104_2011 (Cagle's) — 195 FP
keys in all; the structural cause is the ASC 815 policy
note: the phrase is the policy recital's own vocabulary,
present in the filings of filers who carry the policy and
no position (including express non-application of hedge
accounting). FN: 2,325 of 3,478 any-ACTIVE keys unfired;
sibling-fired misses only 83 — its catch nearly covers its
siblings'; its mass is its own population, and that
population runs 5.9 users to 1 non-user.
**Verdict: KEEP** — the shard's mass leg prices at .830 on
the union assertion it carries, era-stable, and carries
the union's recall; the policy-prose FP population is
named on the face for the combination pricing. Its
per-class prices stand on the face as what they are: a
usage-context leg, not a class lock.

### gen_isda_v22 — `"ISDA Master Agreements" AND "derivative"`

2,953 rows = counted exact; 2,953 distinct pairs, 30
on-frame fired keys. Composition (union): ACTIVE_ANY 29 /
INACTIVE_ALL 1 — P(any-ACTIVE) **.967**, recall .0083.
Era: E1 1.000 (n=4) / E2 1.000 (n=8) / E3 .944 (n=18).
Per class: ir P .667 (20/10), fx .600 (18/12), cr .367
(11/17, 2 EXITED), cp .300 (9/21), eq .300 (9/21) —
definitional presence co-occurs with a book somewhere in
the filing but does not locate its class; the gen
assertion is any-class, and on that assertion the leaf
prices .967. FP specimen (the one FP key): 825313_2022
(AllianceBernstein Holding) — ISDA agreement prose in a
key the register carries inactive in all five classes.
FN: 3,449 of 3,478 any-ACTIVE keys unfired; sibling-fired
misses 1,207.
**Verdict: KEEP** — on n=30 (thin — stated plainly) the
definitional form fires on users 29 to 1; the verdict is
a leg price under §7.

### gen_netting_v22 — `derivative NEAR(8) netting`

28,312 rows = counted exact; 28,308 distinct pairs (4
pagination duplicates removed); 302 fired keys.
Composition (union): ACTIVE_ANY 290 / EXITED_ONLY 1 /
INACTIVE_ALL 11 — P(any-ACTIVE) **.960**, recall .083.
Era: E1 .972 (n=36) / E2 .982 (n=112) / E3 .942 (n=154) —
era-stable. Per class: ir P .649 (196/95, 11 EXITED),
fx .503 (152/149), cp .460 (139/161), eq .285 (86/209),
cr .262 (79/217) — the netting disclosure rides with the
rate book first, as the offsetting presentation of swap
portfolios would put it. FP specimens: 4962_2013
(American Express), 7323_2018 (Entergy), 60549_2024
(PPL), 73986_2018 and 92487_2019 (American Electric
Power), 825313_2022 (AllianceBernstein), 1230245_2004
(Piper Jaffray), 1370755_2017 (TCP Capital) — 11 FP keys
in all; the structural cause is offsetting-policy prose:
the netting recital (ASC 210-20 / FIN 39 presentation
policy) carried in the filings of filers with no
derivative position at the register in that key-year.
FN: 3,188 of 3,478 any-ACTIVE keys unfired; sibling-fired
misses 946.
**Verdict: KEEP** — a .960 precision leg with the shard's
second recall; the policy-prose FP population is named on
the face.

## Coverage account

Cells: 198 counted walk cells over the four leaves
(gen_deriv_not_v22 48, the other three 50 each), all
harvested; the 100 EX-13-grid cells carry counts 0 and
stand unwalked under the zero-cell rule. Priced assembly:
164,518 rows, 160,136 distinct (leaf, accession:document)
pairs against counts 160,222 — the 86-document
identity-face remainder is named in the assembly caveat
above and moves no price (the runner seat's all-faces
remainder is 46 documents over 23 cells). Shard verdicts:
keep 4 / redo 0 / augment 0.
