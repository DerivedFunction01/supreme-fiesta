"""Find all NearLeg > 8, ENear > 8, and bare quantity-noun conjunctions across the codebase."""

from derivative_user.engine.families.eftsleaf import NearLeg
from production.efts_pure_rules import RULES_BY_CLASS
from production.efts_pure_scorer import ENear
from tools.scanners.audits.audit_plan_checklist import _get_forms_by_rc


def main() -> None:
    forms_by_rc = _get_forms_by_rc()

    print("=== 1. ChainSpec NearLeg width > 8 ===")
    cnt1 = 0
    for rc, forms in forms_by_rc.items():
        for f in forms:
            for leg in f.leaf.legs:
                if isinstance(leg, NearLeg) and leg.width > 8:
                    cnt1 += 1
                    print(
                        f"  {rc} {f.form_id}: NearLeg({leg.left!r}, {leg.right!r}, {leg.width})"
                    )
    print(f"Total ChainSpec NearLeg > 8: {cnt1}")

    print("\n=== 2. efts_pure_rules ENear width > 8 ===")
    cnt2 = 0
    for rc, rules in RULES_BY_CLASS.items():
        for r in rules:
            for q in (r.pos,) + r.neg:
                for leg in q.legs:
                    if isinstance(leg, ENear) and leg.width > 8:
                        cnt2 += 1
                        print(
                            f"  {rc} {r.rule_id}: ENear({leg.left!r}, {leg.right!r}, {leg.width})"
                        )
    print(f"Total efts_pure_rules ENear > 8: {cnt2}")


if __name__ == "__main__":
    main()
