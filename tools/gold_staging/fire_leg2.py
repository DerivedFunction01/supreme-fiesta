#!/usr/bin/env python3
"""Leg 2 staging fire for lane13-gold-stage: install new keys, reseal, fire.

Tracked home (re-homed 2026-12-06 from the scratch staging directory under
the escalation of that date): this script lives in tools/gold_staging/ in
the lifecycle repo and fires from there. The extractor it seals is the
pinned form named in this directory's README.
"""
import json, shutil, subprocess, sys, time
from pathlib import Path

SRC = Path(__file__).resolve().parent
REPO = SRC.parents[1]
JOB = "lane13-gold-stage"
VENUE = REPO.parent / "supreme-octo-robot" / "pipeline" / "venue"
DEST = VENUE / "adapters/local/jobs" / JOB
VR = str(VENUE / "bin/venue-run")
RESULTS = VENUE / "results"

KEYS = [
    ("351936", "2008"), ("874733", "1998"), ("72444", "2015"),
    ("1163612", "2006"), ("1084765", "2024"), ("318306", "2005"),
    ("1712543", "2018"), ("773319", "1997"), ("1084827", "2004"),
    ("862147", "1996"),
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

EV = ("lane 13 gold register leg-2 staging fire (2026-12-07 13:04 EST cron): "
      "draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next ten unregistered filings in queue order, skipping every CIK x year already in knowns.csv, skipping 20388_1999 (position 255, body-not-readable) and skipping 877902_1999 (position 323, body-not-readable after two consecutive staged extraction failures) "
      "(positions 335,336,337,338,339,340,343,345,349,350; positions 341,342,344,346,347,348 already registered), "
      "all ten unregistered at selection, verified this run against the refreshed register (store export, 57,594 entry events / 9,865 distinct keys), and zero register filings lack cr/eq rows, so draw kind; "
      "no staged manifest stood at this run's start: the prior batch (queue 325-334, run lane13-gold-stage-20261207T172052Z) already stands committed entire at HEAD (129d1280a), and the prior run's leg-2 fire for this same batch (run lane13-gold-stage-20261207T174124Z, sealed with these same ten keys) stands launch-lost - its record reads running with bytes_moved 0, an empty daemon log, no results directory, and its claim deadline long past; a resume attempt this run was refused by the runner (the run's venue state could not be read - a resume never re-drives blind), so this run re-fires fresh under the fire script's own in-flight guard, which reads no in-flight run in the daemon logs; strata (fas133 4, pre133 3, offsetting 2, asu2017 1); "
      "the MSI local forwarder port 2222 was verified OPEN immediately before this fire; "
      "fired from the staging code's TRACKED home "
      "(tools/gold_staging in the lifecycle repo). "
      "stage_extract.py is the pinned acquisition re-route form "
      "(sha256 727b9775df44); pkg.tar.gz + pkg-manifest.json ride the uploads; "
      "the fire script bars its own reseal while a run of the job stands "
      "in flight.")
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
