# Lane 07 — era census, prose eras (2026-11-29)

Findings first.

- **ACTIVE_YE and INACTIVE are at the §4 floor (30) in almost every
  prose-era cell; EXITED_YE is below floor in every cell, and CR
  ACTIVE_YE is below floor in both eras.** No prose-shape price fitted
  to an EXITED or CR-ACTIVE cell in these eras is a calibration — it
  is a specimen reading until the hunt populates the cell.
- **Pre-FAS 133 (FY<2001): 287 filings in the current register.**
  ACTIVE/INACTIVE at floor for ir, fx, cp, eq (ACTIVE 123/111/162/31;
  INACTIVE 155/172/115/252). Deficits: EXITED ir 22 short (8), fx 27
  (3), cp 21 (9), cr 30 (0), eq 27 (3); CR ACTIVE 24 short (6).
- **FAS 133 (FY2001–FY2008): 126 filings.** ACTIVE/INACTIVE at
  floor for ir and fx only. Deficits: cp ACTIVE 16 short (14),
  eq ACTIVE 15 short (15), cr ACTIVE 28 short (2); EXITED ir 28 (2),
  fx 25 (5), cp 29 (1), cr 30 (0), eq 29 (1).
- **Hunt order implied by the census (SPEC §7 scarcity form):**
  EXITED_YE as its own stratum in both eras, all classes; then
  FAS 133 cp/cr/eq ACTIVE; then pre-133 cr ACTIVE. INACTIVE needs
  no hunt in either era — it is the paired / feature-negative side
  for selection-symmetry draws, drawn deliberately in its own right.

## Basis and method

- Source: `register/knowns.csv` at HEAD `9959432` (3,514 rows).
- Current register view: last row per (cik, fiscal_year, risk_class)
  wins — 3,015 current keys, 392 keys with superseding history.
  Counts below are current keys, not event rows.
- Eras per SPEC §3: pre-FAS 133 = fiscal_year < 2001;
  FAS 133 = 2001–2008 inclusive. Floor per SPEC §4: 30 adjudicated
  members per state per era (per class, read here — the stricter
  era × class × state reading the lanes price against).
- Register-side counting over `knowns.csv` only; no filing body,
  no EFTS fetch, and no compute script was run on the Muse VM.

## Census — current keys per era × class × state

### Pre-FAS 133 (FY<2001) — 287 filings, 1,435 rows (5 per filing, 1 UNRESOLVED per class in the table below is the same filing set)

| class | ACTIVE_YE | INACTIVE | EXITED_YE | UNRESOLVED | total |
|---|---|---|---|---|---|
| ir | 123 | 155 | 8 | 1 | 287 |
| fx | 111 | 172 | 3 | 1 | 287 |
| cp | 162 | 115 | 9 | 1 | 287 |
| cr | 6 | 280 | 0 | 1 | 287 |
| eq | 31 | 252 | 3 | 1 | 287 |

At floor (≥30): ir ACTIVE/INACTIVE, fx ACTIVE/INACTIVE,
cp ACTIVE/INACTIVE, cr INACTIVE, eq ACTIVE/INACTIVE.
Below floor: every EXITED cell; cr ACTIVE (6).

### FAS 133 (FY2001–FY2008) — 126 filings, 630 rows

UNRESOLVED below folds both register forms: the plain `UNRESOLVED`
and the long-form `UNRESOLVED - …` row for 60714 FY2002 (the
R-B4 named undecidability specimen — its exhibit's financial
statements cannot be obtained in readable form), 1 per class.

| class | ACTIVE_YE | INACTIVE | EXITED_YE | UNRESOLVED | total |
|---|---|---|---|---|---|
| ir | 51 | 71 | 2 | 2 | 126 |
| fx | 37 | 82 | 5 | 2 | 126 |
| cp | 14 | 108 | 1 | 3 | 126 |
| cr | 2 | 122 | 0 | 2 | 126 |
| eq | 15 | 108 | 1 | 2 | 126 |

At floor: ir ACTIVE/INACTIVE, fx ACTIVE/INACTIVE,
cp/cr/eq INACTIVE.
Below floor: every EXITED cell; cp ACTIVE (14), cr ACTIVE (2),
eq ACTIVE (15).

## What this census does not establish

- It does not price any prose shape. Shape prices are the next
  pass (`pricing/lane07-prose-pass1.md`, owed in the lane file),
  priced per era × class against this register basis and the
  panel, in kept / eliminated / carried form.
- Sub-floor cells above are not calibrations and are not closed:
  they are hunt targets, routed through lane 13's queues / draws
  under selection symmetry (SPEC §7), never filled by model
  acceptance alone.
- Conflicts between this lane's era readings and class-lane
  readings (lanes 04/05/06/14/15) are not settled here; they enter
  the register as conflicts through lane 13.
