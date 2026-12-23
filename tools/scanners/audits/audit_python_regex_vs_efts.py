"""Audit all Pure ChainSpec pipeline files for unsupported Python regex & shortcut patterns."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    _REPO_ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    _REPO_ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import re
from pathlib import Path

FILES = (
    "production/chainspec_ir.py",
    "production/chainspec_fx_cp_cr.py",
    "production/chainspec_eq.py",
    "production/chainspec_ast_utils.py",
    "production/table_stage_b.py",
)

CHECKS = (
    ("wildcard .{m,n}", re.compile(r"\.\{\d+,\d+\}")),
    ("lookahead/lookbehind (?! / (?=", re.compile(r"\(\?[!=<]")),
    ("regex char class [A-Z]/[0-9]/\\d", re.compile(r"\[A-Z\]|\\d\{|\\d\+|\\\$")),
    ("escaped parens \\(", re.compile(r"\\\(")),
    ("escaped brackets \\[", re.compile(r"\\\[")),
    ("apostrophe / .s", re.compile(r"company\.s|partnership\.s")),
    ("word-internal \\w+ / \\w*", re.compile(r"\\w[\+\*]")),
    ("EXTRA_SLOTS", re.compile(r"\bEXTRA_SLOTS\b")),
    ("npz bypass", re.compile(r"\.npz\b")),
    ("sys.path hack", re.compile(r"sys\.path\.insert")),
)


def _discover_rules_files() -> tuple:
    rules_dir = _REPO_ROOT / "production" / "rules"
    if not rules_dir.exists():
        return ()
    return tuple(
        sorted(str(p.relative_to(_REPO_ROOT)) for p in rules_dir.rglob("*.py"))
    )


CLASSIFIER_RUNTIME_FILES = (
    "derivative_user/engine/families/chainspec.py",
    "production/class_compiler.py",
    "production/efts_token_matcher.py",
    "production/efts_pure_scorer.py",
    "production/chainspec_ast_utils.py",
    "production/chainspec_ir.py",
    "production/chainspec_fx_cp_cr.py",
    "production/chainspec_eq.py",
    "production/table_stage_b.py",
) + _discover_rules_files()


def scan_no_re_in_classifier_runtime(repo_root: Path) -> list[str]:
    """Strict AST + source scanner banning `re`, `re.compile`, and Python regex execution
    anywhere in the classifier runtime path."""
    import ast as _ast

    errs: list[str] = []
    for rel in CLASSIFIER_RUNTIME_FILES:
        txt = (repo_root / rel).read_text()
        tree = _ast.parse(txt, filename=rel)
        for node in _ast.walk(tree):
            if isinstance(node, _ast.Import):
                for alias in node.names:
                    if alias.name == "re" or alias.name.startswith("re."):
                        errs.append(
                            f"[re-ban] {rel} L{node.lineno}: forbidden `import {alias.name}`"
                        )
            elif isinstance(node, _ast.ImportFrom):
                if node.module == "re" or (
                    node.module and node.module.startswith("re.")
                ):
                    errs.append(
                        f"[re-ban] {rel} L{node.lineno}: forbidden `from {node.module} import ...`"
                    )
            elif isinstance(node, _ast.Call):
                if isinstance(node.func, _ast.Name) and node.func.id == "__import__":
                    if (
                        node.args
                        and isinstance(node.args[0], _ast.Constant)
                        and node.args[0].value == "re"
                    ):
                        errs.append(
                            f"[re-ban] {rel} L{node.lineno}: forbidden `__import__('re')`"
                        )
                elif (
                    isinstance(node.func, _ast.Attribute)
                    and node.func.attr == "import_module"
                ):
                    if (
                        node.args
                        and isinstance(node.args[0], _ast.Constant)
                        and node.args[0].value == "re"
                    ):
                        errs.append(
                            f"[re-ban] {rel} L{node.lineno}: forbidden `import_module('re')`"
                        )
            elif (
                isinstance(node, _ast.Attribute)
                and isinstance(node.value, _ast.Name)
                and node.value.id == "re"
            ):
                errs.append(
                    f"[re-ban] {rel} L{node.lineno}: forbidden `re.{node.attr}`"
                )
        for idx, line in enumerate(txt.splitlines(), 1):
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            if "re.compile(" in line:
                errs.append(f"[re-ban] {rel} L{idx}: forbidden `re.compile(` in source")
    return errs


def _audit_near_join_cap() -> int:
    from derivative_user.engine.families.chainspec import NearJoin
    from production import chainspec_eq, chainspec_fx_cp_cr, chainspec_ir

    def _walk(node):
        out = [node]
        for attr in ("left", "right", "inner", "outer", "expr"):
            ch = getattr(node, attr, None)
            if ch is not None:
                out.extend(_walk(ch))
        for op in getattr(node, "operands", ()) or ():
            out.extend(_walk(op))
        return out

    forms_by_rc = {
        "ir": chainspec_ir.IR_FORMS,
        "fx": chainspec_fx_cp_cr.FORMS_BY_RC["fx"],
        "cp": chainspec_fx_cp_cr.FORMS_BY_RC["cp"],
        "cr": chainspec_fx_cp_cr.FORMS_BY_RC["cr"],
        "eq": chainspec_eq.EQ_FORMS,
    }
    bad = 0
    for rc, forms in forms_by_rc.items():
        for f in forms:
            for n in _walk(f.chain.root):
                if isinstance(n, NearJoin) and n.width > 8:
                    print(f"  FAIL NearJoin>8: {rc} {f.form_id} width={n.width}")
                    bad += 1
    return bad


def main() -> int:
    repo_root = _REPO_ROOT
    total_hits = 0
    for rel in FILES + _discover_rules_files():
        lines = (repo_root / rel).read_text().splitlines()
        if rel in FILES:
            print(f"\n=== {rel} ===")
        for cname, rx in CHECKS:
            hits = [
                (idx, line.strip()[:120])
                for idx, line in enumerate(lines, 1)
                if rx.search(line)
            ]
            if hits:
                total_hits += len(hits)
            if rel in FILES or hits:
                print(f"  [{cname}] ({rel}) count={len(hits)}")
            for ln, txt in hits[:5]:
                print(f"    L{ln}: {txt}")
    near_bad = _audit_near_join_cap()
    re_errs = scan_no_re_in_classifier_runtime(repo_root)
    for e in re_errs:
        print(f"  FAIL {e}")
    total_hits += near_bad + len(re_errs)
    print(
        f"\nTotal regex/shortcut violations: {total_hits} (NearJoin>8={near_bad}, runtime_re_ban={len(re_errs)})"
    )
    return 1 if total_hits > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
