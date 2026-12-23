"""OOS-Leakage & DEV-Only Mining Gate (`production/audit_oos_leakage.py`).

Static/AST scanner across scripts/ and production/ banning OOS FN/FP mining
(oos_fn, oos_set, cik % 2 != 0, cik % 2 == 1) in rule-generation scripts.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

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

ALLOWLIST_RELPATHS = frozenset(
    {
        "verify_efts_pure_v116.py",
        "production/efts_pure_scorer.py",
        "production/chainspec_ir.py",
        "production/chainspec_fx_cp_cr.py",
        "production/chainspec_eq.py",
        "production/audit_bundle_completeness.py",
        "production/audit_chainspec_efts_parity.py",
        "production/audit_delta_gaps.py",
        "production/audit_efts_compliance.py",
        "production/audit_extended_hygiene.py",
        "production/audit_m3_and_exhaustion.py",
        "production/audit_oos_leakage.py",
        "production/audit_plan_checklist.py",
        "production/audit_python_regex_vs_efts.py",
        "production/validate_release.py",
        "production/infer_panel.py",
        "production/train_era_models.py",
        "production/feature_matrix.py",
        "production/check_min_effort_gate.py",
        "scripts/v216_phase3_stage_b_verify.py",
        "scripts/run_gates.sh",
    }
)

BANNED_IDENTIFIERS = (
    "oos_fn",
    "oos_set",
    "oos_fp",
    "oos_ir",
    "oos_fx",
    "oos_cp",
    "oos_cr",
    "oos_eq",
)
OOS_MOD_RE = re.compile(r"""cik\s*%\s*2\s*(?:!=\s*0|==\s*1)|["']OOS["']""")


def scan_file(path: Path, relpath: str) -> list[str]:
    if relpath in ALLOWLIST_RELPATHS:
        return []
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits: list[str] = []
    for ident in BANNED_IDENTIFIERS:
        if re.search(rf"\b{re.escape(ident)}\b", text):
            hits.append(f"[OOS_IDENT] {relpath}: references {ident}")
    if OOS_MOD_RE.search(text):
        hits.append(
            f"[OOS_SPLIT] {relpath}: references OOS split (cik % 2 != 0 / == 1 / 'OOS')"
        )
    return hits


def main() -> None:
    violations: list[str] = []
    for sub in ("scripts", "production"):
        d = REPO_ROOT / sub
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.py")):
            relpath = p.relative_to(REPO_ROOT).as_posix()
            violations.extend(scan_file(p, relpath))

    print("=== OOS-Leakage & DEV-Only Mining Gate ===")
    print(f"  violations: {len(violations)}")
    if violations:
        print(f"\nFAIL ({len(violations)} OOS-leakage violations):")
        for v in violations[:40]:
            print(f"  {v}")
        sys.exit(1)
    print("PASS: Zero OOS-leakage violations in scripts/ and production/.")


if __name__ == "__main__":
    main()
