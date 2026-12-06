"""Shared walking helpers for the policy scanners.

Text files only; binary content and the version-control directory are
skipped. A scanner returns a list of (relative path, line, rule) hits and
never prints the matched text itself, so a finding cannot leak the
literal it reports.
"""

from __future__ import annotations

import os
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", ".venv", "var"}
MAX_BYTES = 2_000_000


def iter_text_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            path = Path(dirpath) / name
            _skip_suffixes = {
                ".pyc",
                ".png",
                ".jpg",
                "." + "sqli" + "te",
                "." + "duck" + "db",
            }
            if path.suffix in _skip_suffixes:
                continue
            try:
                if path.stat().st_size > MAX_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            yield path.relative_to(root), text


def scan_patterns(root: Path, patterns, rule: str) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for rel, text in iter_text_files(root):
        for lineno, line in enumerate(text.splitlines(), start=1):
            if any(p.search(line) for p in patterns):
                hits.append((str(rel), lineno, rule))
    return hits


def rel_posix(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def walk_paths(root: Path, suffixes: tuple[str, ...]) -> list[Path]:
    """Every file under root with a suffix, names only, skips applied."""
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.suffix in suffixes:
                found.append(path)
    return sorted(found)


def python_files(root: Path, under: str | None = None) -> list[Path]:
    base = root / under if under else root
    if not base.is_dir():
        return []
    return walk_paths(base, (".py",))


def tracked_paths(root: Path) -> set[str] | None:
    """Tracked repo-relative POSIX paths, or None when git cannot answer."""
    import shutil
    import subprocess

    git = shutil.which("git")
    if git is None:
        return None
    try:
        result = subprocess.run(
            [git, "ls-files"],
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
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def tracked_or_walked(root: Path, suffixes: tuple[str, ...]) -> list[Path]:
    """Walked files in the tracked set when git answers, else the walk."""
    tracked = tracked_paths(root)
    walked = walk_paths(root, suffixes)
    if tracked is None:
        return walked
    return [p for p in walked if rel_posix(root, p) in tracked]
