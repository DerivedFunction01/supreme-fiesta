"""Asymmetry report: per-class coverage from the entry registry.

A pooled total hides imbalance (1,748 candidates reads as coverage
while one class holds 40). This report is a registry query, not a
bespoke harness: it prints per-class totals and the anchor_family
breakdown per class, and flags the measured imbalance from the
data. Run: python3 -m detection.coverage_report
"""
from detection.registry import coverage


def main():
    cov = coverage()
    totals = {name: entry["total"] for name, entry in cov.items()}
    grand = sum(totals.values())
    print(f"{'class':<9} {'candidates':>10} {'share':>7}  anchor_families")
    for name in sorted(totals, key=lambda n: -totals[n]):
        fams = cov[name]["by_anchor_family"]
        fam_str = ", ".join(f"{k}:{v}" for k, v in sorted(fams.items()))
        share = totals[name] / grand if grand else 0
        print(f"{name:<9} {totals[name]:>10} {share:>6.1%}  {fam_str}")
    print(f"{'TOTAL':<9} {grand:>10}")
    biggest = max(totals, key=totals.get)
    smallest = min(totals, key=lambda n: totals[n] if n != "general" else grand)
    ratio = totals[biggest] / totals[smallest] if totals[smallest] else float("inf")
    print(
        f"IMBALANCE: largest class {biggest}={totals[biggest]} vs smallest "
        f"non-general class {smallest}={totals[smallest]} (ratio {ratio:.1f}x); "
        f"per-class rounds can be scoped to one class module via the entry registry."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
