"""The closed-input property, mechanically: the leg enumerates the
inputs the package's code actually reads, fails on any input the
manifest does not classify, and scans for word-list literals beyond
the closed type vocabularies."""
import ast
import json
import pathlib

def _modules(pkg):
    return sorted(pkg.glob("*.py"))


_BARE = None


def _bare_filename(value):
    """A bare data filename (no spaces, globs, or path separators)."""
    global _BARE
    if _BARE is None:
        import re

        _BARE = re.compile(r"^[a-z0-9_]+\.(json|jsonl)$")
    return bool(_BARE.match(value))


def enumerate_inputs(pkg):
    """File inputs and outside imports the package's code names."""
    files, imports = set(), set()
    for path in _modules(pkg):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if _bare_filename(node.value):
                    files.add(node.value)
            elif isinstance(node, ast.Import):
                imports.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.level == 0:
                    imports.add(node.module)
                elif node.level == 2:
                    imports.add(f"classifier.{node.module}")
    return files, imports


def check_inputs(pkg):
    """Compare the enumerated inputs against the manifest's classes."""
    manifest = json.loads((pkg / "inputs.json").read_text())
    classified = set(manifest["list_data"]) | set(
        manifest["derived_at_intake"]) | set(
        manifest["store_state"]) | set(manifest["manifest"]) | set(
        manifest.get("package_data", []))
    files, imports = enumerate_inputs(pkg)
    problems = [f"unclassified input {name}"
                for name in sorted(files - classified)]
    shared = {entry.split(":")[0] for entry in manifest["shared_machinery"]}
    for name in sorted(imports):
        if name.startswith("classifier.querytree"):
            continue
        if name.startswith("classifier.") and name not in shared:
            problems.append(f"undeclared shared import {name}")
    declared = {e["flag"] for e in manifest["intake"]}
    in_code = set()
    for path in _modules(pkg):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Constant) \
                    and isinstance(node.value, str) \
                    and node.value.startswith("--") \
                    and len(node.value) > 2:
                in_code.add(node.value)
    problems += [f"intake flag undeclared {f}"
                 for f in sorted(in_code - declared)]
    problems += [f"intake flag absent from code {f}"
                 for f in sorted(declared - in_code)]
    lists_dir = pkg / "lists"
    if lists_dir.is_dir():
        on_disk = {p.name for p in lists_dir.iterdir() if p.is_file()}
        declared_lists = set(manifest["list_data"])
        problems += [f"list file outside the manifest classes {name}"
                     for name in sorted(on_disk - declared_lists
                                        - {"manifest.json"})]
        computed = {e["name"] for e in manifest.get("computed_state", [])}
    if "tick work list" not in computed:
        problems.append("computed state undeclared: tick work list")
    return {"files": sorted(files), "imports": sorted(imports),
            "intake_flags": sorted(declared), "problems": problems}


def scan_word_lists(pkg):
    """Word-list literals: phrase inventories and content strings.
    An inventory carries five or more multi-word strings in one
    constant; a content string runs to eight words or more."""
    manifest = json.loads((pkg / "inputs.json").read_text())
    declared = {e["literal"] for e in manifest["declared_string_exceptions"]}
    problems = []
    for path in _modules(pkg):
        tree = ast.parse(path.read_text())
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef,
                                 ast.FunctionDef, ast.AsyncFunctionDef)) \
                    and node.body and isinstance(node.body[0], ast.Expr) \
                    and isinstance(node.body[0].value, ast.Constant):
                docstrings.add(id(node.body[0].value))
        for node in ast.walk(tree):
            if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
                words = [e.value for e in node.elts
                         if isinstance(e, ast.Constant)
                         and isinstance(e.value, str)
                         and len(e.value.split()) >= 2]
                if len(words) >= 5:
                    problems.append(
                        f"{path.name}: phrase inventory of {len(words)}")
            if isinstance(node, ast.Dict):
                words = [v for pair in zip(node.keys, node.values)
                         for v in pair
                         if isinstance(v, ast.Constant)
                         and isinstance(v.value, str)
                         and len(v.value.split()) >= 2]
                if len(words) >= 5:
                    problems.append(
                        f"{path.name}: dict phrase inventory of "
                        f"{len(words)}")
            if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                    and id(node) not in docstrings:
                if len(node.value.split()) >= 8 \
                        and node.value not in declared:
                    problems.append(f"{path.name}: {node.value[:40]!r}")
    return problems
