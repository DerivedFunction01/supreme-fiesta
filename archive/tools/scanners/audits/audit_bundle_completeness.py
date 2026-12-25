"""Clean-Checkout Bundle Completeness Gate (`production/audit_bundle_completeness.py`).

Verifies all required modules are git-tracked and (with --clean-worktree)
that a fresh git-archive checkout passes all 8 release gates with zero
external borrows and loud FileNotFoundError when caches are absent.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tarfile
import tempfile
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

REQUIRED_TRACKED = (
    "derivative_user/engine/families/chainspec.py",
    "production/class_compiler.py",
    "production/efts_token_matcher.py",
    "derivative_user/engine/families/eftsleaf.py",
    "production/efts_pure_scorer.py",
    "production/efts_pure_rules.py",
    "production/chainspec_ir.py",
    "production/chainspec_fx_cp_cr.py",
    "production/chainspec_eq.py",
    "production/chainspec_ast_utils.py",
    "production/table_stage_b.py",
    "production/two_stage_compiler.py",
    "production/test_two_stage_compiler.py",
    "production/audit_efts_compliance.py",
    "production/audit_python_regex_vs_efts.py",
    "production/audit_plan_checklist.py",
    "production/audit_extended_hygiene.py",
    "production/audit_oos_leakage.py",
    "production/audit_chainspec_efts_parity.py",
    "audit_gate_violations.py",
    "verify_efts_pure_v116.py",
)

GATE_CMDS = (
    [
        sys.executable,
        "-m",
        "unittest",
        "tests/test_chainspec.py",
        "tests/test_classifier.py",
        "tests/test_efts_scorer_lifecycle.py",
        "tests/test_eftsleaf.py",
        "tests/test_hitcache.py",
        "tests/test_two_stage_html_tables.py",
        "-q",
    ],
    [sys.executable, "production/test_two_stage_compiler.py"],
    [sys.executable, "production/audit_efts_compliance.py"],
    [sys.executable, "production/audit_python_regex_vs_efts.py"],
    [sys.executable, "production/audit_plan_checklist.py"],
    [sys.executable, "audit_gate_violations.py"],
    [sys.executable, "production/audit_extended_hygiene.py"],
    [sys.executable, "production/audit_oos_leakage.py"],
    [sys.executable, "production/audit_chainspec_efts_parity.py"],
)


def check_git_tracked(repo_root: Path) -> list[str]:
    proc = subprocess.run(
        ["git", "ls-files"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = set(proc.stdout.splitlines())
    missing = [p for p in REQUIRED_TRACKED if p not in tracked]
    return missing


def run_clean_worktree(repo_root: Path, run_scorer: bool = False) -> list[str]:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="fiesta_clean_wt_") as tmpdir:
        tmp_path = Path(tmpdir)
        tar_path = tmp_path / "head.tar"
        subprocess.run(
            ["git", "archive", "--format=tar", "-o", str(tar_path), "HEAD"],
            cwd=repo_root,
            check=True,
        )
        wt = tmp_path / "worktree"
        wt.mkdir()
        with tarfile.open(tar_path) as tf:
            tf.extractall(wt)

        env = os.environ.copy()
        env["PYTHONPATH"] = "."
        # Strip DERIVATIVE_USER_* for the loud-failure test
        clean_env = {
            k: v for k, v in env.items() if not k.startswith("DERIVATIVE_USER_")
        }
        fail_check = subprocess.run(
            [
                sys.executable,
                "-c",
                "from production.efts_pure_scorer import EFTSIndex; EFTSIndex()",
            ],
            cwd=wt,
            env=clean_env,
            capture_output=True,
            text=True,
        )
        if fail_check.returncode == 0 or "FileNotFoundError" not in fail_check.stderr:
            errors.append(
                f"[LOUD_CACHE_FAIL] Expected FileNotFoundError on missing cache, got rc={fail_check.returncode}"
            )

        for cmd in GATE_CMDS:
            proc = subprocess.run(
                cmd,
                cwd=wt,
                env=env,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                errors.append(
                    f"[CLEAN_WT_GATE_FAIL] {' '.join(cmd)} -> rc={proc.returncode}\n{proc.stdout[-400:]}\n{proc.stderr[-400:]}"
                )

        if run_scorer:
            proc = subprocess.run(
                [sys.executable, "verify_efts_pure_v116.py"],
                cwd=wt,
                env=env,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                errors.append(
                    f"[CLEAN_WT_SCORER_FAIL] verify_efts_pure_v116.py -> rc={proc.returncode}\n{proc.stderr[-400:]}"
                )
    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-worktree", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()

    missing = check_git_tracked(REPO_ROOT)
    print("=== Bundle Completeness Gate ===")
    print(f"  required_tracked_missing: {len(missing)}")
    if missing:
        for m in missing:
            print(f"  MISSING_TRACKED: {m}")
        sys.exit(1)

    if args.clean_worktree:
        errs = run_clean_worktree(REPO_ROOT, run_scorer=args.score)
        print(f"  clean_worktree_errors   : {len(errs)}")
        if errs:
            for e in errs:
                print(e)
            sys.exit(1)

    print("PASS: Bundle Completeness Gate satisfied (0 violations).")


if __name__ == "__main__":
    main()
