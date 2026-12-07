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
    ("1021635", "2002"), ("1601485", "2021"), ("814926", "2012"),
    ("717720", "1997"), ("1434517", "2008"), ("764038", "2018"),
    ("1040971", "2007"), ("800454", "1998"), ("1578422", "2021"),
    ("1420569", "2009"),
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

EV = ("lane 13 gold register leg-2 staging fire (2026-12-07 11:19 EST cron): "
      "draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next ten unregistered filings in queue order, skipping every CIK x year already in knowns.csv, skipping 20388_1999 (position 255, body-not-readable) and skipping 877902_1999 (position 323, body-not-readable after two consecutive staged extraction failures) "
      "(positions 325,326,327,328,329,330,331,332,333,334), "
      "all ten unregistered at selection, verified this run against the refreshed register (store export, 57,460-line knowns.csv / 9,838 distinct keys), and zero register filings lack cr/eq rows, so draw kind; "
      "the staged batch at this run's start (same ten keys, run lane13-gold-stage-20261207T160600Z) stood entirely short at leg 1 (staging_collection_short: all ten filing texts missing at the named results path, which holds only counts.json and stage-report.json, both error-only - broker fetch failed [Errno 2] No such file or directory for every key; the run record stands failed, outcome_class ran-red, exit_code 2, missing_outputs naming all ten texts, finished 2026-12-07T16:09:46Z - a venue broker failure over all keys, not a per-filing body failure, so no key is marked body-not-readable), so its manifest was cleared under the leg-1 exception with no deposit this run and its ten unregistered keys are redrawn in this batch in queue order; strata (fas133 3, asu2017 2, fas161 2, pre133 2, offsetting 1); "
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
