# Table-vocabulary pass 1 — lane 08 (table eras)

Findings first. Over the locally held population (410 register
cells, 82 filings, drafting pre-check only — the priced pass is
the venue fire named below):

- **loc_table is the strongest shape in every era** — the FAS 161
  fair-value/location table carrying a class row with a nonzero
  cell: FAS 161 12/27 ACTIVE at 0/107 INACTIVE fires; offsetting
  4/27 at 1/108; ASU 2017-12 9/25 at 2/113.
- **notional_table is the second shape** — 6/27, 5/27, 9/25
  ACTIVE by era, at most one INACTIVE fire per era.
- **offsetting_table behaves as the eras predict**: dark across
  FAS 161 (0/27 — the presentation postdates the era), 3/27 in
  its own era at 1/108, 3/25 in the ASU era at 3/113, its
  noisiest cell.
- **effects_table is weak as a standalone presence detector**
  (3/27, 0/27, 1/25): the AOCI module's locators price the
  carrying table strictly, by design. Its FAS 161 EXITED fire
  (1/1) and one INACTIVE fire are the named separation limit —
  an effects table stands for prior-year hedges, so the shape
  cannot separate ACTIVE from EXITED without the anchor rule.
- **basis_adj fires nowhere in 410 cells** — eliminated as
  written. The cumulative-basis-adjustment sentence pattern
  prices zero; the ASU-era fair-value-hedge basis vocabulary
  needs specimen-first growth (below).
- **fv_hierarchy** is middling (6/27, 4/27, 2/25), clean on
  INACTIVE, with one ASU EXITED fire (1/2).

Every ACTIVE denominator here is 25–27 per era across classes:
these are specimen readings that verify the machinery and rank
the shapes, not prices. Nothing is kept or eliminated at §4
weight until the fire.

## Design

Population: register heads (latest resolution per cik × fiscal
year × class) in the three eras — FAS 161 FY2009–FY2012,
offsetting FY2013–FY2018, ASU 2017-12 FY2019+ — priced
separately, never pooled. Truth is the register state; each
shape is scored per era × class as a detector: fire rate on
ACTIVE_YE heads (recall), on INACTIVE heads (false-fire), on
EXITED_YE heads (reported separately — a position shape firing
on an exited class cannot separate ACTIVE from EXITED without
the anchor rule). Bodies resolve store-first, then staged
`bodies/<accession>.txt`; a head whose body is not held reports
not_held, never a silent skip. Module: `pricing/table_vocab_score.py`;
data: `pricing/table-pass1-data.json`.

Shapes (each class-targeted — a shape that cannot name its
class has not done its job):

- **loc_table** — a fair-value/location table (caption form from
  the AOCI module) carrying a row that names the class with a
  nonzero amount cell.
- **notional_table** — a table-form span headed by notional
  vocabulary carrying a class row with a nonzero cell.
- **effects_table** — the FAS 161 effects table (either header
  form, via the AOCI module's locators) carrying a row naming
  the class.
- **offsetting_table** — a table-form span headed by offsetting
  vocabulary (gross amounts / amounts offset / net amounts
  presented / collateral) carrying a class row with a nonzero
  cell.
- **basis_adj** — a cumulative-basis-adjustment sentence naming
  the class with a nonzero amount in its window.
- **fv_hierarchy** — a fair-value-hierarchy span (Level 1/2/3)
  carrying a class row with a nonzero cell.

## Seed vocabulary and the scoping correction

Inherited loose from the scoped acct-cik set:
`prefilter_evidence.py` (NOTIONAL_TERMS, FAIR_VALUE_TERMS,
STRICT_FV_HIERARCHY_TERMS, BALANCE_SHEET_LOCATIONS) and
`table_processor.py`'s GROSS_HEADERS (gross amount / gross
recognized), the offsetting era's seed. **Correction to the
lane file's scoping:** `defs/table_definitions.py` carries no
position-table vocabulary — it is table layout machinery
(a text-table builder); the vocabulary home is the two modules
above. The scoping's named gaps are confirmed by measurement:
no cumulative-basis-adjustment vocabulary and no ASU 2017-12
de-designation table shapes exist in any scoped module — both
programme-grown, specimen-first, standing for lane 13's growth
queue; basis_adj's zero-fire price above is that gap measured.

## Drafting pre-check (local, mechanics only)

Population: 1,295 heads in-era; 410 cells scored over bodies
held in the local store; 885 not_held; 0 unresolved heads (the
current heads are all resolved). Runtime ~3 s of CPU per body
after two equivalence-proven restructurings (per-body shared
span index, effects location, segmentation and candidate
caches; population, tally and every per-record fire identical
across all three versions).

Per era × class detail is in the data file. The era-pooled
shape account is the findings above; the per-class texture
worth naming: FAS 161 cp is loc_table's best cell (4/5 ACTIVE,
0 INACTIVE fires) and ASU ir its broadest (loc 5/11, notional
6/11); eq is thin everywhere in the held population (ACTIVE
denominators 1–5), so no eq shape is ranked on this pass.

## LIBOR-transition specialist set (drafting pre-check)

The set's question is the owed item's own: is benchmark-reform
language context, feature, or evidence? Six families, each
scored raw (anywhere in the body) and gated (within 600
characters of a derivative stem), per era × class, over the
same held population (module `pricing/libor_score.py`; data
`pricing/libor-pass-data.json`). Drafting readings:

- **Era concentration is total.** The reform families —
  cessation, fallback, asc848, transition — fire only in the
  ASU 2017-12 era in the held population: zero hits across FAS
  161 and offsetting. SOFR alone shows a late-offsetting
  shoulder (1/27 ACTIVE, 4/108 INACTIVE) as a rate named in
  debt prose before the reform vocabulary arrives.
- **libor_any is context in every era** — raw ACTIVE 26/27,
  24/27, 19/25 against INACTIVE 58/107, 61/108, 55/113: a rate
  mention tracking floating-rate debt, not reform and not use.
- **The reform families price as ir features in the ASU era.**
  Gated, for ir: cessation 4/11 ACTIVE at 0/16 INACTIVE,
  transition 6/11 at 0/16, asc848 3/11 at 0/16, fallback 2/11
  at 0/16 — in this population they fire only on users. For
  fx, cp, cr, eq the same families fire on INACTIVE heads as
  often as on ACTIVE (the language rides the firm's LIBOR
  debt, not a derivative), so there they are context.
- **sofr follows the rate, not the reform**: ASU-era raw 16/25
  ACTIVE against 48/113 INACTIVE pooled, but gated ir 8/11 at
  0/16 — as a successor rate standing inside derivative prose
  it joins the ir feature set; elsewhere it is a rate mention.

Nothing in the set prices as standalone evidence at drafting
weight; the ir×ASU feature reading is the set's finding, and
the priced fire confirms or overturns it on the full
population, behind the same capture as pass 1.

## QUERY-TREE-PLAN Tier 1 fallback (drafting pre-check)

Tier 1 is the Campbell boolean: USER_ANY (ACTIVE_YE or
EXITED_YE in the register) against NOT_ACTIVE_IN_YEAR, no date
anchoring — the tier an era ships where Tier 2 cannot be
priced. Detector: pass 1's table-shape union for the class,
OR a prose form — a sentence naming the class with a
derivative stem (module `pricing/tier1_score.py`; data
`pricing/tier1-pass-data.json`).

- **Prose v1 (class name + stem alone) does not price.** Its
  recall is perfect (82/82 USER_ANY heads) but it false-fires
  on 65–73% of INACTIVE heads per era — INACTIVE filings
  discuss derivatives in risk-factor, policy and permission
  prose, and for cr/eq nearly every non-user carries such a
  sentence (eq FAS 161: 26/26).
- **Prose v2 (the register's distinctions in sentence form)
  prices.** Requiring a use/position verb and excluding
  modal/permission frames and non-use negations (R-B8/R-B6):
  recall holds at 80/82 (one ASU eq head and one offsetting
  ir head lost to the discipline, named here as its price),
  and INACTIVE false-fires fall to 21/107 (FAS 161), 21/108
  (offsetting), 28/113 (ASU).
- **Per-class adoption at drafting weight.** ir: the boolean
  is clean in the ASU era (12/12 at 0/16) and strong in the
  other two. fx: strong in all eras (false-fires 1–3 per
  era). cp: strong (1–6). eq: usable with noise (4–8 per
  era). cr: the weakest cell in every era (8–12 false-fires)
  — credit-derivative market prose in non-users is the
  residue the fire must re-price at full weight before cr's
  fallback ships on this form.
- The table form alone is the precision floor: false-fires
  1/107, 1/108, 4/113 pooled, at partial recall (16/28,
  10/27, 15/27) — the prose form is what buys the recall,
  and v2 is the price of buying it honestly.

## The priced pass (venue fire)

The fire runs `table_vocab_score.py` venue-side over the full
in-era register population, with bodies staged for the 885
not_held heads in the accession-verified form (the AOCI
assembly's staging note: a staged body prices a cell only as
the row's accession document; a shell under the key reports
not_held, never a scored zero). Placement spreads across the
fleet in the standing form; the module's per-body cost sizes
the run. Kept/eliminated/carried per era × class is entered
here on the fire's record, at §4 weight where the population
carries it.
