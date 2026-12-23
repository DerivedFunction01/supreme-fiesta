"""Full-pipeline EFTS & Pure ChainSpec compliance audit.
Audits Stage A leaves (validate_leaf, bare tokens/phrases only) and
Stage B ChainSpec ASTs (sentence-anchored, positional operators), and
convicts bypasses: EXTRA_SLOTS, .npz table matrices, sys.path hacks.
"""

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

import ast
import re
from collections.abc import Sequence
from pathlib import Path

from derivative_user.engine.families.chainspec import (
    Difference,
    NearJoin,
    OrderedJoin,
    SlotRef,
    Within,
)
from derivative_user.engine.families.eftsleaf import (
    EFTSLeafIR,
    NearLeg,
    PhraseLeg,
    TokenLeg,
    validate_leaf,
)
from production import chainspec_eq, chainspec_fx_cp_cr, chainspec_ir, table_stage_b

BARE_RE = re.compile(r"^[A-Za-z0-9]+$")
PHRASE_RE = re.compile(r"^[A-Za-z0-9 ]+$")

FORBIDDEN_OVERFIT_TERMS = (
    "veritone",
    "enron",
    "vendetta",
    "converge",
    "alagasco",
    "ambac",
    "max sound",
    "commonwealth bank of australia",
    "sheaf entered into",
)

PIPELINE_FILES = (
    Path("production/chainspec_ir.py"),
    Path("production/chainspec_fx_cp_cr.py"),
    Path("production/chainspec_eq.py"),
    Path("production/chainspec_ast_utils.py"),
    Path("production/table_stage_b.py"),
    Path("production/two_stage_compiler.py"),
)


def _ast_contains(node, cls) -> bool:
    if isinstance(node, cls):
        return True
    for attr in ("left", "right", "inner", "outer", "expr"):
        child = getattr(node, attr, None)
        if child is not None and _ast_contains(child, cls):
            return True
    operands = getattr(node, "operands", None)
    if operands:
        return any(_ast_contains(op, cls) for op in operands)
    return False


def _collect_slot_refs(node) -> set:
    out = set()
    if isinstance(node, SlotRef):
        out.add(node.name)
    for attr in ("left", "right", "inner", "outer", "expr"):
        child = getattr(node, attr, None)
        if child is not None:
            out |= _collect_slot_refs(child)
    operands = getattr(node, "operands", None)
    if operands:
        for op in operands:
            out |= _collect_slot_refs(op)
    return out


def render_efts_query(leaf: EFTSLeafIR) -> str:
    parts = []
    for leg in leaf.legs:
        if isinstance(leg, TokenLeg):
            parts.append(leg.token)
        elif isinstance(leg, PhraseLeg):
            parts.append(f'"{leg.text}"')
        elif isinstance(leg, NearLeg):
            parts.append(f"{leg.left} NEAR({leg.width}) {leg.right}")
    if leaf.or_series:
        or_parts = [f'"{t}"' if " " in t else t for t in leaf.or_series]
        parts.append("(" + " OR ".join(or_parts) + ")")
    return " AND ".join(parts)


def audit_forms(name: str, forms: Sequence) -> int:
    bad: list[tuple] = []
    for f in forms:
        try:
            validate_leaf(f.leaf)
        except Exception as e:
            bad.append((f.form_id, f"validate_leaf failed: {e}"))
            continue
        for leg in f.leaf.legs:
            if isinstance(leg, TokenLeg) and not BARE_RE.match(leg.token):
                bad.append((f.form_id, f"non-bare TokenLeg: {leg.token!r}"))
            elif isinstance(leg, PhraseLeg) and not PHRASE_RE.match(leg.text):
                bad.append((f.form_id, f"bad PhraseLeg: {leg.text!r}"))
            elif isinstance(leg, NearLeg) and (
                not BARE_RE.match(leg.left) or not BARE_RE.match(leg.right)
            ):
                bad.append(
                    (f.form_id, f"non-bare NearLeg: {leg.left!r}, {leg.right!r}")
                )
        q = render_efts_query(f.leaf)
        if re.search(r"\b(?:W/\d+|WITHIN|ORDERED|SENTENCE|PARAGRAPH)\b", q):
            bad.append((f.form_id, f"unsupported operator in query: {q}"))

        if not _ast_contains(f.chain.root, Within):
            bad.append(
                (f.form_id, "ChainSpec root must contain Within(..., sentences)")
            )
        if not (
            _ast_contains(f.chain.root, NearJoin)
            or _ast_contains(f.chain.root, OrderedJoin)
        ):
            bad.append(
                (f.form_id, "ChainSpec AST missing NearJoin or OrderedJoin node")
            )
        refs = _collect_slot_refs(f.chain.root)
        if "sentences" not in refs:
            bad.append((f.form_id, "ChainSpec AST missing sentences SlotRef"))

    print(f"[{name}] total_forms={len(forms)}, errors={len(bad)}")
    for fid, err in bad[:10]:
        print(f"  ERROR {fid}: {err}")
    return len(bad)


def audit_source_integrity(repo_root: Path) -> int:
    errs = 0
    for rel in PIPELINE_FILES:
        p = repo_root / rel
        if not p.exists():
            print(f"  ERROR missing pipeline file: {rel}")
            errs += 1
            continue
        txt = p.read_text()
        low = txt.lower()
        if "EXTRA_SLOTS" in txt:
            print(f"  ERROR {rel}: contains forbidden EXTRA_SLOTS")
            errs += 1
        if re.search(r"np\.load\(.*\.npz", txt):
            print(f"  ERROR {rel}: contains forbidden .npz bypass")
            errs += 1
        if re.search(r"sys\.path\.insert\(.*['\"]/", txt):
            print(f"  ERROR {rel}: contains forbidden external sys.path hack")
            errs += 1
        for term in FORBIDDEN_OVERFIT_TERMS:
            if term in low:
                print(f"  ERROR {rel}: contains corpus-specific overfit term {term!r}")
                errs += 1
        tree = ast.parse(txt)
        for node in ast.walk(tree):
            if isinstance(node, ast.Tuple) and len(node.elts) >= 12:
                if all(
                    isinstance(e, ast.Constant)
                    and isinstance(e.value, str)
                    and " " in e.value
                    for e in node.elts
                ):
                    print(
                        f"  ERROR {rel} L{node.lineno}: large multi-word string tuple ({len(node.elts)} entries)"
                    )
                    errs += 1
    for rc, ch in table_stage_b.TABLE_POS_CHAINS.items():
        if not (
            _ast_contains(ch.root, Difference)
            and _ast_contains(ch.root, NearJoin)
            and _ast_contains(ch.root, Within)
        ):
            print(f"  ERROR table_pos_chain[{rc}] missing ChainSpec AST operators")
            errs += 1
    return errs


def main() -> int:
    repo_root = _REPO_ROOT
    e1 = audit_forms("IR Pure ChainSpec", chainspec_ir.IR_FORMS)
    all_fcc = [
        f for rc in ("fx", "cp", "cr") for f in chainspec_fx_cp_cr.FORMS_BY_RC[rc]
    ]
    e2 = audit_forms("FX/CP/CR Pure ChainSpec", all_fcc)
    e3 = audit_forms("EQ Pure ChainSpec", chainspec_eq.EQ_FORMS)
    e4 = audit_source_integrity(repo_root)
    total = e1 + e2 + e3 + e4
    print(f"\nTotal full-pipeline EFTS & ChainSpec audit errors: {total}")
    return total


if __name__ == "__main__":
    raise SystemExit(1 if main() > 0 else 0)
