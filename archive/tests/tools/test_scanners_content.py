"""Convicting and clean fixtures for the ported content scanners."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from tools.scanners.content import (
    literal,
    living_dates,
    portability,
    prose_length,
    restatement,
    skill_form,
    tracking,
    value_source,
)


def _tree(root: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def test_portability_convicts_machine_paths(tmp_path: Path) -> None:
    drive = 'C = "C:' + chr(92) + 'x"'
    _tree(
        tmp_path,
        {
            "mod.py": 'A = "/ho' + 'me/someone/x"\nB = "~/cfg"\n' + drive + "\n",
            "ok.py": 'A = "relative/name"\n',
        },
    )
    hits = portability.scan(tmp_path)
    rules = {rule for _r, _l, rule in hits}
    assert "portability/abs-path" in rules
    assert "portability/home-path" in rules
    assert all(rel != "ok.py" for rel, _l, _r in hits)


def test_living_dates_convict_comments_and_docs(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "mod.py": "# settled 2026-12-04 after review\nX = 1\n",
            "doc.md": "The migration ran in December 2023.\n",
            "code.md": "Text.\n\n```\nrun of 2026-12-04\n```\n",
            "fine.py": 'STAMP = "2026-12-04"\n',
        },
    )
    hits = living_dates.scan(tmp_path)
    rels = {rel for rel, _l, _r in hits}
    assert rels == {"mod.py", "doc.md"}


def test_literal_convicts_credential_and_ssn_shapes(tmp_path: Path) -> None:
    ssn = "123-45-6789"
    _tree(
        tmp_path,
        {
            "mod.py": f'ID = "{ssn}"\ntoken = "a-real-looking-value"\n',
            "ok.py": 'token = "test"\nname = "plain"\n',
        },
    )
    hits = literal.scan(tmp_path)
    rules = {rule for _r, _l, rule in hits}
    assert "literal/ssn-shaped" in rules
    assert "literal/credential-shaped" in rules
    assert all(rel != "ok.py" for rel, _l, _r in hits)


def test_restatement_convicts_a_shared_sentence(tmp_path: Path) -> None:
    sentence = (
        "The store publishes one immutable node per snapshot and the "
        "catalog loader is the single reader of every stored part."
    )
    _tree(
        tmp_path,
        {"a.md": f"# Doc\n\n{sentence}\n", "b.md": f"# Doc\n\n{sentence}\n"},
    )
    hits = restatement.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [("b.md", "restatement")]
    clean = tmp_path / "clean"
    _tree(clean, {"c.md": "# C\n\nA different sentence entirely here.\n"})
    assert restatement.scan(clean) == []


def test_skill_form_convicts_changelog_and_dates(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "skills/demo/SKILL.md": (
                "# Demo\n\n## Changelog\n\n- the old form, superseded by x\n"
            ),
            "skills/fine/SKILL.md": "# Fine\n\nDo the thing.\n",
        },
    )
    hits = skill_form.scan(tmp_path)
    rules = {rule for _r, _l, rule in hits}
    assert "skill-form/changelog-heading" in rules
    assert "skill-form/superseded-language" in rules
    assert all(rel != "skills/fine/SKILL.md" for rel, _l, _r in hits)


def test_tracking_convicts_a_tracked_var_file(tmp_path: Path) -> None:
    if shutil.which("git") is None:
        return
    state = "va" + "r/state.json"
    _tree(tmp_path, {state: "{}\n", "mod.py": "X = 1\n"})
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    hits = tracking.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [(state, "tracking/var-tracked")]


def test_tracking_without_git_is_a_notice(tmp_path: Path) -> None:
    _tree(tmp_path, {"va" + "r/state.json": "{}\n"})
    assert tracking.scan(tmp_path) == []
    assert tracking.notices(tmp_path)


def test_value_source_convicts_a_restated_cap(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "doc.md": "Files stay under the 800-line cap.\n",
            "folder.md": "A folder holds at most 20 files here.\n",
            "ok.md": "Files stay under a 900-line cap.\n",
            "mod.py": "MAX_LINES = 800\n",
        },
    )
    hits = value_source.scan(tmp_path)
    assert {rel for rel, _l, _r in hits} == {"doc.md", "folder.md"}
    rules = {rule for _r, _l, rule in hits}
    assert rules == {
        "value-source/restated-cap",
        "value-source/restated-folder-density",
    }


def test_prose_length_caps_by_surface(tmp_path: Path) -> None:
    long_doc = '"""one\n\ntwo\nthree\nfour\nfive\n"""\nX = 1\n'
    _tree(
        tmp_path,
        {
            "mod.py": long_doc,
            "tests/test_mod.py": long_doc,
            "ok.py": '"""one\n\ntwo\nthree\n"""\nX = 1\n',
        },
    )
    hits = prose_length.scan(tmp_path)
    rels = {rel for rel, _l, _r in hits}
    assert rels == {"mod.py", "tests/test_mod.py"}
    assert prose_length.EXEMPT == {}
