#!/usr/bin/env python3
"""Batch 2 mid-run snapshot staging (verification-on-completed).

Rolls the PERSISTED decisions (batch2/out/results-d12.jsonl, wherever the
run's state is staged) over the phase2 buffer with the driver's own
rollup, into batch2/snapshot1/ — never touching the live run's outputs.
Emits, guard-checked:
  - stage-labels.jsonl + residue.jsonl (the driver's rollup, verbatim)
  - residue packets into the shared queue (the driver's staging, verbatim)
  - snapshot1/resolved-packets/<cik>_<fy>/packet.txt for every fully
    stage-resolved filing, so the verification cycle sample issues from
    the collected output with no second venue round-trip.
No decision calls are made; no credential is needed. The live run's
terminal rollup supersedes this snapshot when it lands.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch2_pass as bp  # noqa: E402

SNAP = bp.HERE / "batch2" / "snapshot1"
SNAP.mkdir(parents=True, exist_ok=True)
bp.OUT_DIR = SNAP

jobs = bp.fill_buffer()
done = {}
src = bp.HERE / "batch2" / "out" / "results-d12.jsonl"
for line in open(src):
    line = line.strip()
    if line:
        r = json.loads(line)
        done[r["span_key"]] = r
print(f"snapshot basis: {len(done)} persisted decisions over "
      f"{sum(1 for j in jobs if 'filing_only' in j)} filings")

bp.rollup(jobs, done)

# resolved filings' packets for the verification cycle sample
labels = [json.loads(l) for l in open(SNAP / "stage-labels.jsonl")]
residue_keys = {(r["cik"], r["fy"]) for r in
                (json.loads(l) for l in open(SNAP / "residue.jsonl"))}
by_key = {j["filing_only"]: j for j in jobs if "filing_only" in j}
sys.path.insert(0, str(HERE / "stage-store"))
import packet_guard  # noqa: E402

out_dir = SNAP / "resolved-packets"
staged, held = 0, []
for key in sorted(by_key):
    if key in residue_keys:
        continue
    j = by_key[key]
    if not j.get("text"):
        continue
    v = packet_guard.check(key[0], key[1], j["accession"], j["text"])
    if v["blocks"]:
        held.append((key, v["blocks"]))
        continue
    d = out_dir / f"{key[0]}_{key[1]}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "packet.txt").write_text(
        f"CIK {key[0]} FY{key[1]} accession {j['accession']}\n\n" + j["text"])
    staged += 1
print(f"resolved packets staged: {staged} at {out_dir}; guard-held: {held}")
