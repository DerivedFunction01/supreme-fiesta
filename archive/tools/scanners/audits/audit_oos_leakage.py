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

# Scope, stated in the check itself (CHECKLIST 11.R10): the split's
# own implementation (production/efts_pure_scorer.py) is out of scope
# by construction; every other scanned file is checked unconditionally.
OUT_OF_SCOPE_RELPATHS = frozenset({"production/efts_pure_scorer.py"})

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
    if relpath in OUT_OF_SCOPE_RELPATHS:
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
