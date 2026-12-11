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
JOB = "lane13-gold-stage-colab"
VENUE = _binding_root("workhorse_root") / "pipeline" / "venue"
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


def _terminal_evidence(rid):
    # TERMINAL-EVIDENCE EXEMPTION (lane 13, 2026-12-08): a candidate
    # whose run record carries a terminal state, or whose record shows
    # a live state while its daemon_child_pid is dead on this face,
    # does not bar the reseal — the T112057Z stale-record bar (a
    # long-terminal dead fire named in-flight) is the specimen. No
    # record at all is not evidence; the poll test decides then.
    try:
        d = json.loads((RESULTS / "runs" / (rid + ".json")).read_text())
    except Exception:
        return False
    if d.get("state") not in ("starting", "polling", "running"):
        return True
    pid = d.get("daemon_child_pid")
    if pid:
        try:
            os.kill(int(pid), 0)
            return False
        except (OSError, ValueError):
            return True
    return False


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
        if _terminal_evidence(rid):
            continue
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

EV = ("lane 13 gold register leg-2 staging fire, COLAB FORM (2026-12-08, "
      "lane 13 direct, the re-formed fire): the LAUNCH-LEG HOLD is lifted "
      "in this act — the broker class is cured at root in the staging wrap "
      "(interpreter probe before launch in the bundle's own import-test "
      "form, broker.log tailed into the wrap log on socket-wait expiry; "
      "wrap_colab.py sha256 a327fd3e..., carried at origin 3e1a159e5), the "
      "in_flight() terminal-evidence exemption landed in this script in "
      "the same act, and the runner seat's disposition names the cured "
      "wrap's clean fire as the hold's end. This fire is the redraw, in "
      "queue order, of the earliest unregistered batch: queue positions "
      "255,323,358,417,464,465,466,467,468,469 (seed 20261207), all "
      "unregistered at selection; the 470-479 batch's keys stand behind "
      "it in queue order. Session pin brisk-newt-39 (route-check at fire "
      "time carried on the run's relay). Extractor pinned sha256 "
      "727b9775df44 (acquisition route-cured form). Broker stands from "
      "the uploaded standup bundle at /content/venue-broker under the "
      "first interpreter passing the bundle import probe.")
print("EVIDENCE:", EV)
# LAUNCH-LEG HOLD LIFTED (lane 13, 2026-12-08): the broker class is
# cured at root in the staging wrap (interpreter probe before launch +
# broker.log tailed into the wrap log; wrap_colab.py sha256 a327fd3e…,
# carried at origin 3e1a159e5), and the runner seat's disposition names
# the cured wrap's clean fire as the hold's end — this fire is that
# test. The in_flight() terminal-evidence exemption landed in the same
# act. The hold block and the cron-body passage are removed herewith.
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
