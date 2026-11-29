# Lane 02-harvest-store — Harvest and store

Goal: Unfiltered EFTS hit store, cap-partitioned, document-set aware (EX-13 partition).

Owns all raw-filing capture end-to-end (thread-bound, owner ruling 2026-11-28): the post-2001 EFTS harvest and the pre-2001 fixture acquisition (harvest/pre2001-fixtures.md, manifest harvest/pre2001-draw.csv) are this lane's tasks, executed via venue routes — never detached venue jobs.

Capture route (owner, 2026-11-28): fixture capture itself can run on Colab — harvest/capture-shaped work is a named load for the standard sessions. The form: SQL for the queries, compute-bound work minimized or done lightly — capture is fetch, store, and light shaping; anything that turns compute-bound gets re-shaped into a query or moved to a strong venue (MSI/hp) rather than growing on a standard session. Local venues remain available for capture when free; the standard-session route is what keeps capture from queueing behind compute work.

**The batch work is sharded, never single-venue** (owner, 2026-11-28): the draw queue this lane maintains for lane 13, and the extraction/counting step that serves it, are built shard-ready — queue rows carry a shard key and the extraction/counting job takes a shard selector, so MSI, hp-envy, and multiple standard Colab sessions work disjoint shards of the same queue concurrently. A batch never has to be 10 filings in one venue; lane 13's effective batch size rises by adding shards and sessions, not by lengthening a run.

**EFTS queries and sets ride the same route, preemptively** (owner, 2026-11-28): the post-2001 harvest's flat leaf queries and their hit sets can be sent to the standard sessions ahead of need — the harvest does not wait for a consumer to ask. Leaves stay flat per the query-tree plan (nesting is local set algebra over the stored sets), sets are stored unfiltered (filtering is the cascade's attribute layer, never a harvest gate), and count-first cap partitioning applies per leaf × period as designed.

Standing rules: SPEC.md S7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and S8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

## Progress log

- 2026-11-28 ~21:57 EST — Lane stood up. Route: Colab standard session teal-delta-62 (lease live, shape cpu, idle) via `bin/venue-run`, caller `derivative-user:lane-02`. Work order: (1) pre-2001 capture — slice of 25 first, then the full 500 in one resumable fire; (2) ADM EX-13 (accession 0000007084-02-000017); (3) EFTS leaf harvest — leaf list derived from battery core bases + worked shapes + the priced pass-1 build-ready sets, count-first (year pre-pass, split quarter→month→week over the 8,000 margin), hit sets unfiltered to `store/efts/`. Pre-2001 store mirrors the edgar fixture schema (cases + body_blobs, zstd) so mining/adjudication tooling reads both stores identically; CIK × fiscal-year join keys ride the tracked capture manifest.
- 2026-11-28 ~22:15 EST — Fires live: ADM EX-13 `derivative-adm-ex13-20261129T030051Z` and pre-2001 slice (25) `derivative-pre2001-capture-20261129T030524Z`, both on teal-delta-62 (caller registration accepted cleanly — the lane-04 mint works for Colab fires). Added deliverable (owner, via main): the lane-13 stratified draw queue, computed venue-side — builder fired on local-main as `derivative-draw-queue-20261129T031245Z` against the sha-verified venue copy of the fixture store; output lands at `register/draw-queue.csv` with its contract in `register/draw-queue.md` (buffer ≥20/stratum, refresh at the buffer line, rounds ordering for the sliding window). EFTS job staged (91 leaves) and fires once the slice clears, to keep the session's aggregate SEC rate inside fair access.

## Document-set capture owed

Exhibits that a register look routed here because the delegating primary is held but its EX-13 is not (register/CORE.md, document-set rule). Capture targets alongside the pre-2001 draw:

- **CIK 7084 (ADM), FY2002, accession 0000007084-02-000017** — EX-13 exhibit: "Portions of annual report to shareholders incorporated by reference" (annual shareholders' report for the year ended June 30, 2002; Item 15 exhibit (13) of the 10-K, primary adm10k02.htm). The primary names the exhibit descriptively only, no filename; not held in any local fixture store, catalog snapshot, or the bulk submissions archive (hunted 2026-11-28, lane 13 owner-correction look). Owed so the register's three UNRESOLVED rows for ADM FY2002 (ir/fx/cp) can be adjudicated from the exhibit.
