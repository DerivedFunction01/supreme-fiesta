"""Flags credential-shaped and token-shaped strings.

Generic legs over tracked content: SSN shape, credential
assignments with a non-placeholder value, token shapes. The
personal denylist is a separate scanner (denylist_literals).
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import rel_posix, tracked_or_walked

RULE = "literal"
SCAN_SUFFIXES = (".py", ".md", ".toml", ".yaml", ".yml")
EXCLUDED_PREFIX = "tests/tools/"

SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
CREDENTIAL_RE = re.compile(
    r"""(?i)\b(password|passwd|secret|token|api_key|apikey)\b"""
    r"""\s*=\s*["']([^"']+)["']"""
)
GITHUB_TOKEN_RE = re.compile(r"ghp_[A-Za-z0-9]{20,}")

PLACEHOLDER_MARKERS = (
    "example",
    "placeholder",
    "changeme",
    "change-me",
    "xxxx",
    "dummy",
    "sample",
    "test",
    "fake",
    "none",
    "null",
)


def _is_placeholder(value: str) -> bool:
    lowered = value.strip().lower()
    if len(lowered) < 4:
        return True
    if len(set(lowered)) == 1:
        return True
    return any(marker in lowered for marker in PLACEHOLDER_MARKERS)


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    hits: list[tuple[str, int, str]] = []
    for lineno, line in enumerate(lines, start=1):
        if SSN_RE.search(line):
            hits.append((relpath, lineno, "literal/ssn-shaped"))
        match = CREDENTIAL_RE.search(line)
        if match and not _is_placeholder(match.group(2)):
            hits.append((relpath, lineno, "literal/credential-shaped"))
        if GITHUB_TOKEN_RE.search(line):
            hits.append((relpath, lineno, "literal/token-shaped"))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in tracked_or_walked(root, SCAN_SUFFIXES):
        if rel_posix(root, path).startswith(EXCLUDED_PREFIX):
            continue
        hits.extend(_scan_file(root, path))
    return hits
