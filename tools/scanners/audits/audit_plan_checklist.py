"""Strict Architectural Checklist Gate.
Enforces the architectural invariants: no Cartesian form expansion,
distinct TargetState forms per risk class, OrderedJoin and
auxiliary-chain negation in custom forms, as coded below."""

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
from collections import defaultdict
from pathlib import Path

from derivative_user.engine.families.chainspec import (
    Difference,
    NearJoin,
    OrderedJoin,
    TargetState,
)
from production import chainspec_eq, chainspec_fx_cp_cr, chainspec_ir
from production.table_stage_b import (
    TABLE_POS_CHAINS,
    TABLE_ZERO_CHAINS,
    TBL_ANCHOR_RE,
    eval_table_blocks_for_class,
    extract_table_blocks,
)

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    REPO_ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    REPO_ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )

REQUIRED_TARGET_STATES: set[TargetState] = {
    TargetState.ACTIVE_YE,
    TargetState.NONUSE_DID_NOT_HOLD,
    TargetState.NOT_DESIGNATED,
    TargetState.NONE_AT_ANCHOR,
    TargetState.EXITED_YE,
}

PIPELINE_FILES = (
    "production/chainspec_ir.py",
    "production/chainspec_fx_cp_cr.py",
    "production/chainspec_eq.py",
    "production/chainspec_ast_utils.py",
    "production/table_stage_b.py",
    "production/two_stage_compiler.py",
)

OVERBROAD_APS = frozenset(
    {
        "interest rate",
        "rate lock",
        "swap agreement",
        "forward contracts",
        "fuel",
        "power",
        "electricity",
        "commodity",
        "natural gas",
        "crude oil",
        "coal",
        "heating oil",
        "jet fuel",
        "diesel",
        "propane",
        "aluminum",
        "copper",
        "steel",
        "corn",
        "soybean",
        "wheat",
        "sugar",
        "derivative liability",
        "derivative liabilities",
        "embedded conversion",
        "conversion feature",
        "conversion option",
        "put option",
        "forward sale",
        "cds",
        "stock index",
        "equity index",
        "equity linked",
        "public warrants",
        "private placement warrants",
    }
)

BOILERPLATE_MARKERS = (
    "fsp requires companies",
    "enable financial statement users",
    "when we consider them to be advantageous",
    "define ebitda",
    "define normalized",
    "chapter 11",
    "10 percent of the carrying",
    "repurchased the properties",
    "potentially after confirmation",
    "dodd",
    "central clearing",
    "policy \\W+text",
    "aside from",
    "fair values of most otc",
    "fsoc will consider",
    "compete with",
    "adjusted ebitda is defined",
    "critical audit matter",
    "public company accounting oversight",
    "s&p",
    "complete submission",
    "document format",
    "files seq",
    "k405 act",
    "state of incorp",
    "liberty ave",
    "pittsburgh pa",
    "cng tower",
    "mailing address",
    "south africa",
    "incorp ny",
    "incorp de",
    "dig issue",
    "c15",
)


def _walk_ast(node) -> list[object]:
    nodes = [node]
    for attr in ("left", "right", "inner", "outer", "expr"):
        child = getattr(node, attr, None)
        if child is not None:
            nodes.extend(_walk_ast(child))
    operands = getattr(node, "operands", None)
    if operands:
        for op in operands:
            nodes.extend(_walk_ast(op))
    return nodes


def _get_forms_by_rc() -> dict[str, tuple]:
    return {
        "ir": tuple(chainspec_ir.IR_FORMS),
        "fx": tuple(chainspec_fx_cp_cr.FORMS_BY_RC["fx"]),
        "cp": tuple(chainspec_fx_cp_cr.FORMS_BY_RC["cp"]),
        "cr": tuple(chainspec_fx_cp_cr.FORMS_BY_RC["cr"]),
        "eq": tuple(chainspec_eq.EQ_FORMS),
    }


def _load_justified_phrases() -> dict[str, str]:
    """Load any documented justified loose phrases from class modules if present."""
    justified: dict[str, str] = {}
    for mod in (chainspec_ir, chainspec_fx_cp_cr, chainspec_eq):
        reg = getattr(mod, "JUSTIFIED_LOOSE_PHRASES", None)
        if isinstance(reg, dict):
            for k, v in reg.items():
                if (
                    isinstance(v, dict)
                    and v.get("justification")
                    and "dev_delta_f1" in v
                ):
                    justified[k] = str(v["justification"])
    return justified


def check_1_no_cartesian_expansion(forms_by_rc: dict[str, tuple]) -> list[str]:
    errs: list[str] = []
    for rel in (
        "production/chainspec_ir.py",
        "production/chainspec_fx_cp_cr.py",
        "production/chainspec_eq.py",
    ):
        txt = (REPO_ROOT / rel).read_text()
        if "build_standard_class_forms" not in txt:
            errs.append(
                f"[Check 1] {rel}: does not use modular build_standard_class_forms"
            )
        tree = ast.parse(txt)
        for fn in ast.walk(tree):
            if not (isinstance(fn, ast.FunctionDef) and fn.name.startswith("build_")):
                continue
            for node in ast.walk(fn):
                if isinstance(node, ast.For):
                    for child in ast.walk(node):
                        if child is not node and isinstance(child, ast.For):
                            for grand in ast.walk(child):
                                if grand is not child and isinstance(grand, ast.For):
                                    errs.append(
                                        f"[Check 1] {rel} L{node.lineno} ({fn.name}): 3-level nested loop Cartesian expansion"
                                    )
                                    break
                            else:
                                continue
                            break
    for rc, forms in forms_by_rc.items():
        if len(forms) > 250:
            errs.append(
                f"[Check 1] {rc}: form count {len(forms)} > 250 (Cartesian ap x core x slot expansion)"
            )
    return errs


def check_2_distinct_target_states(forms_by_rc: dict[str, tuple]) -> list[str]:
    errs: list[str] = []
    custom_prose = {
        "subj_verb_hedge",
        "fut_yr_maturity",
        "passive_verb_hedge",
        "fair_value_position",
        "cross_currency_ir",
        "warrant_liability_fv",
        "cr_trs",
        "eq_trs",
    }
    for rc, forms in forms_by_rc.items():
        states = {f.chain.target_state for f in forms}
        missing = sorted(s.value for s in (REQUIRED_TARGET_STATES - states))
        if missing:
            errs.append(
                f"[Check 2] {rc}: missing required TargetStates {missing} (found {[s.value for s in states]})"
            )

        by_prose: dict[str, set[TargetState]] = defaultdict(set)
        for f in forms:
            if f.prose_type in custom_prose:
                by_prose[f.prose_type].add(f.chain.target_state)
        for pt, pstates in sorted(by_prose.items()):
            if pstates == {TargetState.ACTIVE_YE}:
                errs.append(
                    f"[Check 2] {rc}: custom prose_type {pt!r} is ACTIVE_YE-only (must emit non-active states too)"
                )
    return errs


def check_3_ordered_join_no_200_fence(forms_by_rc: dict[str, tuple]) -> list[str]:
    errs: list[str] = []
    custom_prose = {
        "subj_verb_hedge",
        "fut_yr_maturity",
        "passive_verb_hedge",
        "fair_value_position",
        "cross_currency_ir",
        "warrant_liability_fv",
        "cr_trs",
        "eq_trs",
    }
    for rc, forms in forms_by_rc.items():
        has_oj = False
        has_wide_diff = False
        for f in forms:
            nodes = _walk_ast(f.chain.root)
            form_has_oj = any(isinstance(n, OrderedJoin) for n in nodes)
            if form_has_oj:
                has_oj = True
            if f.prose_type in custom_prose and not form_has_oj:
                errs.append(
                    f"[Check 3] {rc}: custom form {f.form_id} ({f.prose_type}) lacks OrderedJoin"
                )
            for n in nodes:
                if isinstance(n, Difference):
                    for rn in _walk_ast(n.right):
                        if isinstance(rn, NearJoin) and rn.width >= 100:
                            has_wide_diff = True
        if not has_oj:
            errs.append(f"[Check 3] {rc}: no OrderedJoin used in any ChainSpec AST")
        if has_wide_diff:
            errs.append(
                f"[Check 3] {rc}: uses >=100-token sentence-wide Difference(..., NearJoin(..., w>=100)) fence"
            )

    for rc, chain in TABLE_POS_CHAINS.items():
        if not any(isinstance(n, OrderedJoin) for n in _walk_ast(chain.root)):
            errs.append(
                f"[Check 3] table_stage_b.py: TABLE_POS_CHAINS[{rc!r}] lacks OrderedJoin"
            )
    for rc, chain in TABLE_ZERO_CHAINS.items():
        if not any(isinstance(n, OrderedJoin) for n in _walk_ast(chain.root)):
            errs.append(
                f"[Check 3] table_stage_b.py: TABLE_ZERO_CHAINS[{rc!r}] lacks OrderedJoin"
            )

    ast_utils_txt = (REPO_ROOT / "production/chainspec_ast_utils.py").read_text()
    if re.search(r"fence_window\s*:\s*int\s*=\s*(?:1\d\d|2\d\d)", ast_utils_txt):
        errs.append(
            "[Check 3] production/chainspec_ast_utils.py: defines sentence-wide "
            "fence_window >= 100"
        )
    return errs


def check_4_strict_cores_no_loose_phrases(forms_by_rc: dict[str, tuple]) -> list[str]:
    errs: list[str] = []
    justified = _load_justified_phrases()

    for rel in (
        "production/chainspec_ir.py",
        "production/chainspec_fx_cp_cr.py",
        "production/chainspec_eq.py",
    ):
        txt = (REPO_ROOT / rel).read_text()
        if re.search(r'"include"\s*(?:,|\))', txt) or '"verb_include"' in txt:
            if f"{rel}:verb_include" not in justified:
                errs.append(
                    f"[Check 4] {rel}: contains loose verb 'include' / verb_include without documented justification"
                )
        if re.search(r'"verb_hold"[^\n]*\bhad\b', txt):
            errs.append(f"[Check 4] {rel}: verb_hold contains loose 'had'")
        if re.search(
            r'(?:HEDGE_PURPOSE|"hedge_purpose")\s*(?::[^=]+)?=\s*re\.compile\([\s\S]*?re\.I,?\s*\)',
            txt,
        ) and any(
            re.search(
                r"\b(?:notional|outstanding|maturing|designated)\b", m.group(0), re.I
            )
            for m in re.finditer(
                r'(?:HEDGE_PURPOSE|"hedge_purpose")\s*(?::[^=]+)?=\s*re\.compile\([\s\S]*?re\.I,?\s*\)',
                txt,
            )
        ):
            errs.append(
                f"[Check 4] {rel}: hedge_purpose contains generic accounting tokens (notional/outstanding/maturing/designated)"
            )
        if "xp_list_bridge" in txt:
            errs.append(f"[Check 4] {rel}: contains verb-less xp_list_bridge forms")

        low = txt.lower()
        for ap in sorted(OVERBROAD_APS):
            # Ignore bare commodity list if used only to build compound aps (not in strict AP set directly)
            if f'"{ap}"' in low and ap not in justified:
                if (
                    rel == "production/chainspec_fx_cp_cr.py"
                    and f'"{ap}"' in txt.split("_CP_COMPOUND_APS")[0]
                ):
                    continue
                errs.append(
                    f"[Check 4] {rel}: over-broad AP {ap!r} without documented justification"
                )

    # Check FX / CP / CR strict APs & cores
    fx_aps = set(chainspec_fx_cp_cr.RC_STRICT_CONFIGS["fx"]["aps"])
    fx_cores = set(chainspec_fx_cp_cr.RC_STRICT_CONFIGS["fx"]["cores"])
    if (fx_aps & {"foreign currency", "foreign exchange", "cross currency"}) and (
        fx_cores & {"contract", "agreement"}
    ):
        errs.append(
            "[Check 4] chainspec_fx_cp_cr.py: bare FX APs paired with loose "
            "contract/agreement cores"
        )
    cp_cores = set(chainspec_fx_cp_cr.RC_STRICT_CONFIGS["cp"]["cores"])
    cp_aps = set(chainspec_fx_cp_cr.RC_STRICT_CONFIGS["cp"]["aps"])
    if cp_aps & {"commodity price", "fixed commodity"}:
        errs.append(
            "[Check 4] chainspec_fx_cp_cr.py: CP aps contain bare commodity price / "
            "fixed commodity"
        )
    if cp_cores & {"contract", "agreement"}:
        errs.append(
            f"[Check 4] chainspec_fx_cp_cr.py: CP cores contain loose {sorted(cp_cores & {'contract', 'agreement'})}"
        )
    cr_aps = set(chainspec_fx_cp_cr.RC_STRICT_CONFIGS["cr"]["aps"])
    cr_cores = set(chainspec_fx_cp_cr.RC_STRICT_CONFIGS["cr"]["cores"])
    if (cr_aps & {"credit default", "first to default", "credit protection"}) or (
        cr_cores & {"note", "bond", "loan", "agreement", "contract", "protection"}
    ):
        errs.append(
            "[Check 4] chainspec_fx_cp_cr.py: CR APs/cores contain loose "
            "default/protection/contract terms"
        )
    if set(chainspec_eq.EQ_STRICT_APS) & {"warrant liability", "warrant liabilities"}:
        errs.append(
            "[Check 4] chainspec_eq.py: EQ_STRICT_APS contains warrant liability "
            "without RE_WARR_REMEAS_CTX"
        )
    eq_txt = (REPO_ROOT / "production/chainspec_eq.py").read_text()
    if "strict_sp | warr_sp" in eq_txt:
        errs.append(
            "[Check 4] chainspec_eq.py: class_anchor merges warr_sp without "
            "RE_WARR_REMEAS_CTX"
        )

    # Check IR CC ctx & EQ TRS ctx
    if re.search(r"\bnotional\b|\bmaturities\b", chainspec_ir.RE_IR_CC_CTX.pattern):
        errs.append(
            "[Check 4] chainspec_ir.py: RE_IR_CC_CTX contains generic "
            "notional/maturities"
        )
    if any(
        tok.replace(r"\b", "").strip() in {"equity", "stock", "share", "index"}
        for tok in re.split(r"[|()?:]+", chainspec_eq.RE_EQ_TRS_CTX.pattern)
    ):
        errs.append(
            "[Check 4] chainspec_eq.py: RE_EQ_TRS_CTX contains bare "
            "equity/stock/share/index"
        )

    # Check table_stage_b.py PPA & TRS disambiguation
    if TBL_ANCHOR_RE["cp"].search("electricity contract") or TBL_ANCHOR_RE["cp"].search(
        "power agreement"
    ):
        errs.append(
            "[Check 4] table_stage_b.py: TBL_ANCHOR_RE['cp'] matches PPA "
            "electricity/power contract/agreement"
        )
    trs_blk = [
        {
            "kind": "table_row",
            "text": "Total return swaps 15.0",
            "cells": ["Total return swaps", "15.0"],
            "col_year_map": {1: "2024"},
            "hdr_txt": "Derivatives 2024",
            "hdr_flow": False,
            "hdr_pos": True,
        }
    ]
    if eval_table_blocks_for_class(trs_blk, "chk_trs", 2024, "cr")["pos_nz"] > 0:
        errs.append(
            "[Check 4] table_stage_b.py: bare 'total return swap' fires CR without "
            "credit context"
        )
    trs_cr_blk = [
        {
            "kind": "table_row",
            "text": "Total return swaps credit default 15.0",
            "cells": ["Total return swaps credit default", "15.0"],
            "col_year_map": {1: "2024"},
            "hdr_txt": "Credit Derivatives 2024",
            "hdr_flow": False,
            "hdr_pos": True,
        }
    ]
    if eval_table_blocks_for_class(trs_cr_blk, "chk_trs_cr", 2024, "eq")["pos_nz"] > 0:
        errs.append(
            "[Check 4] table_stage_b.py: CR 'total return swap credit default' fires EQ"
        )

    for rel in (
        "production/chainspec_ast_utils.py",
        "production/chainspec_ir.py",
        "production/chainspec_fx_cp_cr.py",
        "production/chainspec_eq.py",
    ):
        txt = (REPO_ROOT / rel).read_text()
        low = txt.lower()
        for marker in BOILERPLATE_MARKERS:
            if marker in low and marker not in justified:
                errs.append(
                    f"[Check 4] {rel}: contains narrow 10-K boilerplate {marker!r}"
                )
        tree = ast.parse(txt)
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "compile"
            ):
                if (
                    node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)
                ):
                    alts = node.args[0].value.count("|")
                    if alts > 35:
                        errs.append(
                            f"[Check 4] {rel} L{node.lineno}: re.compile has {alts} alternations (>35 boilerplate limit)"
                        )

    return errs


def check_5_no_python_pregates_or_hacks() -> list[str]:
    errs: list[str] = []
    for rel in PIPELINE_FILES:
        txt = (REPO_ROOT / rel).read_text()
        if r"\W+" in txt or r"\W*" in txt:
            errs.append(f"[Check 5] {rel}: contains forbidden \\W+ / \\W* regex")
        if re.search(r"\bRE_DOC_EXIT_", txt):
            errs.append(f"[Check 5] {rel}: contains doc-level exit regex RE_DOC_EXIT_*")
        if "warr_liab_doc" in txt:
            errs.append(
                f"[Check 5] {rel}: contains doc-level boolean hack warr_liab_doc"
            )
        if re.search(r"\.npz\b", txt):
            errs.append(f"[Check 5] {rel}: contains .npz reference/bypass")
        if "EXTRA_SLOTS" in txt:
            errs.append(f"[Check 5] {rel}: contains EXTRA_SLOTS")
        if "RE_ANY_RC_AP" in txt:
            errs.append(
                f"[Check 5] {rel}: contains Python sentence pre-filter RE_ANY_RC_AP"
            )

    tsb_txt = (REPO_ROOT / "production/table_stage_b.py").read_text()
    for sym in (
        "_NZ_NUM_RE",
        "_ZERO_CELL_RE",
        "_EARLY_JAN_FEB_RE",
        "scope_spans.add(row_span)",
        "flow_spans.add(row_span)",
        "if row_flow and pos_cell_spans",
        'if "[Member]" in rt:',
    ):
        if sym in tsb_txt:
            errs.append(
                f"[Check 5] production/table_stage_b.py: contains forbidden {sym}"
            )
    if re.search(r"\btrs_ctx_spans\s*=\s*row_set", tsb_txt):
        errs.append(
            "[Check 5] production/table_stage_b.py: injects row_set into trs_ctx_spans"
        )
    if re.search(r"\[0-9\]|\\d\{|\\\(\?", tsb_txt):
        errs.append(
            "[Check 5] production/table_stage_b.py: contains regex "
            "char-class/escaped-paren pattern"
        )

    for rel in (
        "production/chainspec_ir.py",
        "production/chainspec_fx_cp_cr.py",
        "production/chainspec_eq.py",
    ):
        txt = (REPO_ROOT / rel).read_text()
        m = re.search(r"def eval_doc_.*?(?=\ndef |\Z)", txt, re.S)
        if m:
            body = m.group(0)
            for forbidden_gate in (
                "is_as_of_prior",
                "has_doc_exit",
                "fx_de",
                "has_non_ir_swap",
                "has_cc_ctx",
                "has_other_rc",
                "has_eq_dl",
                "has_cr_trs",
                "has_cr_cds",
                "has_capped_deriv",
                "s.isupper()",
                "if not ap_spans",
                "if not strict_spans",
            ):
                if forbidden_gate in body:
                    errs.append(
                        f"[Check 5] {rel}: eval_doc_* has Python pre-gate {forbidden_gate!r} outside ChainSpec"
                    )
        m_eval = re.search(r"def evaluate_corpus.*?(?=\nif __name__|\Z)", txt, re.S)
        if m_eval:
            ebody = m_eval.group(0)
            if re.search(
                r"\bds\s*<\s*[23]\b|\bds\s*<=\s*[23]\b|\bpos_nz\s*>=\s*2\b", ebody
            ):
                errs.append(
                    f"[Check 5] {rel}: evaluate_corpus has doc-level ds/pos_nz threshold hack outside ChainSpec"
                )
            if "len(non_act_sents) > ds" in ebody or "and not tz" in ebody:
                errs.append(
                    f"[Check 5] {rel}: evaluate_corpus has Python-side stratified veto or tz override"
                )

    return errs


def check_6_unified_validator_and_html_tables() -> list[str]:
    errs: list[str] = []
    tsc_txt = (REPO_ROOT / "production/two_stage_compiler.py").read_text()
    if "1 <= d <= 15" in tsc_txt or "near_distance_out_of_bounds" in tsc_txt:
        errs.append(
            "[Check 6] production/two_stage_compiler.py: Stage A width validator "
            "diverges from families/eftsleaf.py PRICED_WIDTHS"
        )
    if "PRICED_WIDTHS" not in tsc_txt:
        errs.append(
            "[Check 6] production/two_stage_compiler.py: does not import/use "
            "families.eftsleaf.PRICED_WIDTHS"
        )

    html_rowspan = """
    <html><body>
    <p>Note 5 (in millions)</p>
    <table>
      <tr><th rowspan="2">Instrument</th><th colspan="2">December 31,</th></tr>
      <tr><th>2024</th><th>2023</th></tr>
      <tr><td rowspan="2">Interest rate swaps</td><td>12.5</td><td>0.0</td></tr>
      <tr><td>8.0</td><td>4.0</td></tr>
    </table>
    </body></html>
    """
    blks = extract_table_blocks(html_rowspan)
    ir_res = eval_table_blocks_for_class(blks, "chk_rowspan", 2024, "ir")
    if ir_res["pos_nz"] < 2:
        errs.append(
            f"[Check 6] HTML parser rowspan broken: expected pos_nz>=2 for rowspan=2 IR swaps, got {ir_res['pos_nz']}"
        )

    html_6hdr = """
    <html><body>
    <table>
      <tr><th colspan="3">Summary of Derivatives</th></tr>
      <tr><th colspan="3">Fair Value Disclosures</th></tr>
      <tr><th colspan="3">(in thousands)</th></tr>
      <tr><th colspan="3">Balance Sheet Location</th></tr>
      <tr><th colspan="3">As of December 31,</th></tr>
      <tr><th>Instrument</th><th>2024</th><th>2023</th></tr>
      <tr><td>Interest rate swaps</td><td>5,000</td><td>0</td></tr>
    </table>
    </body></html>
    """
    blks6 = extract_table_blocks(html_6hdr)
    ir_res6 = eval_table_blocks_for_class(blks6, "chk_6hdr", 2024, "ir")
    if ir_res6["pos_nz"] < 1:
        errs.append(
            f"[Check 6] HTML parser >5 header rows broken: expected pos_nz>=1, got {ir_res6['pos_nz']}"
        )

    return errs


def check_7_no_wide_near_joins(forms_by_rc: dict[str, tuple]) -> list[str]:
    """Enforce <=8-token NearJoin/NearLeg/ENear cap for ALL operands (zero exceptions)."""
    errs: list[str] = []
    for rc, forms in forms_by_rc.items():
        for f in forms:
            pos_root = f.chain.root
            while isinstance(pos_root, Difference):
                pos_root = pos_root.left
            for n in _walk_ast(pos_root):
                if isinstance(n, NearJoin) and n.width > 8:
                    errs.append(
                        f"[Check 7] {rc}: {f.form_id} has NearJoin(width={n.width} > 8)"
                    )
            for leg in f.leaf.legs:
                if (
                    hasattr(leg, "left")
                    and hasattr(leg, "right")
                    and hasattr(leg, "width")
                ):
                    if leg.width > 8:
                        errs.append(
                            f"[Check 7] {rc}: {f.form_id} has banned NearLeg({leg.left}, {leg.right}, {leg.width} > 8)"
                        )
    from production.efts_pure_rules import RULES_BY_CLASS
    from production.efts_pure_scorer import ENear, EPhrase

    qty_words = {
        "notional",
        "million",
        "millions",
        "thousand",
        "thousands",
        "billion",
        "billions",
        "amount",
        "amounts",
    }
    inst_anchors = (
        "swap",
        "swaps",
        "forward",
        "forwards",
        "futures",
        "collar",
        "collars",
        "cap",
        "caps",
        "option",
        "options",
        "derivative",
        "derivatives",
        "contract",
        "contracts",
        "hedg",
        "lock",
        "swaption",
        "swaptions",
        "cds",
        "cdx",
        "warrant",
        "warrants",
        "repurchase",
    )
    for rc, rules in RULES_BY_CLASS.items():
        for r in rules:
            for q in (r.pos,) + r.neg:
                for leg in q.legs:
                    if isinstance(leg, ENear) and leg.width > 8:
                        errs.append(
                            f"[Check 7] efts_pure_rules {rc}:{r.rule_id} has ENear(width={leg.width} > 8)"
                        )
            has_qty = any(
                isinstance(l, ENear) and (l.left in qty_words or l.right in qty_words)
                for l in r.pos.legs
            )
            if has_qty:
                pos_txt = " ".join(
                    [
                        l.text
                        if isinstance(l, EPhrase)
                        else (
                            f"{l.left} {l.right}" if isinstance(l, ENear) else l.token
                        )
                        for l in r.pos.legs
                    ]
                    + list(r.pos.or_series)
                ).lower()
                if not any(ins in pos_txt for ins in inst_anchors):
                    errs.append(
                        f"[Check 7] efts_pure_rules {rc}:{r.rule_id} has bare quantity-noun ENear without instrument anchor"
                    )
    return errs


def check_8_para_year_bind_scope(forms_by_rc: dict[str, tuple]) -> list[str]:
    """Enforce Level.PARAGRAPH_TABLE para_yr/para_yr_strict + <=12-token OrderedJoin in *_para_year_bind."""
    errs: list[str] = []
    for rc, forms in forms_by_rc.items():
        py_forms = [f for f in forms if f.form_id.endswith("_para_year_bind")]
        if not py_forms:
            errs.append(f"[Check 8] {rc}: missing *_para_year_bind form")
            continue
        for f in py_forms:
            slot_names = {s.name: s for s in f.chain.slot_sets}
            if not any(n in slot_names for n in ("para_yr", "para_yr_strict")):
                errs.append(
                    f"[Check 8] {rc}: {f.form_id} lacks para_yr/para_yr_strict slot"
                )
            pos_root = f.chain.root
            while isinstance(pos_root, Difference):
                pos_root = pos_root.left
            for n in _walk_ast(pos_root):
                if isinstance(n, OrderedJoin) and any(g > 12 for g in n.widths):
                    errs.append(
                        f"[Check 8] {rc}: {f.form_id} has OrderedJoin gap > 12 ({n.widths})"
                    )
    return errs


def check_9_ir_provenance_tracking() -> list[str]:
    """Verify IR eval_doc_ir emits structured hit provenance (section, sent_id, para_id, span_width, era, lifecycle)."""
    errs: list[str] = []
    _, hits, _ = chainspec_ir.eval_doc_ir(
        {
            "doc_id": "chk9",
            "fy": 2024,
            "sents": [
                "Item 7A. At December 31, 2024, we held interest rate swaps to hedge "
                "variable-rate debt."
            ],
        }
    )
    if not hits:
        return ["[Check 9] IR eval_doc_ir returned no hits on smoke sentence"]
    prov = hits[0][5] if len(hits[0]) >= 7 else None
    req_keys = {
        "section",
        "sent_id",
        "para_id",
        "span_width",
        "era",
        "lifecycle",
        "burden_elevated",
    }
    if not isinstance(prov, dict) or not (req_keys <= set(prov.keys())):
        errs.append(f"[Check 9] IR hit missing provenance keys: {prov}")
    from production import chainspec_eq, chainspec_fx_cp_cr

    _, fxc_out, _ = chainspec_fx_cp_cr.eval_doc_fx_cp_cr(
        {
            "doc_id": "chk9_fx",
            "fy": 2024,
            "sents": [
                "Item 1A. At December 31, 2024, we held foreign currency forward "
                "contracts to hedge exposure."
            ],
        }
    )
    fx_h = fxc_out.get("fx", [])
    if (
        not fx_h
        or not isinstance(fx_h[0][5], dict)
        or not (req_keys <= set(fx_h[0][5].keys()))
    ):
        errs.append(f"[Check 9] FX hit missing provenance keys: {fx_h[:1]}")
    _, eq_h, _ = chainspec_eq.eval_doc_eq(
        {
            "doc_id": "chk9_eq",
            "fy": 2024,
            "sents": [
                "Note 4. At December 31, 2024, we held equity total return swaps to "
                "hedge stock price risk."
            ],
        }
    )
    if (
        not eq_h
        or not isinstance(eq_h[0][5], dict)
        or not (req_keys <= set(eq_h[0][5].keys()))
    ):
        errs.append(f"[Check 9] EQ hit missing provenance keys: {eq_h[:1]}")
    return errs


def check_10_no_re_in_classifier_runtime() -> list[str]:
    from tools.scanners.audits.audit_python_regex_vs_efts import (
        scan_no_re_in_classifier_runtime,
    )

    return scan_no_re_in_classifier_runtime(REPO_ROOT)


def check_11_no_lone_active_veto() -> list[str]:
    """Verify no lone-ACTIVE (len(act_sents) == 1) veto or per-class suppression aggregator remains."""
    errs: list[str] = []
    for rel in (
        "production/chainspec_ir.py",
        "production/chainspec_fx_cp_cr.py",
        "production/chainspec_eq.py",
    ):
        txt = (REPO_ROOT / rel).read_text()
        for sym in (
            "len(act_sents) == 1",
            "all_item1a_no_parayr",
            "all_item7a_off_weak",
            "has_universal_exit",
            "fx_sup",
            "cp_cr_sup",
            "has_hard_nonactive",
        ):
            if sym in txt:
                errs.append(
                    f"[Check 11] {rel}: contains forbidden lone-ACTIVE veto/suppression symbol {sym!r}"
                )
    return errs


def check_12_efts_pure_boilerplate_and_passthrough() -> list[str]:
    """Check efts_pure_rules.py pos slots for boilerplate and classify_*_document passthroughs."""
    from production.efts_pure_rules import RULES_BY_CLASS
    from production.efts_pure_scorer import ENear, EPhrase, EToken

    errs: list[str] = []
    for rc, rules in RULES_BY_CLASS.items():
        for r in rules:
            parts: list[str] = []
            for leg in r.pos.legs:
                if isinstance(leg, EToken):
                    parts.append(leg.token.lower())
                elif isinstance(leg, EPhrase):
                    parts.append(leg.text.lower())
                elif isinstance(leg, ENear):
                    parts.append(f"{leg.left.lower()} {leg.right.lower()}")
            for item in r.pos.or_series:
                parts.append(item.lower())
            joined = " | ".join(parts)
            for bm in BOILERPLATE_MARKERS:
                if bm in joined:
                    errs.append(
                        f"[Check 12] {rc}:{r.rule_id} pos matches boilerplate {bm!r}"
                    )
    for rel, fn_name in (
        ("production/chainspec_ir.py", "def classify_ir_document"),
        ("production/chainspec_fx_cp_cr.py", "def classify_fx_cp_cr_document"),
        ("production/chainspec_eq.py", "def classify_eq_document"),
    ):
        txt = (REPO_ROOT / rel).read_text()
        if fn_name in txt:
            body = txt.split(fn_name, 1)[1].split("\ndef ", 1)[0]
            for forbidden in ("ds < 2", "UNANCHORED_", "_FORMS_SUPPRESS"):
                if forbidden in body:
                    errs.append(
                        f"[Check 12] {rel}:{fn_name} contains post-filter {forbidden!r}"
                    )
    return errs


def main() -> int:
    forms_by_rc = _get_forms_by_rc()
    all_errs: list[str] = []
    all_errs.extend(check_1_no_cartesian_expansion(forms_by_rc))
    all_errs.extend(check_2_distinct_target_states(forms_by_rc))
    all_errs.extend(check_3_ordered_join_no_200_fence(forms_by_rc))
    all_errs.extend(check_4_strict_cores_no_loose_phrases(forms_by_rc))
    all_errs.extend(check_5_no_python_pregates_or_hacks())
    all_errs.extend(check_6_unified_validator_and_html_tables())
    all_errs.extend(check_7_no_wide_near_joins(forms_by_rc))
    all_errs.extend(check_8_para_year_bind_scope(forms_by_rc))
    all_errs.extend(check_9_ir_provenance_tracking())
    all_errs.extend(check_10_no_re_in_classifier_runtime())
    all_errs.extend(check_11_no_lone_active_veto())
    all_errs.extend(check_12_efts_pure_boilerplate_and_passthrough())

    print("=== Architectural Plan Checklist Gate ===")
    for rc, forms in forms_by_rc.items():
        states = sorted({f.chain.target_state.value for f in forms})
        print(f"  {rc.upper()}: forms={len(forms)}, target_states={states}")
    print(f"\nTotal checklist violations: {len(all_errs)}")
    for e in all_errs:
        print(f"  FAIL {e}")
    return 1 if all_errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
