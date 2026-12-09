"""Convicting and clean fixtures for the ported mechanics scanners."""

from __future__ import annotations

from pathlib import Path

from tools.scanners.mechanics import (
    fire_materialization,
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


_REAL_ROOT = Path(__file__).resolve().parents[2]


def test_fire_materialization_convicts_the_standing_hitcontext(
    tmp_path: Path,
) -> None:
    source = (_REAL_ROOT / "derivative_user/engine/hitcontext.py").read_text(
        encoding="utf-8"
    )
    root = _tree(tmp_path, {"derivative_user/engine/specimen.py": source})
    hits = fire_materialization.scan(root)
    rules = {rule for _r, _l, rule in hits}
    assert "fire-materialization/list-surface" in rules
    assert "fire-materialization/list-accumulation" in rules
    assert "fire-materialization/jsonl-read" in rules
    assert "fire-materialization/jsonl-write" in rules


def test_fire_materialization_convicts_jsonl_corpus_forms(
    tmp_path: Path,
) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/engine/fire.py": (
                "import json\n\n\n"
                "def fire(path, out):\n"
                "    rows = []\n"
                "    with open('bodies.jsonl') as handle:\n"
                "        for line in handle:\n"
                "            rows.append(json.loads(line))\n"
                "    return rows\n"
            ),
        },
    )
    hits = fire_materialization.scan(tmp_path)
    rules = {rule for _r, _l, rule in hits}
    assert "fire-materialization/jsonl-name" in rules
    assert "fire-materialization/jsonl-read" in rules
    assert "fire-materialization/list-accumulation" in rules


def test_fire_materialization_passes_streaming_and_duckdb_forms(
    tmp_path: Path,
) -> None:
    _tree(
        tmp_path,
        {
            "derivative_user/engine/fire.py": (
                "import json\n\n\n"
                "def contexts(bodies, writer):\n"
                "    for doc_id, text in bodies:\n"
                "        yield doc_id, text\n\n\n"
                "def counts(con, writer):\n"
                "    cursor = con.execute('SELECT doc_id FROM bodies')\n"
                "    while True:\n"
                "        batch = cursor.fetchmany(512)\n"
                "        if not batch:\n"
                "            break\n"
                "        writer.write_batch(batch)\n\n\n"
                "def account(path):\n"
                "    return json.loads(path.read_text(encoding='utf-8'))\n"
            ),
        },
    )
    assert fire_materialization.scan(tmp_path) == []


def test_fire_materialization_population_line(tmp_path: Path) -> None:
    shape = (
        "import json\n\n\n"
        "def fire(handle):\n"
        "    rows = []\n"
        "    for line in handle:\n"
        "        rows.append(json.loads(line))\n"
        "    return rows\n"
    )
    _tree(
        tmp_path,
        {
            "derivative_user/domain/register/staging.py": shape,
            "derivative_user/engine/irscore.py": shape,
            "tools/fire_tool.py": shape,
        },
    )
    assert fire_materialization.scan(tmp_path) == []


def test_fire_materialization_real_tree_sanctioned_only() -> None:
    assert fire_materialization.scan(_REAL_ROOT) == []
    noticed = {rel for rel, _l, _r in fire_materialization.notices(_REAL_ROOT)}
    assert noticed == {
        "derivative_user/engine/hitcontext.py",
        "derivative_user/engine/families/chainspec.py",
        "derivative_user/engine/families/harvest.py",
        "derivative_user/engine/families/hitcache.py",
        "derivative_user/engine/families/stageb.py",
    }
