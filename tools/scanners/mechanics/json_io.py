"""Flags private JSON helpers and non-atomic JSON writes.

A private canonical-JSON helper yields a second serialization,
so identity hashes stop agreeing; a direct write of a dumps
payload can leave a truncated file. The canonical form's home
is the stores manifest; the atomic writer's home is
derivative_user.foundation.atomic.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "json-io"
CANONICAL_HOME = "derivative_user/infra/stores/manifest.py"
_EXCLUDED_PREFIXES = ("tests/", "tools/scanners/")
_HELPER_DEF = re.compile(
    r"^def (canonical_json|dump_json|write_json|save_json|dumps_json)\s*\("
)
_STREAM_DUMP = re.compile(r"\bjson\.dump\s*\(")
_NON_ATOMIC_WRITE = re.compile(r"\.(?:write_text|write_bytes)\(\s*json\.dumps\s*\(")


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        relpath = rel_posix(root, path)
        if relpath.startswith(_EXCLUDED_PREFIXES) or "tests" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if _HELPER_DEF.match(line) and relpath != CANONICAL_HOME:
                hits.append((relpath, lineno, "json-io/redundant-definition"))
        for match in _STREAM_DUMP.finditer(text):
            hits.append((relpath, _line_of(text, match.start()), "json-io/stream-dump"))
        for match in _NON_ATOMIC_WRITE.finditer(text):
            hits.append(
                (relpath, _line_of(text, match.start()), "json-io/non-atomic-write")
            )
    return hits
