"""Flags corpus materialization shapes in engine fire code.
At corpus scale a Python list of bodies, postings or hit rows is
resident memory that grows with the corpus; the banned shapes are
list accumulation, list fire surfaces, whole reads, JSONL forms.
"""

from __future__ import annotations

import ast
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "fire-materialization"
POPULATION_PREFIX = "derivative_user/engine/"

# Non-fire residents of the engine layer, out of the population
# with their grounds: their collections are bounded by a frame, a
# document, or a specimen set, never by the corpus.
EXCLUDED_FILES = {
    "derivative_user/engine/irscore.py": (
        "the scoring harness of record: frame-scale claims over the "
        "frozen frame and the bundle assembly's files, held out of "
        "the conversion as the scoring surface"
    ),
    "derivative_user/engine/families/classifier.py": (
        "persisted-bundle scoring over the bundle's own assembly "
        "frame; frame-scale by construction, not a corpus fire path"
    ),
    "derivative_user/engine/families/battery.py": (
        "the battery test surface: a priced specimen-scale surface "
        "over the battery's own JSON document (single-object "
        "interchange), not a corpus fire path"
    ),
    "derivative_user/engine/families/bodyread.py": (
        "the per-body conversion seam: its collections are bounded "
        "by one body, never by the corpus"
    ),
    "derivative_user/engine/families/spans.py": (
        "per-body sentence and token machinery: collections bounded "
        "by one body, never by the corpus"
    ),
    "derivative_user/engine/families/templates.py": (
        "the templates family home: specimen-scale template "
        "matching, not a corpus fire path"
    ),
    "derivative_user/engine/families/partitions.py": (
        "the per-body partition builder: its collections are "
        "bounded by one body's blocks and rows, never by the corpus"
    ),
    "derivative_user/engine/families/stagea.py": (
        "the lowering compiler: its collections are bounded by "
        "the battery and template inventory it lowers, never by "
        "the corpus"
    ),
    "derivative_user/engine/families/stagea_nodes.py": (
        "the TemplateIR lowering: its collections are bounded by "
        "the template inventory and one template's node tree"
    ),
    "derivative_user/engine/families/proof/proof.py": (
        "the step-5 proof harness: batch-bounded campaign "
        "evaluation over held bodies (the priced specimen frame), "
        "not a corpus fire path"
    ),
    "derivative_user/engine/families/proof/proofchains.py": (
        "the step-5 detector chains: chain expressions and the "
        "leaf translator, bounded by the detection matrix's "
        "families and one compiled leaf"
    ),
    "derivative_user/engine/families/proof/proofplan.py": (
        "the step-5 plan adapter: its collections are bounded by "
        "the firing-plan artifact it joins, never by the corpus"
    ),
}
EXCLUDED_PREFIXES = (
    # The provider-client subsystem: no corpus fire path runs
    # through it.
    "derivative_user/engine/llm/",
)

# Standing convictions carried as sanctions, each with its cure
# owner: the shapes stand until the Phase 3 conversion line lands
# the DuckDB form, which is the cure for all of them.
_SANCTIONED = {
    "derivative_user/engine/hitcontext.py": (
        "the named specimen: a list-in / list-out fire surface, a "
        "JSONL CLI in and out, and whole-shard body accumulation; "
        "cure is the Phase 3 conversion line's DuckDB rebuild"
    ),
    "derivative_user/engine/families/harvest.py": (
        "the ingest legs accumulate postings and spans into Python "
        "lists before the store write; cure is the Phase 3 "
        "conversion line (postings stream into the store form)"
    ),
    "derivative_user/engine/families/hitcache.py": (
        "the compiler materializes posting document sets in Python "
        "lists during expression evaluation; cure is the Phase 3 "
        "conversion line (evaluation rides the store's DuckDB form)"
    ),
    "derivative_user/engine/families/chainspec.py": (
        "the chain evaluator materializes set-algebra results over "
        "the supplied slot sets in Python lists during evaluation; "
        "cure is the Phase 3 conversion line (evaluation rides "
        "the store's DuckDB form)"
    ),
    "derivative_user/engine/families/stageb.py": (
        "the firing plan's runner materializes each fired leaf's "
        "document set in Python lists during plan and chain "
        "evaluation; cure is the Phase 3 conversion line "
        "(evaluation rides the store's DuckDB form)"
    ),
}

_NESTED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
_LOOPS = (ast.For, ast.AsyncFor, ast.While)


def _is_list_annotation(node: ast.expr | None) -> bool:
    if isinstance(node, ast.Subscript):
        return isinstance(node.value, ast.Name) and node.value.id in {"list", "List"}
    return isinstance(node, ast.Name) and node.id in {"list", "List"}


def _param_names(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    args = fn.args
    names = {a.arg for a in [*args.posonlyargs, *args.args, *args.kwonlyargs]}
    if args.vararg:
        names.add(args.vararg.arg)
    if args.kwarg:
        names.add(args.kwarg.arg)
    return names


def _own_nodes(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[ast.AST]:
    """The function's own-scope nodes, nested scopes excluded."""
    out: list[ast.AST] = []

    def visit(node: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, _NESTED):
                continue
            out.append(child)
            visit(child)

    visit(fn)
    return out


def _iterates_param(
    fn: ast.FunctionDef | ast.AsyncFunctionDef, params: set[str]
) -> bool:
    for node in _own_nodes(fn):
        if not isinstance(node, (ast.For, ast.AsyncFor)):
            continue
        iter_node = node.iter
        if isinstance(iter_node, ast.Name) and iter_node.id in params:
            return True
        if isinstance(iter_node, ast.Call):
            func = iter_node.func
            if (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id in params
            ):
                return True
            if (
                isinstance(func, ast.Name)
                and func.id == "enumerate"
                and iter_node.args
                and isinstance(iter_node.args[0], ast.Name)
                and iter_node.args[0].id in params
            ):
                return True
    return False


def _is_json_call(node: ast.Call, attr: str) -> bool:
    func = node.func
    return (
        isinstance(func, ast.Attribute)
        and func.attr == attr
        and isinstance(func.value, ast.Name)
        and func.value.id == "json"
    )


def _list_vars(nodes: list[ast.AST]) -> set[str]:
    names: set[str] = set()
    for node in nodes:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.List):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    names.add(target.id)
        elif (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and _is_list_annotation(node.annotation)
        ):
            names.add(node.target.id)
    return names


def _flowed_names(nodes: list[ast.AST]) -> set[str]:
    """Names flowing into a return value or a call's arguments."""
    names: set[str] = set()
    for node in nodes:
        if isinstance(node, ast.Return) and node.value is not None:
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.Name):
                    names.add(sub.id)
        elif isinstance(node, ast.Call):
            for arg in [*node.args, *[kw.value for kw in node.keywords]]:
                for sub in ast.walk(arg):
                    if isinstance(sub, ast.Name):
                        names.add(sub.id)
    return names


def _scan_calls(
    node: ast.AST,
    parent: ast.AST | None,
    in_loop: bool,
    relpath: str,
    list_vars: set[str],
    flowed: set[str],
    hits: list[tuple[str, int, str]],
) -> None:
    for child in ast.iter_child_nodes(node):
        if isinstance(child, _NESTED):
            continue
        loop = in_loop or isinstance(child, _LOOPS)
        if isinstance(child, ast.Call):
            func = child.func
            if (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.attr in {"append", "extend"}
                and func.value.id in list_vars
                and func.value.id in flowed
                and in_loop
            ):
                hits.append((relpath, child.lineno, RULE + "/list-accumulation"))
            if isinstance(func, ast.Attribute) and func.attr in {"fetchall", "readall"}:
                hits.append((relpath, child.lineno, RULE + "/whole-read"))
            if _is_json_call(child, "loads") and in_loop:
                hits.append((relpath, child.lineno, RULE + "/jsonl-read"))
            if _is_json_call(child, "dumps") and (
                in_loop or _newline_concat(child, node)
            ):
                hits.append((relpath, child.lineno, RULE + "/jsonl-write"))
        _scan_calls(child, node, loop, relpath, list_vars, flowed, hits)


def _newline_concat(call: ast.Call, parent: ast.AST | None) -> bool:
    if not isinstance(parent, ast.BinOp) or not isinstance(parent.op, ast.Add):
        return False
    other = parent.right if parent.left is call else parent.left
    return isinstance(other, ast.Constant) and (
        isinstance(other.value, str) and "\n" in other.value
    )


def _scan_file(relpath: str, tree: ast.Module) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if ".jsonl" in node.value:
                hits.append((relpath, node.lineno, RULE + "/jsonl-name"))
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = _param_names(node)
        if _is_list_annotation(node.returns) and _iterates_param(node, params):
            hits.append((relpath, node.lineno, RULE + "/list-surface"))
        own = _own_nodes(node)
        _scan_calls(
            node, None, False, relpath, _list_vars(own), _flowed_names(own), hits
        )
    return hits


def _in_population(relpath: str) -> bool:
    if not relpath.startswith(POPULATION_PREFIX):
        return False
    if relpath in EXCLUDED_FILES or relpath in _SANCTIONED:
        return False
    return not relpath.startswith(EXCLUDED_PREFIXES)


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root, under="derivative_user/engine"):
        relpath = rel_posix(root, path)
        if not _in_population(relpath):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, UnicodeDecodeError):
            continue
        hits.extend(_scan_file(relpath, tree))
    return hits


def notices(root: Path) -> list[tuple[str, int, str]]:
    out: list[tuple[str, int, str]] = []
    for relpath in sorted(_SANCTIONED):
        if (root / relpath).is_file():
            out.append((relpath, 0, RULE + "/sanctioned"))
    return out
