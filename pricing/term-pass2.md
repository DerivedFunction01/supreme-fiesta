# Termination pass 2 — the combination priced over bodies (lane 10)

**Findings first.** (1) The pass-1 combination does **not** transfer
to bodies at sentence scope in its evidence-string shape: over held
bodies it reads **8/13 EXITED, 126/204 ACTIVE, 177/668 INACTIVE** —
the false volume is carried by two legs whose body forms are far
looser than their evidence forms (S3 and causation, below). Pass 1's
12/15 at 0/73 was a price over *reader-extracted evidence*; the body
price is a different instrument and it says so. (2) The core leg
transfers: **S1 ∧ closure reads 6/13 EXITED at 10/668 INACTIVE**
(60/204 ACTIVE — partial-closure books, the event-spot reading of
pass 1). Closure alone: 7/13 EXITED at 13/668 INACTIVE. (3) **S3 as
a body detector is eliminated at this form**: standing alone it
fires on 121 INACTIVE and 40 ACTIVE cells and adds **zero** EXITED
cells beyond the other legs — its pass-1 value was an artefact of
evidence scope (the reader's extracted comparative text), not of
the comparative shape in a whole body. (4) **Causation's body form
(3-sentence window) does not separate**: it fires on 98 ir cells
across all three states; inside the EXITED set it carries
1474903/2022+2023, 30697/2008, 916540/2012 and 16040/2000, but as a
body leg it is a context surface, not a spot — its priced form
remains the evidence-string pair of pass 1. (5) **The leaf-gap reach
is measured, and it is zero on the EXITED side**: replacing closure
with its EFTS-buildable form (bare clos-/exercis- stems removed)
leaves EXITED at 8/13 and INACTIVE unchanged; `bare_only` cells
(filings whose only closure surface is a bare stem) number **0
EXITED, 0 INACTIVE, 8 ACTIVE** — all pre-133 (cp 7, fx 1). The
combination-with-nb reads 8/13, 123/204, 177/668 against the full
form's 8/13, 126/204, 177/668: the EFTS leaf set loses no EXITED
recall to the clos-/exercis- gap on held bodies; the gap's reach is
ACTIVE partial-closure spotting in the pre-133 era. (6) The
attestation surface stays a read act at body level too:
none_anchor fires on 1/13 EXITED, 3/204 ACTIVE, 5/668 INACTIVE —
sentence-scope none+anchor is rare in whole bodies, exactly the
scarcity that made bolting it on collapse pass 1's form.

Run of record: `derivative-term-pass2-20261129-20261130T004901Z`,
local-hp (hp-envy — the light venue at the fire's measure), caller
`derivative-user:lane-10`, exit 0; bodies store SHA-verified in
run.sh (58851d15…). Script `pricing/term_pass2.py`; data
`pricing/term-pass2-data.json`. Scope line as commissioned: **no
10-Q leg** — the population is the adjudicated annual filings'
bodies; the no-trace specimens are named in §3 for the sensitivity
question, not built into a stratum.

## 1. Population and form

Register heads at fire time: 3,015 cells. Held-body cells: **890
over 176 filings** (the regbodies store's cases ∩ register heads —
the pass-3 probe's population form, extended to the v1 legs).
EXITED cells held: **13 of 15**; the two not held are
1179929/2010/ir (the rights-settled residue) and 3673/1999/ir (the
terse dated closure) — neither body is in the store, so both stay
priced only on their pass-1 evidence readings. Five cells in the
population carry a prose UNRESOLVED state string (a register note
in the state field); they are counted in the population and in no
state row. Legs are sentence-scope over the linearized body
(to_text, SPEC §2 form), class-anchored per the seed account's form
grammar; era bands per SPEC §3. Every era × class EXITED cell here
is sub-floor (max 2) — specimen readings throughout, per the
standing rule.

## 2. Leg prices over bodies (kept / eliminated / carried)

| leg (body form) | EXITED /13 | ACTIVE /204 | INACTIVE /668 | disposition |
|---|---|---|---|---|
| anchor present | 12 | 179 | 64 | context |
| S1 (in-year, class-anchored) | 8 | 136 | 28 | kept as context leg |
| closure (full set) | 7 | 75 | 13 | kept |
| closure_nb (EFTS-buildable) | 7 | 67 | 13 | kept — the leaf form |
| S1 ∧ closure | 6 | 60 | 10 | **kept — the body core** |
| S1 ∧ closure_nb | 6 | 53 | 10 | kept — leaf-reachable core |
| S3 (comparative disappearance) | 3 | 66 | 136 | **eliminated as a body detector** (adds 0 EXITED alone) |
| completion (eq) | 1 | 0 | 3 fires are INACTIVE cells* | carried — evidence form only |
| causation (ir, 3-sent. window) | 5 | 46 | 47 | **eliminated as a body leg at window form** — context surface |
| none_anchor | 1 | 3 | 5 | carried — read attestation, not a leg |
| **combination (full)** | **8** | **126** | **177** | superseded by the minus-S3 reading |
| **combination minus S3** | **8** | **86** | **56** | the body price of record |
| combination_nb minus S3 | 8 | 79 | 56 | the leaf-reachable body price |

*completion body fires: 60667/2024/eq EXITED (kept), plus
3000/2000, 863110/2019, 99780/2020 as INACTIVE cells — the body
form's ASR-token leg fires on repurchase-programme prose in
non-ASR filings; the pass-1 evidence form (completed + ASR anchor
in the reader's evidence) read 2/15 at zero false and stands as the
priced form.

Reading of the table. The body price separates the combination
into what survives whole-body scope and what was evidence-scope
all along. S1 ∧ closure is the surviving core — and its INACTIVE
cost (10) concentrates where pass 1 said it would: books with real
in-year activity and a real closure sentence whose class the
reader resolved INACTIVE on the anchor leg (the conjunction spots
the event; the verdict still needs the read). S3 and causation do
not survive: both were priced in pass 1 over text a reader had
already scoped to the class's evidence, and at body scope their
shapes (comparative columns; payoff-near-closure windows) occur in
ordinary live and non-user books at rates that swamp the EXITED
signal. They return to their pass-1 status — evidence-string legs,
usable where a reader or a scoped extraction supplies the scope —
and are eliminated as whole-body detectors. That is a form
elimination, not a theory elimination: the occurrence modes stand
in the seed account; their body detectors at these forms do not.

## 3. The five EXITED misses, and the no-trace specimens

Combination misses among the 13 held EXITED cells:

- **16040/1997/eq** — no class anchor anywhere in the body under
  the pass-2 anchor set (anchor=false, every leg dark). The exit is
  invisible to the anchor grammar itself.
- **19704/2000/ir, 3000/1999/cp, 42888/2002/fx** — anchor present,
  no leg fires: the terse-exit shape at body scope (the closure
  lives in a form none of the legs carry — 3673's "terminated in
  June 1999" is the same shape in the unheld residue).
- **26172/2016/eq** — S1 fires, closure dark, completion's body
  form misses: the ASR completed in-year, but the body's completion
  surface does not match the (completed|finalized) + ASR-anchor
  window — the evidence form caught it in pass 1 from the reader's
  extract.

Under the coordinator's scope line these are named as **specimens
for the sensitivity question**: four of the five (16040/1997/eq;
19704/2000/ir; 3000/1999/cp; 42888/2002/fx) carry no closure or
completion surface in the 10-K body under any pass-2 form — if an
intra-year round trip or a terse annual note is all the 10-K
carries, these are the filings on which a 10-Q sensitivity would
have to be priced. They are priced here as specimens (4 of 13 held
EXITED cells dark at body scope); no stratum is built.

## 4. Era × class (EXITED cells; all sub-floor, specimen readings)

EXITED kept by the minus-S3 combination, by cell: pre133/ir 1/2,
pre133/cp 1/2, pre133/eq 0/1, f133/ir 1/1, f133/fx 1/2, f161/ir 1/1,
offsetting/eq 0/1, asu2017/ir 2/2, asu2017/eq 1/1 — total 8/13.
The full era × class × state table stands in the data file
(`summary.by_era_class`). Two era notes: the bare_only reach is
entirely pre-133 (cp 7, fx 1, all ACTIVE) — the clos-/exercis- gap
is a pre-133 partial-closure phenomenon on this population; and
asu2017/ir INACTIVE carries the combination's worst cell rate
(15/19 with S3, driven by S3's body form) — the minus-S3 reading
is the one that travels.

## 5. What pass 2 discharges and what it leaves

Discharged: the term v1 **body price** owed item — the combination
priced over bodies per era × class with run ID, the leaf-gap reach
measured (zero EXITED cost; pre-133 ACTIVE spotting only), and the
no-10-Q scope line executed with its specimens named. Carried
forward, unchanged in kind: S3 and causation as evidence-string
legs (their body forms eliminated here); completion's evidence
form; the AOCI mechanical price (joint 08/09 — coordination opened
with lane 08 at its staffing, this date); the EXITED hunt draw's
blind-read return, on which trigger (b) settles.
