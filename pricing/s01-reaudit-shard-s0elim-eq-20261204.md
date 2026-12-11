# S0/S1 re-audit — shard pricing: S0_ELIM eq (5 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s0elim-eq-20261204T220235Z, banked at
the venue results dir — hits.jsonl 18,202,128 B, sha256
14725ffd…, 55,278 lines = hits_stored exact (verified
first-hand at this seat); the hits run's own counts.json,
sha256 5f858415…, is the counts face used — the standalone
counts run T214607Z's counts.json carries an HTTP 500 marker
on eq_issuer_asr_v22 and omits that leaf's 21 EX-13 year
entries, and was not used. Instrument: the five S0_ELIM eq
leaves of the re-audit population (4131ec9f), priced in their
cascade role — the s0 elimination seat: a firing asserts the
filer's eq complex is issuer-side or settled, and eliminates
the key before the lock seats. Bar: current gold — lane
13's key-cells scratch/lane13-gold-cells-20261204-1633.csv,
sha256 8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 cb1a68a9… (46,729 rows) alongside
— of 8,902 eq keys present in both, 8,408 agree and 494
differ: knowns is the live register view and carries
supersessions landed after the 16:33 stamp; the stamped
key-cells file is the pricing basis. Join accession-exact
with dash normalization on both sides; dedupe on (leaf,
accession:document) — 55,278 rows, 55,269 distinct pairs (9
pagination duplicates removed: eq_issuer_asr_v22 2,
eq_issuer_idx_v22 7). Three accessions in the eq frame are
registered under two keys with divergent eq states; none is
fired by this shard's leaves, so no fired accession was
dropped. Era bands are accession-year bands: E1 2001–2008,
E2 2009–2016, E3 2017–2025. Frame eq population: 7,570
keys — INACTIVE 6,517 / ACTIVE_YE 912 / EXITED_YE 141.

## Findings

- **The shard union is majority-correct as an elimination
  instrument.** The five leaves together fire on 610 decided
  keys: 452 non-ACTIVE (421 INACTIVE + 31 EXITED) against
  158 ACTIVE — P(non-ACTIVE) .741. Unlike the fx refuse
  shard, the union is not inverted; but it still fires on
  17.3% of ALL gold eq ACTIVE keys, and 109 of the 158
  ACTIVE-key firings come from the one mass leaf.
- **`eq_issuer_idx_v22` — KEEP.** The shard's carrier:
  best elimination precision (.760) on the largest frame
  (n=455), and the only leaf whose catch the siblings
  barely extend (106 sibling-caught misses, against
  399–449 for the other legs).
- **`eq_issuer_asr_v22` — KEEP** (.726, n=73) and
  **`eq_issuer_cap_v22` — KEEP** (.707, n=41). Both price
  in the keep band; their leak classes are named below and
  carried on the face for the combination pricing.
- **`eq_asr_final_v25` — REDO.** The exit seat fails its
  own claim: P(EXITED_YE) .125 and leak .625 on the walked
  frame. The settlement phrase prices a completed tranche;
  serial ASR programmes carry a successor forward at the
  anchor.
- **`eq_warr_equity_excl_v25` — REDO.** Leak .433, and it
  prices strictly worse than its looser sibling
  eq_issuer_idx_v22 (.760) on the same seat: the
  quoted-phrase tightening selects the filings that discuss
  warrant classification at length — the mixed books.
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  eq_asr_final_v25 830 vs 204 (4.1×), eq_issuer_asr_v22
  5,785 vs 1,229 (4.7×), eq_issuer_cap_v22 4,419 vs 751
  (5.9×), eq_issuer_idx_v22 37,574 vs 6,922 (5.4×),
  eq_warr_equity_excl_v25 6,670 vs 1,504 (4.4×) — shard
  mass 55,278 counted vs 10,610 estimated. As in the fx
  refuse shard, the register's expectation figures for this
  shard do not stand.
- **FN is fragmentation, not absence.** Each leaf's
  coverage of the gold non-ACTIVE population is small
  (INACTIVE coverage .03%–5.0%) — elimination legs are
  precision instruments and are priced as such. The union
  still reaches only 452 of 6,658 non-ACTIVE keys (6.8%),
  and each leaf misses 106–449 non-ACTIVE keys a sibling
  leaf fires on. Under §7 these are leg prices, not
  derivations: the legs combine with the seats they
  eliminate against, and the combination — not any leg
  singly — is where the elimination's FN is answered.

## Per-leaf prices

### eq_asr_final_v25 — `"final settlement of the asr" OR "asr program was completed" OR "final settlement of the accelerated share repurchase"` (role: exit)

830 rows = counted exact (39 positive cells); 805 distinct
accessions, 8 on-frame (thin — stated plainly; the verdict
is a leg price). Composition of on-frame firings (eq):
ACTIVE_YE 5 / EXITED_YE 1 / INACTIVE 2 — P(non-ACTIVE)
**.375**, leak **.625**, and P(EXITED_YE) **.125** against
the leaf's own exit claim. Era: E2 .000 (n=3, all ACTIVE);
E3 .600 (n=5); no E1 firings on-frame. As an exit detector
it has neither precision nor recall: it fires on 1 of 141
gold EXITED keys. FP specimens (all five): 18349_2014,
750577_2013, 750577_2020, 1060822_2013, 1711269_2018.
The register names the mechanism: serial ASR programmes —
1711269_2018 (Evergy) settled its two August 2018 ASRs in
Q4 while the November 2018 $475M ASR stood open at the
anchor; 1060822_2013 entered its ASRs in August 2013 with
the forward standing, partially delivered, at the anchor;
750577_2013's ASR forward was outstanding at its anchor,
settlement not yet reached — the phrase fires on programme
prose mid-term, and on completion prose for one tranche
while a successor runs. The remaining two (18349_2014,
750577_2020) are eq ACTIVE on a Visa Class B
conversion-ratio derivative, a third-party equity
underlying unrelated to the ASR prose. FN: 6,515 of 6,517
gold INACTIVE keys unfired; sibling-fired misses 449
(specimens: 8504_2008, 19411_2011, 22701_2024, 30371_2006,
30554_2007, 40729_2018, 40729_2024, 57725_2020).
**Verdict: REDO** — a completion phrase cannot carry an
exit seat singly. The redo's direction: bind the phrase to
absence of a successor ASR / outstanding forward at the
anchor; that is a new leaf, fire-verified before it takes
the seat.

### eq_issuer_asr_v22 — `"accelerated share repurchase" AND "stockholders' equity"` (role: refusal)

5,785 rows counted; 5,783 distinct pairs (2 pagination
duplicates removed); 5,683 distinct accessions, 73
on-frame. Composition (eq): ACTIVE_YE 20 / EXITED_YE 7 /
INACTIVE 46 — P(non-ACTIVE) **.726**, leak **.274**. Era:
E1 .625 / E2 .600 / E3 .838 — no era inversion. Coverage:
2.19% of all gold ACTIVE keys against 0.71% of INACTIVE
and 4.96% of EXITED. FP specimens: 7789_2014, 51143_2007,
54480_2020, 77776_2014, 203527_2013, 319201_2022,
731802_2010, 750577_2013 — 20 FP keys in all. The register
names two leak subclasses: (a) the ASR forward itself
standing at the anchor — 51143_2007 ($12.5B of 2007 ASRs,
remaining settlement expected March 2008) and 54480_2020
(ASRs #3/#4 open at Dec 31, 2020, $75M forward carried in
APIC): the leaf's premise is that ASR-in-equity prose
eliminates, and the register prices a mid-term ASR forward
as a live eq position — the disagreement is doctrinal and
is priced here at this leaf's firings; (b) unrelated eq
books in ASR-active filers (7789_2014 purchased options
over equity underlyings; 1276520_2009 freestanding equity
hedge book). FN: 6,471 of 6,517 INACTIVE keys unfired;
sibling-fired misses 399 (specimens: 6281_2022, 8504_2008,
19411_2011, 22701_2024, 40729_2018, 40729_2024,
57725_2020, 60549_2019).
**Verdict: KEEP** — elimination precision .726 on n=73,
era-stable; the leak classes are named, bounded (20 keys),
and carried on the face for the combination pricing.

### eq_issuer_cap_v22 — `"capped call" AND "additional paid-in capital"` (role: refusal)

4,419 rows = counted exact; 4,407 distinct accessions, 41
on-frame. Composition (eq): ACTIVE_YE 12 / EXITED_YE 2 /
INACTIVE 27 — P(non-ACTIVE) **.707**, leak **.293**. Era:
E1 1.000 (n=1), E2 .875 (n=8), E3 .656 (n=32) — the leak
is late-era, where capped calls ride convertible issuance.
Coverage: 1.32% of ACTIVE keys against 0.41% of INACTIVE
and 1.42% of EXITED. FP specimens: 1013857_2021,
1029142_2021, 1093691_2023, 1137789_2024, 1408356_2016,
1466538_2016, 1466538_2020, 1467858_2009 — 12 FP keys in
all, in three named subclasses: (a) the capped calls
themselves fail the ASC 815 own-equity scope exception and
are carried as derivative instruments (1013857_2021 — the
leaf's premise fails on its own instrument); (b)
convertible-package companions — an own-share forward
purchase outstanding at the anchor (1093691_2023),
liability-classified warrants (1029142_2021); (c)
unrelated eq books (1137789_2024 total return swap;
1467858_2009 held warrants; 1878848_2025 prepaid forwards
carried at fair value through earnings). FN: 6,490 of
6,517 INACTIVE keys unfired; sibling-fired misses 423
(specimens: 6281_2022, 8504_2008, 19411_2011, 22701_2024,
30371_2006, 30554_2007, 40729_2018, 40729_2024).
**Verdict: KEEP** — elimination precision .707 on n=41;
the leak is named in its three subclasses and carried on
the face for the combination pricing.

### eq_issuer_idx_v22 — `warrants NEAR(10) stockholders NEAR(4) equity` (role: refusal)

37,574 rows counted; 37,567 distinct pairs (7 pagination
duplicates removed); 37,225 distinct accessions, 455
on-frame. Composition (eq): ACTIVE_YE 109 / EXITED_YE 22 /
INACTIVE 324 — P(non-ACTIVE) **.760**, leak **.240**, the
shard's best precision on its largest frame. Era: E1 .929
/ E2 .729 / E3 .698 — a decay, not an inversion; the
recital's population broadens as classification prose
standardizes. Coverage: 109 of 912 gold ACTIVE keys
(11.9%) against 324 of 6,517 INACTIVE (5.0%) and 22 of
141 EXITED (15.6%) — the leaf fires on users at 2.4× the
rate on non-users, the price of the shard's mass. FP
specimens: 24090_2011, 38984_2017, 58361_2018,
318299_2025, 765880_2007, 770461_2009, 798528_2012,
811830_2010 — 109 FP keys in all. The cause is
structural: the NEAR form matches the ASC 815-40
indexation/classification recital itself, and that recital
is narrated for both outcomes of the analysis — the FP
keys carry liability-classified warrants recited in the
same prose (24090_2011, 38984_2017, 58361_2018,
1493594_2012) or bifurcated conversion features
(318299_2025); the recital is instrument-specific, the
class state is book-wide. FN: 6,193 of 6,517 INACTIVE keys
unfired; sibling-fired misses only 106 (specimens:
6281_2022, 30371_2006, 30554_2007, 40729_2018,
40729_2024, 57725_2020, 60519_2019, 60549_2019) — this
leaf carries the shard's elimination catch.
**Verdict: KEEP** — the shard's carrier leg: best
precision, the catch the siblings barely extend; its leak
class (109 keys) and era decay are carried on the face for
the combination pricing.

### eq_warr_equity_excl_v25 — `"warrants" AND "classified as equity" AND "indexed to"` (role: refusal)

6,670 rows = counted exact; 6,629 distinct accessions, 67
on-frame. Composition (eq): ACTIVE_YE 29 / EXITED_YE 3 /
INACTIVE 35 — P(non-ACTIVE) **.567**, leak **.433**. Era:
E1 .333 (n=3) / E2 .462 / E3 .658 — improving but never in
the keep band. Coverage: 3.18% of ACTIVE keys against
0.54% of INACTIVE and 2.13% of EXITED — it fires on users
at 5.9× the rate on non-users. FP specimens: 716643_2010,
750577_2013, 820027_2010, 845819_2016, 874766_2013,
889423_2003, 889971_2015, 913760_2007 — 29 FP keys in all.
The cause is the form itself: requiring all three quoted
phrases selects filings that discuss warrant classification
at length, and those are the mixed books — a
liability-classified tranche beside the equity-classified
one (930553_2009), held warrants carried as derivative
assets (889423_2003), a written equity put (716643_2010),
an equity-index trading book (913760_2007). The same
concept in the looser NEAR form (eq_issuer_idx_v22) prices
.760 on 455 firings; the tightening subtracts precision.
FN: 6,482 of 6,517 INACTIVE keys unfired; sibling-fired
misses 414 (specimens: 6281_2022, 8504_2008, 19411_2011,
22701_2024, 30371_2006, 30554_2007, 57725_2020,
60519_2019).
**Verdict: REDO** — retire the form or re-express it on
the idx NEAR basis; the seat is already carried by
eq_issuer_idx_v22, and this form's added phrases are a
selection for the population it exists to eliminate
against.

## Coverage account

Cells: 375 counted cells over the five leaves; 231 of 231
positive cells harvested exact, cell-for-cell (per leaf:
eq_asr_final_v25 39, eq_issuer_asr_v22 47,
eq_issuer_cap_v22 46, eq_issuer_idx_v22 50,
eq_warr_equity_excl_v25 49); the 144 EX-13-grid and other
zero cells carry counts 0 and stand unwalked under the
zero-cell rule. Banked 55,278 = counted 55,278 exact, no
remainder. Shard verdicts: keep 3 / redo 2 / augment 0.
