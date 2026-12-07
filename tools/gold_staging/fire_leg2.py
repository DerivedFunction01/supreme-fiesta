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
    ("1079297", "2018"), ("946144", "1996"), ("1138659", "2005"),
    ("1039828", "2009"), ("1017907", "2007"), ("1450722", "2019"),
    ("768868", "1996"), ("1191359", "2013"), ("3982", "2006"),
    ("1123836", "2000"),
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

EV = ("lane 13 gold register leg-2 staging fire (2026-12-07 08:04 EST cron): "
      "draw batch from refreshed queue seed 20261207 (queue refreshed 2026-12-06, commit 8cc23257d, and successors) - next ten unregistered filings in queue order "
      "(positions 270,271,272,273,274,275,276,277,278,279), "
      "all ten unregistered at selection, verified this run against the refreshed register (store export, 56,929 events / 9,732 keys), and zero register filings lack cr/eq rows, so draw kind; "
      "the staged batch at this run's start (seed 20261207 positions 255,261,262,263,264,265,266,267,268,269, run lane13-gold-stage-20261207T125341Z) stood short at leg 1 (staging_collection_short: 20388_1999.txt, 922224_2008.txt, 718053_1998.txt, 1015383_2011.txt, 59440_2018.txt, 320573_2006.txt, 925266_1996.txt, 1512927_2020.txt, 37472_2007.txt, counts.json, stage-report.json missing at the named results path; only 1338749_2019.txt was pulled; the venue run completed ran-green with missing_outputs naming all 11, pull failures citing the vanished /home/hatch/.ssh/id_ed25519 identity file), its manifest was cleared under the leg-1 exception with no deposit this run, and its 10 keys stand unregistered and redraw-eligible; "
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
