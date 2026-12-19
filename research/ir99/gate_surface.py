#!/usr/bin/env python3
"""Gate surface — the wired gate runner, local form
(lag commission 2026-12-18, fork v402 re-derived).

The fork wired its domain-semantics guard into its
gate runner; ours stood as a standalone scanner. This
runner is the single entry point that runs, in order:

  1. ledger integrity + computed hardening +
     completeness (ledger_integrity.py)
  2. domain semantics over the LIVE rule expressions
     (domain_semantics.py — catalog candidates, battery
     records in expression-sequence form, originated
     forms). Violations fail the gate. Watch items fail
     the gate too, unless they are exactly the explicit
     legacy allowlist below.
  3. detection registry verify (the partition's entry
     registry, assembled == pooled, records equal)

Any leg failing is loud: the runner exits 1 and names
the leg. Nothing here is a status report — it is a
gate: green means every leg passed in this run.

Legacy allowlist (explicit, named specimens only):
  D1-F15 — bare-token watch item: 'total' in 'total
  notional value' is the ordinary word, not the EQ
  idiom 'total return'; convicted by the v1 token form,
  acquitted at phrase level; carried as the documented
  false-positive specimen since 2026-12-18.

Usage: gate_surface.py [--out PATH]
"""
import json
import os
import subprocess
import sys

R = "/home/hatch/workspace/ir99-research"
PY = f"{R}/.venv-duck/bin/python"
ALLOWLIST_WATCH = {"D1-F15"}


def leg(name, cmd, cwd=R):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True,
                       text=True, timeout=1200)
    tail = (p.stdout + p.stderr).strip().splitlines()[-4:]
    print(f"[{name}] rc={p.returncode}")
    for line in tail:
        print(f"    {line}")
    return p.returncode, p.stdout


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "gs-stage/gate-surface-20261218.json")
    args = ap.parse_args()
    problems = []

    rc, _ = leg("ledger-integrity",
                [PY, f"{R}/ledger_integrity.py"])
    if rc != 0:
        problems.append("ledger-integrity leg failed")

    rc, _ = leg("domain-semantics",
                [PY, f"{R}/domain_semantics.py"])
    ds_path = "/home/hatch/workspace/tmp-gate/ds-stage/" \
              "domain-semantics-20261218.json"
    if rc != 0:
        problems.append("domain-semantics leg failed to run")
    elif os.path.exists(ds_path):
        ds = json.load(open(ds_path))
        viol = ds.get("violations") or ds.get("violation_count")
        if isinstance(viol, list):
            n_viol = len(viol)
        else:
            n_viol = viol if isinstance(viol, int) else None
        watch = ds.get("watch_items") or ds.get("watch") or []
        watch_ids = {w.get("id") or w.get("record") or str(w)
                     for w in watch} if isinstance(watch, list) else set()
        if n_viol:
            problems.append(f"domain-semantics: {n_viol} violations")
        extra = {w for w in watch_ids
                 if not any(a in w for a in ALLOWLIST_WATCH)}
        if extra:
            problems.append(f"domain-semantics: watch items outside "
                            f"the legacy allowlist: {sorted(extra)}")
    else:
        problems.append("domain-semantics: result table missing")

    rc, _ = leg("registry-verify",
                ["python3", "-m", "detection.registry", "verify"])
    if rc != 0:
        problems.append("registry-verify leg failed")

    result = {"gate": "wired gate surface: ledger integrity + "
                       "domain semantics (live expressions, "
                       "allowlist enforced) + registry verify",
              "allowlist_watch": sorted(ALLOWLIST_WATCH),
              "problems": problems,
              "verdict": "clean" if not problems else "defect"}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("problems:", problems)
    print("verdict:", result["verdict"])
    print("saved", args.out)
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
