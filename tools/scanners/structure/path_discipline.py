"""Flags path construction outside the paths spine.
One home determines the root: derivative_user/foundation/paths. Root climbs,
__file__ chains, slash-carrying literals, join constructions, and cwd roots
outside sanctioned homes are findings; absolute home paths are infra-paths'.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "path-discipline"
_OWN_PREFIX = "tools/scanners/"
_SPINE_NAMES = {"paths.py", "paths.sh"}

CLIMB_PARENTS = re.compile(r"__file__[^\n]*\.parents\[\s*[1-9]")
CLIMB_PARENT_CHAIN = re.compile(r"__file__[^\n]*\.parent\.parent")
DIRNAME = re.compile(r"dirname\s*\(")
FILE_CHAIN = re.compile(r"Path\(\s*__file__\s*\)")
FILE_DIRNAME = re.compile(r"(?:os\.path\.)?dirname\(\s*__file__\s*\)")
CHAIN_TAIL = re.compile(r"\.parents?\b|\)\s*/")
JOIN_LITERAL = re.compile(r"os\.path\.join\s*\([^)]*[\"']")
CWD_ROOT = re.compile(r"os\.getcwd\(\)|Path\.cwd\(\)")
_LITERAL = re.compile(r"(?:f|rf|fr)?([\"'])((?:\\.|(?!\1).)*)\1")
_SEGMENTED = re.compile(r"[\w.%-]+(/[\w.%-]+)+")
_PATH_SUFFIXES = {
    "py",
    "md",
    "json",
    "yaml",
    "yml",
    "toml",
    "txt",
    "csv",
    "parquet",
    "db",
    "html",
    "htm",
    "xml",
    "sql",
    "sh",
    "cfg",
    "ini",
    "pin",
}
_FIRST_SEGMENTS = {"data", "var"}

# Declared derivations, in declaration form {path, kind}: a declared finding
# prints as a notice with its kind and never fails the gate; a declaration
# whose file no longer carries a pattern is a stale-exception finding.
EXCEPTIONS: tuple[dict[str, str], ...] = (
    {
        "path": "check.py",
        "kind": "the gate harness's own repo-root derivation",
    },
    {
        "path": "derivative_user/domain/spec/data.py",
        "kind": "the spec package's one data-directory derivation, "
        "homed in its data module and consumed by its renderer",
    },
    {
        "path": "derivative_user/infra/stores/resources.py",
        "kind": "a platform probe path (/proc/meminfo) read by the "
        "memory-budget derivation: a system file, not a tree path",
    },
    {
        "path": "derivative_user/engine/pqfire_base.py",
        "kind": "a platform probe path (/proc/self/status) read by "
        "the fire engine's RSS watchdog: a system file, not a "
        "tree path",
    },
    {
        "path": "census/run_proof.py",
        "kind": "the step-5 campaign call site's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/run_stage_a.py",
        "kind": "the Stage A population run's own location "
        "derivations: the bootstrap climb for its imports and the "
        "script-directory anchor for its sibling census artifacts",
    },
    {
        "path": "census/step6/step6_pricing.py",
        "kind": "the step-6 pricing call site's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/step6/step6_portfolio.py",
        "kind": "the step-6 aggregate call site's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/step6/step6_run.py",
        "kind": "the step-6 campaign runner's own location "
        "derivations: the bootstrap climb for its imports and "
        "the script-directory anchor for its sibling engine",
    },
    {
        "path": "census/step6/step6_sample.py",
        "kind": "the step-6 sample draw call site's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/step6/build_joint_inputs.py",
        "kind": "the step-6 joint inputs builder's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/step6/build_joint_jobs.py",
        "kind": "the step-6 joint job builder's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/step6/build_joint_local_jobs.py",
        "kind": "the step-6 joint local job builder's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
    {
        "path": "census/step6/watch_joint.py",
        "kind": "the step-6 joint watcher's own repo-root "
        "derivation: a direct-script call site whose bootstrap "
        "climb puts the tree root on sys.path for its imports",
    },
)


def _is_path_literal(content: str) -> bool:
    if "://" in content or not content:
        return False
    if content.startswith("/") and not content.startswith("//"):
        return True
    if content.startswith(("./", "../")):
        return True
    if not _SEGMENTED.fullmatch(content):
        return False
    first, _, last = content.partition("/")
    tail = last.rsplit("/", 1)[-1]
    if first in _FIRST_SEGMENTS:
        return True
    if "." in tail and tail.rsplit(".", 1)[-1] in _PATH_SUFFIXES:
        return True
    return False


def _scan_text(text: str) -> list[tuple[int, str]]:
    rows: list[tuple[int, str]] = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        ctx = lines[i - 1] + "\n" + line if i else line
        lineno = i + 1
        if "__file__" in ctx and (
            CLIMB_PARENTS.search(ctx)
            or CLIMB_PARENT_CHAIN.search(ctx)
            or len(DIRNAME.findall(ctx)) >= 2
        ):
            rows.append((lineno, "path-discipline/root-climb"))
            continue
        if FILE_DIRNAME.search(line) or (
            FILE_CHAIN.search(line) and CHAIN_TAIL.search(line)
        ):
            rows.append((lineno, "path-discipline/file-chain"))
            continue
        if any(_is_path_literal(m.group(2)) for m in _LITERAL.finditer(line)):
            rows.append((lineno, "path-discipline/slash-literal"))
            continue
        if JOIN_LITERAL.search(line):
            rows.append((lineno, "path-discipline/join-construction"))
            continue
        if CWD_ROOT.search(line):
            rows.append((lineno, "path-discipline/cwd-root"))
    return rows


def _declared_kind(relpath: str) -> str | None:
    for decl in EXCEPTIONS:
        if relpath == decl["path"]:
            return decl["kind"]
    return None


def _population(root: Path) -> list[Path]:
    out: list[Path] = []
    for path in python_files(root):
        relpath = rel_posix(root, path)
        parts = relpath.split("/")
        if "tests" in parts or relpath.startswith(_OWN_PREFIX):
            continue
        if parts[-1] in _SPINE_NAMES:
            continue
        out.append(path)
    return out


def _rows(root: Path) -> tuple[dict[str, list[tuple[int, str]]], set[str]]:
    found: dict[str, list[tuple[int, str]]] = {}
    scanned: set[str] = set()
    for path in _population(root):
        relpath = rel_posix(root, path)
        scanned.add(relpath)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        rows = _scan_text(text)
        if rows:
            found[relpath] = rows
    return found, scanned


def scan(root: Path) -> list[tuple[str, int, str]]:
    found, scanned = _rows(root)
    hits: list[tuple[str, int, str]] = []
    for relpath, rows in sorted(found.items()):
        if _declared_kind(relpath) is not None:
            continue
        for lineno, rule in rows:
            hits.append((relpath, lineno, rule))
    for decl in EXCEPTIONS:
        if decl["path"] in scanned and decl["path"] not in found:
            hits.append((decl["path"], 0, "path-discipline/stale-exception"))
    return hits


def notices(root: Path) -> list[tuple[str, int, str]]:
    found, _scanned = _rows(root)
    out: list[tuple[str, int, str]] = []
    for relpath, rows in sorted(found.items()):
        if _declared_kind(relpath) is None:
            continue
        for lineno, rule in rows:
            out.append((relpath, lineno, rule))
    return out
