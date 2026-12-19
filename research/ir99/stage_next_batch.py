#!/usr/bin/env python3
"""Stage the next pricing batch into queue-next.json.

Standing staging form for the IR 0.9/0.9 loop: the executor runs this
after pricing a batch so the queue never sits on a priced batch waiting
for the generator's 3h tick. The generator/reconciliator keeps its own
staging as backstop and folds the verdicts this produces.

Pool: candidates whose status in the latest catalog-recon is
"untested", minus every candidate id already priced (any
queue-batch-*-verdicts.json in this directory), minus any candidate in
a staged-but-unpriced queue-next.json. Order: IR first, then classes
interleaved round-robin (CP, FX, EQ, CR, general). Batch size 25.

Refuses (exit 2) when queue-next.json holds a batch with no verdicts
file yet: that batch is staged and unpriced, and overwriting it would
lose it. --dry-run prints the batch instead of writing.
"""
import glob
import json
import os
import sys
from datetime import datetime

R = os.path.dirname(os.path.abspath(__file__))
CR_STAGE = "/home/hatch/workspace/tmp-gate/cr-stage"
CATALOG = os.path.join(R, "cascade-catalog-20261217.json")
QUEUE_NEXT = os.path.join(R, "queue-next.json")
BATCH_SIZE = 25
ADOPTION_GATE = ("price standalone on drawn face; adopt only if per-candidate "
                 "precision >= 0.9 with TP support and the M-b gate "
                 "(full-face TP >= 8), else priced_not_adopted")
CLASS_ORDER = ["ir", "cp", "fx", "eq", "cr", "general"]


def load(path):
    with open(path) as f:
        return json.load(f)


def priced_ids():
    ids = set()
    batch_ids = set()
    for path in glob.glob(os.path.join(R, "queue-batch-*-verdicts.json")):
        try:
            table = load(path)
        except Exception:
            continue
        if table.get("batch_id"):
            batch_ids.add(table["batch_id"])
        for verdict in table.get("verdicts", []):
            cid = verdict.get("candidate_id")
            if cid:
                ids.add(cid)
    return ids, batch_ids


def main():
    dry_run = "--dry-run" in sys.argv

    recon_paths = sorted(glob.glob(os.path.join(CR_STAGE, "catalog-recon-*.json")))
    if not recon_paths:
        print("no catalog-recon file found", file=sys.stderr)
        return 1
    recon = load(recon_paths[-1])
    status = {row["candidate_id"]: row["class"] for row in recon["rows"]}

    catalog = {c["candidate_id"]: c for c in load(CATALOG)["candidates"]}

    done_ids, done_batches = priced_ids()
    for cid, state in status.items():
        if state in ("covered", "priced_not_adopted"):
            done_ids.add(cid)

    staged_ids = set()
    if os.path.exists(QUEUE_NEXT):
        current = load(QUEUE_NEXT)
        if current.get("batch_id") not in done_batches:
            staged_ids = {c["candidate_id"] for c in current.get("candidates", [])}
            if staged_ids - done_ids:
                print(f"REFUSED: queue-next holds unpriced batch "
                      f"{current.get('batch_id')}", file=sys.stderr)
                return 2

    pool = {}
    for cid, state in status.items():
        if state == "untested" and cid not in done_ids and cid in catalog:
            pool.setdefault(catalog[cid]["risk_class"], []).append(cid)
    for ids in pool.values():
        ids.sort()

    picked = []
    # IR first (the goal's bar class), then round-robin the rest.
    picked.extend(pool.pop("ir", [])[:BATCH_SIZE])
    order = [c for c in CLASS_ORDER if c in pool]
    while len(picked) < BATCH_SIZE and any(pool[c] for c in order):
        for cls in order:
            if len(picked) >= BATCH_SIZE:
                break
            if pool[cls]:
                picked.append(pool[cls].pop(0))
    picked = picked[:BATCH_SIZE]

    unpriced_remaining = sum(
        1 for cid, state in status.items()
        if state == "untested" and cid not in done_ids and cid not in picked)

    now = datetime.now().astimezone()
    batch_id = f"queue-batch-{now:%Y%m%d}-{now:%H%M}"
    # Disambiguate same-minute ids: a per-batch verdict file is keyed by
    # batch_id, so reusing an already-priced id would overwrite its verdicts.
    suffix = "b"
    while batch_id in done_batches:
        batch_id = f"queue-batch-{now:%Y%m%d}-{now:%H%M}{suffix}"
        suffix = chr(ord(suffix) + 1)
    candidates = []
    for cid in picked:
        c = catalog[cid]
        candidates.append({
            "candidate_id": cid,
            "phrase": f"{c['anchor']} [{c['lifecycle']}]",
            "class": c["risk_class"],
            "risk_anchor": c["anchor"],
            "anchor_family": c["anchor_family"],
            "lifecycle": c["lifecycle"],
            "era_scope": c["era"],
            "harness_form": c["form"],
            "live_efts_executable": c["live_efts_executable"],
            "adoption_gate": ADOPTION_GATE,
        })
    batch = {
        "batch_id": batch_id,
        "staged_at": now.isoformat(timespec="seconds"),
        "move_type": "EXPAND",
        "pricing_only": True,
        "steer_note": ("Staged by stage_next_batch.py (executor self-staging): "
                       "25 previously untested candidates, IR first, classes "
                       "interleaved; EXPAND in the pricing sense only, adoption "
                       "solely through the M-b gate."),
        "source": "cascade-catalog-20261217.json via latest catalog-recon",
        "source_untested_total": sum(
            1 for s in status.values() if s == "untested"),
        "staged_count": len(candidates),
        "unpriced_remaining": unpriced_remaining,
        "candidates": candidates,
    }

    if dry_run:
        print(json.dumps({"batch_id": batch_id, "staged_count": len(candidates),
                          "unpriced_remaining": unpriced_remaining,
                          "ids": picked}, indent=1))
        return 0

    tmp = QUEUE_NEXT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(batch, f, indent=1)
    os.replace(tmp, QUEUE_NEXT)
    print(json.dumps({"batch_id": batch_id, "staged_count": len(candidates),
                      "unpriced_remaining": unpriced_remaining}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
