#!/usr/bin/env python3
"""Collect one joint step6 shard's outputs from the results
branch into fx-front-scratch/collection/<run_id>/, verify shas against
the in-tree result-manifest.json, and count priced docs against the
shard's sample manifest. Data files only; nothing is executed.

Usage: collect_shard.py <run_id> <shard_index> [verdict_file] [--checkpoint]

verdict_file defaults to step6-verdicts-s0.jsonl (the single-shard
fire's promoted name); a range fire's per-sub-shard harvest passes
step6-verdicts-s<k>.jsonl. The git fetch is checked: a failed fetch
exits 3 immediately instead of silently harvesting a stale branch.
--checkpoint is the incremental-harvest form, callable while the run
is still live: sha failures still exit 2, but a verdict file whose
priced docs are a proper subset of the sample is a partial harvest
(exit 0, "partial": true in the summary), not a failure; the final
terminal collection re-runs without the flag and must match entire.
"""
import hashlib
import json
import subprocess
import sys
import tarfile
import io
from pathlib import Path

CLONE = Path.home() / "workspace/fx-front-scratch/collection/results-branch"
DEST_ROOT = Path.home() / "workspace/fx-front-scratch/collection"
INPUTS = Path.home() / "workspace/fx-front-scratch/joint/inputs"


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    argv = [a for a in sys.argv[1:] if a != "--checkpoint"]
    checkpoint = len(argv) != len(sys.argv[1:])
    run_id, shard = argv[0], int(argv[1])
    verdict_name = argv[2] if len(argv) > 2 else "step6-verdicts-s0.jsonl"
    dest = DEST_ROOT / run_id
    dest.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            ["git", "-C", str(CLONE), "fetch", "origin",
             "results/derivative-user"],
            capture_output=True, timeout=1200, check=True,
        )
    except subprocess.CalledProcessError as e:
        print(json.dumps({
            "run_id": run_id, "shard": shard, "error": "fetch_failed",
            "rc": e.returncode,
            "tail": (e.stdout or b"")[-400:].decode(errors="replace")
                    + (e.stderr or b"")[-400:].decode(errors="replace"),
        }, indent=1))
        return 3
    # Extract the run dir from the branch tree (read-only data pull).
    arc = subprocess.run(
        ["git", "-C", str(CLONE), "archive", "origin/results/derivative-user", run_id],
        capture_output=True, check=True,
    )
    tf = tarfile.open(fileobj=io.BytesIO(arc.stdout))
    members = {}
    for m in tf.getmembers():
        if m.isfile():
            members[m.name] = tf.extractfile(m).read()
    for name, data in members.items():
        rel = Path(name).relative_to(run_id)
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    # Verify against result-manifest.json
    manifest = json.loads(members[f"{run_id}/result-manifest.json"])
    entries = manifest.get("outputs") or manifest.get("files") or manifest
    if isinstance(entries, dict):
        entries = [{"path": k, "sha256": v} for k, v in entries.items()]
    sha_ok, sha_bad = 0, []
    for e in entries:
        p = e["path"]
        data = members.get(f"{run_id}/{p}")
        if data is None:
            sha_bad.append((p, "missing"))
        elif sha256(data) != e["sha256"]:
            sha_bad.append((p, "sha-mismatch"))
        else:
            sha_ok += 1
    # Priced doc count: distinct docs in the verdicts file + progress close.
    if f"{run_id}/{verdict_name}" not in members:
        print(json.dumps({
            "run_id": run_id, "shard": shard, "verdict_file": verdict_name,
            "sha_verified": sha_ok, "sha_bad": sha_bad,
            "verdict_docs": 0, "partial": checkpoint,
            "error": "verdict_file_absent",
        }, indent=1))
        return 0 if checkpoint and not sha_bad else 2
    verdicts = members[f"{run_id}/{verdict_name}"].decode()
    docs = set()
    for line in verdicts.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if isinstance(row.get("docs"), list):
            docs.update(row["docs"])
        elif row.get("doc"):
            docs.add(row["doc"])
    sample = json.loads((INPUTS / f"step6-joint-sample-manifest-s{shard}.json").read_text())
    sample_docs = set(sample["docs"].keys()) if isinstance(sample["docs"], dict) else set(sample["docs"])
    progress = members[f"{run_id}/step6-progress.jsonl"].decode()
    priced_line = [l for l in progress.splitlines() if "docs_priced" in l]
    partial = docs != sample_docs and docs.issubset(sample_docs)
    summary = {
        "run_id": run_id,
        "shard": shard,
        "verdict_file": verdict_name,
        "files": sorted(Path(n).name for n in members),
        "sha_verified": sha_ok,
        "sha_bad": sha_bad,
        "verdict_docs": len(docs),
        "sample_docs": len(sample_docs),
        "docs_match_sample": docs == sample_docs,
        "partial": partial,
        "progress_docs_priced": priced_line[-1] if priced_line else None,
        "dest": str(dest),
    }
    print(json.dumps(summary, indent=1))
    if sha_bad:
        return 2
    if docs == sample_docs:
        return 0
    if checkpoint and partial:
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
