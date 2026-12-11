# Lane 11 — Blind re-read audit spec (pass-2 deliverable)

Purpose: price the register's own false-negative rate on INACTIVE
(CORE.md adjudication protocol item 5). The audit population is the shape
pass-1 showed carries the register's INACTIVE mass with no explicit form:
**NU-0 looked-and-absent**. Until this audit runs, every recall figure
priced against the register is provisional (CORE.md).

## Population (measured, pass-1 basis)

Chain-head INACTIVE rows with `read.coverage=whole` whose evidence is
looked-and-absent only: **415 rows in 139 filings**.

| era | rows | ir | fx | cp | cr | eq |
|---|---|---|---|---|---|---|
| pre-2001 | 192 | 30 | 33 | 16 | 66 | 47 |
| 2001–08 | 63 | 5 | 6 | 16 | 20 | 16 |
| 2009–12 | 65 | 9 | 10 | 15 | 15 | 16 |
| 2013–18 | 46 | 5 | 8 | 9 | 14 | 10 |
| 2019+ | 49 | 2 | 7 | 12 | 16 | 12 |

Concentration, as commissioned: pre-2001 is 46% of rows; cr+eq are 232 of
415 rows (56%). Filings carry 1–5 NU-0 classes (19 filings carry all five;
the audit read is per filing, the verdict per class row).

Excluded: the 55 INACTIVE heads with no `read.coverage` key (pre-protocol
rows) — they are a backfill debt, not an audit population; partial-coverage
rows are capped UNRESOLVED by R-B3 and never enter.

## Sample

- **40 NU-0 filings**, era-quota'd with pre-2001 oversampled against its
  population share and a floor of 5 per era: pre-2001 **16**, 2001–08 **7**,
  2009–12 **6**, 2013–18 **5**, 2019+ **6**.
- Within an era, draw filings carrying cr or eq NU-0 rows preferentially
  until at least **60% of the sample carries a cr or eq NU-0 row**; then
  fill the quota at random from the era's remaining NU-0 filings. Draw is
  by accession from `register/knowns.csv` heads, seed recorded in the
  audit run record; a drawn filing whose body cannot be obtained is
  replaced by the next draw in the same era and the replacement is named
  (document-set rule R-B4 applies: a delegating primary routes to its
  EX-13, and only an unobtainable exhibit excludes).
- Expected yield ≈ 120 NU-0 class rows (sample filings average ~3 NU-0
  classes), each era ≥ 15 rows — enough to price a false-negative rate
  per era at the resolution the register's floor rule asks (≥30 per state
  per era is the verdict floor; the audit prices a *rate*, and eras under
  30 rows report their interval honestly rather than a point claim).
- **12 positive-control filings**, interleaved blind in the same work
  queue: 6 drawn from NU-1 whole-coverage filings (pass-1 pool: 82 whole
  rows) and 6 from NU-2 whole-coverage filings (53 whole rows), era-spread
  where the pools allow. Controls are indistinguishable from sample
  filings in the reader's queue.

## Blind protocol

1. The reader receives, per filing: the body (document set, per R-B4),
   accession, and the fiscal year-end anchor. Nothing else — no register
   row, no evidence string, no pass-1 `nonuse` tag, no panel reading, no
   first verdict, no indication whether the filing is sample or control.
2. The read follows CORE.md protocol items 1–3 unchanged: whole read in
   order (known-empty items excepted), then the over-broad stem sweep;
   the reader deposits a verdict per class (all five, per the
   whole-document core rule) with `read.coverage` attestation and an
   evidence locator, **before** any comparison is shown.
3. Comparison happens only after deposit, by the audit lane (not the
   reader): per class row — agree / false-negative (register INACTIVE,
   audit finds ACTIVE_YE or EXITED_YE evidence) / false-positive-direction
   (register non-INACTIVE, audit finds none — possible only on controls'
   non-target classes) / unresolved-with-reason.
4. Every disagreement is resolved against the original source by a second
   look (lane 13's form): the register row stands corrected by superseding
   entry, stands confirmed, or is recorded ambiguous — a disagreement is
   never averaged away.
5. **Instrument check:** if the audit reader misses the explicit
   statement on any control filing's tagged class (returns non-INACTIVE,
   or INACTIVE without locating the statement), the audit instrument has
   failed, not the register: the wave's NU-0 verdicts are void, the
   reader/protocol defect is named, and the wave re-runs with a fresh
   reader. Control results are reported before sample results, always.

## Price and reporting

- Work unit: 52 whole-document reads (40 sample + 12 control), each with
  a five-class deposit. This is the entire price of the wave; there is no
  venue compute beyond body retrieval for any drawn filing not already
  held (retrieval in lane 02's ordinary form).
- The wave reports: control outcome (pass/fail per control, named);
  false-negative count and rate per era × class over NU-0 rows, with the
  denominator per cell and an interval where the cell is small; every
  corrected register row by superseding id; and the residual — cells whose
  rate remains unpriced at this sample size, named for the next rotation.
- Rotation: the audit repeats on fresh draws (no filing re-audited until
  the population is exhausted) until every era's NU-0 false-negative rate
  is priced. A priced rate above zero in any era × class cell re-opens
  recall priced against that cell, per CORE.md item 5.
