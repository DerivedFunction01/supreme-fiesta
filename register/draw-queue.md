# Draw queue — contract (lane 02 maintains, lane 13 consumes)

**SUPPLY CLOSED (owner's ruling, 2026-12-09).** New supply is closed:
refresh #17's queue (seed 202612096) is the last queue of record, and its
unconsumed rows (81–500) are never drawn. The further draws priced on
that queue — t264, t265, t266, t267 — are struck/void and do not issue,
and refresh #18 does not issue. The last draw is t263; its claiming
coverage is the last claiming act. The only countermand form is the
owner's own word.

`register/draw-queue.csv` is the precomputed stratified draw queue for
lane 13's continuous gold build. Lane 13's batches consume it
top-down (skipping CIK × fiscal years already in `knowns.csv`)
instead of drawing inside the run. Built venue-side by lane 02
(`harvest/build_draw_queue.py`: the oracle panel joined to the held
10-K fixture store on CIK × fiscal year; FY from report_date under
the Compustat convention; `join_shift=-1` marks rows whose panel
year sits one under the report-date fiscal year — an FYE-convention
edge, flagged, never silent).

## Strata and ordering

Strata are era × panel reading. Eras: pre133 (FY≤2000), fas133
(2001–2008), fas161 (2009–2012), offsetting (2013–2018), asu2017
(2019+). Readings: flags_no_rollup (panel user=0 with a class flag
set), user_no_flags (user=1, no class flags), user_flags, nonuser.

The queue is ordered in repeated **rounds**: each round walks eras
in order and, within an era, readings in the adjacency order
flags_no_rollup → user_no_flags → user_flags → nonuser, emitting
2 candidates per disagreement stratum (flags_no_rollup,
user_no_flags) and 1 per other stratum, in seeded random order
within the stratum. Top-down consumption therefore yields batches
stratified across era × reading, weighted to disagreement shapes;
and a **slide** stays local: a short stratum's neighbours in the
round are its own era's adjacent readings first, then neighbouring
eras (the sliding-window rule). Only a queue that cannot produce 10
at all stops a batch; a batch that cannot be filled to its full
shape from the queue is a queue defect, reported as such — never a
reason to draw in-run or ship a partial shape.

## Buffer and refresh

Buffer line: **20 unconsumed, unregistered candidates per active
stratum** (two full batches' worth). Lane 02 refreshes the queue
when any stratum's remaining depth (queue rows for the stratum,
minus rows consumed or since registered) falls to the buffer line —
the refresh is owed before the next batch needs it, not at
exhaustion. A refresh rebuilds from the then-current panel, fixture
store, and register, with a new recorded seed.

Population bound (first build measured 2026-11-28; present state
restated 2026-12-09): the first build's population was held fixture
bodies ∩ panel, and both sides bound — most strata sat under the
buffer line and the slide was the operative fallback. The queue of
record is now the seventeenth refresh (2026-12-09; 500 rows; era allocation
pre133 116 / fas133 167 / fas161 65 / offsetting 84 / asu2017 68;
seed 202612096), drawn from the full eligible pool order (246,271
drawable cells over the oracle panel of record, `data/oracle/
derivatives_data.parquet`, 261,481 CIK × year cells) with the
designated union's keys folded into prior-designated entire.
Consumption runs in two forms against the same exclusions: the gold
cron's batches off this queue, and the tranche cadence — oracle-frame
tranches drawn from the pool order behind the queue, designated
across the reading lanes by the standing rotation, each draw's
exclusions updated to the register face at draw time. Depths per
stratum and per shard are stated in the build summary beside each
refresh and in lane 02's report.

## Shards

Shard scheme: **`shard = cik mod 8`**, assigned at queue build
(column `shard`, 0–7). A firm's years share its shard. The
extraction/counting step takes a shard selector (a set of shard
ids): several venues/sessions work disjoint shards of the same
queue concurrently with no consumer collision, and lane 13's batch
size rises by adding shards/sessions rather than by lengthening any
single run. Consumption bookkeeping (which queue positions are
consumed) is per queue file version; a refresh renumbers positions
and restates depths, and consumers skip registered CIK × years
regardless.
