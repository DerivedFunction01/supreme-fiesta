# Draw queue — contract (lane 02 maintains, lane 13 consumes)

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

Population bound (measured at first build, 2026-11-28): the queue's
population is held fixture bodies ∩ panel, and both sides bind. The
fixture store holds 871 10-K cases skewed recent (5 at FY2001; 64 at
FY2025), and the panel covers 37,573 CIKs at ~7 years each with rows
effectively ending 2023 (2024 is a 501-row stub). Most strata
therefore sit **under** the buffer line from the first build — the
depths in the build summary are the population's, not a builder
shortfall, and the slide is the operative fallback for those strata.
The queue deepens structurally when (a) lane 02's pre-2001 capture
lands its store (the pre133 strata, currently empty — the store
holds no pre-2001 bodies), and (b) further fixture bodies are held.
Depths per stratum and per shard are stated in the build summary
beside each refresh and in lane 02's report.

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
