"""Flags code files over the line cap and creep-band growth.

Over MAX_LINES is a finding; a non-suite file in the creep band
lists as a notice and may not grow past HEAD. Sanctioned over-cap
files are named in _SANCTIONED with their reason and list as
notices, so the sanction is visible in every run.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from tools.scanners._common import rel_posix, tracked_or_walked

RULE = "file-length"
MAX_LINES = 800
CREEP_LINES = 700
CODE_SUFFIXES = (".py", ".sh")

# path -> reason the file stands over the cap at this landing.
_SANCTIONED = {
    "derivative_user/apps/generator2/atoms.py": (
        "landed app module over the cap; the split is the app lane's follow-up"
    ),
}


def _is_suite(path: Path) -> bool:
    name = path.name
    return name.startswith("test_") or path.stem.endswith("_test")


def _head_count(root: Path, relpath: str) -> int | None:
    git = shutil.which("git")
    if git is None:
        return None
    try:
        result = subprocess.run(
            [git, "show", f"HEAD:{relpath}"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return len(result.stdout.splitlines())


def _counts(root: Path) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for path in tracked_or_walked(root, CODE_SUFFIXES):
        try:
            count = len(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeDecodeError):
            continue
        out.append((rel_posix(root, path), count))
    return sorted(out)


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for relpath, count in _counts(root):
        if count > MAX_LINES:
            if relpath not in _SANCTIONED:
                hits.append((relpath, 0, RULE))
        elif count >= CREEP_LINES and not _is_suite(Path(relpath)):
            head = _head_count(root, relpath)
            if head is not None and count > head:
                hits.append((relpath, 0, "file-length/band-growth"))
    return hits


def notices(root: Path) -> list[tuple[str, int, str]]:
    out: list[tuple[str, int, str]] = []
    for relpath, count in _counts(root):
        if count > MAX_LINES and relpath in _SANCTIONED:
            out.append((relpath, 0, "file-length/sanctioned-over-cap"))
        elif CREEP_LINES <= count <= MAX_LINES and not _is_suite(Path(relpath)):
            head = _head_count(root, relpath)
            if head is None or count <= head:
                out.append((relpath, 0, "file-length/creep-band"))
    return out
