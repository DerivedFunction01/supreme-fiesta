"""Fail-closed denylist scanner for personal and form-level literals.

Checks STARTER_DENYLIST_FILE, var/config/denylist.txt, or form_denylist.txt."""

from __future__ import annotations

import os
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.content.denylist_match import (
    line_matches,
    parse_literals,
)
from classifier.scanners.content.portability import scanned_files
from classifier.scanners.files import rel

DENYLIST_ENV_VAR = "STARTER_DENYLIST_FILE"
DEFAULT_DENYLIST_PATH = Path("var/config/denylist.txt")
FORM_DENYLIST_PATH = Path("classifier/config/form_denylist.txt")

# Exact repo-relative paths exempt because they define denylist/pattern rules.
EXACT_EXEMPT_PATHS = frozenset(
    {
        "classifier/scanners/content/negation_semantics.py",
        "classifier/config/form_denylist.txt",
    }
)


def _resolve_denylist(root: Path) -> tuple[Path | None, bool]:
    """(path, from_env) for the denylist in force, if any."""
    raw = os.environ.get(DENYLIST_ENV_VAR)
    if raw:
        return Path(raw), True
    default = root / DEFAULT_DENYLIST_PATH
    if default.is_file():
        return default, False
    form_default = root / FORM_DENYLIST_PATH
    if form_default.is_file():
        return form_default, False
    return None, False


def _load_denylist(root: Path) -> list[str]:
    """The provisioned literals; empty when no list resolves."""
    denylist_path, _from_env = _resolve_denylist(root)
    if denylist_path is None:
        return []
    try:
        lines = denylist_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return parse_literals(lines)


def denylist_provisioned(root: Path) -> bool:
    """Whether a denylist resolves for this clone."""
    return bool(_load_denylist(root))


def _read_lines(path: Path) -> list[str] | None:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def scan(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    literals = _load_denylist(root)
    if not literals:
        return [
            Finding(
                scanner="denylist",
                rule="denylist/unprovisioned",
                path=str(FORM_DENYLIST_PATH),
                line=None,
                message="no denylist provisioned in this clone (fail-closed)",
            )
        ]
    denylist_path, _from_env = _resolve_denylist(root)
    denylist_real = None
    if denylist_path is not None:
        try:
            denylist_real = denylist_path.resolve()
        except OSError:
            denylist_real = None
    for path in scanned_files(root):
        if denylist_real is not None:
            try:
                if path.resolve() == denylist_real:
                    continue  # never scan the denylist itself
            except OSError:
                pass
        relpath = rel(root, path)
        if relpath in EXACT_EXEMPT_PATHS:
            continue
        lines = _read_lines(path)
        if lines is None:
            continue
        for lineno, line in enumerate(lines, start=1):
            if line_matches(line, literals):
                # NEVER include the literal or the line content here.
                findings.append(
                    Finding(
                        scanner="denylist",
                        rule="denylist/personal",
                        path=relpath,
                        line=lineno,
                        message=(
                            "personal or form denylist literal present (content withheld)"
                        ),
                    )
                )
    return findings


SCANNER = Scanner(
    name="denylist",
    description="fail-closed denylist literals in tracked content",
    run=scan,
)
