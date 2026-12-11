"""Root validation gate: format, lint, policy scanners, tests.

Modes:
  python check.py          # format check, lint, scanners, targeted pytest
  python check.py --all    # full pytest suite (explicit instruction only)
  python check.py --fast   # format, lint, scanners; skips tests
  python check.py --scan   # policy scanners only
  python check.py --test   # pytest only (full suite with --all)
  python check.py <path>   # explicit test path(s) passed to pytest
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY_PATHS = ["check.py", "paths.py", "tools", "tests"]
for _pkg in ("src", "llm", "register", "spec", "stores", "families", "generator2"):
    _dir = ROOT / _pkg
    if _dir.is_dir() and any(_dir.rglob("*.py")):
        PY_PATHS.append(_pkg)


def run_cmd(label: str, cmd: list[str]) -> None:
    print(f"==> {label}")
    result = subprocess.run(cmd, check=False, cwd=ROOT)
    if result.returncode != 0:
        sys.exit(result.returncode)


def run_scanners() -> None:
    print("==> policy scanners")
    sys.path.insert(0, str(ROOT))
    from tools.scanners.run_all import run_all

    code = run_all(ROOT)
    if code != 0:
        sys.exit(code)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--fast", action="store_true")
    parser.add_argument("--scan", action="store_true")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    python = sys.executable

    if args.scan:
        run_scanners()
        print("==> scan passed.")
        return

    if not args.test:
        run_cmd(
            "ruff format check",
            [python, "-m", "ruff", "format", "--check", *PY_PATHS],
        )
        run_cmd("ruff lint check", [python, "-m", "ruff", "check", *PY_PATHS])
        run_scanners()
        if args.fast:
            print("==> fast check passed (tests skipped).")
            return

    test_paths = args.paths or ["tests"]
    if args.all or args.paths:
        label = "pytest"
    else:
        label = "pytest (targeted: tests/)"
    cmd = [python, "-m", "pytest", "-n", str(args.workers), *test_paths]
    run_cmd(label, cmd)
    print("==> gate passed.")


if __name__ == "__main__":
    main()
