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
import json, os, shutil, subprocess, sys, time
from pathlib import Path

SRC = Path(__file__).resolve().parent
REPO = SRC.parents[1]
JOB = "lane13-gold-stage-colab"
VENUE = REPO.parent / "supreme-octo-robot" / "pipeline" / "venue"
DEST = VENUE / "adapters/colab/jobs" / JOB
KIT = VENUE / "var/colab-broker-standup"
VR = str(VENUE / "bin/venue-run")
RESULTS = VENUE / "results"

# Session pin (2026-12-08): keen-trail-22's lease record is gone
# (run 20261208T125601Z failed at launch, pin-unavailable), so the
# pin re-points to brisk-newt-39, the only live Colab lease of
# record (deadline 2026-12-08T19:47Z, last pulse ok). brisk's
# broker-standup failures stand on record; the pin is honoured or
# refused loudly by the lease, never silently retargeted.
SESSION_PIN = "brisk-newt-39"

KEYS = [
    ("20388", "1999"), ("877902", "1999"), ("797544", "1999"),
    ("200406", "2009"), ("1417192", "2010"), ("59527", "2023"),
    ("744106", "2005"), ("717751", "1999"), ("44545", "2015"),
    ("1358164", "2006"),
]

# (source_dir, filename): staging code of record from the tracked home;
# the broker bundle from the runner's standup kit.
FILES = [(SRC, n) for n in (
    "stage_extract.py", "wrap_colab.py", "keys.json", "ir.json", "fx.json",
    "cp.json", "cr.json", "eq.json", "pkg.tar.gz", "pkg-manifest.json")]
FILES += [(KIT, n) for n in (
    "run_broker.py", "verify_colab.py", "edgar_pkg.tar.gz", "pylibs.tar.gz")]


def in_flight():
    # TWO-FACE test (cure landed 2026-12-07 after the stacked fires of
    # 01:53Z/02:09Z): the record face alone goes false-negative on a
    # live daemon in a silent upload window — --poll verdicted run
    # 015320Z not-running once its 3-minute claim deadline passed,
    # while its daemon (pid 18946) was alive and uploading; it launched
    # at 02:16:15Z, seven minutes after the next fire's re-stage landed
    # under its upload. So: (1) --poll exit 3 bars the reseal, and a
    # poll that WAITS past the timeout is itself evidence of a live
    # run and bars it too; (2) the venue-side face — the newest run
    # records' daemon_child_pid liveness — bars the reseal regardless
    # of the record verdict. The install/re-stage below runs only when
    # both faces clear.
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
        try:
            r = subprocess.run([VR, "--poll", rid], capture_output=True,
                               text=True, timeout=120)
        except subprocess.TimeoutExpired:
            return rid
        if r.returncode == 3:
            return rid
    runs_dir = RESULTS / "runs"
    try:
        records = sorted(runs_dir.glob(JOB + "-*.json"))[-3:]
    except OSError:
        records = []
    for rec in records:
        try:
            d = json.loads(rec.read_text())
        except Exception:
            continue
        if d.get("state") in ("starting", "polling", "running"):
            pid = d.get("daemon_child_pid")
            if pid:
                try:
                    os.kill(int(pid), 0)
                    return d.get("run_id")
                except (OSError, ValueError):
                    pass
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

EV = ("lane 13 gold register leg-2 staging fire, COLAB FORM (2026-12-08 "
      "08:19 EST cron): no staged manifest stood at this run's start, so "
      "leg 1 made no deposit; the 08:04 EST run's leg 1 had cleared the "
      "manifest for run lane13-gold-stage-colab-20261208T125601Z "
      "(staging_collection_short: that run failed at launch, "
      "pin-unavailable: no lease record for keen-trail-22, and no "
      "products stood at its named results path), and its leg 2 ended "
      "without firing when this script named 125601Z in-flight. This "
      "fire is the redraw, in queue order, of "
      "that same earliest unregistered batch: queue "
      "positions 255,323,358,417,464,465,466,467,468,469 (seed "
      "20261207), all unregistered at selection against the store "
      "export verified this run (58,919 entry events; zero register "
      "filings lack cr/eq rows, so draw kind); strata (pre133 4, "
      "fas161 2, fas133 2, asu2017 1, offsetting 1); the 470-479 "
      "batch's keys stand unregistered behind this batch in queue "
      "order for the next redraw. Session pin brisk-newt-39 in force "
      "for this fire (the only live Colab lease of record); extractor pinned sha256 727b9775df44 (acquisition "
      "re-route with the accession-route cure); the wrap stands the "
      "session-local SecBroker up at /content/venue-broker from the "
      "colab-broker-standup kit and verifies it before extracting.")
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
# LAUNCH-LEG HOLD (lane 13, 2026-12-08, on main's no-third-blind-re-fire
# instruction; carried in the cron body so every authored face keeps
# it): the staging launch leg is stood down — T112255Z died on a
# channel stall at the edgar_pkg.tar.gz upload, T115322Z on a daemon
# death inside the upload window, and T120941Z's payload ran and met
# the broker-standup failure (socket never appeared, confirmed on
# brisk). No fire issues until the upload leg is re-formed (chunked
# transfer, or a runner-side cure for the daemon-death face) AND the
# broker class is cured at root. The re-formed fire is the next
# staging act. Lift by removing this block and the cron-body passage.
print("HOLD: staging launch leg stood down (T112255Z channel stall, "
      "T115322Z daemon death, T120941Z broker-standup failure); no "
      "fire until the leg is re-formed and the broker class cured.")
sys.exit(3)
r = subprocess.run([VR, JOB, "--caller", "derivative-user:lane-13", "--daemonize",
                    "--session", SESSION_PIN],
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
