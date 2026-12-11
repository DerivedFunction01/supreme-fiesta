# S0/S1 re-audit — shard pricing: S0_ELIM fx (5 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: the banked fire set at
pricing/s01-reaudit-fires-20261204/s0elim-fx/ — hits.jsonl
2,501,760 B, sha256 5acc2e44…, 7,620 lines = hits_stored
exact (verified first-hand at this seat); counts.json sha256
02af9764… (counts run
derivative-efts-counts-s01-s0elim-fx-20261204T214612Z; hits
run derivative-efts-hits-s01-s0elim-fx-20261204T220240Z);
the shard's account.json verdict is EXACT on all five leaves,
no error cells. Instrument: the five S0_ELIM fx leaves of
the re-audit population (4131ec9f), priced in their cascade
role — the s0 elimination seat: a firing asserts the filer
does not use fx derivatives, and eliminates the key before
the lock seats. Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows) alongside
— of 8,990 fx keys present in both, 8,520 agree and 470
differ: knowns is the live register view and carries
supersessions landed after the 16:33 stamp; the stamped
key-cells file is the pricing basis. Join accession-exact
with dash normalization on both sides; dedupe on (leaf,
accession:document) — 7,620 rows, 7,620 distinct pairs (0
pagination duplicates). Eight accessions in the fx frame
are registered under two keys with divergent fx states (one
is the blank accession carried by pre-accession-era rows);
none is fired by this shard's leaves, so no fired accession
was dropped. Era bands are accession-year bands: E1
2001–2008, E2 2009–2016, E3 2017–2025. Frame fx population:
7,570 keys — INACTIVE 5,836 / ACTIVE_YE 1,597 / EXITED_YE
137.

## Findings

- **The shard union is majority-correct and not inverted.**
  The five leaves together fire on 98 decided keys: 82
  non-ACTIVE (80 INACTIVE + 2 EXITED) against 16 ACTIVE —
  P(non-ACTIVE) .837, and the union fires on only 1.0% of
  ALL gold fx ACTIVE keys (against the eq shard's 17.3%).
  The shard's defect is reach, not direction: the union
  reaches only 82 of 5,973 non-ACTIVE keys (1.4%).
- **`fx_nh_neg_pack0` — KEEP.** The shard's carrier:
  elimination precision 1.000 on the largest frame (n=42),
  era-flat, zero leak. A filer-stated absence of foreign
  operations is a class-wide fact, not an
  instrument-scoped negation — the form the failing leaves
  lack.
- **`fx_no_hedge_tx_v25` — AUGMENT.** Pooled precision
  .727 sits in the keep band, but the entire leak (6 keys)
  is one named class — non-designated forward books — and
  it concentrates in E3 (.615). The added condition is
  stated on the leaf's face.
- **`fx_no_open_fwd_v25` — REDO.** Leak .385, precision
  .615 era-flat: a forward-specific negation against a
  class-wide fx state — the fx_ref_nothold cause, priced
  REDO in the refuse shard in the same form.
- **`fx_dodd_exempt_v25` and `fx_no_eng_curr_v25` —
  KEEP, thin.** Both price 1.000 with no contrary specimen,
  on n=4 each; the thin bases are stated plainly on their
  faces and the verdicts are leg prices.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  fx_dodd_exempt_v25 86 vs 43 (2.0×), fx_nh_neg_pack0
  3,011 vs 408 (7.4×), fx_no_eng_curr_v25 469 vs 62
  (7.6×), fx_no_hedge_tx_v25 2,971 vs 642 (4.6×),
  fx_no_open_fwd_v25 1,083 vs 144 (7.5×) — shard mass
  7,620 counted vs 1,299 estimated. As in the sibling
  shards, the register's expectation figures for this
  shard do not stand.
- **FN is fragmentation, not absence.** Each leaf's
  coverage of the gold non-ACTIVE population is small
  (INACTIVE coverage .07%–.72%) — elimination legs are
  precision instruments and are priced as such. Each leaf
  misses 40–78 non-ACTIVE keys a sibling leaf fires on.
  Under §7 these are leg prices, not derivations: the legs
  combine with the seats they eliminate against, and the
  combination — not any leg singly — is where the
  elimination's FN is answered.

## Per-leaf prices

### fx_dodd_exempt_v25 — `"foreign exchange swaps and foreign exchange forwards" AND "definition of swap"` (role: refusal)

86 rows = counted exact (22 positive cells); 4 on-frame
(thin — stated plainly; the verdict is a leg price).
Composition of on-frame firings (fx): ACTIVE_YE 0 /
EXITED_YE 0 / INACTIVE 4 — P(non-ACTIVE) **1.000**, leak
**.000**. Era: E3 1.000 (n=4); no E1/E2 firings on-frame.
The leaf's mass sits off-frame by construction: the query
is a Dodd-Frank definitional co-occurrence, and its 86
counted rows land in swap-definition prose (fund-complex
and registrant filings reciting the statutory definition)
that the gold frame's decided population barely intersects.
No FP specimens exist. FN: 5,832 of 5,836 gold INACTIVE
keys unfired; sibling-fired misses 78 (specimens:
20629_2016, 38725_2021, 55772_2018, 75208_2014,
98677_2012, 230557_2008, 230557_2011, 230557_2015).
**Verdict: KEEP** — no contrary specimen on the walked
frame; the thin base (n=4) is carried on the face, and the
seat is in any case carried jointly with fx_nh_neg_pack0.

### fx_nh_neg_pack0 — `"no foreign operations" OR "minimal foreign currency"` (role: negative)

3,011 rows = counted exact (50 positive cells); 2,970
distinct accessions, 42 on-frame. Composition (fx):
ACTIVE_YE 0 / EXITED_YE 0 / INACTIVE 42 — P(non-ACTIVE)
**1.000**, leak **.000**, the shard's best precision on
its largest frame. Era: E1 1.000 (n=6) / E2 1.000 (n=18) /
E3 1.000 (n=18) — flat, no decay, no inversion. Coverage:
0.72% of all gold INACTIVE keys against 0.00% of ACTIVE
and EXITED — it fires on no user at all. No FP specimens
exist. The form is the reason: "no foreign operations" is
a statement about the filer's whole business, class-wide
in scope, where the failing leaves negate one instrument
or one designation state. FN: 5,794 of 5,836 INACTIVE keys
unfired; sibling-fired misses 40, the shard's fewest
(specimens: 20629_2016, 75208_2014, 98677_2012,
730349_2008, 803097_2008, 827054_2012, 827054_2017,
849146_2009) — this leaf carries the shard's elimination
catch.
**Verdict: KEEP** — the shard's carrier leg: perfect
precision, era-flat, zero leak on the largest frame.

### fx_no_eng_curr_v25 — `"have not engaged in currency hedging" OR "have not engaged in any currency hedging"` (role: refusal)

469 rows = counted exact (50 positive cells); 4 on-frame
(thin — stated plainly; the verdict is a leg price).
Composition (fx): ACTIVE_YE 0 / EXITED_YE 0 / INACTIVE 4 —
P(non-ACTIVE) **1.000**, leak **.000**. Era: E2 1.000
(n=3) / E3 1.000 (n=1); no E1 firings on-frame. The
first-person non-engagement statement is class-wide in
scope — it negates the activity, not an instrument or a
designation state — and no gold fx ACTIVE key fires on it.
No FP specimens exist. FN: 5,832 of 5,836 gold INACTIVE
keys unfired; sibling-fired misses 78 (specimens:
20629_2016, 38725_2021, 55772_2018, 75208_2014,
98677_2012, 230557_2008, 230557_2011, 230557_2015).
**Verdict: KEEP** — no contrary specimen on the walked
frame; the thin base (n=4) is carried on the face.

### fx_no_hedge_tx_v25 — `"do not enter into foreign currency hedging" OR "do not use derivative instruments to hedge"` (role: refusal)

2,971 rows = counted exact (50 positive cells); 2,966
distinct accessions, 22 on-frame. Composition (fx):
ACTIVE_YE 6 / EXITED_YE 0 / INACTIVE 16 — P(non-ACTIVE)
**.727**, leak **.273**. Era: E1 .667 (n=3) / E2 1.000
(n=6) / E3 .615 (n=13) — the leak is late-era. Coverage:
0.38% of all gold ACTIVE keys against 0.27% of INACTIVE.
FP specimens (all six): 1180262_2004, 1526113_2021,
1666138_2017, 1666138_2018, 1666138_2019, 1666138_2021.
The register names the leak class entire: non-designated
forward books. The leaf's second disjunct — "do not use
derivative instruments to hedge" — is designation-scoped
prose: it states that the filer does not designate, and
filers holding undesignated forwards state it verbatim
beside the book — 1526113_2021 (86 non-designated forwards
outstanding at the anchor, $110.7M combined notional) and
1666138 in four read years (undesignated forward currency
contracts standing at each anchor, GBP 37.4M–52.6M
notional). 1180262_2004 carries designated cash-flow-hedge
options and freestanding forwards at its anchor — the
first disjunct's prose is policy-scoped there. No FP key
is grounded by a CCIRS (R-B1 does not arise on any
specimen — 1526113_2021's Note 8 states the final cross
currency swaps were removed by the natural hedge, and the
forwards price the class) and none rests on translation
residue (R-D2 does not arise — every specimen carries an
anchor-dated forward book). FN: 5,820 of 5,836 INACTIVE
keys unfired; sibling-fired misses 66 (specimens:
20629_2016, 38725_2021, 55772_2018, 75208_2014,
98677_2012, 230557_2008, 230557_2011, 230557_2015).
**Verdict: AUGMENT** — pooled precision .727 is in the
keep band and the leak is a single named class with a
stated cure. Added condition, in EFTS form: the leaf AND
NOT ((undesignated OR "not designated") NEAR(10)
forward). The augmented form is fire-verified before it
takes the seat; the unaugmented leaf does not carry the
seat alone in E3.

### fx_no_open_fwd_v25 — `"no open foreign currency forward" OR "no outstanding foreign exchange forward" OR "no foreign currency forward contracts outstanding" OR "did not have any foreign currency forward"` (role: refusal)

1,083 rows = counted exact (50 positive cells); 1,072
distinct accessions, 26 on-frame. Composition (fx):
ACTIVE_YE 10 / EXITED_YE 2 / INACTIVE 14 — P(non-ACTIVE)
**.615**, leak **.385**, below the keep band. Era: E1
.500 (n=2) / E2 .643 (n=14) / E3 .600 (n=10) — flat, so
no era cure exists. Coverage: 0.63% of all gold ACTIVE
keys against 0.24% of INACTIVE and 1.46% of EXITED — it
fires on users at 2.6× the rate on non-users. FP
specimens: 203527_2013, 203527_2015, 203527_2017,
898174_2006, 917520_2011, 917520_2012, 1037868_2022,
1078271_2022, 1078271_2023, 1477294_2011 — 10 FP keys in
all. The cause is the form itself, and it is the
fx_ref_nothold cause priced REDO in the refuse shard: a
forward-specific negation against a class-wide fx state.
The specimens are serial forward users whose derivative
notes table outstanding forwards at the anchor (203527's
Note 8 outstanding-forward tables in three read years;
917520_2011/2012's non-designated forwards; 1078271's
Item 7A forward-contracts section; 1477294_2011's three
forwards entered Dec 28, 2011 standing at the anchor) —
in each, the leaf's negation is comparative-date-bound
(none at the prior anchor) or scoped to one contract
form, while the class state is book-wide. No specimen is
a CCIRS grounding (R-B1 does not arise — 1477294_2011's
forwards are plain currency forwards exchanging no
interest streams) and none is translation residue (R-D2
does not arise). The 2 EXITED firings do not rescue it as
an exit detector either: P(EXITED_YE) .077. FN: 5,822 of
5,836 INACTIVE keys unfired; sibling-fired misses 66
(specimens: 38725_2021, 55772_2018, 230557_2008,
230557_2011, 230557_2015, 707604_2009, 730349_2008,
803097_2008).
**Verdict: REDO** — a forward-scoped negation cannot
carry a class-wide elimination seat. The redo's
direction: re-express the seat on the class-wide
non-engagement form (the fx_no_eng_curr_v25 /
fx_no_hedge_tx_v25 first-disjunct basis); that is a new
leaf, fire-verified before it takes the seat.

## Coverage account

Cells: 250 counted cells over the five leaves; 222 of 222
positive cells harvested exact, cell-for-cell (per leaf:
fx_dodd_exempt_v25 22, fx_nh_neg_pack0 50,
fx_no_eng_curr_v25 50, fx_no_hedge_tx_v25 50,
fx_no_open_fwd_v25 50); the 28 zero cells (all
fx_dodd_exempt_v25) carry counts 0 and stand unwalked
under the zero-cell rule. Banked 7,620 = counted 7,620
exact, no remainder. Shard verdicts: keep 3 / redo 1 /
augment 1.
