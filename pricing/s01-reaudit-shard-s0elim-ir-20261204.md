# S0/S1 re-audit — shard pricing: S0_ELIM ir (5 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s0elim-ir-20261204T220248Z, banked
at pricing/s01-reaudit-fires-20261204/s0elim-ir/ —
hits.jsonl 2,298,259 B, sha256 efa11d47…, 7,004 lines =
hits_stored exact (verified first-hand at this seat);
counts of record are the hits run's own counts.json, sha256
d88107e8…, banked in the same dir — the standalone counts
canonical carried a leaf-poisoning query_error on
ir_nh_neg_pack0, cured by the hits canonical's re-count
inside the hits fire, and was not used. Instrument: the
five S0_ELIM ir leaves of the re-audit population
(4131ec9f), priced in their cascade role — the s0
elimination seat: a firing asserts the filer does not use
interest-rate derivatives, and eliminates the key before
the lock seats. Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — all 7,570 ir keys present in both agree: no ir
supersession since the 16:33 stamp diverges on this
class; the stamped key-cells file is the pricing basis.
Join accession-exact with dash normalization on both
sides; dedupe on (leaf, accession:document) — 7,004 rows,
7,004 distinct pairs (0 pagination duplicates removed).
Eight accessions in the ir frame are registered under two
keys with divergent ir states; none is fired by this
shard's leaves, so no fired accession was dropped. Era
bands are accession-year bands: E1 pre-2008, E2
2008–2015, E3 2016+. Frame ir population: 7,570 keys —
INACTIVE 5,455 / ACTIVE_YE 1,932 / EXITED_YE 183.

## Findings

- **The shard union is the cleanest elimination
  instrument priced so far in the s0 tier.** The five
  leaves together fire on 85 decided keys: 66 non-ACTIVE
  (56 INACTIVE + 10 EXITED) against 19 ACTIVE —
  P(non-ACTIVE) .776 — and the union fires on only 1.0%
  of ALL gold ir ACTIVE keys, against the eq sibling
  union's 17.3%. Swap-negation prose, unlike the eq
  classification recital, is rarely narrated by a filer
  holding a live swap book elsewhere in the same filing.
- **`ir_nh_neg_pack0` — KEEP.** The shard's best price:
  elimination precision .800 on the largest frame (n=40),
  era-stable (.800/.875/.778). Its leak is a named class,
  not noise — hedged-book exposure prose.
- **`ir_no_rem_swp_v25` — KEEP** (.714, n=28) and
  **`ir_had_no_swp_v25` — KEEP** (.714, n=14, thin base
  stated). Both price in the keep band the eq sibling
  set (.707–.760); no_rem carries the shard's highest
  EXITED share (.214) — firing on exited books is correct
  elimination at this seat.
- **`ir_ref_notent_v24` — KEEP.** Precision 1.000, leak
  0, on n=4 — the never-entered form ("have not entered
  into interest rate") is the semantically strongest in
  the shard; the base is very thin and there is no FP
  population to bind an augment against.
- **`ir_zero_nohold` — AUGMENT.** Precision .667, leak
  .333 on n=3, and its one FP names the defect: the bare
  stem "did not hold any interest rate" truncates before
  the instrument noun. The added condition is stated in
  EFTS form in its section below.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  ir_had_no_swp_v25 922 vs 121 (7.6×), ir_nh_neg_pack0
  3,503 vs 371 (9.4×), ir_no_rem_swp_v25 1,987 vs 326
  (6.1×), ir_ref_notent_v24 319 vs 43 (7.4×),
  ir_zero_nohold 273 vs 41 (6.7×) — shard mass 7,004
  counted vs 902 estimated. As in the sibling shards, the
  register's expectation figures for this shard do not
  stand.
- **FN is fragmentation, not absence.** Each leaf's
  coverage of the gold non-ACTIVE population is small
  (INACTIVE coverage .02%–.55%) — elimination legs are
  precision instruments and are priced as such. The union
  still reaches only 66 of 5,638 non-ACTIVE keys (1.2%),
  and each leaf misses 35–64 non-ACTIVE keys a sibling
  leaf fires on. Under §7 these are leg prices, not
  derivations: the legs combine with the seats they
  eliminate against, and the combination — not any leg
  singly — is where the elimination's FN is answered.

## Per-leaf prices

### ir_had_no_swp_v25 — `"had no interest rate swap" OR "do not hold any interest rate"` (role: refusal)

922 rows = counted exact (50 positive cells); 889
distinct accessions, 14 on-frame (thin — stated plainly;
the verdict is a leg price). Composition of on-frame
firings (ir): ACTIVE_YE 4 / EXITED_YE 2 / INACTIVE 8 —
P(non-ACTIVE) **.714**, leak **.286**, P(EXITED_YE)
**.143**. Era: E1 .667 (n=3) / E2 .667 (n=6) / E3 .800
(n=5) — flat, no inversion. Coverage: 0.21% of all gold
ACTIVE keys against 0.15% of INACTIVE and 1.09% of
EXITED. FP specimens (all four): 773840_2009,
1039684_2008, 1306830_2004, 1873923_2021. The register
names the cause: the negation is passage-scoped while
the class state is book-wide — 773840_2009 carries swap
agreements of $600M at December 31, 2009 in its financial
instruments passage, 1039684_2008 carries fair value
hedges at its anchor, 1306830_2004 an interest-rate
risk-management book, 1873923_2021 a live derivatives
note; in each, the "had no interest rate swap" sentence
scopes a facility, an entity, or a period the register
does not price, beside a book it does. FN: 5,447 of 5,455
INACTIVE keys unfired; sibling-fired misses 56
(specimens: 49648_2000, 65350_2008, 76063_2015,
722723_2000, 732717_2024, 850460_2007, 882835_2014,
882835_2019).
**Verdict: KEEP** — elimination precision .714 on n=14,
in the keep band the eq sibling set; the thin base is
stated on the face and the leak class (4 keys) is carried
for the combination pricing.

### ir_nh_neg_pack0 — `"minimal interest rate risk" OR "no variable-rate debt" OR "no floating-rate debt"` (role: negative)

3,503 rows = counted exact (50 positive cells); 3,482
distinct accessions, 40 on-frame — the shard's largest
frame. Composition (ir): ACTIVE_YE 8 / EXITED_YE 1 /
INACTIVE 31 — P(non-ACTIVE) **.800**, leak **.200**, the
shard's best precision. Era: E1 .800 (n=5) / E2 .875
(n=8) / E3 .778 (n=27) — stable across eras. Coverage:
0.41% of ACTIVE keys against 0.55% of INACTIVE and 0.55%
of EXITED — the only leaf in the shard that fires on
non-users at a higher rate than on users. FP specimens
(all eight): 70858_2020, 1037038_2023, 1037038_2025,
1307748_2005, 1381197_2011, 1497275_2017, 1581164_2018,
1581164_2019. The register names the cause: the pack
prices exposure prose, not position absence — "minimal
interest rate risk" is the assertion a *hedged* book
makes about its residual risk, and the FP keys are
hedged books (1497275_2017's mortgage derivatives and
fair-value/cash-flow hedge sections, 1581164_2018/2019's
cash-flow-hedge AOCI line, 1037038_2025's cross-currency
swap contracts) or fixed-rate-funded filers whose
"no variable-rate debt" sentence coexists with a
derivative book the debt sentence does not reach. FN:
5,425 of 5,455 INACTIVE keys unfired; sibling-fired
misses 35 (specimens: 20520_2023, 37785_2017,
49648_2000, 51434_2017, 65350_2008, 76063_2015,
722723_2000, 732717_2024) — the fewest in the shard.
**Verdict: KEEP** — the shard's carrier leg: best
precision on the largest frame, era-stable; the leak
class (hedged-book exposure prose, 8 keys) is named and
carried on the face for the combination pricing.

### ir_no_rem_swp_v25 — `"no interest rate swaps outstanding" OR "no outstanding interest rate swaps" OR "no remaining interest rate swaps" OR "had no interest rate swaps"` (role: refusal)

1,987 rows = counted exact (50 positive cells); 1,945
distinct accessions, 28 on-frame. Composition (ir):
ACTIVE_YE 8 / EXITED_YE 6 / INACTIVE 14 — P(non-ACTIVE)
**.714**, leak **.286**, and P(EXITED_YE) **.214**, the
shard's highest exited share: the "no remaining /
none outstanding" phrasing is the form an exited book
narrates itself with, and at the elimination seat those
firings are correct eliminations. Era: E1 .750 (n=4) /
E2 .667 (n=9) / E3 .733 (n=15) — flat. Coverage: 0.41%
of ACTIVE keys against 0.26% of INACTIVE and 3.28% of
EXITED. FP specimens (all eight): 74303_2013,
723612_2000, 1012100_2015, 1497275_2017, 1503579_2014,
1536035_2013, 1538990_2022, 1873923_2021. The register
names the cause: tranche-scoped completion prose beside
a live book — 74303_2013's own swap table stands at
December 31, 2013 ($5.9M asset / $7.3M liability),
1503579_2014 converts $1.0B on cash flow hedging swaps,
1538990_2022 carries the $200.0M swap on its April 2022
term loans, 1536035_2013 the August 27, 2013 Swap; the
"no remaining" sentence closes one tranche or facility
while another stands. FN: 5,441 of 5,455 INACTIVE keys
unfired; sibling-fired misses 46 (specimens:
20520_2023, 37785_2017, 49648_2000, 51434_2017,
785956_2003, 785956_2020, 860097_2000, 886835_2018).
**Verdict: KEEP** — elimination precision .714 on n=28,
era-flat, with the exited-book catch (6 of 183 gold
EXITED keys) the form exists for; the leak class is
named and carried on the face.

### ir_ref_notent_v24 — `"have not entered into interest rate"` (role: refusal)

319 rows = counted exact (50 positive cells); 318
distinct accessions, 4 on-frame (very thin — stated
plainly; the verdict is a leg price). Composition (ir):
INACTIVE 4 — P(non-ACTIVE) **1.000**, leak **.000**,
no FP keys. Era: E1 1.000 (n=2) / E2 1.000 (n=2); no E3
firings on-frame. Coverage: 0.07% of INACTIVE keys; it
fires on no ACTIVE or EXITED key in the frame. The
never-entered assertion is the one form in the shard
whose prose cannot scope a tranche, a facility, or a
period: it speaks to the filer's whole history with the
instrument class, and on the walked frame it is never
narrated by a user. FN: 5,451 of 5,455 INACTIVE keys
unfired; sibling-fired misses 62 (specimens:
20520_2023, 37785_2017, 49648_2000, 51434_2017,
65350_2008, 76063_2015, 722723_2000, 732717_2024) —
the leaf contributes precision, not catch.
**Verdict: KEEP** — a perfect leg price on a very thin
base; there is no error population to redo against and
no FP specimen to bind an augment against.

### ir_zero_nohold — `"did not hold any interest rate"` (role: refusal)

273 rows = counted exact (44 positive cells); 271
distinct accessions, 3 on-frame (very thin — stated
plainly). Composition (ir): ACTIVE_YE 1 / EXITED_YE 1 /
INACTIVE 1 — P(non-ACTIVE) **.667**, leak **.333**.
Era: E1 .500 (n=2) / E3 1.000 (n=1). Coverage: 0.05% of
ACTIVE keys against 0.02% of INACTIVE and 0.55% of
EXITED. FP specimen (the one): 36146_2006 — a mortgage
banker whose Exhibit 13 Note 18 carries a full
derivative financial instruments book (with MSR hedging)
for FY2006: the bare stem "did not hold any interest
rate" stops before the instrument noun, so the leaf
cannot tell its intended completion (…swaps) from a
commitment-scoped negation (…rate locks / pipeline
commitments) inside a filer whose derivative book is
live on other instruments. Its sibling forms do not
share the defect: ir_had_no_swp_v25's arms name the swap
or the holding directly, and ir_ref_notent_v24's
never-entered form prices 1.000. FN: 5,454 of 5,455
INACTIVE keys unfired; sibling-fired misses 64
(specimens: 20520_2023, 37785_2017, 51434_2017,
65350_2008, 76063_2015, 722723_2000, 732717_2024,
785956_2003).
**Verdict: AUGMENT** — the added condition, in EFTS
form: complete the phrase to its instrument noun —
`"did not hold any interest rate swap" OR "did not hold
any interest rate swaps"` — so the negation's object is
the swap itself and a commitment-scoped completion
cannot fire it; the completed form prices with the
had_no pack, and on n=3 the unaugmented stem carries no
seat alone in any case.

## Coverage account

Cells: 250 counted cells over the five leaves (50 per
leaf: 10-K + 10-Q × 2001–2025); 244 of 244 positive
cells harvested exact, cell-for-cell (per leaf:
ir_had_no_swp_v25 50, ir_nh_neg_pack0 50,
ir_no_rem_swp_v25 50, ir_ref_notent_v24 50,
ir_zero_nohold 44); the 6 remaining cells carry counts 0
and stand unwalked under the zero-cell rule. Banked
7,004 = counted 7,004 exact, no remainder, no hit-error
cells. Shard verdicts: keep 4 / redo 0 / augment 1.
