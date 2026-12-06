"""Flags tracked text that does not resolve inside the repo.

No /Users, /opt, or /tmp absolute paths, no tilde-anchored paths
beyond the infra-paths scanner's coverage, no drive letters, no
specific untracked plan files or dated memory logs, and no
tracked code naming another repository when a repo set is
provisioned as data. The /home leg is not carried: infra-paths
owns absolute home paths in tracked text.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from tools.scanners._common import rel_posix, tracked_or_walked

RULE = "portability"
SCAN_SUFFIXES = (
    ".py",
    ".md",
    ".toml",
    ".yaml",
    ".yml",
    ".json",
    ".sh",
    ".txt",
)
CODE_SUFFIXES = (".py", ".sh")
EXTRA_FILES = (".gitignore",)
EXCLUDED_PREFIX = "tests/tools/"
EXCEPTION_FILES: tuple[str, ...] = ()

_MARKER = "portability" + "-exception:"
EXCEPTION_DIRECTIVE_RE = re.compile(re.escape(_MARKER) + r"\s*(\S+)\s+—\s*(\S.*)$")

_BOUNDARY = r"(?<![\w/.-])"
_PATH_TAIL = r"[\w.-]+(?:/[\w.-]+)*"

ABS_USERS_RE = re.compile(_BOUNDARY + "/Users/" + _PATH_TAIL)
ABS_OPT_RE = re.compile(_BOUNDARY + "/opt/" + _PATH_TAIL)
ABS_TMP_RE = re.compile(_BOUNDARY + "/tmp/" + _PATH_TAIL)
DRIVE_RE = re.compile(
    r"(?<![\w])[A-Za-z]" + ":" + r"\\" + r"|(?<=[\s\"'(=])[A-Za-z]" + ":" + "/"
)
TILDE_RE = re.compile(_BOUNDARY + r"~/[\w.-][\w./-]*")
PLAN_FILE_RE = re.compile(
    r"\.plans/(?!finished/)[\w.-]+\.(?:md|json|ya?ml)"
    r"|\.plans/(?!finished/)[\w.-]+/"
    r"|\.plans/finished/[\w.-]+\.(?:md|json|ya?ml)"
)
DATED_MEMORY_RE = re.compile(_BOUNDARY + r"memory/\d{4}-\d{2}-\d{2}")

GENERIC_LEGS = (
    ("portability/abs-path", ABS_USERS_RE),
    ("portability/abs-path", ABS_OPT_RE),
    ("portability/abs-path", ABS_TMP_RE),
    ("portability/abs-path", DRIVE_RE),
    ("portability/home-path", TILDE_RE),
    ("portability/untracked-ref", PLAN_FILE_RE),
    ("portability/untracked-ref", DATED_MEMORY_RE),
)

REPO_SET_ENV_VAR = "DERIVATIVE_REPO_SET_FILE"
DEFAULT_REPO_SET_PATH = Path("var/config/repo-set.txt")


def _scanned_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in tracked_or_walked(root, SCAN_SUFFIXES):
        if rel_posix(root, path).startswith(EXCLUDED_PREFIX):
            continue
        files.append(path)
    for name in EXTRA_FILES:
        extra = root / name
        if extra.is_file() and extra not in files:
            files.append(extra)
    return files


def _read_lines(path: Path) -> list[str] | None:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def _declared_exceptions(relpath: str, lines: list[str]) -> set[str]:
    if relpath not in EXCEPTION_FILES:
        return set()
    found = set()
    for line in lines:
        match = EXCEPTION_DIRECTIVE_RE.search(line)
        if match:
            found.add(match.group(1))
    return found


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    lines = _read_lines(path)
    if lines is None:
        return []
    exceptions = _declared_exceptions(relpath, lines)
    hits: list[tuple[str, int, str]] = []
    for lineno, line in enumerate(lines, start=1):
        if relpath not in EXCEPTION_FILES and EXCEPTION_DIRECTIVE_RE.search(line):
            hits.append((relpath, lineno, "portability/exception-misuse"))
        for rule, pattern in GENERIC_LEGS:
            for match in pattern.finditer(line):
                if match.group(0) in exceptions:
                    continue
                hits.append((relpath, lineno, rule))
    return hits


def _load_repo_set(root: Path) -> list[str]:
    raw = os.environ.get(REPO_SET_ENV_VAR)
    repo_set_path = Path(raw) if raw else root / DEFAULT_REPO_SET_PATH
    if not repo_set_path.is_file():
        return []
    try:
        lines = repo_set_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]


def _repo_ref_hits(root: Path) -> list[tuple[str, int, str]]:
    names = [name for name in _load_repo_set(root) if name != root.name]
    if not names:
        return []
    alternation = "|".join(
        re.escape(name) for name in sorted(names, key=len, reverse=True)
    )
    pattern = re.compile(r"(?<![\w-])(" + alternation + r")(?![\w-])")
    hits: list[tuple[str, int, str]] = []
    for path in tracked_or_walked(root, CODE_SUFFIXES):
        relpath = rel_posix(root, path)
        if relpath.startswith(EXCLUDED_PREFIX):
            continue
        lines = _read_lines(path)
        if lines is None:
            continue
        exceptions = _declared_exceptions(relpath, lines)
        for lineno, line in enumerate(lines, start=1):
            for match in pattern.finditer(line):
                if match.group(0) in exceptions:
                    continue
                hits.append((relpath, lineno, "portability/external-repo-ref"))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in _scanned_files(root):
        hits.extend(_scan_file(root, path))
    hits.extend(_repo_ref_hits(root))
    return hits
