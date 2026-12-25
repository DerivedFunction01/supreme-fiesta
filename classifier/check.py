"""The classifier apparatus's own test entry.

The archived gate does not return; the apparatus carries its own
gate in this entry. Checks register here as data — name, owning
step, surface — and the runner executes the built ones, reports
the unbuilt ones by name with their owning step, and exits
nonzero on any built check's failure. An unbuilt check is never
reported as a pass. Each later step's verify names the check it
lands; when it lands, its entry here flips from NOT BUILT to a
callable and the gate grows by exactly that check.

Run: python3 -m classifier.check (from the repo root), or
python3 classifier/check.py. Fixtures for the checks stand under
classifier/tests/ and are fictional in construction.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent
SCHEMA = HOME / "SCHEMA.md"
RULES = HOME / "RULES.md"

SCHEMA_SECTIONS = [
    "Filing identity and document set",
    "The per-filing index record",
    "The form record",
    "The number slot's normalization grammar",
    "The tag vocabulary",
    "The decision record",
    "Result-file form and destination",
    "The frame declaration",
    "The control set and its floors",
    "Fire-time reads",
    "The rounds ledger",
]


def check_apparatus_sections() -> list[str]:
    """Both apparatus docs stand, and the schema carries every
    section its consumers cite."""
    problems = []
    for doc in (SCHEMA, RULES):
        if not doc.is_file():
            problems.append(f"missing apparatus doc: {doc.name}")
    if problems:
        return problems
    schema_text = SCHEMA.read_text(encoding="utf-8")
    for section in SCHEMA_SECTIONS:
        if f"## " not in schema_text or section not in schema_text:
            problems.append(f"schema section not standing: {section}")
    return problems


def check_cross_references() -> list[str]:
    """Every section reference between the two docs resolves to a
    standing section of the doc it names."""
    problems = []
    schema_text = SCHEMA.read_text(encoding="utf-8")
    rules_text = RULES.read_text(encoding="utf-8")
    schema_heads = {
        int(n) for n in re.findall(r"^## (\d+)\.", schema_text, re.M)
    }
    for n in re.findall(r"classifier/SCHEMA\.md` §(\d+)", rules_text):
        if int(n) not in schema_heads:
            problems.append(f"RULES.md cites SCHEMA.md §{n}, not standing")
    for n in re.findall(r"SCHEMA\.md` §(\d+)", schema_text):
        if int(n) not in schema_heads:
            problems.append(f"SCHEMA.md cites its §{n}, not standing")
    return problems


# name, owning step, callable or None (None = registered, unbuilt)
CHECKS = [
    ("apparatus-sections", 1, check_apparatus_sections),
    ("apparatus-cross-references", 1, check_cross_references),
    ("fixture-index-build", 2, None),
    ("index-build-verify", 4, None),
    ("core-fixture-decisions", 5, None),
]


def main() -> int:
    failed = False
    for name, step, fn in CHECKS:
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
