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

## Population, present basis (register heads, measured 2026-11-29)

The register's evidence form has moved since pass 1: the NU-0 shape is
now carried in the evidence text itself. The audit population is the
chain-head INACTIVE rows whose evidence is looked-and-absent only:
**462 rows in 148 filings** (pass-1 basis: 415 rows / 139 filings; the
growth is register growth, not a definition change).

| era | filings | ir | fx | cp | cr | eq |
|---|---|---|---|---|---|---|
| pre-2001 | 67 | 32 | 34 | 16 | 67 | 50 |
| 2001–08 | 26 | 8 | 9 | 21 | 26 | 19 |
| 2009–12 | 21 | 9 | 12 | 19 | 18 | 18 |
| 2013–18 | 15 | 6 | 9 | 10 | 12 | 8 |
| 2019+ | 19 | 6 | 9 | 17 | 16 | 11 |

Concentration unchanged in shape: pre-2001 is 45% of filings; cr+eq are
270 of 462 rows (58%).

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
