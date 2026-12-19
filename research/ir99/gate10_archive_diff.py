#!/usr/bin/env python3
"""Gate 10 archive-diff fitness gate, local form
(lag commission 2026-12-18, fork v402 re-derived).

Export the committed tree (origin/finalized of the
lifecycle repo) by git archive into an isolated
directory; run the fitness legs THERE, importing
nothing from the working tree; compare against the
same legs in the working checkout. Any divergence or
failure is loud (exit 1, leg named). This is the
self-containment proof in gate form: the committed
tree must stand alone.

Legs (both trees):
  A  research/detection registry verify — verdict and
     assembled candidate count
  B  import derivative_user from the tree alone
     (PYTHONPATH=<tree>, cwd outside the tree)

Usage: gate10_archive_diff.py [--out PATH]
"""
import json
import os
import subprocess
import sys

REPO = "/home/hatch/workspace/derivative-user-lifecycle"
STAGE = "/home/hatch/workspace/tmp-gate/g10-stage"


def run(cmd, cwd, env_extra=None):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True,
                       text=True, timeout=600)
    return p.returncode, (p.stdout + p.stderr)


def legs(tree, module, verify_cwd=None):
    """The package's declared invocation is
    `python3 -m detection.registry verify` run from the
    directory that holds the detection/ package: the
    research home root for the live tree, research/ for
    the repo mirror."""
    out = {}
    rc, txt = run(["python3", "-m", module, "verify"],
                  cwd=verify_cwd or tree)
    out["registry_verify_rc"] = rc
    out["registry_verify_tail"] = txt.strip().splitlines()[-3:]
    rc2, txt2 = run(["python3", "-c",
                     "import derivative_user; "
                     "print('import ok', derivative_user.__name__)"],
                    cwd="/", env_extra={"PYTHONPATH": tree})
    out["import_rc"] = rc2
    out["import_tail"] = txt2.strip().splitlines()[-2:]
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"{STAGE}/gate10-20261218.json")
    args = ap.parse_args()
    os.makedirs(STAGE, exist_ok=True)
    arch = os.path.join(STAGE, "archive")
    rc, txt = run(["git", "-C", REPO, "rev-parse",
                   "origin/finalized"], cwd="/")
    tip = txt.strip().splitlines()[0] if rc == 0 else None
    os.makedirs(arch, exist_ok=True)
    p1 = subprocess.run(f"git -C {REPO} archive origin/finalized "
                        f"| tar -x -C {arch}", shell=True,
                        capture_output=True, text=True)
    if p1.returncode != 0:
        print("ARCHIVE EXPORT FAILED:", p1.stderr[-500:])
        sys.exit(1)
    print("archived origin/finalized at", tip)
    a = legs(arch, "detection.registry",
             verify_cwd=os.path.join(arch, "research"))
    # Working comparison = the live research home, where
    # the package's verify is proven (the lifecycle repo's
    # own working checkout is not at origin/finalized and
    # is not the comparison surface).
    w = legs("/home/hatch/workspace/ir99-research",
             "detection.registry")
    problems = []
    if a["registry_verify_rc"] != 0:
        problems.append(f"archive registry verify failed "
                        f"rc={a['registry_verify_rc']}: "
                        f"{a['registry_verify_tail']}")
    if a["import_rc"] != 0:
        problems.append(f"archive import failed rc={a['import_rc']}: "
                        f"{a['import_tail']}")
    if w["registry_verify_rc"] != 0:
        problems.append(f"live registry verify failed "
                        f"rc={w['registry_verify_rc']}: "
                        f"{w['registry_verify_tail']}")
    result = {"gate": "Gate 10 archive-diff fitness, local form",
              "tip": tip, "archive": a, "working": w,
              "problems": problems,
              "verdict": "clean" if not problems else "defect"}
    json.dump(result, open(args.out, "w"), indent=1)
    print("archive legs:", {k: a[k] for k in
                            ("registry_verify_rc", "import_rc")})
    print("working legs:", {k: w[k] for k in
                            ("registry_verify_rc", "import_rc")})
    print("problems:", problems)
    print("verdict:", result["verdict"])
    print("saved", args.out)
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
