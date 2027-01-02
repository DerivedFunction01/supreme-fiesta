"""Path-discipline scanner: path derivation has one spine.

Text-level scan: root climbs, cwd roots, hardcoded home
roots, and hardcoded PATH literals in shell outside the
paths spine are findings.
"""

from __future__ import annotations

import re
from pathlib import Path

from classifier.scanners.base import (
    SEVERITY_NOTICE,
    Finding,
    Scanner,
)
from classifier.scanners.files import (
    MIRROR_TEST_PREFIX,
    python_files,
    rel,
    walk_tracked,
)

EXCLUDED_PATH = "classifier/scanners/structure/path_discipline.py"
EXCLUDED_PREFIX = MIRROR_TEST_PREFIX
# Test trees are the standing declaration (fixture location
# derivation), so the tests/ tree is out of scope entirely.
TEST_PREFIX = "classifier/tests/"

CLIMB_PARENTS = re.compile(r"__file__[^\n]*\.parents\[\s*[1-9]")
CLIMB_PARENT_CHAIN = re.compile(r"__file__[^\n]*\.parent\.parent")
DIRNAME = re.compile(r"dirname\s*\(")
JOIN_SEGMENT = re.compile(r"[\"']\.\.[\"']")
CWD_ROOT = re.compile(r"os\.getcwd\(\)|Path\.cwd\(\)")
HARDCODED_ROOT = re.compile(r"[\"']" + "/home/")
PATH_ASSIGN = re.compile(r"^\s*(?:export\s+)?PATH\s*=\s*(\"[^\"]*\"|'[^']*'|\S+)")

PATHS_MODULE_NAMES = ("paths.py", "paths.sh")

# Declared derivations, in the leg's declaration form:
# {path, kind}. A declared finding prints as a notice with
# its kind and never fails the gate.

# A "skill:" path matches wherever a "skills" segment
# anchors its tail, flat or under one group segment:
# one declaration covers every layout the skill lands in.
EXCEPTIONS: tuple[dict[str, str], ...] = (
    {
        "path": "classifier/build_run.py",
        "kind": "standalone build entry: derives its repo root "
        "to import the register's catalog before any spine "
        "is importable",
    },
    {
        "path": "classifier/jobs/contract.py",
        "kind": "the job contract's runs-home derivation: the "
        "contract module is the home its consumers import",
    },
    {
        "path": "classifier/jobs/runner.py",
        "kind": "standalone job-runner entry: derives the venue "
        "binding's home by location (the marked binding)",
    },
    {
        "path": "classifier/telemetry.py",
        "kind": "standalone telemetry entry: derives its repo "
        "root for the read-only census when no root is passed",
    },
    {
        "path": "classifier/scanners/content/portability.py",
        "kind": "the portability scanner: its home-anchor "
        "literals are pattern data, not a derivation",
    },
    {
        "path": "classifier/check_scanners.py",
        "kind": "the gate's scanner adapter: derives the repo "
        "root every policy leg scans, the harness's own "
        "derivation",
    },
)


def _references_paths_module(text: str) -> bool:
    return "paths.py" in text or "paths.sh" in text


def _scan_text(text: str) -> list[tuple[int, str]]:
    rows: list[tuple[int, str]] = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        ctx = lines[i - 1] + "\n" + line if i else line
        lineno = i + 1
        if _references_paths_module(ctx):
            pass
        elif "__file__" in ctx and (
            CLIMB_PARENTS.search(ctx)
            or CLIMB_PARENT_CHAIN.search(ctx)
            or len(DIRNAME.findall(ctx)) >= 2
            or (JOIN_SEGMENT.search(line) and ("__file__" in ctx or "dirname" in ctx))
        ):
            rows.append((lineno, "root-climb"))
            continue
        if CWD_ROOT.search(line):
            rows.append((lineno, "cwd-root"))
        elif HARDCODED_ROOT.search(line):
            rows.append((lineno, "hardcoded-root"))
    return rows


def _scan_shell_text(text: str) -> list[tuple[int, str]]:
    """Hardcoded PATH literals: an assignment restating PATH
    from literals alone, never referencing the inherited one."""
    rows: list[tuple[int, str]] = []
    for i, line in enumerate(text.splitlines()):
        match = PATH_ASSIGN.match(line)
        if match and "$PATH" not in match.group(1) and "${PATH}" not in match.group(1):
            rows.append((i + 1, "hardcoded-path"))
    return rows


def _decl_matches(decl: dict[str, str], relpath: str) -> bool:
    path = decl["path"]
    if path.startswith("skill:"):
        tail = path[len("skill:") :].split("/")
        segs = relpath.split("/")
        for i, seg in enumerate(segs):
            if seg != "skills":
                continue
            rest = segs[i + 1 :]
            if rest == tail or (len(rest) == len(tail) + 1 and rest[1:] == tail):
                return True
        return False
    if path.endswith("/**"):
        prefix = path[:-3]
        return relpath == prefix or relpath.startswith(prefix + "/")
    return relpath == path


def _declared_kind(relpath: str) -> str | None:
    for decl in EXCEPTIONS:
        if _decl_matches(decl, relpath):
            return decl["kind"]
    return None


def _error_message(finding_kind: str) -> str:
    if finding_kind == "hardcoded-path":
        return (
            "hardcoded PATH assignment literal outside the shared "
            "environment anchor; source the anchor (paths.sh), or "
            "declare the file in the scanner's exception data"
        )
    return (
        f"{finding_kind} derivation outside a paths "
        "module; derive it in the paths spine, or "
        "declare it in the scanner's exception data"
    )


def scan(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    found_in: dict[str, list[str]] = {}
    scanned: set[str] = set()

    def record(relpath: str, rows: list[tuple[int, str]]) -> None:
        kind = _declared_kind(relpath)
        for lineno, finding_kind in rows:
            found_in.setdefault(relpath, []).append(finding_kind)
            if kind is None:
                findings.append(
                    Finding(
                        scanner="path_discipline",
                        rule=f"path-discipline/{finding_kind}",
                        path=relpath,
                        line=lineno,
                        message=_error_message(finding_kind),
                    )
                )
            else:
                findings.append(
                    Finding(
                        scanner="path_discipline",
                        rule=f"path-discipline/{finding_kind}",
                        path=relpath,
                        line=lineno,
                        message=f"declared derivation: {kind}",
                        severity=SEVERITY_NOTICE,
                    )
                )

    for path in python_files(root):
        relpath = rel(root, path)
        if relpath == EXCLUDED_PATH or relpath.startswith(EXCLUDED_PREFIX):
            continue
        if relpath.startswith(TEST_PREFIX):
            continue
        if relpath.rsplit("/", 1)[-1] in PATHS_MODULE_NAMES:
            continue
        scanned.add(relpath)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        record(relpath, _scan_text(text))
    for path in walk_tracked(root, (".sh",)):
        relpath = rel(root, path)
        if relpath.startswith(TEST_PREFIX):
            continue
        if relpath.rsplit("/", 1)[-1] in PATHS_MODULE_NAMES:
            continue
        scanned.add(relpath)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        record(relpath, _scan_shell_text(text))
    for decl in EXCEPTIONS:
        covered = [relpath for relpath in scanned if _decl_matches(decl, relpath)]
        if covered and not any(found_in.get(relpath) for relpath in covered):
            findings.append(
                Finding(
                    scanner="path_discipline",
                    rule="path-discipline/stale-exception",
                    path=decl["path"],
                    line=None,
                    message=(
                        "a declared exception no longer carries its "
                        "pattern; remove or re-argue it in the "
                        "scanner's exception data"
                    ),
                )
            )
    return findings


SCANNER = Scanner(
    name="path_discipline",
    description="path derivations live in the one paths spine",
    run=scan,
)
