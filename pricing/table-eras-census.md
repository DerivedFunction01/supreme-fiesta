# Lane 08 — Era census: register basis for the three table eras

**Findings first.** At HEAD (`e1e9a04`; `register/knowns.csv`, 3,515 rows,
3,015 current heads — last row per CIK × fiscal year × class), **no
era × class × state cell in this lane's three eras stands at the §4
floor of 30 except two**: FAS 161 ir ACTIVE_YE (30, exactly at floor)
and FAS 161 ir INACTIVE (65). INACTIVE is the deep side in the two
later eras (25–46 per class); ACTIVE_YE and EXITED_YE are thin
everywhere — ACTIVE_YE peaks at 15 outside the FAS 161 ir cell, and
EXITED_YE never exceeds 5 in any cell (offsetting fx/cp/cr and ASU-era
fx/cr stand at 0). Every price this lane takes on these bases is
therefore a specimen reading under the thin-cell rule (SPEC §7),
never a calibration, until the hunt populates the cells; the hunt
order is the census's own output (below).

Basis: current heads only (superseded rows excluded by chain-head
selection), fiscal year as keyed in the register, eras per SPEC §3.
UNRESOLVED heads in these eras: 0 in every cell.

## FAS 161 era (FY2009–FY2012) — 100 filings

| class | ACTIVE_YE | INACTIVE | EXITED_YE |
|---|---|---|---|
| ir | **30** | **65** | 5 |
| fx | 25 | **72** | 3 |
| cp | 9 | **90** | 1 |
| cr | 7 | **93** | 0 |
| eq | 10 | **90** | 0 |

## Offsetting era (FY2013–FY2018) — 41 filings

| class | ACTIVE_YE | INACTIVE | EXITED_YE |
|---|---|---|---|
| ir | 15 | 25 | 1 |
| fx | 12 | 29 | 0 |
| cp | 7 | 34 | 0 |
| cr | 3 | 38 | 0 |
| eq | 4 | 36 | 1 |

## ASU 2017-12 era (FY2019+) — 49 filings

| class | ACTIVE_YE | INACTIVE | EXITED_YE |
|---|---|---|---|
| ir | 15 | 31 | 3 |
| fx | 15 | 34 | 0 |
| cp | 2 | 46 | 1 |
| cr | 3 | 46 | 0 |
| eq | 8 | 40 | 1 |

Bold = at or above the §4 floor of 30.

## What the census prices and orders

- **The table-vocabulary pass (owed, lane file) prices against a
  one-sided basis in every era:** INACTIVE depth is real (the
  position-table *absence* side can be priced), ACTIVE_YE depth is
  not — a kept-side price on 2–15 specimens per cell is a spotting
  reading, stated as such in the pass report.
- **Hunt order for this lane's draws** (SPEC §7 scarcity order applied
  to these cells): CP and CR ACTIVE_YE first (2–9 per era), then EQ
  ACTIVE_YE, then EXITED_YE as its own stratum in all three eras
  (notably the five zero cells), then FX/IR ACTIVE_YE toward the
  floor. Draws ride the era's own table vocabulary — FAS 161
  location-table captions, offsetting gross/net captions, ASU-era
  basis-adjustment sentences — under the standing NEAR-over-anchor
  form with selection symmetry.
- **The offsetting era is the thinnest basis overall** (41 filings
  against 100 / 49): its gross/net shapes price on the smallest
  sample of the three eras, and its census share is itself a draw
  target — offsetting-era filings of any state deepen every cell.

## AOCI joint item — specimen set and pass shape (lanes 08/09/10)

The R-D2 v2 mechanical signature (A1∧A2∧A3(∧A4), `pricing/term-pass1.md`;
R-D2 v2 in `register/RULES.md`) prices over linearized table text.
From this seat, the specimen set is:

- **Residue positive:** Darling Ingredients 916540 FY2012, ir —
  swaps discontinued and settled Dec 2010, $260k AOCI reclassification
  in FY2012, no ir row in the current fair-value tables (register
  head: EXITED_YE). A1 fires (nonzero reclassification row), A2 fires
  (zero current-period ir OCI recognition), A3 fires (no current
  table row); A4 fires (runoff over the original term ending
  Apr 2012).
- **Live-AOCI negative, same filing:** Darling 916540 FY2012, cp —
  the BBP programme's live designated hedges (natural gas swaps, corn
  options) with live AOCI mechanics and an estimated $0.3M
  reclassification in the same body (`pricing/boil-pass1.md`). A2 and
  A3 fail by construction (nonzero recognition; current table rows
  present). This is the separating pair the phrase forms could not
  separate: one filing, both sides.
- **Enlarged-panel AOCI rows:** the enlarged panel's AOCI-carrying
  spans as they stand in lane 09/10's bases, added to the set at the
  joint pass's assembly, each named in the joint report.

Pass shape (this lane's table side): a venue body pass over the
specimen bodies — no EFTS fetch or compute on the Muse VM — reading
each filing's linearized tables in reading order, captions kept
(R-S2), and scoring A1 (reclassification-out row naming the class
instrument, nonzero current-period amount), A2 (recognition row
zero/dashed or absent where the reclassification row stands), A3
(class row absent or zero across the current column of the
fair-value/location table, or no such table), A4 (stated runoff end)
per class. Kept / eliminated / carried reported per specimen × class
in the joint report; lane 09 carries the share/boilerplate side,
lane 10 the termination side.
