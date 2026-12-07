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

# Where each module file stands after the folder-density regrouping:
# the stock loaders in stock/, the surfaces in surfaces/, the rest
# at the package root. Layer membership above is by leaf name, which
# is unique across the package, so the groups change no verdict.
_FILES = {
    **{name: f"{name}.py" for name in DOWNWARD},
    **{
        name: f"stock/{name}.py"
        for name in (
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
    },
}


_GROUPS = ("generator2.stock", "generator2.surfaces")


def _targets(node: ast.ImportFrom | ast.Import) -> set[str]:
    found = set()
    if isinstance(node, ast.ImportFrom):
        if node.module == "generator2" or node.module in _GROUPS:
            # from generator2[.group] import <module>[, ...]
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif node.module and node.module.startswith("generator2."):
            # from generator2.<path> import <names of that module>
            found.add(
                "tests"
                if node.module.startswith("generator2.tests")
                else node.module.split(".")[-1]
            )
    else:
        for alias in node.names:
            if alias.name.startswith("generator2.") and alias.name not in _GROUPS:
                found.add(
                    "tests"
                    if alias.name.startswith("generator2.tests")
                    else alias.name.split(".")[-1]
                )
    return found


def _generator2_imports(module: str) -> set[str]:
    tree = ast.parse((PACKAGE / _FILES[module]).read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.ImportFrom, ast.Import)):
            found.update(_targets(node))
    return found


def test_downward_modules_import_nothing_upward() -> None:
    for module in DOWNWARD:
        imports = _generator2_imports(module)
        assert not (imports & UPWARD), f"{module} imports upward: {imports & UPWARD}"
        assert imports <= set(DOWNWARD) | {"tests"}, (
            f"{module} imports outside the downward layer: {imports}"
        )
