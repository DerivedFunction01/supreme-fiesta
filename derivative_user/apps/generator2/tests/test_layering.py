"""Import layering is one-directional (plan Ruling): loaders/records
import nothing from engine or surfaces; engine imports loaders +
contracts; surfaces import engine; generate imports downward only."""

from __future__ import annotations

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]

# Loaders and record modules: the downward layer.
DOWNWARD = (
    "paths",
    "records",
    "contracts",
    "state",
    "cooccurrence",
    "templates",
    "tables",
    "arrays",
    "entities",
    "intents",
    "eras",
    "paradigms",
    "names",
    "inventory",
)

UPWARD = {"engine", "composer", "sections", "generate", "quantities"}


def _generator2_imports(module: str) -> set[str]:
    tree = ast.parse((PACKAGE / f"{module}.py").read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module.startswith("generator2."):
                found.add(node.module.split(".")[1])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("generator2."):
                    found.add(alias.name.split(".")[1])
    return found


def test_downward_modules_import_nothing_upward() -> None:
    for module in DOWNWARD:
        imports = _generator2_imports(module)
        assert not (imports & UPWARD), f"{module} imports upward: {imports & UPWARD}"
        assert imports <= set(DOWNWARD) | {"tests"}, (
            f"{module} imports outside the downward layer: {imports}"
        )
