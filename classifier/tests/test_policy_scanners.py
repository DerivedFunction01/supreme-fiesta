"""Fictional-fixture tests for the ported policy scanners.

Every tree is built fresh under a temporary directory; the
standing tree is never scanned by these tests.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.scanners import registry
from classifier.scanners.base import SEVERITY_ERROR, SEVERITY_NOTICE
from classifier.scanners.content import (
    denylist,
    infra_paths,
    literal,
    live_specifics,
    living_dates,
    portability,
    prose_length,
    restatement,
    tracking,
    typographic_separators,
)
from classifier.scanners.structure import length, path_discipline
from classifier import check_scanners


def _root(files):
    root = Path(tempfile.mkdtemp(prefix="policy-fixture-"))
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def _rules(findings):
    return sorted(f.rule for f in findings)


class _Env:
    def __init__(self, **values):
        self.values = values
        self.saved = {}

    def __enter__(self):
        for key, value in self.values.items():
            self.saved[key] = os.environ.get(key)
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        return self

    def __exit__(self, *exc):
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        return False


def test_living_dates_convicts_doc_and_docstring_only():
    root = _root(
        {
            "doc.md": "The register moved on 2024-03-15 for good.\n",
            "fenced.md": "Example:\n\n```\nrun on 2024-03-15\n```\n",
            "mod.py": '"""Dated 2024-03-15 in prose."""\nX = "2024-03-15"\n',
        }
    )
    findings = living_dates.scan(root)
    assert _rules(findings) == ["living-dates/iso-date"] * 2, findings
    assert {f.path for f in findings} == {"doc.md", "mod.py"}, findings


def test_denylist_casefold_and_unprovisioned():
    root = _root({"notes.md": "Owned by FICTIONAL PERSONNAME.\n"})
    list_file = _root({"list.txt": "Fictional Personname\n"}) / "list.txt"
    with _Env(STARTER_DENYLIST_FILE=str(list_file)):
        findings = denylist.scan(root)
        assert _rules(findings) == ["denylist/personal"], findings
        assert "Personname" not in findings[0].message
    with _Env(STARTER_DENYLIST_FILE=None):
        assert _rules(denylist.scan(root)) == ["denylist/unprovisioned"]


def test_portability_home_plan_and_repo_legs():
    root = _root(
        {
            "mod.py": 'HOME = "~/workspace/fictional"\n',
            "doc.md": "See .plans/fictional-plan.md for the steps.\n",
            "clean.md": "See docs/INDEX.md for the standing docs.\n",
        }
    )
    findings = portability.scan(root)
    assert _rules(findings) == [
        "portability/home-path",
        "portability/untracked-ref",
    ], findings
    set_file = _root({"repos.txt": "fictional-repo\n"}) / "repos.txt"
    code = _root({"other.py": 'REPO = "fictional-repo"\n'})
    with _Env(STARTER_REPO_SET_FILE=str(set_file)):
        findings = portability.scan(code)
        assert _rules(findings) == ["portability/external-repo-ref"], findings


def test_prose_length_caps():
    long_doc = '"""One.\n\nTwo.\nThree.\nFour.\nFive.\n"""\nX = 1\n'
    comments = "# one\n# two\n# three\n# four\nX = 1\n"
    root = _root({"a.py": long_doc, "b.py": comments, "c.py": '"""Short."""\n'})
    findings = prose_length.scan(root)
    assert _rules(findings) == [
        "prose_length/comment-block",
        "prose_length/module-docstring",
    ], findings


def test_restatement_duplicate_and_companion_exception():
    sentence = (
        "the quick brown fox jumps over the lazy dog "
        "near the river bank today"
    )
    root = _root({"a.md": f"Intro. {sentence}.\n", "b.md": f"{sentence}.\n"})
    findings = restatement.scan(root)
    assert _rules(findings) == ["restatement/duplicate-sentence"], findings
    companion = root / "classifier/scanners/restatement_exceptions.json"
    companion.parent.mkdir(parents=True, exist_ok=True)
    companion.write_text(
        '{"' + sentence + '": "deliberate shared sentence"}',
        encoding="utf-8",
    )
    assert restatement.scan(root) == []


def test_literal_shapes_and_placeholders():
    root = _root(
        {
            "a.py": 'token = "sk-live-fictional-value"\n',
            "b.py": 'token = "example-placeholder"\n',
            "c.md": "The fictional number 123-45-6789 stands here.\n",
        }
    )
    findings = literal.scan(root)
    assert _rules(findings) == [
        "literal/credential-shaped",
        "literal/ssn-shaped",
    ], findings


def test_tracking_var_population():
    root = _root({"var/state.txt": "x\n", "tracked.txt": "y\n"})
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "var/state.txt", "tracked.txt"], cwd=root, check=True)
    findings = tracking.scan(root)
    assert _rules(findings) == ["tracking/var-tracked"], findings
    assert findings[0].path == "var/state.txt", findings


def test_live_specifics_and_sanctioned_home():
    root = _root(
        {
            "doc.md": "Filing 1234567890-12-123456 was read.\n",
            "docs/SPEC.md": "Filing 1234567890-12-123456 was read.\n",
            "notes.md": "The store is register.duckdb on disk.\n",
        }
    )
    findings = live_specifics.scan(root)
    assert _rules(findings) == [
        "live-specifics/accession",
        "live-specifics/db-file",
    ], findings
    assert {f.path for f in findings} == {"doc.md", "notes.md"}, findings


def test_infra_paths_residue_legs():
    set_file = _root({"repos.txt": "fictional-repo\n"}) / "repos.txt"
    root = _root(
        {
            "doc.md": "The fictional-repo layout governs this.\n",
            "mod.py": 'REPO = "fictional-repo"\nRUN = "$HOME/work"\n',
        }
    )
    with _Env(STARTER_REPO_SET_FILE=str(set_file)):
        findings = infra_paths.scan(root)
    assert _rules(findings) == [
        "infra-paths/home-anchor",
        "infra-paths/repo-name",
    ], findings
    assert {f.path for f in findings} == {"doc.md", "mod.py"}, findings


def test_typographic_separators_glyphs_and_entities():
    dash = "—"
    root = _root(
        {
            "a.md": f"One {dash} two, separated by a glyph.\n",
            "b.md": "One &mdash; two, separated by an entity.\n",
            "c.md": "```\n" + f"code {dash} data\n" + "```\n",
            "d.md": "One - two, separated by a hyphen.\n",
        }
    )
    findings = typographic_separators.scan(root)
    assert _rules(findings) == [
        "typographic-separators/em-dash",
        "typographic-separators/html-entity",
    ], findings
    assert {f.path for f in findings} == {"a.md", "b.md"}, findings


def test_path_discipline_climb_declaration_and_stale():
    climb = "from pathlib import Path\nX = Path(__file__).resolve().parents[2]\n"
    root = _root({"mod.py": climb})
    findings = path_discipline.scan(root)
    assert _rules(findings) == ["path-discipline/root-climb"], findings
    assert findings[0].severity == SEVERITY_ERROR, findings
    saved = path_discipline.EXCEPTIONS
    try:
        path_discipline.EXCEPTIONS = (
            {"path": "mod.py", "kind": "fictional declaration"},
        )
        findings = path_discipline.scan(root)
        assert _rules(findings) == ["path-discipline/root-climb"], findings
        assert findings[0].severity == SEVERITY_NOTICE, findings
        plain = _root({"mod.py": "X = 1\n"})
        findings = path_discipline.scan(plain)
        assert _rules(findings) == ["path-discipline/stale-exception"], findings
    finally:
        path_discipline.EXCEPTIONS = saved


def test_length_cap_band_and_clean():
    over = "\n".join(f"x{i} = {i}" for i in range(810)) + "\n"
    band = "\n".join(f"y{i} = {i}" for i in range(750)) + "\n"
    root = _root({"over.py": over, "band.py": band, "small.py": "Z = 1\n"})
    findings = length.scan(root)
    by_rule = {f.rule: f for f in findings}
    assert by_rule["length/file-length"].severity == SEVERITY_ERROR, findings
    assert by_rule["length/creep-band"].severity == SEVERITY_NOTICE, findings
    assert len(findings) == 2, findings


def test_registry_and_adapter_forms_cover_every_scanner():
    names = {scanner.name for scanner in registry.ALL_SCANNERS}
    assert names == {
        "denylist",
        "literal",
        "living_dates",
        "portability",
        "prose_length",
        "restatement",
        "tracking",
        "live_specifics",
        "infra_paths",
        "typographic_separators",
        "path_discipline",
        "length",
        "negation_semantics",
        "cross_class",
        "auditor_rules",
    }, names
    assert check_scanners.FAILING | check_scanners.FINDINGS == names
    assert not (check_scanners.FAILING & check_scanners.FINDINGS)
    for scanner in registry.ALL_SCANNERS:
        assert callable(scanner.run), scanner.name
