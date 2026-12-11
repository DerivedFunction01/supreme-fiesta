#!/usr/bin/env python3
"""Leg 2 staging fire for lane13-gold-stage: install new keys, reseal, fire.

Tracked home (re-homed 2026-12-06 from the scratch staging directory under
the escalation of that date): this script lives in tools/gold_staging/ in
the lifecycle repo and fires from there. The extractor it seals is the
pinned form named in this directory's README.
"""
import json, shutil, subprocess, sys, time
from pathlib import Path
def _binding_root(key):
    # Sibling roots resolve through the untracked binding file, never a tracked literal.
    import json as _json
    from pathlib import Path as _Path

    for _parent in _Path(__file__).resolve().parents:
        _f = _parent / "bindings.local.json"
        if _f.exists():
            return _Path(_json.loads(_f.read_text())[key])
    raise SystemExit(f"untracked binding {key!r} missing: plant bindings.local.json at the repo root")

SRC = Path(__file__).resolve().parent
REPO = SRC.parents[1]
JOB = "lane13-gold-stage"
VENUE = _binding_root("workhorse_root") / "pipeline" / "venue"
DEST = VENUE / "adapters/local/jobs" / JOB
VR = str(VENUE / "bin/venue-run")
RESULTS = VENUE / "results"

KEYS = [
    ("797544", "1999"), ("200406", "2009"), ("1084382", "2003"),
    ("806168", "1996"), ("31107", "2015"), ("1114927", "2005"),
    ("1954336", "2022"), ("848865", "1996"), ("1041803", "2008"),
    ("1389050", "2016"),
]

FILES = ["stage_extract.py", "run.sh", "keys.json", "ir.json", "fx.json",
         "cp.json", "cr.json", "eq.json", "pkg.tar.gz", "pkg-manifest.json"]


def in_flight():
    """A lane13-gold-stage run in a non-terminal state bars a reseal: the
    seal is shared mutable state and a concurrent reseal corrupts both
    fires (the concurrent-instance reseal collision, cured here)."""
    now = time.time()
    for d in sorted(RESULTS.glob(JOB + "-*")):
        if not d.is_dir():
            continue
        log = RESULTS / (d.name + ".daemon.log")
        state = None
        try:
            tail = log.read_text(errors="replace")[-2000:]
            for line in reversed(tail.splitlines()):
                line = line.strip()
                if line.startswith('"state"'):
                    state = line.split('"')[3]
                    break
        except OSError:
            continue
        if state in ("daemonized", "running") and now - d.stat().st_mtime < 3700:
            return d.name
    return None


live = in_flight()
if live:
    print("IN-FLIGHT:", live, "- reseal barred until that run settles")
    sys.exit(2)

keys_payload = [{"cik": c, "fiscal_year": y} for c, y in KEYS]
(SRC / "keys.json").write_text(json.dumps(keys_payload, indent=1))

for name in FILES:
    shutil.copyfile(SRC / name, DEST / name)

outputs = [f"{c}_{y}.txt" for c, y in KEYS] + ["counts.json", "stage-report.json"]
manifest = {
    "caller": "derivative-user:lane-13",
    "name": JOB,
    "output_dir": "$VENUE_OUTPUT_DIR",
    "outputs": outputs,
    "script": "run.sh",
    "shape": "local",
    "timeout_s": 3600,
    "uploads": [f"adapters/local/jobs/{JOB}/{n}" for n in FILES if n != "run.sh"],
    "venue": "local",
}
(DEST / "job.json").write_text(json.dumps(manifest, indent=1))
print("job dir rebuilt:", DEST)

EV = "lane 13 gold register leg-2 staging fire (2026-12-07 18:49 EST cron): draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next 10 filings in queue order, skipping every CIK x year already in knowns.csv, skipping 20388_1999 (position 255, body-not-readable) and skipping 877902_1999 (position 323, body-not-readable after two consecutive staged extraction failures) (positions 358,417,418,419,420,421,422,423,424,425), all ten unregistered at selection, verified this run against the refreshed register (store export, 58,029 entry events / 9,952 distinct keys), and zero register filings lack cr/eq rows, so draw kind; leg 1 this run reported staging_collection_short on staged draw batch lane13-gold-stage-20261207T233502Z (these same keys): that run is launch-lost (daemon log: local lease refused adopting local-main, its target's transport did not answer at fire time) and no products stand at its named results path (no results directory exists; all 10 texts, counts.json and stage-report.json missing), so no deposit and the old manifest was cleared; this is the sixth consecutive launch-lost fire of this batch (predecessors 222115Z, 223555Z, 225215Z, 230548Z and 232031Z likewise); these keys remain unregistered and are redrawn here in queue order; strata (pre133 3, fas133 3, offsetting 2, fas161 1, asu2017 1); the MSI local forwarder port 2222 was verified OPEN immediately before this fire; fired from the staging code's TRACKED home (tools/gold_staging in the lifecycle repo). stage_extract.py is the pinned acquisition re-route form (sha256 727b9775df44); pkg.tar.gz + pkg-manifest.json ride the uploads; the fire script bars its own reseal while a run of the job stands in flight."
r = subprocess.run([VR, "--seal", JOB, "--evidence", EV],
                   capture_output=True, text=True)
print("SEAL rc=", r.returncode, (r.stdout + r.stderr)[:400])
if r.returncode != 0:
    sys.exit(1)
r = subprocess.run([VR, "--verify-sealed", JOB], capture_output=True, text=True)
print("VERIFY rc=", r.returncode, (r.stdout + r.stderr)[:400])
if r.returncode != 0:
    sys.exit(1)
r = subprocess.run([VR, JOB, "--caller", "derivative-user:lane-13", "--daemonize"],
                   capture_output=True, text=True)
print("FIRE rc=", r.returncode, (r.stdout + r.stderr)[:800])
if r.returncode != 0:
    sys.exit(1)
try:
    run_id = json.loads(r.stdout).get("run_id", "")
except Exception:
    run_id = ""
print("RUN_ID:", run_id)
(SRC / "run_id.txt").write_text(run_id)
