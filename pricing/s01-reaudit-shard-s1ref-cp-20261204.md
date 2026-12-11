# S0/S1 re-audit — shard pricing: S1_REFUSE cp (3 leaves)

Item 1 re-audit, per-shard pricing on the shard's own landing.
Assembly: hits of run
derivative-efts-hits-s01-s1ref-cp-20261204T220300Z, banked in
the fire set pricing/s01-reaudit-fires-20261204/s1ref-cp/ —
hits.jsonl 2,700,797 B, sha256 2dc0123d…, 7,803 lines =
hits_stored exact (verified first-hand at this seat);
counts.json sha256 386f7301…, the shard's counts of record
(counts run derivative-efts-counts-s01-s1ref-cp-20261204T214702Z);
account.json verdict EXACT on all three leaves, zero
hit-error cells, tranche_complete true. Instrument: the
three S1_REFUSE cp leaves of the re-audit population
(4131ec9f), priced in their cascade role — the s1 refuse
seat: a firing asserts cp non-use (negative leaves) or
excluded context (the NPNS exclusion leaf) and refuses the
lock. Bar: current gold — lane 13's key-cells
scratch/lane13-gold-cells-20261204-1633.csv, sha256
8f198764…, 37,850 cells (7,570 keys × 5 classes);
register/knowns.csv sha256 a0ac6558… (47,539 rows)
alongside — the frame agrees with knowns on all 37,850
cells (0 disagreements, 0 missing; knowns is a grown
superset and carries a superseded state alongside the gold
state on 2,201 cells). Join accession-exact with dash
normalization on both sides; dedupe on (leaf,
accession:document) — 7,803 rows, 7,803 distinct pairs (0
pagination duplicates). Accessions registered under two
keys with divergent cp states (5) are dropped from the
frame, as in the earlier fragments. Era bands are
accession-year bands, as commissioned: E1 pre-2008, E2
2008–2015, E3 2016+ (the fx sibling fragment used E1
2001–2008 / E2 2009–2016 / E3 2017–2025; both bandings are
carried in the companion JSON and no verdict differs
between them). Frame cp population: 7,570 keys — INACTIVE
6,514 / ACTIVE_YE 994 / EXITED_YE 62.

## Findings

- **The shard union is inverted as a refusal instrument —
  on every leg.** The three leaves together fire on 127
  decided keys: 96 cp ACTIVE_YE against 31 non-ACTIVE (28
  INACTIVE + 3 EXITED). The union fires on 9.7% of ALL
  gold cp ACTIVE keys against 0.43% of INACTIVE keys. No
  leg of the three prices the refusal's way; the shard has
  no serviceable leg.
- **The two negative legs repeat the fx sibling's
  structural cause in cp dress.** Both negations are
  instrument-scoped — "no outstanding" binds to *fuel
  derivatives*, "did not hold" binds to *natural gas
  futures* — priced against a class-wide cp state. A filer
  can state both sentences truly and still run a commodity
  book in other instruments; the walked frames show the
  firings landing on exactly those filers (Peabody Energy,
  the AEP operating companies, gas utilities and E&P
  names). This is fx_ref_nothold's cause — a
  forward-specific negation against a class-wide state —
  stated as comparison, in two cp forms.
- **`cp_ref_npns` — the exclusion premise is false at the
  register.** NPNS is an accounting scope election a filer
  takes for physical contracts *inside* a live commodity
  programme; the election's prose ("normal purchases and
  normal sales" over natural gas) therefore concentrates in
  the derivative and policy notes of cp users — utilities
  and industrials documenting programmes that also carry
  marked positions. The leg fires on 7.3% of ALL gold cp
  ACTIVE keys against 0.2% of INACTIVE keys (37× the rate
  on users). It is the ir shard's exclusion-family failure
  — the excluded context is the filer's own use — in cp
  form, and it is the shard's mass leaf (5,183 counted).
- **Register estimates understated every leaf.** Counted
  totals against the population's est_hits_10yr:
  cp_ref_noopen 389 vs 212 (1.8×), cp_ref_nothold 2,231 vs
  927 (2.4×), cp_ref_npns 5,183 vs 908 (5.7×) — shard mass
  7,803 counted vs 2,047 estimated. The delta priced these
  leaves on its own corpus; the register's expectation
  figures for this shard do not stand.
- **FN is near-total, not fragmentation.** The union
  reaches only 31 of 6,576 gold non-ACTIVE keys (0.5%).
  Sibling-caught misses are small in absolute terms
  (30 / 14 / 17) because the siblings catch almost nothing
  either: the refusal function for cp barely exists in
  these forms. Under §7 these are leg prices, not
  derivations — but unlike the fx and ir shards, where
  serviceable legs survive for the combination to carry,
  this shard contributes no leg the combination can use as
  priced.

## Per-leaf prices

### cp_ref_noopen — `"no outstanding" AND "fuel derivative"`

389 rows = counted exact (389/389 cells harvested
entire); 379 distinct accessions, 5 on-frame.
Composition of on-frame firings (cp): ACTIVE_YE 4 /
INACTIVE 1 / EXITED_YE 0 — P(non-ACTIVE) **.200**, leak
**.800**, on n=5 (thin — stated plainly; no firm price
stands on n=5, and the direction on the walked frame is
majority-user). Era: no E1 on-frame firings; E2 0/2
non-ACTIVE; E3 P(non-ACTIVE) .333 (n=3). Coverage: 4 of
994 gold ACTIVE keys fired (.40%) against 1 of 6,514
INACTIVE (.02%). FP specimens (fired, gold cp ACTIVE_YE):
22198_2009 (Columbus Southern Power, AEP), 92487_2010
(Southwestern Electric Power, AEP), 1064728_2018 and
1064728_2022 (Peabody Energy) — integrated energy filers
whose "no outstanding fuel derivative" prose coexists with
cp use in other instruments (coal, power, emissions and
marked physical books); the negation names fuel
derivatives, the class state is instrument-wide. FN: 6,513
of 6,514 gold INACTIVE keys unfired; sibling-fired misses
30 (specimens: 54476_2017, 54476_2020, 54476_2021,
60549_2019, 60549_2024, 73986_2018, 75208_2014,
92487_2019).
**Verdict: REDO** — where its fx sibling fx_ref_noopen
kept at P(non-ACTIVE) .714, the cp twin prices inverted on
its walked frame; the form's defect is the same scope
error (an instrument-scoped negation against a class-wide
state), and no width adjustment cures a scope error. The
redo's direction: re-express against a class-wide non-use
form, or retire the leg. The thin base is carried on the
face: the redo rests on the direction of the walked
firings and the named FP class, not on a firm price at
n=5.

### cp_ref_nothold — `"did not hold" AND "natural gas" AND "futures"`

2,231 rows = counted exact; 2,189 distinct accessions, 43
on-frame. Composition (cp): ACTIVE_YE 26 / INACTIVE 14 /
EXITED_YE 3 — P(non-ACTIVE) **.395**, leak **.605**.
Era-flat: P(non-ACTIVE) E1 .400 / E2 .350 / E3 .444 — no
era cure exists. Coverage: 26 of 994 gold ACTIVE keys
fired (2.62%) against 14 of 6,514 INACTIVE (.21%) and 3 of
62 EXITED (4.84%) — it refuses users at 12× the rate it
refuses non-users. FP specimens: 38984_2017 (Real
Industry), 49648_2000 (IDACORP), 70145_2013 (National Fuel
Gas), 70858_2007 (Bank of America), 104918_2014 (Avista),
316300_2016 (EXCO Resources), 827876_2025 (CleanSpark),
895421_2020 (Morgan Stanley) — 26 FP keys in all: gas
utilities and E&P filers whose books run in swaps, options
and physical positions rather than exchange futures, plus
two bank commodity books. The sentence "did not hold
natural gas futures" is true of all of them and asserts
nothing about cp use. FN: 6,500 of 6,514 INACTIVE keys
unfired; sibling-fired misses 14.
**Verdict: REDO** — as carried, the leg refuses users
more often than non-users in every era; the defect is
structural, the fx_ref_nothold cause in cp form: a
commodity-and-instrument-scoped negation against a
class-wide state. The redo's direction: re-express against
a class-wide non-use form, or retire the leg and let the
cp refusal ride on the combination's other seats.

### cp_ref_npns — `"normal purchases and normal sales" AND "natural gas"` (exclusion)

5,183 rows = counted exact; 4,911 distinct accessions, 87
on-frame. Composition (cp): ACTIVE_YE 73 / INACTIVE 13 /
EXITED_YE 1 — P(non-ACTIVE) **.161**, leak **.839**, the
shard's worst and its mass leaf. Era: P(non-ACTIVE) E1
.111 / E2 .100 / E3 .208 — inverted in every era; the
leaf's era_scope is fas133 (population file) and no era
restriction cures it. Coverage: 73 of 994 gold ACTIVE keys
fired (7.34%) against 13 of 6,514 INACTIVE (.20%) — 37×
the rate on users. FP specimens: 3146_2015 (Laclede Gas),
4904_2017 (American Electric Power), 22198_2009 (Columbus
Southern Power), 30371_2006 (Duke Energy Carolinas),
31978_2018 (El Paso Electric), 37996_2011 and 37996_2023
(Ford Motor), 49648_2011 (Idaho Power) — 73 FP keys in
all: utilities and industrials whose NPNS election prose
sits inside the commodity-programme notes of live cp
books. The election removes elected physical contracts
from derivative accounting; it does not assert the filer
runs no commodity programme, and at the register the
electing filers are the programme's population. FN: 6,501
of 6,514 INACTIVE keys unfired; sibling-fired misses 17.
**Verdict: REDO** — the exclusion's premise is false at
the register: NPNS prose marks a scope election inside a
commodity programme, not the programme's absence, so the
leg refuses the filer's own programme documentation. The
redo's direction: retire the leg from the refuse seat; if
the form prices anywhere, it is as a programme-presence
indicator for the lock side, not as a refusal.

## Coverage account

Cells: 150 counted cells over the three leaves; 147 walk
cells harvested exact, cell-for-cell (cp_ref_noopen
389/389, cp_ref_nothold 2,231/2,231, cp_ref_npns
5,183/5,183; zero hit-error cells); the 3 unharvested
cells are zero-total and stand unwalked under the
zero-cell rule, as do the 75 EX-13-grid cells (counts 0).
Banked 7,803 = counted 7,803 exact. Shard verdicts: keep
0 / redo 3 / augment 0.
