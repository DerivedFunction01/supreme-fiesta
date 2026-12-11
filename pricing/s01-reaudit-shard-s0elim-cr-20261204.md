# S0/S1 re-audit — shard pricing: S0_ELIM cr (1 leaf)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: banked set at pricing/s01-reaudit-fires-20261204/
s0elim-cr/ (counts run derivative-efts-counts-s01-s0elim-cr-
20261204T214603Z; hits run derivative-efts-hits-s01-s0elim-cr-
20261204T220231Z) — hits.jsonl 1,358,992 B, sha256 75aa148e…,
3,970 lines = hits_stored exact (verified first-hand at this
seat); counts.json is the counts face; the shard account.json
carries the leaf EXACT (expected grid 3,970 = banked grid
3,970, zero hit-error cells, tranche_complete true).
Instrument: the single S0_ELIM cr leaf of the re-audit
population (4131ec9f), priced in its cascade role — the s0
elimination seat: a firing asserts the filer's cr complex is
non-usage, and eliminates the key before the lock seats. Bar:
current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows) alongside
— all 7,570 cr keys are present in both and all 7,570 agree:
the live register view and the stamped extract carry the
same cr states at this measure, and the stamped key-cells
file is the pricing basis. Join accession-exact with dash
normalization on both sides; dedupe on (leaf,
accession:document) — 3,970 rows, 3,969 distinct pairs (1
pagination duplicate removed); 3,903 distinct accessions.
One accession in the cr frame is registered under two keys
with divergent cr states; it is not fired by this leaf, so
no fired accession was dropped. Era bands are the fired
key's fiscal year: pre-2008 / 2008–2015 / 2016+. Frame cr
population: 7,570 keys — INACTIVE 7,193 / ACTIVE_YE 358 /
EXITED_YE 19.

## Findings

- **`cr_dodd_clear_v25` — KEEP.** The cr s0 seat's only
  leaf prices elimination precision **.699** on n=83 —
  in the keep band the eq sibling shard set (.707–.760),
  with no era inversion (.729 in 2008–2015, .657 in 2016+;
  the pre-2008 band is empty by construction — the form
  names a 2010 statute and its first counted cell is
  2010). The leak is one named, bounded class, carried
  below.
- **The leak is the dealer population itself.** All 25
  ACTIVE-key firings are filers carrying a live
  credit-derivative book at the anchor — CDS held or
  written, swap participations, credit contracts in a
  trading or ALM book — whose filings also carry the
  Dodd-Frank mandatory-clearing discussion the leaf's
  three quoted phrases match. The phrases assert
  regulatory-regime discussion, not non-usage, and the
  filers who discuss CDS clearing at length are
  disproportionately the dealers who hold CDS books: the
  leaf fires on 7.0% of ALL gold cr ACTIVE keys against
  0.80% of the non-ACTIVE population — users at 8.7× the
  rate on non-users. That selection is the price of the
  form and is carried on the face for the combination
  pricing; it does not invert the leaf (58 of 83 fired
  keys are non-ACTIVE).
- **Register estimate understated the leaf.** Counted
  3,970 against the population's est_hits_10yr 1,545
  (2.6×) — the register's expectation figure for this
  leaf does not stand, as in the sibling shards.
- **FN is the seat's thinness, not absence.** The cr s0
  seat is this single leaf; it reaches 58 of 7,212
  non-ACTIVE keys (0.80%). Its EXITED catch is
  disproportionate — 4 of 19 gold EXITED keys (21.1%):
  former credit-derivative users keep the clearing
  discussion after the book closes. Under §7 this is a
  leg price, not a derivation: the leg combines with the
  seats it eliminates against, and the combination — not
  the leg singly — is where the elimination's FN is
  answered.

## Per-leaf price

### cr_dodd_clear_v25 — `"credit default swaps" AND "dodd-frank" AND "clearing"` (role: refusal)

3,970 rows banked = counted exact (32 positive cells);
3,969 distinct pairs (1 pagination duplicate removed);
3,903 distinct accessions, 83 on-frame. Composition of
on-frame firings (cr): ACTIVE_YE 25 / EXITED_YE 4 /
INACTIVE 54 — P(non-ACTIVE) **.699**, leak **.301**. Era
(fiscal year): pre-2008 — no firings (the leaf's first
counted cell is 2010; the form postdates the statute it
names); 2008–2015 **.729** (n=48: ACTIVE 13 / EXITED 3 /
INACTIVE 32); 2016+ **.657** (n=35: ACTIVE 12 / EXITED 1
/ INACTIVE 22) — a decay, not an inversion. Coverage:
25 of 358 gold ACTIVE keys (7.0%) against 54 of 7,193
INACTIVE (0.75%) and 4 of 19 EXITED (21.1%). FP
specimens (25 keys in all): 874766_2013, 895421_2010,
937834_2013, 831001_2021, 83246_2021, 1232582_2013,
1527590_2018, 1273813_2016 — the register names the
cause on each: a credit-derivative book standing at the
anchor beside the clearing prose. 874766_2013 holds CDS
both directions ($5,768M notional, Note 6); 895421_2010
is an active market-maker in credit derivatives by its
own statement; 937834_2013 carries purchased CDS $1,506M
and written CDS $6,600M notional at the anchor;
831001_2021 carries protection sold $572,486M /
purchased $645,996M notional as trading instruments;
1232582_2013's CMBX protection bought in August 2011
remains outstanding; 1527590_2018 holds one open CDS
contract at the anchor. Two specimens are the
participation form: 1193125_2010 and 1281761_2010
(Regions — credit protection bought and sold in the form
of participations on interest rate swaps, which the
filings state meet the definition of credit derivatives;
classed cr under R-B15 by the credit-contingent payout,
not by the host swap). No FP specimen rests on a
guarantee: guarantees running to the filer or supporting
its own debt are R-B13 non-usage and none is priced as
an FP here. FN: 7,139 of 7,193 INACTIVE keys unfired;
specimens 1000045_2019, 1000177_1997, 1000181_1999,
1000181_2000, 1000184_1998, 1000209_2002, 1000209_2021,
1000228_2020 — the non-usage population mostly never
discusses CDS clearing at all, which is the seat's
thinness stated above.
**Verdict: KEEP** — elimination precision .699 on n=83,
era-stable in direction; the leak class (credit-
derivative dealers carrying the clearing discussion
beside a live book, 25 keys) is named, bounded, and
carried on the face for the combination pricing.

## Coverage account

Cells: 50 counted cells over the leaf (10-K + 10-Q ×
2001–2025); 32 of 32 positive cells harvested exact,
cell-for-cell (counts totals reconcile against banked
hits per form-year cell with zero mismatches); the 18
zero cells carry counts 0 and stand unwalked under the
zero-cell rule; the EX-13 grid carries counts 0 on every
cell. Banked 3,970 = counted 3,970 exact, no remainder.
Shard verdicts: keep 1 / redo 0 / augment 0.
