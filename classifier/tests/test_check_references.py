"""Fictional-fixture tests for check_references.py: resolving
references convict nothing; each dangling form convicts once;
an unexceptioned serial declaration convicts."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from classifier.check_references import check_references


def _root(tmp: Path, ladder) -> Path:
    (tmp / "classifier").mkdir(parents=True)
    (tmp / "docs").mkdir()
    (tmp / "classifier" / "check.py").write_text("")
    (tmp / "docs" / "SPEC.md").write_text(
        "The STANDING_ANCHOR_TOKEN machinery stands here.\n"
    )
    (tmp / "classifier" / "dispatch_ladder.json").write_text(
        json.dumps(ladder)
    )
    return tmp


def test_resolving_surface_convicts_nothing(tmp_path):
    root = _root(tmp_path, {
        "repo_references": {"check": "classifier/check.py"},
        "slots": [{"repo_pointer": "python3 -m classifier.check"}],
        "fan_out_anchor": "STANDING_ANCHOR_TOKEN",
    })
    assert check_references(root) == []


def test_dangling_path_module_and_anchor_convict(tmp_path):
    root = _root(tmp_path, {
        "repo_references": {"gone": "classifier/no_such_file.py"},
        "slots": [{"repo_pointer": "python3 -m classifier.no_such"}],
        "fan_out_anchor": "MISSING_ANCHOR_TOKEN",
    })
    problems = check_references(root)
    assert len(problems) == 3
    assert any("no_such_file" in p for p in problems)
    assert any("no_such" in p and "module" in p for p in problems)
    assert any("MISSING_ANCHOR_TOKEN" in p for p in problems)


def test_serial_without_exception_record_convicts(tmp_path):
    root = _root(tmp_path, {
        "slots": [{"mode": "serial when the helper is absent"}],
    })
    problems = check_references(root)
    assert len(problems) == 1
    assert "serial" in problems[0]


def test_serial_with_exception_record_convicts_nothing(tmp_path):
    root = _root(tmp_path, {
        "slots": [{"mode": "serial"}],
        "serial_exception": {"run": "fictional run", "reason": "named"},
    })
    assert check_references(root) == []
