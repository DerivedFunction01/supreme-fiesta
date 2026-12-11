# Lane 11 — Blind re-read audit, wave 2 (staged specification)

Author: lane 11, as the audit spec's author (`pricing/nonuse-audit-spec.md`).
Execution: lane 13, in its rotation, when its queue allows. This document
stages the wave; it does not commission reads by itself.

## Why a second wave, and what wave 1 settled

The standing spec's rotation clause: the audit repeats on fresh draws
until every era's NU-0 false-negative rate is priced. Wave 1 (lane 13,
2026-11-29) returned **0 false negatives** over its 40-filing draw —
a priced zero at wave-1 resolution, not a priced rate per era × class
cell: most cells sat under the 30-row verdict floor and reported
intervals, per the spec's own honesty rule. Wave 2 holds the design
constant so the two waves' rates pool: same quotas, same protocol,
same instrument check, fresh filings only.

## Population, present basis (register heads, measured 2026-11-29; basis corrected same day)

The register's evidence form has moved since pass 1: the NU-0 shape is
now carried in the evidence text itself. The audit population is the
standing spec's definition unchanged — chain-head INACTIVE rows with
`read.coverage=whole` whose evidence is looked-and-absent only —
applied to the present register: **419 rows in 141 filings** (lane
13's independent variant count of the same population: 420/141; the
one-row difference is a boundary row whose attestation form the two
counters read differently, immaterial to the draw).

| era | rows | ir | fx | cp | cr | eq |
|---|---|---|---|---|---|---|
| pre-2001 | 199 | 32 | 34 | 16 | 67 | 50 |
| 2001–08 | 67 | 7 | 6 | 17 | 22 | 15 |
| 2009–12 | 69 | 9 | 10 | 16 | 17 | 17 |
| 2013–18 | 38 | 4 | 7 | 9 | 11 | 7 |
| 2019+ | 46 | 2 | 7 | 12 | 15 | 10 |

Concentration unchanged in shape: pre-2001 is 47% of rows; cr+eq are
266 of 419 rows (63%).

Basis note, recorded because the two seats' first counts diverged and
the divergence is priced here: the evidence-shape superset (NU-0
evidence text, no coverage condition) is 462 rows / 148 filings; the
43 rows carrying the shape with no whole-coverage attestation in any
recorded form are not audit population — they belong to the
coverage-backfill rotation (the lane file's owed item), exactly as
the standing spec excludes unattested rows. The pass-1 table
(415/139) is a frozen basis, not the definition: several cells have
since *shrunk* under correction (e.g. 2013–18 cr 14 → 11 on this
basis), which a frozen count cannot represent. Wave comparability is
a property of the definition, which is identical across waves; the
draw is taken from the present population under that definition,
with wave 1's audited filings excluded.

Excluded, as in wave 1: partial-coverage rows (capped UNRESOLVED by
R-B3); rows whose INACTIVE rests on an express form (NU-1/NU-2 — they
are the control pool, not the sample); and **every filing audited in
wave 1** — the rotation rule bars re-audit until the population is
exhausted, and wave 1's draw is named by lane 13's wave-1 run record.

## Sample

- **40 NU-0 filings**, era quotas identical to wave 1 (pre-2001
  oversampled against its share, floor of 5 per era): pre-2001 **16**,
  2001–08 **7**, 2009–12 **6**, 2013–18 **5**, 2019+ **6**.
- Within an era, cr/eq-carrying filings drawn preferentially until at
  least **60% of the sample carries a cr or eq NU-0 row**; the quota
  then fills at random from the era's remaining eligible filings.
  Draw by accession from `register/knowns.csv` heads, seed recorded in
  the run record; an unobtainable body is replaced by the next draw in
  the same era and the replacement named (R-B4 document-set rule).
- **12 positive controls**, interleaved blind in the same queue: 6 from
  present NU-1-form whole-coverage filings, 6 from NU-2-form
  whole-coverage filings, era-spread where the pools allow.

## Protocol

The standing spec's blind protocol carries unchanged: body + accession
+ fiscal year-end anchor only; whole read in order, then the stem
sweep; five-class deposit with `read.coverage` attestation before any
comparison; comparison by the audit lane after deposit; every
disagreement resolved against the original source by a second look,
never averaged; the instrument check voids the wave on a missed
control statement, and control results report before sample results.

One addition, priced by the wave's own reads at no extra cost: the
comparison pass also records agreement on the **dedesignated flag**
per class row. Wave 1's spec predates the dedesignation corrections
(Progress Energy FY2000 cp); the flag now carries register weight and
the audit prices it on the same deposits.

## Price and reporting

- Work unit: **52 whole-document reads** (40 sample + 12 control),
  each a five-class deposit — the entire price of the wave; body
  retrieval for any drawn filing not already held rides lane 02's
  ordinary form.
- The wave reports: control outcome first (pass/fail per control,
  named); false-negative count and rate per era × class over NU-0
  rows with denominators, pooled with wave 1 where the design matches
  (it does, by construction) and per-wave alongside; dedesignated-flag
  agreement rate; every corrected register row by superseding id; and
  the residual — cells still unpriced at the pooled sample size, named
  for wave 3's rotation.
- A priced rate above zero in any era × class cell re-opens recall
  priced against that cell, per CORE.md item 5 — unchanged from the
  standing spec.
