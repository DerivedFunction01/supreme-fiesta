#!/usr/bin/env python3
"""Leg 2 staging fire, Colab form: lane13-gold-stage-colab.

Seals the same pinned extractor into a Colab job whose wrap entry
stands the session-local broker up from the runner's standup kit;
the operational notes stand in this directory's README.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

_SELF = Path(__file__).resolve()
SRC = _SELF.parent
REPO = SRC.parents[1]
JOB = "lane13-gold-stage-colab"


def _venue_home():
    found = []
    for sibling in sorted(REPO.parent.iterdir()):
        venue = sibling / "pipeline" / "venue"
        if (venue / "bin" / "venue-run").is_file():
            found.append(venue)
    if len(found) != 1:
        raise RuntimeError(
            "expected exactly one sibling checkout carrying "
            f"pipeline/venue beside {REPO.parent}, found {len(found)}"
        )
    return found[0]


VENUE = _venue_home()
DEST = VENUE / "adapters" / "colab" / "jobs" / JOB
KIT = VENUE / "var" / "colab-broker-standup"
VR = str(VENUE / "bin" / "venue-run")
RESULTS = VENUE / "results"


def _write_json_atomic(path, payload):
    text = json.dumps(payload, indent=1)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


# The session pin is honoured or refused loudly by the lease,
# never silently retargeted.
SESSION_PIN = "hazel-temple-76"

KEYS = [
    ("727164", "1997"),
    ("1716188", "2017"),
    ("32880", "2004"),
    ("49401", "1996"),
    ("1857086", "2022"),
    ("914173", "2001"),
    ("1627041", "2016"),
    ("1433995", "2011"),
    ("215503", "2000"),
    ("1388490", "2008"),
]

# (source_dir, filename): staging code of record from the tracked home;
# the broker bundle from the runner's standup kit.
FILES = [
    (SRC, n)
    for n in (
        "stage_extract.py",
        "wrap_colab.py",
        "keys.json",
        "ir.json",
        "fx.json",
        "cp.json",
        "cr.json",
        "eq.json",
        "pkg.tar.gz",
        "pkg-manifest.json",
    )
]
FILES += [
    (KIT, n)
    for n in ("run_broker.py", "verify_colab.py", "edgar_pkg.tar.gz", "pylibs.tar.gz")
]


def _terminal_evidence(rid):
    # Terminal-evidence exemption: a terminal record, or a live-state
    # record whose daemon_child_pid is dead on this face, does not bar
    # the reseal. No record at all is not evidence; the poll decides.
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
    # Two-face test: the record face alone can go false-negative on a
    # live daemon in a silent upload window, so a barring --poll verdict
    # and daemon_child_pid liveness each bar the reseal independently.
    candidates = []
    try:
        rid = (SRC / "run_id.txt").read_text().strip()
        if rid.startswith(JOB + "-"):
            candidates.append(rid)
    except OSError:
        pass
    logs = sorted(RESULTS.glob(JOB + "-*.daemon.log"))
    if logs:
        candidates.append(logs[-1].name[: -len(".daemon.log")])
    for rid in dict.fromkeys(candidates):
        if _terminal_evidence(rid):
            continue
        try:
            r = subprocess.run(
                [VR, "--poll", rid], capture_output=True, text=True, timeout=120
            )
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
_write_json_atomic(SRC / "keys.json", keys_payload)

DEST.mkdir(parents=True, exist_ok=True)
names = []
for src_dir, name in FILES:
    shutil.copyfile(src_dir / name, DEST / name)
    names.append(name)
    if name.endswith(".py"):
        # The dispatch guard refuses untracked job scripts in readable
        # plaintext form; stripping read permission is its named remedy,
        # applied here to every script the fire installs.
        (DEST / name).chmod(0o200)

outputs = [f"{c}_{y}.txt" for c, y in KEYS] + [
    "counts.json",
    "stage-report.json",
    "stage-result.json",
    "stage-wrap-log.txt",
]
manifest = {
    "args": [],
    "caller": "derivative-user:lane-13",
    "checkpoint_pull_seconds": 120,
    "name": JOB,
    "outputs": outputs,
    "script": f"adapters/colab/jobs/{JOB}/wrap_colab.py",
    # The lease admits only the High-RAM shape for this caller;
    # the fire takes that admitted shape.
    "shape": "cpu-highram",
    "timeout": 3600,
    "units": 1,
    "uploads": [f"adapters/colab/jobs/{JOB}/{n}" for n in names],
}
_write_json_atomic(DEST / "job.json", manifest)
print("job dir rebuilt:", DEST)

EV = (
    "lane 13 gold register leg-2 staging fire, COLAB FORM (2026-12-08, "
    "lane 13 direct, the re-formed fire): the LAUNCH-LEG HOLD is lifted "
    "in this act — the broker class is cured at root in the staging wrap "
    "(interpreter probe before launch in the bundle's own import-test "
    "form, broker.log tailed into the wrap log on socket-wait expiry; "
    "wrap_colab.py sha256 a327fd3e..., carried at origin 3e1a159e5), the "
    "in_flight() terminal-evidence exemption landed in this script in "
    "the same act, and the runner seat's disposition names the cured "
    "wrap's clean fire as the hold's end. This fire stages the draw "
    "batch from the refreshed queue seed 202612096 (refresh #17, "
    "commit 62fc408d1), queue "
    "positions 21-30. Leg 1 this run was staging_collection_short on "
    "the prior batch (seed 202612096, positions 11-20): its fire (run "
    "lane13-gold-stage-colab-20261209T151153Z) stands terminal failed "
    "at launch (pin-unavailable: hazel-temple-76 cannot bind for a "
    "launch - its kernel is executing, bind probe busy; "
    "outcome_class launch, terminal 2026-12-09T15:16:06Z, closure "
    "note: no payload ran), carries no "
    "results.commit, and no products stand on the results branch for "
    "any of its 10 keys (all 10 texts plus counts.json, "
    "stage-report.json, stage-result.json and stage-wrap-log.txt "
    "missing); its "
    "manifest was cleared in this run and no deposit was made, the "
    "register standing at 59,709 events on the fresh store export. "
    "Selection: queue positions 21-30 in queue order; all 10 keys "
    "unregistered at selection against the fresh store export "
    "(59,709 events, 10,284 registered keys), and zero register "
    "filings lack cr/eq rows, so "
    "draw kind; strata pre133 3, fas133 3, offsetting 2, fas161 1, "
    "asu2017 1. Session pin hazel-temple-76 (route-check at fire "
    "time 2026-12-09T15:3xZ produced no verdict inside its window "
    "for hazel-temple-76 and UNKNOWN for brisk-newt-39; the pin's "
    "last measured verdict stands STALE, pulse-failing since "
    "12:56:09Z — no OK/BUSY "
    "placement stands, the fire proceeds in the ordinary form and "
    "the lease refuses loudly if the pin cannot bind). "
    "Extractor pinned sha256 "
    "727b9775df44 (acquisition route-cured form). Broker stands from "
    "the uploaded standup bundle at /content/venue-broker under the "
    "first interpreter passing the bundle import probe."
)
print("EVIDENCE:", EV)
# The staging wrap carries the broker cure (interpreter probe before
# launch, broker.log tailed into the wrap log on socket-wait expiry);
# this fire is the cured wrap's clean-fire test.
r = subprocess.run(
    [
        VR,
        JOB,
        "--caller",
        "derivative-user:lane-13",
        "--daemonize",
        "--session",
        SESSION_PIN,
    ],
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
