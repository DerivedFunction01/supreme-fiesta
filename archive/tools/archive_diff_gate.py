#!/usr/bin/env python3
"""Archive-diff fitness gate (CHECKLIST 11.R9): the
committed tree, exported by git archive, must pass the
same registry-verify and package-import legs as the live
surface. Exit 0 = clean; 1 = defect, leg named.
"""

import argparse
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path


def run(cmd, cwd, env_extra=None):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=600
    )
    return p.returncode, (p.stdout + p.stderr)


def legs(tree, module, package_name, verify_cwd=None):
    """Run the two fitness legs against one tree."""
    out = {}
    rc, txt = run(["python3", "-m", module, "verify"], cwd=verify_cwd or tree)
    out["registry_verify_rc"] = rc
    out["registry_verify_tail"] = txt.strip().splitlines()[-3:]
    rc2, txt2 = run(
        [
            "python3",
            "-c",
            f"import {package_name}; print('import ok', {package_name}.__name__)",
        ],
        cwd=str(Path(tree).parent),
        env_extra={"PYTHONPATH": tree},
    )
    out["import_rc"] = rc2
    out["import_tail"] = txt2.strip().splitlines()[-2:]
    return out


def evaluate(archive_legs, working_legs):
    """The conviction rules over the two leg results."""
    problems = []
    if archive_legs["registry_verify_rc"] != 0:
        problems.append(
            f"archive registry verify failed "
            f"rc={archive_legs['registry_verify_rc']}: "
            f"{archive_legs['registry_verify_tail']}"
        )
    if archive_legs["import_rc"] != 0:
        problems.append(
            f"archive import failed rc={archive_legs['import_rc']}: "
            f"{archive_legs['import_tail']}"
        )
    if working_legs["registry_verify_rc"] != 0:
        problems.append(
            f"live registry verify failed "
            f"rc={working_legs['registry_verify_rc']}: "
            f"{working_legs['registry_verify_tail']}"
        )
    return problems


def export_archive(repo, ref, arch_dir):
    """Export ref of repo into arch_dir via git archive."""
    tar_path = arch_dir.parent / "archive.tar"
    with open(tar_path, "wb") as fh:
        p = subprocess.run(
            ["git", "-C", str(repo), "archive", ref],
            stdout=fh,
            stderr=subprocess.PIPE,
            text=False,
        )
    if p.returncode != 0:
        print("ARCHIVE EXPORT FAILED:", p.stderr.decode()[-500:])
        return False
    arch_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path) as tf:
        tf.extractall(arch_dir, filter="data")
    return True


def default_root():
    """The repo root: the paths spine when the package is
    importable, else the git toplevel of the working dir."""
    try:
        from derivative_user.foundation.paths import RootPaths

        return RootPaths.discover().root
    except ImportError:
        rc, txt = run(["git", "rev-parse", "--show-toplevel"], cwd=".")
        if rc != 0:
            raise SystemExit(
                "repo root not derivable: pass --repo explicitly"
            ) from None
        return Path(txt.strip().splitlines()[0])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--repo",
        default=None,
        help="repo to archive (default: the paths spine root)",
    )
    ap.add_argument("--ref", default="origin/finalized")
    ap.add_argument(
        "--stage",
        default=None,
        help="scratch dir for the archive export "
        "(default: <root>/var/archive-diff-stage)",
    )
    ap.add_argument(
        "--research-home",
        required=True,
        help="live comparison surface holding the package",
    )
    ap.add_argument("--package-module", default="detection.registry")
    ap.add_argument(
        "--package-dir",
        default="research",
        help="dir inside the archive holding the package",
    )
    ap.add_argument("--package-name", default="derivative_user")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    repo = Path(args.repo) if args.repo else default_root()
    sys.path.insert(0, str(default_root()))
    stage = Path(args.stage) if args.stage else repo / "var" / "archive-diff-stage"
    out_path = Path(args.out) if args.out else stage / "archive-diff-result.json"
    stage.mkdir(parents=True, exist_ok=True)
    arch = stage / "archive"
    rc, txt = run(["git", "-C", str(repo), "rev-parse", args.ref], cwd=str(stage))
    tip = txt.strip().splitlines()[0] if rc == 0 else None
    if not export_archive(repo, args.ref, arch):
        return 1
    print("archived", args.ref, "at", tip)
    a = legs(
        str(arch),
        args.package_module,
        args.package_name,
        verify_cwd=str(arch / args.package_dir),
    )
    # The working comparison is the live research home, where
    # the package's verify is proven; the repo's own working
    # checkout is not the comparison surface.
    w = legs(args.research_home, args.package_module, args.package_name)
    problems = evaluate(a, w)
    result = {
        "gate": "archive-diff fitness gate",
        "tip": tip,
        "archive": a,
        "working": w,
        "problems": problems,
        "verdict": "clean" if not problems else "defect",
    }
    from derivative_user.foundation.atomic import write_text_atomic

    write_text_atomic(out_path, json.dumps(result, indent=1))
    print(
        "archive legs:",
        {k: a[k] for k in ("registry_verify_rc", "import_rc")},
    )
    print(
        "working legs:",
        {k: w[k] for k in ("registry_verify_rc", "import_rc")},
    )
    print("problems:", problems)
    print("verdict:", result["verdict"])
    print("saved", out_path)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
