"""ChainSpec-to-EFTS Parity Validator.
Verifies the chainspec families cover the required TargetStates per
risk class within PRICED_WIDTHS, and that every active EFTSRule maps
to a valid class, scope, tier, and ChainSpec coverage domain.
"""

from __future__ import annotations

import sys
from collections import Counter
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
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from derivative_user.engine.families.chainspec import TargetState
from derivative_user.engine.families.eftsleaf import PRICED_WIDTHS
from production import chainspec_eq, chainspec_fx_cp_cr, chainspec_ir
from production.efts_pure_rules import RULES_BY_CLASS
from production.efts_pure_scorer import ENear, EPhrase, EToken

VALID_CLASSES = ("IR", "FX", "CP", "CR", "EQ")
VALID_SCOPES = ("doc", "sent_fy2", "sent_fy5", "sent_pos")
VALID_TIERS = ("strong", "standard", "tier1", "tier1_5", "tier2", "tier3", "tier4")
MAX_PRICED_WIDTH = max(PRICED_WIDTHS) if PRICED_WIDTHS else 8
REQUIRED_TARGET_STATES = (
    TargetState.ACTIVE_YE,
    TargetState.EXITED_YE,
    TargetState.NONE_AT_ANCHOR,
    TargetState.NONUSE_DID_NOT_HOLD,
    TargetState.NONUSE_PERMISSION,
    TargetState.NOT_DESIGNATED,
)


def _collect_chainspec_forms():
    return {
        "IR": list(chainspec_ir.IR_FORMS),
        "FX": list(chainspec_fx_cp_cr.FORMS_BY_RC["fx"]),
        "CP": list(chainspec_fx_cp_cr.FORMS_BY_RC["cp"]),
        "CR": list(chainspec_fx_cp_cr.FORMS_BY_RC["cr"]),
        "EQ": list(chainspec_eq.EQ_FORMS),
    }


def main() -> None:
    errors: list[str] = []
    forms_by_rc = _collect_chainspec_forms()

    for rc in VALID_CLASSES:
        forms = forms_by_rc[rc]
        if not forms:
            errors.append(f"[CHAINSPEC_EMPTY] {rc} has 0 ChainSpec forms")
            continue
        states = {
            getattr(getattr(f, "chain", None), "target_state", None) for f in forms
        }
        for ts in REQUIRED_TARGET_STATES:
            if ts not in states:
                errors.append(f"[CHAINSPEC_STATE] {rc} missing TargetState {ts.name}")

    rule_counts = Counter()
    for rc_key, rules in RULES_BY_CLASS.items():
        rc = rc_key.upper()
        if rc not in VALID_CLASSES:
            errors.append(f"[INVALID_CLASS] Unknown risk_class {rc_key!r}")
            continue
        if not forms_by_rc[rc]:
            errors.append(f"[UNMAPPED_CLASS] {rc} has EFTSRules but no ChainSpec forms")
        seen_ids = set()
        for r in rules:
            rule_counts[rc] += 1
            if r.rule_id in seen_ids:
                errors.append(f"[DUP_RULE_ID] {rc}:{r.rule_id}")
            seen_ids.add(r.rule_id)
            if r.risk_class.upper() != rc:
                errors.append(f"[CLASS_MISMATCH] {r.rule_id}: {r.risk_class} != {rc}")
            if r.scope not in VALID_SCOPES:
                errors.append(f"[INVALID_SCOPE] {r.rule_id}: {r.scope!r}")
            if r.tier not in VALID_TIERS:
                errors.append(f"[INVALID_TIER] {r.rule_id}: {r.tier!r}")
            if not r.pos.legs and not r.pos.or_series:
                errors.append(f"[EMPTY_POS] {r.rule_id}")
            for leg in r.pos.legs:
                if not isinstance(leg, (EToken, EPhrase, ENear)):
                    errors.append(f"[INVALID_LEG] {r.rule_id}: {type(leg).__name__}")
                elif isinstance(leg, ENear) and leg.width > MAX_PRICED_WIDTH:
                    errors.append(
                        f"[WIDTH_GT_{MAX_PRICED_WIDTH}] {r.rule_id}: {leg.width}"
                    )

    print("=== ChainSpec-to-EFTS Parity Validator ===")
    for rc in VALID_CLASSES:
        print(
            f"  {rc}: chainspec_forms={len(forms_by_rc[rc])}, efts_rules={rule_counts[rc]}"
        )
    if errors:
        print(f"\nFAIL ({len(errors)} parity violations):")
        for e in errors[:30]:
            print(f"  {e}")
        sys.exit(1)
    print("PASS: ChainSpec-to-EFTS Parity verified (0 violations).")


if __name__ == "__main__":
    main()
