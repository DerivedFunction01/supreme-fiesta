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
    ("25598", "2022"),
    ("1442492", "2017"),
    ("1288741", "2007"),
    ("55604", "1999"),
    ("1383394", "2009"),
    ("1360474", "2007"),
    ("1469510", "2013"),
    ("1389545", "2021"),
    ("740726", "1998"),
    ("1040593", "2003"),
]

FILES = [
    "stage_extract.py",
    "run.sh",
    "keys.json",
    "ir.parquet",
    "fx.parquet",
    "cp.parquet",
    "cr.parquet",
    "eq.parquet",
    "pkg.tar.gz",
    "pkg-manifest.json",
]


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

EV = "lane 13 gold register leg-2 staging fire (2026-12-07 15:04 EST cron): draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next ten unregistered filings in queue order, skipping every CIK x year already in knowns.csv (positions 407,408,409,410,411,412,413,414,415,416; no registered keys in that window), all ten unregistered at selection, verified this run against the refreshed register (store export, 57,909 entry events after this run's leg-1 deposit), and zero register filings lack cr/eq rows, so draw kind; leg 1 this run adjudicated the staged draw batch lane13-gold-stage-20261207T200007Z entire (10 filings, 50 rows: 790705/2000 fx ACTIVE_YE, 1015780/2016 ir ACTIVE_YE, 875316/1998 all UNRESOLVED at partial coverage (EX-13 not held), 7 filings all INACTIVE, plus counts) and committed it as 9991d376a before this fire; strata (fas133 3, asu2017 2, offsetting 2, pre133 2, fas161 1); the MSI local forwarder port 2222 was verified OPEN immediately before this fire; fired from the staging code's TRACKED home (tools/gold_staging in the lifecycle repo). stage_extract.py is the pinned acquisition re-route form (sha256 727b9775df44); pkg.tar.gz + pkg-manifest.json ride the uploads; the fire script bars its own reseal while a run of the job stands in flight."
r = subprocess.run(
    [VR, "--seal", JOB, "--evidence", EV], capture_output=True, text=True
)
print("SEAL rc=", r.returncode, (r.stdout + r.stderr)[:400])
if r.returncode != 0:
    sys.exit(1)
r = subprocess.run([VR, "--verify-sealed", JOB], capture_output=True, text=True)
print("VERIFY rc=", r.returncode, (r.stdout + r.stderr)[:400])
if r.returncode != 0:
    sys.exit(1)
r = subprocess.run(
    [VR, JOB, "--caller", "derivative-user:lane-13", "--daemonize"],
    capture_output=True,
    text=True,
)
print("FIRE rc=", r.returncode, (r.stdout + r.stderr)[:800])
if r.returncode != 0:
    sys.exit(1)
try:
    run_id = json.loads(r.stdout).get("run_id", "")
except Exception:
    run_id = ""
print("RUN_ID:", run_id)
(SRC / "run_id.txt").write_text(run_id)
