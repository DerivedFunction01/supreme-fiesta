# S0/S1 re-audit — shard pricing: S1_REFUSE fx (3 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s1ref-fx-20261204T220304Z, banked at
the venue results dir — hits.jsonl 14,254,130 B, sha256
6f564748…, 43,784 lines = hits_stored exact (verified
first-hand at this seat); counts.json sha256 80cce7ad…, the
shard's counts of record. Instrument: the three S1_REFUSE fx
leaves of the re-audit population (4131ec9f), priced in their
cascade role — the s1 refuse seat: a firing asserts express
fx non-use and refuses the lock. Bar: current gold — lane
13's key-cells scratch/lane13-gold-cells-20261204-1633.csv,
sha256 8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 5e76776f… alongside. Join
accession-exact with dash normalization on both sides;
dedupe on (leaf, accession:document) — 43,784 rows, 43,782
distinct pairs (2 pagination duplicates removed, both in
fx_dnm_tight). Accessions registered under two keys with
divergent fx states (8) are dropped from the frame, as in
the earlier fragments. Era bands are accession-year bands:
E1 2001–2008, E2 2009–2016, E3 2017–2025. Frame fx
population: 7,570 keys — INACTIVE 5,836 / ACTIVE_YE 1,597 /
EXITED_YE 137.

## Findings

- **The shard union is majority-wrong as a refusal
  instrument.** The three leaves together fire on 594
  decided keys: 367 fx ACTIVE_YE against 227 non-ACTIVE
  (208 INACTIVE + 19 EXITED). A refuse seat whose combined
  firings land on users more often than on non-users is
  inverted; the inversion is carried by two of the three
  leaves (below), not by the shard's form family as a whole.
- **`fx_ref_noopen` — KEEP.** The shard's only serviceable
  leg: P(non-ACTIVE | firing) .714 on the walked frame.
- **`fx_ref_nothold` — REDO.** Leak .667, era-flat: its
  firings are majority-user in every era. The defect is
  structural — a forward-specific negation priced against a
  class-wide fx state.
- **`fx_dnm_tight` — REDO.** Leak .623 on the shard's mass
  leaf (39,437 counted); it fires on 21.2% of ALL gold fx
  ACTIVE keys against 3.2% of INACTIVE keys — it refuses
  users at 6.6× the rate it refuses non-users. The 609-hit
  remainder cannot move the verdict (bound below).
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  fx_ref_noopen 1,109 vs 275 (4.0×), fx_ref_nothold 3,847
  vs 1,877 (2.0×), fx_dnm_tight 39,437 vs 6,566 (6.0×) —
  shard mass 44,393 counted vs 8,718 estimated. The delta
  priced these leaves on its own corpus; the register's
  expectation figures for this shard do not stand.
- **FN is fragmentation, not absence.** Each leaf's
  coverage of the gold non-use population is small
  (INACTIVE coverage .17% / .27% / 3.2%) — refuse legs are
  precision instruments and are priced as such. But the
  three forms barely overlap in what they catch: each leaf
  misses 208–217 non-ACTIVE keys that a sibling leaf fires
  on. The refusal function for fx is fragmented across
  phrasings; no single leg carries it, and the union still
  reaches only 227 of 5,973 non-ACTIVE keys (3.8%). Under
  §7 these are leg prices, not derivations: the legs
  combine with the s1 lock seats they refuse against, and
  the combination — not any leg singly — is where the
  refusal's FN is answered.

## Per-leaf prices

### fx_ref_noopen — `no NEAR(5) open NEAR(10) currency NEAR(4) forward`

1,109 rows = counted exact (1,109/1,109 cells harvested
entire); 1,091 distinct accessions, 14 on-frame.
Composition of on-frame firings (fx): INACTIVE 10 /
ACTIVE_YE 4 / EXITED_YE 0 — P(non-ACTIVE) **.714**, leak
.286, on n=14 (thin — stated plainly; the verdict is a leg
price). Era: E1 2/2 non-ACTIVE; E2 P(non-ACTIVE) .875
(n=8); E3 .250 (n=4) — the leak is late-era and
fund-shaped. FP specimens (fired, gold fx ACTIVE_YE):
37785_2017 (FMC Corp), 1261379_2016 (Equinox Frontier
Funds), 1389122_2022 (Frontier Funds), 1418076_2009 (Solar
Capital) — three of four are fund-complex filers whose "no
open currency forward" prose coexists with fx use in other
instruments; the form asserts the forward book only, and
the class state is instrument-wide. FN: 5,826 of 5,836 gold
INACTIVE keys unfired; sibling-fired misses 217 (specimens:
4962_2013, 20290_2000, 21175_2015, 22198_2009, 23055_2000,
33185_2023, 34067_2013, 36146_2014).
**Verdict: KEEP** — the tightest express non-use form in
the shard, best refuse precision, its FP class named and
small in count (4 keys). The E3 fund-prose leak is carried
on the face for the combination pricing; on n=14 it does
not carry an augment condition.

### fx_ref_nothold — `not NEAR(5) hold NEAR(10) currency NEAR(4) forward`

3,847 rows = counted exact (3,847/3,847); 3,790 distinct
accessions, 51 on-frame (55 keys). Composition (fx):
ACTIVE_YE 34 / INACTIVE 14 / EXITED_YE 3 — P(non-ACTIVE)
**.333**, leak **.667**. Era-flat: P(non-ACTIVE) E1 .308 /
E2 .278 / E3 .400 — no era cure exists. It fires on 2.25%
of all gold ACTIVE keys against 0.27% of INACTIVE keys
(8× the rate on users). FP specimens: 38777_2005 (Franklin
Resources), 51434_2017 and 51434_2019 (International
Paper), 67887_2009 (Moog), 75288_2013 (Oxford Industries),
105770_2024 (West Pharmaceutical), 40779_2000 / 53456_2000
(GPU Inc accession under two keys) — operating-company
Item 7A prose ("does not hold currency forward contracts")
in filers hedging fx by other instruments or in other
periods; the negation is forward-specific, the class state
is not. FN: 5,820 of 5,836 INACTIVE keys unfired;
sibling-fired misses 208 (specimens: 4962_2013, 20290_2000,
20629_2016, 21175_2015, 22198_2009, 23055_2000, 33185_2023,
34067_2013).
**Verdict: REDO** — as carried, the leg refuses users
twice as often as non-users in every era; no width or era
adjustment cures an instrument-narrow negation against a
class-wide state. The redo's direction: re-express against
a class-wide non-use form, or retire the leg and let the
refusal ride on fx_ref_noopen plus the combination.

### fx_dnm_tight — `not NEAR(2) hedge NEAR(6) currency`

38,828 rows banked of 39,437 counted (the remainder
below); 38,827 distinct pairs; 37,721 distinct accessions,
539 on-frame (542 keys). Composition (fx): ACTIVE_YE 336 /
INACTIVE 186 / EXITED_YE 17 — P(non-ACTIVE) **.377**, leak
**.623**. Era: P(non-ACTIVE) E1 .319 / E2 .389 / E3 .414 —
inverted in every era. Coverage: 339 of 1,597 gold ACTIVE
keys fired (21.2%) against 186 of 5,836 INACTIVE (3.2%)
and 17 of 137 EXITED (12.4%). The firing population is
hedge-designation prose — "not designated as hedges" over
currency contracts inside users' derivative notes; the
leading token is the negation word, and it binds to
designation, not to non-use. FP specimens: 4127_2014
(Skyworks), 4285_2005 (Alcan), 4904_2017 (American
Electric Power), 4962_2012 (American Express), 6281_2022
(Analog Devices), 6951_2024 (Applied Materials),
9389_2014 (Ball), 9984_2011 (Barnes Group) — 339 FP keys
in all. FN: 5,650 of 5,836 INACTIVE keys unfired;
sibling-fired misses only 24 — this leaf's catch barely
overlaps its siblings'; its mass is its own population,
and that population is majority-user.
**Verdict: REDO** — the form reads designation prose, not
non-use statements. The redo's direction: the negation
must bind to a non-use verb phrase, or the designation
construction must be excluded by construction; either is
a new leaf, fire-verified before it takes the seat.

**The 609 bound.** The single unharvested cell
(fx_dnm_tight | 10-K | 2009: counts 709, 100 partial rows
banked and included above, shortfall 609, HTTP 500) bounds
P(non-ACTIVE) to [.177, .707] over all compositions of the
missing hits — all-ACTIVE at one end, all-INACTIVE at the
other. The verdict does not move inside the bound: under
the composition most favourable to the leaf (all 609 on
INACTIVE keys), its ACTIVE coverage stays .212 against an
INACTIVE coverage of .136 — it still fires on users at a
higher rate than on non-users. Under the adverse
composition ACTIVE coverage rises to .594. The
anti-correlation the redo rests on holds under every
composition of the remainder; no re-walk is commissioned
from this pricing.

## Coverage account

Cells: 225 counted cells over the three leaves; 149 of
150 walk cells harvested exact, cell-for-cell
(fx_ref_noopen 1,109/1,109; fx_ref_nothold 3,847/3,847;
fx_dnm_tight 38,828/39,437 with the one named remainder);
the 75 EX-13-grid cells carry counts 0 and stand unwalked
under the zero-cell rule. Banked 43,784 = 44,393 − 609
exact. Shard verdicts: keep 1 / redo 2 / augment 0.
