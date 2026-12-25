"""Flags tracked runtime files under var/.

Runtime never lives in tracked source: any tracked path under
var/ is a finding. When git cannot answer, the leg degrades to
a notice rather than failing or passing silently.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

RULE = "tracking"


def _git_ls_files(root: Path) -> list[str] | None:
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
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def scan(root: Path) -> list[tuple[str, int, str]]:
    tracked = _git_ls_files(root)
    if tracked is None:
        return []
    return [
        (path, 0, "tracking/var-tracked") for path in tracked if path.startswith("var/")
    ]


def notices(root: Path) -> list[tuple[str, int, str]]:
    if _git_ls_files(root) is None:
        return [("-", 0, "tracking/var-unchecked")]
    return []
