"""Venue wrapper — lane13 gold staging, Colab form (re-formed 2026-12-07).

The old local form (lane13-gold-stage) died dispatch-blocked /
launch_lost ten consecutive times: its daemonized local launch died
before any launch began, every run record still 'claiming' with its
daemon driver dead — the form's death, convicted on ten identical
records. This Colab form replaces it under a fresh job identity.

Flow: stand the session-local SecBroker up at /content/venue-broker
from the uploaded broker bundle (the colab-broker-standup kit's form;
idempotent — a live broker from an earlier pass stands), verify it
(healthcheck + one real EFTS fetch), then run the pinned extractor
with EFTS_BROKER_SOCKET at the session broker and VENUE_OUTPUT_DIR
at the job's out dir. The extractor and its vendored package are the
tracked staging code of record (tools/gold_staging), unchanged.
"""

import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

here = Path(__file__).resolve().parent
log = []
BROKER_HOME = Path("/content/venue-broker")
SOCKET = BROKER_HOME / "broker.sock"


def split_args(argv):
    out, rest = None, []
    i = 0
    while i < len(argv):
        if argv[i] == "--out" and i + 1 < len(argv):
            out = argv[i + 1]
            i += 2
        else:
            rest.append(argv[i])
            i += 1
    p = Path(out) if out else here
    if not p.is_absolute():
        p = Path.cwd() / p
    p.mkdir(parents=True, exist_ok=True)
    return p, rest


def note(msg):
    log.append(msg)
    print(msg, flush=True)


def broker_alive():
    if not SOCKET.exists():
        return False
    pidf = BROKER_HOME / "broker.pid"
    try:
        pid = int(pidf.read_text().strip())
        os.kill(pid, 0)
        return True
    except Exception:
        return False


# The broker bundle's pylibs are cp312-only (zstandard's and
# charset_normalizer's compiled backends): under any other interpreter
# generation the broker's import chain dies at import, before it can
# bind the socket — the T120941Z standup failure's root (diagnosis of
# 2026-12-08, the runner seat's read of record). The cure is the
# bundle's own restore form (standup.sh): probe the imports before
# launch and launch under the first interpreter that passes.
IMPORT_TEST = (
    'import sys; sys.path.insert(0, "pylibs"); '
    'sys.path.insert(0, "pkg"); '
    "from edgar_sec.infra.broker.broker_server import SecBroker; "
    "from edgar_sec.infra.sec_http.client import SecHttpClient; "
    'print("imports ok")'
)
BROKER_PY = None


def pick_broker_python():
    cands = [sys.executable, "/usr/bin/python3.12", shutil.which("python3.12")]
    seen = []
    for c in cands:
        if c and c not in seen:
            seen.append(c)
    for cand in seen:
        r = subprocess.run(
            [cand, "-c", IMPORT_TEST],
            cwd=BROKER_HOME,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if r.returncode == 0:
            note(f"broker interpreter probe passed: {cand}")
            return cand
        tail = (r.stderr or r.stdout).strip().splitlines()
        note(
            f"broker interpreter probe failed: {cand}: "
            f"{tail[-1] if tail else 'no output'}"
        )
    return None


def stand_broker():
    global BROKER_PY
    if broker_alive():
        note("broker already standing")
        return True
    BROKER_HOME.mkdir(parents=True, exist_ok=True)
    (BROKER_HOME / "pkg").mkdir(exist_ok=True)
    with tarfile.open(here / "edgar_pkg.tar.gz") as tf:
        tf.extractall(BROKER_HOME / "pkg", filter="data")
    with tarfile.open(here / "pylibs.tar.gz") as tf:
        tf.extractall(BROKER_HOME, filter="data")
    for f in ("run_broker.py", "verify_colab.py"):
        (BROKER_HOME / f).write_bytes((here / f).read_bytes())
    BROKER_PY = pick_broker_python()
    if BROKER_PY is None:
        note("broker standup failed: no interpreter passes the bundle import probe")
        return False
    proc = subprocess.Popen(
        [BROKER_PY, "run_broker.py"],
        cwd=BROKER_HOME,
        stdout=open(BROKER_HOME / "broker.log", "w"),
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    for _ in range(60):
        if SOCKET.exists():
            break
        time.sleep(2)
    if not SOCKET.exists():
        note("broker socket never appeared")
        try:
            tail = (
                (BROKER_HOME / "broker.log")
                .read_text(errors="replace")
                .strip()
                .splitlines()[-20:]
            )
            note("broker.log tail: " + " | ".join(tail))
        except Exception as e:
            note(f"broker.log unreadable: {e}")
        return False
    note(f"broker launched pid {proc.pid}")
    return True


def verify_broker():
    env = dict(os.environ, BROKER_HOME=str(BROKER_HOME))
    r = subprocess.run(
        [BROKER_PY or sys.executable, "verify_colab.py"],
        cwd=BROKER_HOME,
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
    )
    note("verify: " + (r.stdout.strip().splitlines() or [""])[-1])
    try:
        v = json.loads(r.stdout.strip().splitlines()[-1])
        return (
            v.get("health") == "ok"
            and v.get("fetch_status") == "ok"
            and (v.get("fetch_bytes") or 0) > 0
        )
    except Exception:
        return False


def main():
    out, _ = split_args(sys.argv[1:])
    ok = False
    stage = "broker-standup"
    try:
        if stand_broker() and verify_broker():
            stage = "extract"
            pkg = here / "pkg"
            if not pkg.exists():
                with tarfile.open(here / "pkg.tar.gz") as tf:
                    tf.extractall(pkg, filter="data")
            try:
                import selectolax  # noqa: F401
            except ImportError:
                subprocess.run(
                    [sys.executable, "-m", "pip", "install", "selectolax"],
                    check=False,
                    capture_output=True,
                    timeout=600,
                )
            env = dict(os.environ)
            env["EFTS_BROKER_SOCKET"] = str(SOCKET)
            env["VENUE_OUTPUT_DIR"] = str(out)
            env["PYTHONPATH"] = os.pathsep.join(
                [
                    str(pkg),
                    str(BROKER_HOME / "pylibs"),
                    str(BROKER_HOME / "pkg"),
                    str(here),
                ]
            )
            r = subprocess.run(
                [sys.executable, "stage_extract.py"],
                cwd=here,
                env=env,
                capture_output=True,
                text=True,
                timeout=3300,
            )
            note("extract stdout tail: " + r.stdout[-3000:])
            note("extract stderr tail: " + r.stderr[-2000:])
            ok = r.returncode == 0 and (out / "stage-report.json").exists()
            stage = "done" if ok else "extract-failed"
    except Exception as e:
        note(f"wrap error at {stage}: {e!r}")
    (out / "stage-result.json").write_text(
        json.dumps({"ok": ok, "stage": stage}, indent=1)
    )
    (out / "stage-wrap-log.txt").write_text("\n".join(log))
    print("STAGE WRAP COMPLETE" if ok else "STAGE WRAP FAILED", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
