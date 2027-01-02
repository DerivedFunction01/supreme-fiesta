"""The hardened gate: checks register here as data (name, owning
step, surface); built checks run and unbuilt ones report by name,
never as a pass; fixtures are fictional.
Run: python3 -m classifier.check or python3 classifier/check.py."""

from __future__ import annotations

import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent

# Run by path, the interpreter puts this file's directory on
# sys.path, not the repo root; the entry resolves its own root
# so the classifier package imports either way.
sys.path.insert(0, str(HOME.parent))

from classifier.check_references import check_references
from classifier.check_scanners import scanner_checks


# name, owning step, callable or None (None = registered, unbuilt)
CHECKS = [
    ("reference-resolution", 6, check_references),
    *scanner_checks(),
]


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    selected: set[str] | None = None
    i = 0
    while i < len(args):
        if args[i] == "--only" and i + 1 < len(args):
            if selected is None:
                selected = set()
            for item in args[i + 1].split(","):
                item = item.strip()
                if item:
                    selected.add(item)
            i += 2
        elif args[i].startswith("--only="):
            if selected is None:
                selected = set()
            for item in args[i].split("=", 1)[1].split(","):
                item = item.strip()
                if item:
                    selected.add(item)
            i += 1
        else:
            print(f"FAIL       cli: unknown argument {args[i]!r}")
            return 1
    if selected is not None:
        known = {name for name, _, _ in CHECKS}
        unknown = sorted(selected - known)
        if unknown:
            print(f"FAIL       cli: unknown check(s) {unknown}")
            return 1
    failed = False
    for name, step, fn in CHECKS:
        if selected is not None and name not in selected:
            continue
        if fn is None:
            print(f"NOT BUILT  {name} (step {step})")
            continue
        problems = fn()
        if problems:
            failed = True
            for problem in problems:
                print(f"FAIL       {name}: {problem}")
        else:
            print(f"PASS       {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
