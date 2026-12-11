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
    "build_spans": "families/spans.py",
    "cut_sentences": "families/spans.py",
    "strip_furniture": "families/spans.py",
    "ensure_on_path": "families/bootstrap.py",
    "package_root": "families/bootstrap.py",
    "deposit_results": "families/deposit.py",
    "load_battery": "families/battery.py",
    "run_battery": "families/battery.py",
    "load_leaves": "families/battery.py",
    "battery_phrases": "families/battery.py",
    "load_states": "spec/data.py",
    "load_flags": "spec/data.py",
    "load_eras": "spec/data.py",
    "era_for_year": "spec/data.py",
    "build_node": "stores/build.py",
    "publish_node": "stores/publish.py",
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
