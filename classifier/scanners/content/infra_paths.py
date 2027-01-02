"""Infra-paths scanner: the residue portability does not carry.

Home-anchored references in the ``$HOME`` form, and provisioned
infrastructure repository names in non-code tracked text; the
absolute and tilde forms are portability's legs, in its home.
"""

from __future__ import annotations

import re
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.files import CODE_SUFFIXES, MIRROR_TEST_PREFIX, rel
from classifier.scanners.content.portability import load_repo_names, scanned_files

HOME_ANCHOR_RE = re.compile(r"(?<![\w/.-])\$(?:HOME|\{HOME\})/")


def _read_lines(path: Path) -> list[str] | None:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def _repo_name_pattern(root: Path) -> re.Pattern[str] | None:
    """The provisioned infra-repo alternation, or None."""
    names = [name for name in load_repo_names(root) if name != root.name]
    if not names:
        return None
    alternation = "|".join(
        re.escape(name) for name in sorted(names, key=len, reverse=True)
    )
    return re.compile(r"(?<![\w-])(" + alternation + r")(?![\w-])")


def scan(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    name_pattern = _repo_name_pattern(root)
    for path in scanned_files(root):
        relpath = rel(root, path)
        if relpath.startswith(MIRROR_TEST_PREFIX):
            continue
        lines = _read_lines(path)
        if lines is None:
            continue
        in_code = path.suffix in CODE_SUFFIXES
        for lineno, line in enumerate(lines, start=1):
            if HOME_ANCHOR_RE.search(line):
                findings.append(
                    Finding(
                        scanner="infra_paths",
                        rule="infra-paths/home-anchor",
                        path=relpath,
                        line=lineno,
                        message="home-anchored reference (content withheld)",
                    )
                )
            if name_pattern is None or in_code:
                continue
            for match in name_pattern.finditer(line):
                findings.append(
                    Finding(
                        scanner="infra_paths",
                        rule="infra-paths/repo-name",
                        path=relpath,
                        line=lineno,
                        message=(
                            f"non-code tracked text names infrastructure "
                            f"repository '{match.group(1)}'"
                        ),
                    )
                )
    return findings


SCANNER = Scanner(
    name="infra_paths",
    description="no $HOME anchors or infra repo names in tracked text",
    run=scan,
)
