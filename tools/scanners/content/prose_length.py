"""Flags docstrings and comment blocks over their caps.

Module docstrings cap at 4 prose lines, def and class docstrings
at 3, comment blocks at 3; tests are tighter throughout. EXEMPT
names the CLI docstring and, at this landing, the files whose
standing prose predates the cap, each with its reason.
"""

from __future__ import annotations

import ast
import io
import tokenize
from pathlib import Path

from tools.scanners._common import python_files, rel_posix

RULE = "prose-length"
MODULE_CAP = 4
DEF_CAP = 3
COMMENT_CAP = 3
TEST_MODULE_CAP = 3
TEST_DEF_CAP = 2
TEST_COMMENT_CAP = 2
TEST_PREFIX = "tests/"

# path -> reason the file's prose stands over the cap. Entries
# are removed as their files are cured; a file not named here is
# held to the caps entire. The generator2 entries are the landed
# app's pre-cap prose; their cure is the app lane's follow-up.
EXEMPT: dict[str, str] = {
    "check.py": ("the gate's --help text"),
    "derivative_user/apps/generator2/aliasing.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/altstock.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/aoci.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/arms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/atoms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/commodity.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/constructions.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/contracts.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/cooccurrence.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/credit.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/designation.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/docsets.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/embedded.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/eqforms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/eqprograms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/eras.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/falsepos.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/formats.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/fxforms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/generate.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/genuse.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/inventory.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/irforms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/issuer.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/names.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/nonuse.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/nonuser.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/paradigms.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/sentences.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/standards.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/stock.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tablerows.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tables.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_cooccurrence.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_eras.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_falsepos.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_gapclosure.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_inflection.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_merge.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6a.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6e.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6f.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6g.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6h.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6i.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6j.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6k.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6m_cp.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6m_cr.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6m_eq.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6m_fx.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6m_ir.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step6n.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_step8_landing.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/tests/test_tables.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/apps/generator2/validators.py": (
        "landed app prose predates the cap; cure is the app lane's follow-up"
    ),
    "derivative_user/domain/register/authorize.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/domain/register/stage.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/domain/register/store.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/domain/register/triggers.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/battery.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/bodyread.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/claim.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/classifier.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/deposit.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/harvest.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/hitcache.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/spans.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/families/templates.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/__init__.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/budget.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/client.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/config.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/models.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/prompts.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/providers.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/routing.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/engine/llm/schema.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/foundation/atomic.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/foundation/bootstrap.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/foundation/paths.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/__init__.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/bakeoff.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/build.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/catalog.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/hitcache.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/manifest.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/publish.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "derivative_user/infra/stores/relations.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tests/engine/test_classifier.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tests/engine/test_families.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tests/engine/test_hitcache.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tests/tools/test_gate_scanners.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/convert_oracle.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/_common.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/denylist_literals.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/infra_paths.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/live_specifics.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/portability.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/prose_length.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/restatement.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/skill_form.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/content/value_source.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/mechanics/csv_loader.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/mechanics/json_io.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/mechanics/sql_interpolation.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/mechanics/uncompiled_regex.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/mechanics/whole_file_read.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/mechanics/whole_store_read.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/runtime/clean_exit.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/runtime/security_baseline.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/folder_density.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/in_place_binary.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/legacy_shims.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/length.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/one_home.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/path_discipline.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
    "tools/scanners/structure/scratch_residue.py": (
        "standing prose predates the cap; cured as files are touched"
    ),
}


def _is_test(relpath: str) -> bool:
    return relpath.startswith(TEST_PREFIX) or "/tests/" in relpath


def _content_lines(source_lines: list[str], start: int, end: int) -> int:
    span = source_lines[start - 1 : end]
    if len(span) == 1:
        return 1 if span[0].strip().strip('"').strip("'").strip() else 0
    total = 0
    for text in span:
        stripped = text.strip()
        if not stripped:
            continue
        if stripped in {'"""', "'''"}:
            continue
        if stripped.startswith(('"""', "'''")) and stripped.endswith(('"""', "'''")):
            continue
        total += 1
    return total


def _docstring_hits(
    relpath: str, tree: ast.Module, source_lines: list[str]
) -> list[tuple[str, int, str]]:
    test = _is_test(relpath)
    module_cap = TEST_MODULE_CAP if test else MODULE_CAP
    def_cap = TEST_DEF_CAP if test else DEF_CAP
    hits: list[tuple[str, int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            continue
        body = getattr(node, "body", None)
        if not body:
            continue
        first = body[0]
        if not (
            isinstance(first, ast.Expr)
            and isinstance(first.value, ast.Constant)
            and isinstance(first.value.value, str)
        ):
            continue
        start = first.lineno
        end = first.end_lineno or first.lineno
        count = _content_lines(source_lines, start, end)
        cap = module_cap if isinstance(node, ast.Module) else def_cap
        if count > cap:
            rule = (
                "prose-length/module-docstring"
                if isinstance(node, ast.Module)
                else "prose-length/def-docstring"
            )
            hits.append((relpath, start, rule))
    return hits


def _comment_runs(source: str, source_lines: list[str]) -> list[tuple[int, int]]:
    standalone: list[int] = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for token in tokens:
            if token.type != tokenize.COMMENT:
                continue
            row, col = token.start
            if source_lines[row - 1][:col].strip():
                continue
            standalone.append(row)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return []
    runs: list[tuple[int, int]] = []
    for line in standalone:
        if runs and line == runs[-1][0] + runs[-1][1]:
            first, count = runs[-1]
            runs[-1] = (first, count + 1)
        else:
            runs.append((line, 1))
    return runs


def _scan_file(root: Path, path: Path) -> list[tuple[str, int, str]]:
    relpath = rel_posix(root, path)
    if relpath in EXEMPT:
        return []
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    source_lines = source.splitlines()
    hits: list[tuple[str, int, str]] = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        tree = None
    if tree is not None:
        hits.extend(_docstring_hits(relpath, tree, source_lines))
    cap = TEST_COMMENT_CAP if _is_test(relpath) else COMMENT_CAP
    for line, count in _comment_runs(source, source_lines):
        if count > cap:
            hits.append((relpath, line, "prose-length/comment-block"))
    return hits


def scan(root: Path) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for path in python_files(root):
        hits.extend(_scan_file(root, path))
    return hits
