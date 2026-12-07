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
    ("23632", "2010"), ("797544", "1999"), ("907237", "2003"),
    ("947011", "2004"), ("1022893", "1997"), ("1499453", "2019"),
    ("1045425", "2003"), ("1356093", "2011"), ("1302343", "2013"),
    ("710752", "2000"),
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

EV = "lane 13 gold register leg-2 staging fire (2026-12-07 14:04 EST cron): draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next ten unregistered filings in queue order, skipping every CIK x year already in knowns.csv, skipping 20388_1999 (position 255, body-not-readable) and skipping 877902_1999 (position 323, body-not-readable after two consecutive staged extraction failures) (positions 357,358,359,361,362,363,364,365,366,367; positions 351-356 and 360 already registered), all ten unregistered at selection, verified this run against the refreshed register (store export, 57,694 entry events), and zero register filings lack cr/eq rows, so draw kind; leg 1 this run reported staging_collection_short for the prior staged draw batch lane13-gold-stage-20261207T185221Z (run complete ran-green venue-side: 9 of 10 texts extracted, 797544_1999 extraction error; collection pull failed on port 2222 banner timeout for 23632_2010.txt, 797544_1999.txt, 1022893_1997.txt, 1499453_2019.txt, 1356093_2011.txt, 1302343_2013.txt and stage-report.json - only 907237_2003, 947011_2004, 1045425_2003, 710752_2000 and counts.json reached the named results path), cleared its manifest, and this fire redraws the same ten keys by construction; strata (fas133 3, pre133 3, fas161 2, asu2017 1, offsetting 1); the MSI local forwarder port 2222 was verified OPEN immediately before this fire; fired from the staging code's TRACKED home (tools/gold_staging in the lifecycle repo). stage_extract.py is the pinned acquisition re-route form (sha256 727b9775df44); pkg.tar.gz + pkg-manifest.json ride the uploads; the fire script bars its own reseal while a run of the job stands in flight."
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
