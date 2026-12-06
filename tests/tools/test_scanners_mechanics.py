"""Convicting and clean fixtures for the ported mechanics scanners."""

from __future__ import annotations

from pathlib import Path

from tools.scanners.mechanics import (
    json_io,
    sql_interpolation,
    uncompiled_regex,
    whole_file_read,
)
from tools.scanners.runtime import clean_exit, security_baseline


def _tree(root: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def test_json_io_convicts_private_helpers_and_writes(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "mod.py": (
                "import json\n\n\n"
                "def canonical_json(payload):\n"
                "    return json.dumps(payload)\n\n\n"
                "def save(path, payload):\n"
                "    path.write_text(\n"
                "        json.dumps(payload), encoding='utf-8'\n"
                "    )\n"
                "    with path.open('w') as handle:\n"
                "        json.dump(payload, handle)\n"
            ),
            "derivative_user/infra/stores/manifest.py": (
                "import json\n\n\n"
                "def canonical_json(payload):\n"
                "    return json.dumps(payload)\n"
            ),
        },
    )
    hits = json_io.scan(tmp_path)
    rules = {rule for _r, _l, rule in hits}
    assert rules == {
        "json-io/redundant-definition",
        "json-io/non-atomic-write",
        "json-io/stream-dump",
    }
    assert all(rel == "mod.py" for rel, _l, _r in hits)


def test_whole_file_read_convicts_a_digest_of_read_bytes(
    tmp_path: Path,
) -> None:
    _tree(
        tmp_path,
        {
            "mod.py": (
                "import hashlib\n\n\n"
                "def digest(path):\n"
                "    return hashlib.sha256(path.read_bytes()).hexdigest()\n\n\n"
                "def raw(path):\n"
                "    return path.read_bytes()\n"
            ),
            "derivative_user/foundation/hashing.py": (
                "import hashlib\n\n\n"
                "def digest(path):\n"
                "    return hashlib.sha256(path.read_bytes()).hexdigest()\n"
            ),
        },
    )
    hits = whole_file_read.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [("mod.py", "whole-file-read")]


def test_uncompiled_regex_convicts_literal_call_sites(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "mod.py": (
                "import re\n\n\ndef find(text):\n    return re.sea"
                + "rch(r'x+', text)\n"
            ),
            "ok.py": (
                "import re\n\n"
                "PATTERN = re.compile(r'x+')\n\n\n"
                "def find(text, alias):\n"
                "    hit = PATTERN.search(text)\n"
                "    other = re.compile(re.escape(alias)).search(text)\n"
                "    return hit, other\n"
            ),
        },
    )
    hits = uncompiled_regex.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [("mod.py", "uncompiled-regex")]


def test_sql_interpolation_convicts_built_queries(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "mod.py": (
                "def run(cur, name):\n"
                "    cur.execute(f'SELECT * FROM t WHERE n = {name}')\n"
                "    cur.execute('SELECT * FROM t WHERE n = ?', (name,))\n"
            ),
        },
    )
    hits = sql_interpolation.scan(tmp_path)
    assert len(hits) == 1
    assert hits[0][0] == "mod.py"
    assert hits[0][2] == "sql-interpolation"


def test_clean_exit_convicts_library_exits(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/foundation/mod.py": (
                "import sys\n\n\ndef main():\n    sys.exit(1)\n"
            ),
            "derivative_user/foundation/cli.py": (
                "import sys\n\n\n"
                "def main():\n    return 1\n\n\n"
                "if __name__ == '__main__':\n    sys.exit(main())\n"
            ),
            "derivative_user/apps/tool.py": (
                "import sys\n\n\ndef main():\n    sys.exit(1)\n"
            ),
        },
    )
    hits = clean_exit.scan(tmp_path)
    assert [(rel, rule) for rel, _l, rule in hits] == [
        ("derivative_user/foundation/mod.py", "clean-exit")
    ]


def test_security_baseline_convicts_unsafe_forms(tmp_path: Path) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/mod.py": (
                "import pickle\nimport yaml\n\n\n"
                "def load(blob, text):\n"
                "    a = pickle.loads(blob)\n"
                "    b = yaml.load(text)\n"
                "    c = eval('1')\n"
                "    return a, b, c\n"
            ),
            "derivative_user/engine/families/classifier.py": (
                "import pickle\n\n\n"
                "def load(path):\n"
                "    with path.open('rb') as handle:\n"
                "        return pickle.load(handle)\n"
            ),
            "derivative_user/ok.py": (
                "import yaml\n\n\n"
                "def load(text):\n"
                "    return yaml.load(text, Loader=yaml.SafeLoader)\n"
            ),
        },
    )
    hits = security_baseline.scan(tmp_path)
    assert {rel for rel, _l, _r in hits} == {"derivative_user/mod.py"}
    assert len(hits) == 3
