# Seen-pass 1 — reader queue (shards 1–3 complete, 2026-11-29)

**What this is.** The producer/reader split's queue. The stream's
collected filings that the register has not adjudicated were buffered
as span maps, scored by the decision stage (carrier Liquid d1.2 at its
carrying bar 0.70, Jev as rate-limit backup at 0.80), and rolled up
per filing × class. Stage labels are **decision-stage provenance,
never gold**; gold enters only through the blind reads this queue
assigns. Provenance of every figure below: assembly = the priced v6
form (6,398 chars); instrument = Liquid d1.2; bar = 0.70.

**History.** The queue first landed partial (owner direction: land it
while the pass was still scoring — 128 filings, 5,735 spans decided,
$0.2723). The pass has since completed shards 1–3 and this landing is
its full account; the extension to shards 4–7 follows as its own pass.

## Roll-up — the completed pass (shards 1–3)

- Population: 297 unregistered filings, 13,249 spans, **all decided,
  total spend $0.6293, every span carried by d1.2** — the Jev backup
  carried zero spans in the whole run.
- Filings: **158 fully stage-resolved, 139 with residue.**
- Cells (1,485): **294 stage ACTIVE_YE, 974 stage INACTIVE,
  217 RESIDUE** (reader-routed).
- Files: `stage-labels.jsonl` (every cell of the 297, RESIDUE cells
  included — the pass's record), `residue.jsonl` (**open reader stock
  only**: of the 217 residue cells, 83 were resolved by round 1a's
  reads and entered as gold; the 134 standing here, over 84 filings,
  are round 1c's stock), `packets/<cik>_<fy>/packet.txt` (blind
  packets for the 84 open residue filings — body + accession + FY +
  CIK only).

## The CP conflict stratum

`conflicts.jsonl` carries lane 06's 54-entry CP conflict queue as a
stratum of this worklist: each entry names both readings (register
gold vs the panel's cp flag and the tree's keep), its kinds
(panel_vs_gold / tree_vs_gold), and its source. **29 of 54 bodies are
held** and their blind packets are staged under `conflict-packets/`;
the other 25 are named with `body_held: false` and take their reads
when lane 02's bodies land. Resolutions deposit through lane 13 with
the conflict's source named and price back into lane 06's next pass.

## Reader assignments

See `assignments.md`. Yield accounting is per stratum — keepers per
read by source (residue / conflict / unseen-ledger / EXITED draw) —
reported with each deposit round.
