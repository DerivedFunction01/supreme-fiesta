#!/usr/bin/env python3
"""Watcher for the joint step6 pricing formation (27 shards), v2.

Placement order for every new fire / re-drive (class-8 determinations,
15:07 + 15:22 EST, as amended by the restart-reconcile dispositions):
  1. msi-hx18 (local form, --target msi-hx18; cap 4 concurrent joint)
  2. hp-envy  (local form, --target hp-envy;  cap 9)
  3. marble-tower-85 (colab form, --daemonize; cap 9)
Never teal. One live attempt per shard across all forms. msi is
probed once per pass (ssh through its forwarder); a failed probe or a
dispatch refusal falls to the next venue in the same pass order.

Write-off handling:
- s9 run T192413Z is WRITTEN OFF (coordinator disposition): never
  collected, never counted live; the shard re-drives only once the
  written-off run's remote tree is verified dead (ssh pgrep check).
- s19 run T195338Z: LIVE venue-side (coordinator correction —
  heartbeat and DOWNLOAD_OK/STAGE_OK read on the venue at ~20:21Z;
  the record's frozen last_evidence is collector lag). NO write-off
  and NO re-fire for s19 under any record-face predicate; it stands
  driver-managed and is collected from T195338Z on completion.
- Any other shard whose attempts all sit past the evidence clock
  (15m colab / 30m local) re-drives fresh in the same order.
- s1: verdicts are taken ONLY from the re-placement run T192512Z;
  the original attempt is never collected.

Collection: completed runs are collected via collect_shard.py
(results-branch route, sha-verified, doc counts vs shard manifest).
State: watch-state.json; log: watch-log.jsonl.
"""
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

VENUE = Path.home() / "workspace/supreme-octo-robot/pipeline/venue"
RUNS = VENUE / "results/runs"
JOINT = Path.home() / "workspace/fx-front-scratch/joint"
CALLER = "derivative-user:gen2"
TERMINAL = {"complete", "failed"}
S1_COLLECT_RUN = "deriv-joint-step6-pricing-s1-20261212-20261212T192512Z"
WO_RUNS = {
    9: "deriv-joint-step6-pricing-s9-local-20261212-20261212T192413Z",
}
# Duplicate attempts birthed by watcher v3's misread board at
# 20:38-20:44Z and killed at their trees in the same movement:
# never collected, never counted live, never a fire basis.
DEAD_RUNS = {
    "deriv-joint-step6-pricing-s19-local-20261212-20261212T204040Z",
    "deriv-joint-step6-pricing-s18-local-20261212-20261212T204040Z",
    "deriv-joint-step6-pricing-s17-local-20261212-20261212T204041Z",
    "deriv-joint-step6-pricing-s15-local-20261212-20261212T204042Z",
    "deriv-joint-step6-pricing-s15-local-20261212-20261212T204209Z",
    "deriv-joint-step6-pricing-s6-local-20261212-20261212T204043Z",
    "deriv-joint-step6-pricing-s6-local-20261212-20261212T204356Z",
    "deriv-joint-step6-pricing-s11-local-20261212-20261212T204117Z",
    "deriv-joint-step6-pricing-s13-local-20261212-20261212T204139Z",
}
# Shards this watcher never fires: s1 (priced, collected); s19
# (stands driver-managed on T195338Z per the coordinator correction);
# s6 (attempt set settled by coordinator disposition — T203315Z is
# the live attempt of record; T205125Z stood beside it until it was
# killed in this chain's duplicate cure at 21:19Z, minutes before
# the coordinator's face update naming it standing arrived);
# s9 (re-drive owned by a separate builder at the coordinator's
# seat; the leg's T204929Z attempt is hands-off here).
NEVER_FIRE = {1, 6, 9, 19}
# Shards collected from exactly one named attempt:
COLLECT_ONLY = {
    1: "deriv-joint-step6-pricing-s1-20261212-20261212T192512Z",
    6: "deriv-joint-step6-pricing-s6-local-20261212-20261212T203315Z",
}
# Runs never collected and never counted (killed duplicates and
# hands-off attempts):
HANDS_OFF_RUNS = {
    "deriv-joint-step6-pricing-s6-local-20261212-20261212T204823Z",
    "deriv-joint-step6-pricing-s6-local-20261212-20261212T205125Z",
    "deriv-joint-step6-pricing-s6-local-20261212-20261212T210133Z",
    "deriv-joint-step6-pricing-s15-local-20261212-20261212T204643Z",
    "deriv-joint-step6-pricing-s15-local-20261212-20261212T205013Z",
    "deriv-joint-step6-pricing-s9-local-20261212-20261212T204929Z",
}
CAPS = {"msi-hx18": 4, "hp-envy": 9, "marble-tower-85": 9}
DEADLINE = time.time() + 4 * 3600
PASS_SLEEP = 180
# Confirmed launch (rewrite target 3): a fire is not counted as
# launched until its run record is born AND carries
# launch_confirmed_at / root_pid (or a terminal state). The
# confirmation deadline is the venue write-off clock — 15 min
# Colab / 30 min local — polled every 15 s. No record birth inside
# the clock is a fire_dead, logged in the same pass with the
# venue-run output tail, not discovered 600 s / 3 fires later.
CONFIRM_POLL_S = 15
CONFIRM_DEADLINE_S = {"colab": 900, "local": 1800}
RUN_ID_RE = re.compile(r"deriv-[A-Za-z0-9\-]+-\d{8}T\d{6}Z")
SSH_KEY = str(Path.home() / "workspace/.keys/id_ed25519_venue")


def now():
    return datetime.now(timezone.utc)


def log(event, **kw):
    rec = {"at": now().isoformat(), "event": event, **kw}
    with open(JOINT / "watch-log.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)


def job_names(k):
    return (f"deriv-joint-step6-pricing-s{k}-20261212",
            f"deriv-joint-step6-pricing-s{k}-local-20261212")


def read_runs():
    """All joint run records; None if any record fails to parse —
    a partially read board is never a fire basis."""
    runs = []
    for p in RUNS.glob("deriv-joint-step6-pricing-*.json"):
        try:
            runs.append(json.loads(p.read_text()))
        except Exception:
            return None
    return runs


def shard_of(job):
    return int(job.split("pricing-", 1)[1].split("-")[0][1:])


def ev_age_min(run):
    ev = run.get("last_evidence_at")
    if not ev:
        return 1e9
    return (now() - datetime.fromisoformat(ev)).total_seconds() / 60.0


def is_local(run):
    return run.get("venue") == "local"


def venue_key(run):
    if is_local(run):
        return run.get("target") or "hp-envy"
    return (run.get("session") or "").split("-r1")[0]


def ssh_probe(port, remote_cmd, timeout=25):
    argv = ["ssh", "-o", "BatchMode=yes", "-o", f"ConnectTimeout=15",
            "-p", str(port), "-i", SSH_KEY, "agent@127.0.0.1", remote_cmd]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        return r.stdout
    except Exception:
        return ""


def msi_validates():
    """msi validates only on the lease's own fresh pulse face:
    last pulse ok and <5 min old. (An ssh banner read is not the
    runner's verdict — dispatch refused STALE while ssh answered.)"""
    try:
        lease = json.loads((VENUE / "var/lease-local-main.json").read_text())
        if lease.get("last_pulse_result") != "ok":
            return False
        age = (now() - datetime.fromisoformat(lease["last_pulse_at"])) \
            .total_seconds() / 60.0
        return age < 5
    except Exception:
        return False


def remote_tree_alive(run_id, port):
    out = ssh_probe(port, f"pgrep -f '{run_id}' | head -1")
    return bool(out.strip())


def confirm_launch(run_id, form, out_text, k, venue, job):
    """Poll the run record until launch is confirmed, inside the
    write-off clock for the form. Returns True on confirmation;
    on no record birth / no confirmation inside the clock, logs
    fire_dead with the captured venue-run output tail and returns
    False — the silent mid-launch death (s5 teal form) now
    surfaces in the firing pass, not ~1,464 s later."""
    deadline = time.time() + CONFIRM_DEADLINE_S[form]
    born = False
    while time.time() < deadline:
        path = RUNS / f"{run_id}.json"
        if path.exists():
            born = True
            try:
                rec = json.loads(path.read_text())
            except Exception:
                rec = None
            if rec and (rec.get("launch_confirmed_at")
                        or rec.get("root_pid")
                        or rec.get("state") in TERMINAL):
                log("launch_confirmed", shard=k, venue=venue, job=job,
                    run_id=run_id, state=rec.get("state"))
                return True
        time.sleep(CONFIRM_POLL_S)
    log("fire_dead", shard=k, venue=venue, job=job, run_id=run_id,
        record_born=born, tail=out_text[-400:])
    return False


def fire(k, venue):
    """Confirmed launch: capture the venue-run reply (never a
    bare Popen into an unread .out file), parse the run_id, and
    confirm the launch against the run record before returning.
    Returns the run_id on a confirmed launch, else None."""
    if venue in ("msi-hx18", "hp-envy"):
        job = job_names(k)[1]
        argv = ["bin/venue-run", job, "--caller", CALLER, "--target", venue]
        tag = "msi" if venue == "msi-hx18" else "local"
        form = "local"
    else:
        job = job_names(k)[0]
        argv = ["bin/venue-run", job, "--caller", CALLER,
                "--session", "marble-tower-85", "--daemonize"]
        tag = "marble"
        form = "colab"
    out = JOINT / f"fire-joint-pricing-s{k}-{tag}-watch.out"
    try:
        res = subprocess.run(argv, cwd=VENUE, capture_output=True,
                             text=True,
                             timeout=CONFIRM_DEADLINE_S[form] + 120)
    except subprocess.TimeoutExpired:
        log("fire_dead", shard=k, venue=venue, job=job,
            reason="venue_run_timeout", tail="")
        return None
    text = res.stdout + res.stderr
    with open(out, "a") as f:
        f.write(text)
    m = RUN_ID_RE.search(text)
    if res.returncode != 0 or not m:
        log("fire_dead", shard=k, venue=venue, job=job,
            rc=res.returncode, tail=text[-400:])
        return None
    run_id = m.group(0)
    log("fire", shard=k, venue=venue, job=job, run_id=run_id)
    if confirm_launch(run_id, form, text, k, venue, job):
        return run_id
    return None


def poll(run_id):
    """Checked poll: the venue-run reply is captured and its
    return code read; a failed poll is logged with its tail in
    the same pass instead of vanishing into an unread .out file."""
    out = JOINT / f"poll-watch-{run_id[-13:-1]}.out"
    try:
        res = subprocess.run(["bin/venue-run", "--poll", run_id,
                              "--caller", CALLER],
                             cwd=VENUE, capture_output=True, text=True,
                             timeout=1200)
    except subprocess.TimeoutExpired:
        log("poll_failed", run_id=run_id, reason="timeout")
        return
    with open(out, "a") as f:
        f.write(res.stdout + res.stderr)
    if res.returncode != 0:
        log("poll_failed", run_id=run_id, rc=res.returncode,
            tail=(res.stdout + res.stderr)[-400:])
        return
    log("poll", run_id=run_id)


def main():
    collected = {}
    written_off = {}
    poll_attempted = {}
    checkpoint_collect_attempted = {}
    fire_count = {}
    last_fire = {}
    clear_passes = {}  # shard -> consecutive fully-read passes with no live attempt
    wo_blocked = set()  # shards whose written-off tree still lives
    log("watch_start_v5")
    while time.time() < DEADLINE:
        runs = read_runs()
        if runs is None:
            log("board_unreadable_skip_pass")
            time.sleep(PASS_SLEEP)
            continue
        excluded = set(WO_RUNS.values()) | DEAD_RUNS | HANDS_OFF_RUNS
        live = [r for r in runs if r.get("state") not in TERMINAL
                and r["run_id"] not in excluded]
        by_shard = {}
        for r in runs:
            by_shard.setdefault(shard_of(r["job"]), []).append(r)
        # --- collect completed shards
        for k in range(27):
            if k in collected or k == 9:
                continue
            for r in by_shard.get(k, []):
                if r.get("state") != "complete":
                    continue
                if r["run_id"] in excluded:
                    continue
                if k in COLLECT_ONLY and r["run_id"] != COLLECT_ONLY[k]:
                    continue
                try:
                    res = subprocess.run(
                        ["python3", str(JOINT / "collect_shard.py"),
                         r["run_id"], str(k)],
                        capture_output=True, text=True, timeout=1800)
                except subprocess.TimeoutExpired:
                    log("collect_timeout", shard=k, run_id=r["run_id"])
                    continue
                if res.returncode == 0:
                    collected[k] = json.loads(res.stdout)
                    log("collected", shard=k, run_id=r["run_id"],
                        verdict_docs=collected[k]["verdict_docs"])
                else:
                    log("collect_failed", shard=k, run_id=r["run_id"],
                        rc=res.returncode, tail=(res.stdout + res.stderr)[-400:])
        # --- incremental harvest on checkpoint evidence (rewrite
        # target 2): a live run whose record carries checkpoint
        # evidence (progress/checkpoint units >= 1) is collected in
        # --checkpoint mode, at most every 900 s per run. Promoted
        # verdict files already pulled to the results branch are
        # sha-verified and harvested then, so a venue loss costs at
        # most the in-flight sub-shard, never the promoted ones.
        # The terminal collection above remains the closing form.
        for k in range(27):
            if k in collected or k == 9:
                continue
            for r in by_shard.get(k, []):
                if r.get("state") in TERMINAL:
                    continue
                if r["run_id"] in excluded:
                    continue
                if k in COLLECT_ONLY and r["run_id"] != COLLECT_ONLY[k]:
                    continue
                units = max(r.get("progress_units") or 0,
                            r.get("last_checkpoint_units") or 0)
                if units < 1:
                    continue
                if time.time() - checkpoint_collect_attempted.get(
                        r["run_id"], 0) < 900:
                    continue
                checkpoint_collect_attempted[r["run_id"]] = time.time()
                try:
                    res = subprocess.run(
                        ["python3", str(JOINT / "collect_shard.py"),
                         r["run_id"], str(k), "--checkpoint"],
                        capture_output=True, text=True, timeout=1800)
                except subprocess.TimeoutExpired:
                    log("checkpoint_collect_timeout", shard=k,
                        run_id=r["run_id"])
                    continue
                if res.returncode == 0:
                    try:
                        summary = json.loads(res.stdout)
                    except Exception:
                        summary = {}
                    log("checkpoint_collected", shard=k,
                        run_id=r["run_id"],
                        verdict_docs=summary.get("verdict_docs"),
                        partial=summary.get("partial"))
                else:
                    log("checkpoint_collect_failed", shard=k,
                        run_id=r["run_id"], rc=res.returncode,
                        tail=(res.stdout + res.stderr)[-400:])
        # --- tenancy over live attempts (written-off runs excluded)
        tenancy = {}
        for r in live:
            tenancy[venue_key(r)] = tenancy.get(venue_key(r), 0) + 1
        # --- written-off shards: check the dead-tree condition
        for k, rid in list(WO_RUNS.items()):
            if k in collected:
                continue
            attempts = by_shard.get(k, [])
            fresh = [r for r in attempts
                     if r["run_id"] != rid and r.get("state") not in TERMINAL]
            if fresh:
                wo_blocked.discard(k)
                continue
            port = 2223  # both written-off runs are on hp-envy
            if remote_tree_alive(rid, port):
                if k not in wo_blocked:
                    log("wo_tree_still_live", shard=k, run_id=rid)
                wo_blocked.add(k)
            else:
                if k in wo_blocked:
                    log("wo_tree_dead", shard=k, run_id=rid)
                wo_blocked.discard(k)
        # --- fires / re-drives
        msi_ok = None
        for k in range(27):
            if k in collected or k in wo_blocked or k in NEVER_FIRE:
                continue
            attempts = by_shard.get(k, [])
            live_attempts = [r for r in attempts
                             if r.get("state") not in TERMINAL
                             and r["run_id"] not in excluded]
            if live_attempts:
                clear_passes[k] = 0
                continue
            if attempts and any(r.get("state") == "complete"
                                and r["run_id"] not in excluded
                                for r in attempts):
                continue  # collection leg owns it
            # a fire needs two consecutive fully-read passes agreeing
            # the shard has no live attempt
            clear_passes[k] = clear_passes.get(k, 0) + 1
            if clear_passes[k] < 2:
                continue
            if attempts and k not in WO_RUNS:
                real = [r for r in attempts if r["run_id"] not in excluded]
                if real:
                    newest_ev = min(ev_age_min(r) for r in real)
                    clocks = [30.0 if is_local(r) else 15.0 for r in real]
                    if newest_ev < max(clocks):
                        continue
                    written_off.setdefault(k, []).extend(
                        r["run_id"] for r in real
                        if r["run_id"] not in written_off.get(k, []))
                    log("write_off", shard=k,
                        attempts=[r["run_id"] for r in real])
            if fire_count.get(k, 0) >= 4:
                log("fire_not_taking", shard=k)
                continue
            if time.time() - last_fire.get(k, 0) < 600:
                continue
            if msi_ok is None:
                msi_ok = msi_validates()
                log("msi_probe", ok=msi_ok)
            placed = None
            if msi_ok and tenancy.get("msi-hx18", 0) < CAPS["msi-hx18"]:
                placed = "msi-hx18"
            elif tenancy.get("hp-envy", 0) < CAPS["hp-envy"]:
                placed = "hp-envy"
            elif tenancy.get("marble-tower-85", 0) < CAPS["marble-tower-85"]:
                placed = "marble-tower-85"
            if not placed:
                continue
            rid = fire(k, placed)
            if rid is not None:
                tenancy[placed] = tenancy.get(placed, 0) + 1
            # A fire_dead still counts against the fire cap and the
            # re-fire throttle: the failure is named in the log in
            # the firing pass, and the cap/throttle govern retries.
            fire_count[k] = fire_count.get(k, 0) + 1
            last_fire[k] = time.time()
        # --- re-poll stale-evidence live runs
        for r in live:
            if ev_age_min(r) > 12 \
                    and time.time() - poll_attempted.get(r["run_id"], 0) > 900:
                poll_attempted[r["run_id"]] = time.time()
                poll(r["run_id"])
        state = {
            "at": now().isoformat(),
            "collected": {str(k): v["verdict_docs"] for k, v in collected.items()},
            "tenancy": tenancy,
            "written_off": written_off,
            "wo_runs": WO_RUNS,
            "wo_blocked": sorted(wo_blocked),
            "live": [r["run_id"] for r in live],
        }
        (JOINT / "watch-state.json").write_text(json.dumps(state, indent=1))
        if len(collected) == 27:
            log("all_collected")
            return 0
        time.sleep(PASS_SLEEP)
    log("deadline_reached", collected=sorted(collected))
    return 1


if __name__ == "__main__":
    sys.exit(main())
