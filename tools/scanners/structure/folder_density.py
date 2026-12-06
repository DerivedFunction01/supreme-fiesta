"""Flags folders over the direct-child file cap.

Counts tracked files, direct children only; over MAX_FILES is a
finding, the band a notice, band additions past HEAD an error.
Sanctioned folders are named in _SANCTIONED with their reason
and list as notices, so the sanction is visible in every run.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from collections import Counter
from pathlib import Path, PurePosixPath

from tools.scanners._common import SKIP_DIRS, tracked_paths

RULE = "folder-density"
MAX_FILES = 20
CREEP_FILES = 16

# folder -> reason the folder stands over the cap at this landing.
_SANCTIONED = {
    "derivative_user/apps/generator2": (
        "the landed app is one flat module family; regrouping is the "
        "app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests": (
        "the landed app's suite mirrors its flat module family; "
        "regrouping rides the same follow-up"
    ),
}


def _walked(root: Path) -> list[str]:
    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            found.append((Path(dirpath) / name).relative_to(root).as_posix())
    return found


def _counts(paths: list[str]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for path in paths:
        counts[PurePosixPath(path).parent.as_posix()] += 1
    return dict(counts)


def _folder_counts(root: Path) -> dict[str, int]:
    tracked = tracked_paths(root)
    if tracked is None:
        tracked_set = [p for p in _walked(root) if ".git" not in p.split("/")]
        return _counts(tracked_set)
    return _counts(sorted(tracked))


def _head_counts(root: Path) -> dict[str, int] | None:
    git = shutil.which("git")
    if git is None:
        return None
    try:
        result = subprocess.run(
            [git, "ls-tree", "-r", "--name-only", "HEAD"],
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
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    return _counts(lines)


def scan(root: Path) -> list[tuple[str, int, str]]:
    counts = _folder_counts(root)
    head = _head_counts(root)
    hits: list[tuple[str, int, str]] = []
    for folder in sorted(counts):
        count = counts[folder]
        if count > MAX_FILES:
            if folder not in _SANCTIONED:
                hits.append((folder, 0, RULE))
        elif count > CREEP_FILES and head is not None:
            if folder in head and count > head[folder]:
                hits.append((folder, 0, "folder-density/band-addition"))
    return hits


def notices(root: Path) -> list[tuple[str, int, str]]:
    counts = _folder_counts(root)
    head = _head_counts(root)
    out: list[tuple[str, int, str]] = []
    for folder in sorted(counts):
        count = counts[folder]
        if count > MAX_FILES and folder in _SANCTIONED:
            out.append((folder, 0, "folder-density/sanctioned-over-cap"))
        elif count > CREEP_FILES:
            if head is None or folder not in head or count <= head[folder]:
                out.append((folder, 0, "folder-density/creep-band"))
    return out
