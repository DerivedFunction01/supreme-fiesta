"""Root validation gate: format, lint, policy scanners, tests.

Modes: plain runs targeted pytest; --all the full suite; --fast
skips tests; --scan scanners only; --test pytest only; a path
argument passes explicit test paths to pytest.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY_PATHS = ["check.py", "derivative_user", "tools", "tests"]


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
    parser.add_argument("--battery", action="store_true",
                        help="run the battery gate leg over the paths "
                             "named (battery JSON files); the leg "
                             "convicts on findings and never passes "
                             "vacuously")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    python = sys.executable

    if args.scan:
        run_scanners()
        print("==> scan passed.")
        return

    if args.battery:
        run_cmd("battery gate",
                [python, str(ROOT / "tools" / "battery_gate.py"),
                 *args.paths])
        print("==> battery gate passed.")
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
