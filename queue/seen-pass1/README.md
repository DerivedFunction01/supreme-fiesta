# Seen-pass 1 — reader queue (partial landing, 2026-11-29)

**What this is.** The producer/reader split's first queue landing. The
stream's collected filings that the register has not adjudicated were
buffered as span maps, scored by the decision stage (carrier Liquid
d1.2 at its carrying bar 0.70, Jev as rate-limit backup at 0.80), and
rolled up per filing × class. Stage labels are **decision-stage
provenance, never gold**; gold enters only through the blind reads this
queue assigns.

**This landing is partial, by the owner's direction to land the queue
now.** The pass is still scoring; this commit covers the filings whose
spans were all decided at landing time. Extension commits follow as
the pass completes shards 1–3 and extends to shards 4–7.

## Roll-up at landing

- Population: 297 unregistered filings (shards 1–3), 13,249 spans.
- Decided at landing: 5,735 spans, spend $0.2723, **all carried by
  d1.2** (no span has needed the Jev backup yet).
- Filings complete: **128 of 297** — 73 fully stage-resolved, 55 with
  residue.
- Cells over the 128 filings (640): **112 stage ACTIVE_YE, 445 stage
  INACTIVE, 83 RESIDUE** (reader-routed).
- Files: `stage-labels.jsonl` (every cell of the 128, RESIDUE cells
  included), `residue.jsonl` (the 83 reader-routed cells),
  `packets/<cik>_<fy>/packet.txt` (blind packets for the 55 residue
  filings — body + accession + FY + CIK only).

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
