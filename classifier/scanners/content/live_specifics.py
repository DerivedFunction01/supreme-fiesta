"""Live-specifics scanner: no real filing specifics as specimens.

Accession numbers, specimen keys, stored-artifact names, and
database file names enter tracked content only at sanctioned
data homes; everywhere else they are live specifics.
"""

from __future__ import annotations

import re
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.files import MIRROR_TEST_PREFIX, rel
from classifier.scanners.content.portability import scanned_files

# The scanner infrastructure is exempt by design: the patterns
# below are stated here as data, not carried as specimens.
EXCLUDED_PREFIX = "classifier/scanners/"

PATTERNS = (
    ("live-specifics/accession", re.compile(r"\b\d{10}-\d{2}-\d{6}\b")),
    ("live-specifics/specimen-key", re.compile(r"\b\d{4,7}_\d{4}\b")),
    (
        "live-specifics/artifact-store",
        re.compile(r"\b(?:efts-hits|hit-store|body-store|reg-bodies)\b"),
    ),
    ("live-specifics/db-file", re.compile(r"\.(?:duckdb|sqlite)\b")),
)

# Sanctioned data homes, by exact path: the standing docs that
# carry the register's own record of its stored artifacts.
SANCTIONED_PATHS = frozenset(
    {"docs/CHECKLIST.md", "docs/INDEX.md", "docs/SPEC.md"}
)


def _read_lines(path: Path) -> list[str] | None:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def scan(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in scanned_files(root):
        relpath = rel(root, path)
        if relpath.startswith(EXCLUDED_PREFIX):
            continue
        if relpath.startswith(MIRROR_TEST_PREFIX):
            continue
        if relpath in SANCTIONED_PATHS:
            continue
        lines = _read_lines(path)
        if lines is None:
            continue
        for lineno, line in enumerate(lines, start=1):
            for rule, pattern in PATTERNS:
                if pattern.search(line):
                    findings.append(
                        Finding(
                            scanner="live_specifics",
                            rule=rule,
                            path=relpath,
                            line=lineno,
                            message=(
                                "live program specific in tracked content "
                                "(content withheld)"
                            ),
                        )
                    )
    return findings


SCANNER = Scanner(
    name="live_specifics",
    description="no real filings or stored artifacts as specimens",
    run=scan,
)
