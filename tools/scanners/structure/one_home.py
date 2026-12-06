"""Flags a shared shape defined outside its one home.

Shared recognizers and helpers have one homed module per intent,
registered in _HOMES. A top-level definition of a registered name
in any other module is a private copy and a finding: extend the
home, never define locally.
"""

from __future__ import annotations

import re
from pathlib import Path

from tools.scanners._common import iter_text_files

RULE = "one-home"
_HOMES = {
    "build_spans": "derivative_user/engine/families/spans.py",
    "cut_sentences": "derivative_user/engine/families/spans.py",
    "strip_furniture": "derivative_user/engine/families/spans.py",
    "ensure_on_path": "derivative_user/foundation/bootstrap.py",
    "package_root": "derivative_user/foundation/bootstrap.py",
    "deposit_results": "derivative_user/engine/families/deposit.py",
    "load_battery": "derivative_user/engine/families/battery.py",
    "run_battery": "derivative_user/engine/families/battery.py",
    "load_leaves": "derivative_user/engine/families/battery.py",
    "battery_phrases": "derivative_user/engine/families/battery.py",
    "load_states": "derivative_user/domain/spec/data.py",
    "load_flags": "derivative_user/domain/spec/data.py",
    "load_eras": "derivative_user/domain/spec/data.py",
    "era_for_year": "derivative_user/domain/spec/data.py",
    "build_node": "derivative_user/infra/stores/build.py",
    "publish_node": "derivative_user/infra/stores/publish.py",
    "file_sha256": "derivative_user/foundation/hashing.py",
    "is_sha256_hex": "derivative_user/foundation/hashing.py",
    "write_text_atomic": "derivative_user/foundation/atomic.py",
    "load_table": "tools/convert_oracle.py",
}
_DEF = re.compile(r"^def ([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for rel, text in iter_text_files(root):
        if rel.suffix != ".py":
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            match = _DEF.match(line)
            if match and match.group(1) in _HOMES:
                if str(rel) != _HOMES[match.group(1)]:
                    hits.append((str(rel), lineno, RULE))
    return hits
