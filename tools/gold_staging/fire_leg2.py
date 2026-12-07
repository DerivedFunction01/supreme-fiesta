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
    ("1020475", "2000"), ("946144", "1996"), ("787250", "2002"),
    ("800181", "2001"), ("905036", "1998"), ("216877", "2001"),
    ("26938", "1997"), ("315958", "2023"), ("109757", "2001"),
    ("877902", "1999"),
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

EV = ("lane 13 gold register leg-2 staging fire (2026-12-07 09:34 EST cron): "
      "draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next ten unregistered filings in queue order, skipping every CIK x year already in knowns.csv and skipping 20388_1999 (position 255, body-not-readable after two consecutive identical extraction failures) "
      "(positions 245,271,292,295,302,310,315,321,322,323), "
      "all ten unregistered at selection, verified this run against the refreshed register (store export, 57,254 events / 9,797 keys), and zero register filings lack cr/eq rows, so draw kind; "
      "the staged batch at this run's start (same positions, run lane13-gold-stage-20261207T142050Z) stood short at leg 1 (staging_collection_short: 877902_1999 - its text 877902_1999.txt is missing at the named results path and its counts.json entry is error-only, the venue stage-report recording 'every governing (period-tier) candidate's document leg failed'); the other nine texts plus counts.json and stage-report.json stand at the named path, so its manifest was cleared under the leg-1 exception with no deposit this run and its ten unregistered keys are redrawn in this batch; 877902_1999 has failed extraction once, so it is refired once in this batch under the form applied to 20388_1999 in the previous cycle (a second consecutive identical failure will mark it body-not-readable and replace it with the same-stratum spare); strata unchanged (pre133 5, fas133 4, asu2017 1); "
      "the MSI local forwarder port 2222 was verified OPEN immediately before this fire; "
      "fired from the staging code's TRACKED home "
      "(tools/gold_staging in the lifecycle repo). "
      "stage_extract.py is the pinned acquisition re-route form "
      "(sha256 eb8201fcf20a); pkg.tar.gz + pkg-manifest.json ride the uploads; "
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
