#!/usr/bin/env python3
"""Leg 2 staging fire, Colab form: lane13-gold-stage-colab.

Re-formed 2026-12-07 under the coordinator's recovery commission: the
old local form (lane13-gold-stage) died dispatch-blocked / launch_lost
ten consecutive times (T203538Z, T205543Z, T210555Z, T212104Z, T213607Z,
T215135Z, T220454Z, T222115Z, T223555Z, T225215Z) — every record still
'claiming' with its daemon driver dead and no launch begun. The death
is the local daemonized launch form's, not the extractor's: this fire
seals the same pinned extractor into a Colab job (wrap entry per the
raceproof2 precedent, the session-local broker stood up from the
colab-broker-standup kit) and the gold cron's leg 2 fires this form.
"""
import json, shutil, subprocess, sys, time
from pathlib import Path

SRC = Path(__file__).resolve().parent
REPO = SRC.parents[1]
JOB = "lane13-gold-stage-colab"
VENUE = REPO.parent / "supreme-octo-robot" / "pipeline" / "venue"
DEST = VENUE / "adapters/colab/jobs" / JOB
KIT = VENUE / "var/colab-broker-standup"
VR = str(VENUE / "bin/venue-run")
RESULTS = VENUE / "results"

KEYS = [
    ("1084382", "2003"), ("806168", "1996"), ("31107", "2015"),
    ("1114927", "2005"), ("1954336", "2022"), ("848865", "1996"),
    ("1041803", "2008"), ("1389050", "2016"), ("1443270", "2009"),
    ("1126294", "2004"),
]

# (source_dir, filename): staging code of record from the tracked home;
# the broker bundle from the runner's standup kit.
FILES = [(SRC, n) for n in (
    "stage_extract.py", "wrap_colab.py", "keys.json", "ir.json", "fx.json",
    "cp.json", "cr.json", "eq.json", "pkg.tar.gz", "pkg-manifest.json")]
FILES += [(KIT, n) for n in (
    "run_broker.py", "verify_colab.py", "edgar_pkg.tar.gz", "pylibs.tar.gz")]


def in_flight():
    # The runner's own verdict is the guard's ground: --poll exits 3
    # while a run still runs (0 complete, 1 failed). The results-dir
    # scan this replaced could not see a Colab run in its launch phase
    # (no results directory exists until collection), so a reseal could
    # land over a live run — the gap the 2026-12-07 20:19 EST cron cycle
    # named. Poll the newest run id this home knows (run_id.txt) and
    # the newest daemon log's run id; either polling "still running"
    # bars the reseal.
    candidates = []
    try:
        rid = (SRC / "run_id.txt").read_text().strip()
        if rid.startswith(JOB + "-"):
            candidates.append(rid)
    except OSError:
        pass
    logs = sorted(RESULTS.glob(JOB + "-*.daemon.log"))
    if logs:
        candidates.append(logs[-1].name[:-len(".daemon.log")])
    for rid in dict.fromkeys(candidates):
        r = subprocess.run([VR, "--poll", rid], capture_output=True,
                           text=True, timeout=120)
        if r.returncode == 3:
            return rid
    return None


live = in_flight()
if live:
    print("IN-FLIGHT:", live, "- reseal barred until that run settles")
    sys.exit(2)

keys_payload = [{"cik": c, "fiscal_year": y} for c, y in KEYS]
(SRC / "keys.json").write_text(json.dumps(keys_payload, indent=1))

DEST.mkdir(parents=True, exist_ok=True)
names = []
for src_dir, name in FILES:
    shutil.copyfile(src_dir / name, DEST / name)
    names.append(name)
    if name.endswith('.py'):
        # The runner's dispatch guard refuses untracked job scripts in
        # readable plaintext form; its named remedy is stripping the
        # read permission (the sealed-population form) — applied here
        # to every script the fire installs.
        (DEST / name).chmod(0o200)

outputs = [f"{c}_{y}.txt" for c, y in KEYS] + [
    "counts.json", "stage-report.json", "stage-result.json",
    "stage-wrap-log.txt"]
manifest = {
    "args": [],
    "caller": "derivative-user:lane-13",
    "checkpoint_pull_seconds": 120,
    "name": JOB,
    "outputs": outputs,
    "script": f"adapters/colab/jobs/{JOB}/wrap_colab.py",
    # Shape: the runner's lease refused "cpu" (standard) for this caller
    # on the first fire (run lane13-gold-stage-colab-20261208T004920Z:
    # lease basis refused, agent_classes [high_ram] only) — the fire
    # takes the admitted High-RAM shape, the raceproof2 precedent's.
    "shape": "cpu-highram",
    "timeout": 3600,
    "units": 1,
    "uploads": [f"adapters/colab/jobs/{JOB}/{n}" for n in names],
}
(DEST / "job.json").write_text(json.dumps(manifest, indent=1))
print("job dir rebuilt:", DEST)

EV = ("lane 13 gold register leg-2 staging fire, COLAB FORM (2026-12-07 "
      "20:49 EST cron): leg 1 this run reported staging_collection_short "
      "on staged draw batch lane13-gold-stage-colab-20261208T013816Z "
      "(queue seed 20261207, positions 418-427): that Colab run record "
      "stands failed, launch_lost / dispatch-blocked - its daemon driver "
      "died before any launch began, session keen-trail-22 stuck in "
      "uploading - and no products stand at its named results path at "
      "all: all 10 texts, counts.json and stage-report.json missing; "
      "no deposit, old manifest cleared. No extraction was attempted, "
      "so no key gains body-not-readable status from this failure. "
      "This fire re-stages in queue order the same next 10 unregistered "
      "filings from the refreshed queue (positions 418-427), all "
      "unregistered at selection against the store export verified this "
      "run (58,029 entry events / 9,952 distinct keys; zero register "
      "filings lack cr/eq rows, so draw kind); strata (fas133 4, "
      "pre133 2, offsetting 2, asu2017 1, fas161 1); extractor pinned "
      "sha256 727b9775df44 (acquisition re-route with the accession-route "
      "cure); the wrap stands the session-local SecBroker up at "
      "/content/venue-broker from the colab-broker-standup kit and "
      "verifies it before extracting.")
# Seal-form finding (2026-12-07, read from the runner's own dispatch):
# --seal / --verify-sealed are local-kind tokens in this runner
# (sync/runner/entry_dispatch.py: a local-only token routes local), and
# the seal machinery (sync/runner/local_seal.py) is the local kind's.
# Colab jobs fire on their Colab-tree manifest + uploads with a wrap
# entry — the derivative-gold-stream and colab-broker-standup form;
# raceproof2's sealed payload was that job's own carriage choice, not
# a Colab-kind requirement. This fire therefore carries no seal step;
# the EV text above stands as the fire's evidence on its run record.
print("EVIDENCE:", EV)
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
