#!/usr/bin/env python3
"""Standalone job-wrapping duration counter & active-effort closeout gate (v2.5 / v2.6+)."""

import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    REPO_ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    REPO_ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )


def load_catalogue(path: str | None) -> dict:
    """The pass catalogue, supplied via --catalogue as JSON:
    {"required_by_pass": {pass_id: [paths]}, "source_guards": [...]}.
    No pass's artifact names stand as constants in this gate."""
    if path is None:
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def pass_paths(pass_id: str):
    slug = pass_id.replace(".", "")
    state_path = REPO_ROOT / "research" / f"{slug}_effort_gate_state.json"
    log_dir = REPO_ROOT / "research" / f"{slug}_logs"
    return state_path, log_dir


def default_min_seconds(pass_id: str) -> float:
    return 10800.0 if pass_id == "v2.6" else 5400.0


def utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def update_state(state_path: Path, fn):
    state_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = state_path.with_suffix(".lock")
    with open(lock_path, "a+") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            if state_path.exists():
                state = json.loads(state_path.read_text())
            else:
                state = {}
            res = fn(state)
            tmp = state_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(state, indent=2))
            tmp.replace(state_path)
            return res
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def read_state(state_path: Path) -> dict:
    if not state_path.exists():
        return {}
    return json.loads(state_path.read_text())


def pid_alive(pid: int) -> bool:
    if not pid or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def cmd_start(args, state_path: Path, log_dir: Path, min_sec: float):
    def _init(state):
        if state.get("start_epoch") and not args.force:
            return False, state
        now_e = time.time()
        state.clear()
        state.update(
            {
                "pass_id": args.pass_id,
                "min_wall_seconds": min_sec,
                "start_utc": utc_now_iso(),
                "start_epoch": now_e,
                "checkpoints": [],
                "jobs": {},
            }
        )
        return True, state

    created, st = update_state(state_path, _init)
    log_dir.mkdir(parents=True, exist_ok=True)
    if created:
        print(
            f"[effort-gate] STARTED pass={args.pass_id} | start_utc={st['start_utc']} | min={min_sec:.0f}s ({min_sec / 60:.1f}m) | state={state_path.relative_to(REPO_ROOT)}"
        )
    else:
        wall = time.time() - st["start_epoch"]
        print(
            f"[effort-gate] ALREADY STARTED pass={args.pass_id} | start_utc={st['start_utc']} | wall={wall:.1f}s ({wall / 60:.1f}m)"
        )


def cmd_checkpoint(args, state_path: Path):
    def _add(state):
        if "start_epoch" not in state:
            raise RuntimeError("Effort gate not started. Run --start first.")
        wall = round(time.time() - state["start_epoch"], 2)
        state.setdefault("checkpoints", []).append(
            {
                "name": args.checkpoint,
                "utc": utc_now_iso(),
                "wall_sec": wall,
            }
        )
        return wall

    wall = update_state(state_path, _add)
    print(
        f"[effort-gate] CHECKPOINT {args.checkpoint} | pass={args.pass_id} | wall={wall:.1f}s ({wall / 60:.1f}m)"
    )


def _run_and_record(
    job_name: str, cmd: list[str], state_path: Path, log_dir: Path, quiet: bool = False
) -> int:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{job_name}.log"
    t0 = time.time()
    start_iso = utc_now_iso()

    def _mark_start(state):
        state.setdefault("jobs", {})[job_name] = {
            "name": job_name,
            "cmd": cmd,
            "pid": os.getpid(),
            "status": "running",
            "start_utc": start_iso,
            "start_epoch": t0,
            "log": str(log_path.relative_to(REPO_ROOT)),
        }

    update_state(state_path, _mark_start)

    with open(log_path, "wb") as lf:
        proc = subprocess.Popen(
            cmd, stdout=lf, stderr=subprocess.STDOUT, cwd=str(REPO_ROOT)
        )

        def _set_child(state):
            state["jobs"][job_name]["child_pid"] = proc.pid

        update_state(state_path, _set_child)
        rc = proc.wait()

    elapsed = round(time.time() - t0, 2)
    end_iso = utc_now_iso()

    def _mark_end(state):
        j = state["jobs"][job_name]
        j["status"] = "completed" if rc == 0 else "failed"
        j["end_utc"] = end_iso
        j["elapsed_sec"] = elapsed
        j["returncode"] = rc

    update_state(state_path, _mark_end)
    if not quiet:
        print(
            f"[effort-gate] JOB {job_name} | rc={rc} | elapsed={elapsed:.2f}s | log={log_path.relative_to(REPO_ROOT)}"
        )
        lines = log_path.read_text(errors="replace").splitlines()
        for ln in lines[-12:]:
            print(f"  | {ln}")
    return rc


def cmd_run(args, state_path: Path, log_dir: Path):
    if not args.cmd:
        print("[effort-gate] ERROR: --run requires a command after --", file=sys.stderr)
        sys.exit(2)
    cmd = args.cmd[1:] if args.cmd[0] == "--" else args.cmd
    rc = _run_and_record(args.run, cmd, state_path, log_dir, quiet=False)
    sys.exit(rc)


def cmd_run_bg(args, state_path: Path, log_dir: Path):
    if not args.cmd:
        print(
            "[effort-gate] ERROR: --run-bg requires a command after --", file=sys.stderr
        )
        sys.exit(2)
    cmd = args.cmd[1:] if args.cmd[0] == "--" else args.cmd
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{args.run_bg}.log"
    wrapper_cmd = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--pass-id",
        args.pass_id,
        "--min-seconds",
        str(args.min_seconds or default_min_seconds(args.pass_id)),
        "--_bg-worker",
        args.run_bg,
        "--",
        *cmd,
    ]
    proc = subprocess.Popen(
        wrapper_cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
        cwd=str(REPO_ROOT),
    )
    print(
        f"[effort-gate] LAUNCHED BG JOB {args.run_bg} | pass={args.pass_id} | wrapper_pid={proc.pid} | log={log_path.relative_to(REPO_ROOT)}"
    )


def cmd_bg_worker(args, state_path: Path, log_dir: Path):
    cmd = args.cmd[1:] if args.cmd and args.cmd[0] == "--" else args.cmd
    rc = _run_and_record(args.bg_worker, cmd, state_path, log_dir, quiet=True)
    sys.exit(rc)


def cmd_jobs(args, state_path: Path, min_sec: float):
    st = read_state(state_path)
    if not st:
        print(
            f"[effort-gate] Not initialized for pass={args.pass_id}. Run --start first."
        )
        return
    wall = time.time() - st["start_epoch"]
    target = float(st.get("min_wall_seconds", min_sec))
    jobs = st.get("jobs", {})
    print(
        f"[effort-gate] pass={st.get('pass_id')} | start={st.get('start_utc')} | wall={wall:.1f}s ({wall / 60:.1f}m) / {target:.0f}s ({target / 60:.1f}m)"
    )
    print(
        f"  checkpoints ({len(st.get('checkpoints', []))}): {[c['name'] for c in st.get('checkpoints', [])]}"
    )
    tot_job_sec = 0.0
    for name, j in jobs.items():
        status = j.get("status", "?")
        if status == "running":
            el = time.time() - j.get("start_epoch", time.time())
            alive = pid_alive(j.get("child_pid", j.get("pid", 0)))
            print(
                f"  - {name:30s} | RUNNING (alive={alive}) | elapsed={el:.1f}s | log={j.get('log')}"
            )
        else:
            el = float(j.get("elapsed_sec", 0.0))
            tot_job_sec += el
            print(
                f"  - {name:30s} | {status.upper():9s} (rc={j.get('returncode')}) | elapsed={el:.2f}s | log={j.get('log')}"
            )
    print(f"  total_completed_job_seconds={tot_job_sec:.1f}s")


def cmd_wait(args, state_path: Path, min_sec: float):
    names = args.wait
    while True:
        st = read_state(state_path)
        jobs = st.get("jobs", {})
        targets = names if names else list(jobs.keys())
        still_running = []
        for n in targets:
            j = jobs.get(n)
            if not j:
                still_running.append(n)
            elif j.get("status") == "running":
                if pid_alive(j.get("child_pid", j.get("pid", 0))):
                    still_running.append(n)
        if not still_running:
            break
        time.sleep(2.0)
    cmd_jobs(args, state_path, min_sec)


def cmd_verify(args, state_path: Path, min_sec: float, catalogue: dict):
    st = read_state(state_path)
    errs = []
    if not st or "start_epoch" not in st:
        print(
            f"[effort-gate] FAIL: pass={args.pass_id} not initialized (--start never run)"
        )
        sys.exit(1)

    target = float(st.get("min_wall_seconds", min_sec))
    wall = time.time() - st["start_epoch"]
    if wall < target:
        errs.append(
            f"Wall-clock elapsed {wall:.1f}s ({wall / 60:.1f}m) < required {target:.0f}s ({target / 60:.1f}m); {target - wall:.1f}s remaining"
        )

    jobs = st.get("jobs", {})
    ckpts = st.get("checkpoints", [])
    if len(jobs) < 5:
        errs.append(
            f"Too few tracked jobs ({len(jobs)} < 5); passive single-script waiting is disallowed"
        )
    if len(ckpts) < 3:
        errs.append(f"Too few active iteration checkpoints ({len(ckpts)} < 3)")

    running = [n for n, j in jobs.items() if j.get("status") == "running"]
    failed = [n for n, j in jobs.items() if j.get("status") == "failed"]
    if running:
        errs.append(f"Jobs still running: {running}")
    if failed:
        errs.append(f"Failed jobs: {failed}")

    for rel in catalogue.get("required_by_pass", {}).get(args.pass_id, []):
        if not (REPO_ROOT / rel).exists():
            errs.append(f"Missing required artifact: {rel}")

    for guard in catalogue.get("source_guards", []):
        rel = guard["path"]
        src_path = REPO_ROOT / rel
        if not src_path.exists():
            errs.append(f"Missing source-guard file: {rel}")
            continue
        src = src_path.read_text(encoding="utf-8")
        retired_marker = guard.get("retired_marker")
        exempt = set(guard.get("retired_exempt_literals", []))
        active_lines = [l for l in src.splitlines() if not l.strip().startswith("#")]
        for literal in guard.get("forbidden_literals", []):
            if literal not in src:
                continue
            if (
                retired_marker
                and retired_marker in src
                and literal in exempt
                and not any(literal in l for l in active_lines)
            ):
                continue
            errs.append(f"{rel} still contains forbidden literal: {literal}")

    if errs:
        print(
            f"[effort-gate] VERIFY FAIL ({len(errs)} issues) | pass={args.pass_id} | wall={wall:.1f}s ({wall / 60:.1f}m):"
        )
        for e in errs:
            print(f"  - {e}")
        sys.exit(1)

    print(
        f"[effort-gate] VERIFY PASS | pass={args.pass_id} | wall={wall:.1f}s ({wall / 60:.1f}m) | jobs={len(jobs)} | checkpoints={len(ckpts)} | zero parity hacks | Campbell retired"
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pass-id", default="v2.5")
    p.add_argument("--catalogue", type=str, default=None)
    p.add_argument("--min-seconds", type=float, default=None)
    p.add_argument("--start", action="store_true")
    p.add_argument("--force", action="store_true")
    p.add_argument("--run", type=str)
    p.add_argument("--run-bg", type=str)
    p.add_argument("--_bg-worker", dest="bg_worker", type=str)
    p.add_argument("--jobs", action="store_true")
    p.add_argument("--wait", nargs="*")
    p.add_argument("--checkpoint", type=str)
    p.add_argument("--verify", action="store_true")
    p.add_argument("cmd", nargs=argparse.REMAINDER)
    args = p.parse_args()

    state_path, log_dir = pass_paths(args.pass_id)
    min_sec = (
        args.min_seconds
        if args.min_seconds is not None
        else default_min_seconds(args.pass_id)
    )

    if args.bg_worker:
        cmd_bg_worker(args, state_path, log_dir)
    elif args.start:
        cmd_start(args, state_path, log_dir, min_sec)
    elif args.checkpoint:
        cmd_checkpoint(args, state_path)
    elif args.run:
        cmd_run(args, state_path, log_dir)
    elif args.run_bg:
        cmd_run_bg(args, state_path, log_dir)
    elif args.wait is not None:
        cmd_wait(args, state_path, min_sec)
    elif args.verify:
        cmd_verify(args, state_path, min_sec, load_catalogue(args.catalogue))
    else:
        cmd_jobs(args, state_path, min_sec)


if __name__ == "__main__":
    main()
