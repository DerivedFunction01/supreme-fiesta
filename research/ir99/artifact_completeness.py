#!/usr/bin/env python3
"""Structural completeness checks for programme artifacts (census B2).

A deterministic rule exists as a mechanical check or it is a gap:
this script is the check for the record-form rules — the
exhaustion proof (CHECKLIST 11.R8, plan rule 11), price records
(11.T2 execution face, 11.T4 unique contribution, 11.T7 slice
faces, 11.R2 untouched line, the three-legged test), and
rejection records (11.M7 branch log). It reads structure only;
whether the contents are right is the pricing's business.

Usage: artifact_completeness.py <exhaustion|price|rejection> <file.json>
Exit 0 = structurally complete; 2 = findings (printed).
For exhaustion artifacts the verdict separates COMPLETE (the
record carries every required face) from EARNED (the claim
stands): a non-empty unpriced_remaining means not earned, by
construction.
"""
import json
import sys

ERA_SLICES = ("pre133", "fas133", "modern")


def check_exhaustion(a):
    findings = []
    if not a.get("surface_id"):
        findings.append("missing surface_id")
    if not a.get("checklist_entries_tested"):
        findings.append("missing/empty checklist_entries_tested")
    grid = a.get("combinations_grid")
    if not grid:
        findings.append("missing/empty combinations_grid")
    elif any("result" not in cell for cell in grid):
        findings.append("combinations_grid cells without a result")
    if "unpriced_remaining" not in a:
        findings.append("missing unpriced_remaining (must be explicit)")
        remaining = None
    else:
        remaining = a["unpriced_remaining"]
    earned = remaining == []
    return findings, earned


def check_price(a):
    findings = []
    if not a.get("execution_face"):
        findings.append("missing execution_face (11.T2)")
    if not any(k in a for k in ("unique_tp", "utp")) or not any(
        k in a for k in ("unique_fp", "ufp")
    ):
        findings.append("missing unique contribution uTP/uFP (11.T4)")
    slices = a.get("slices") or {}
    for s in ERA_SLICES:
        if s not in slices:
            findings.append(f"missing era slice face: {s} (11.T7)")
    fp_split = a.get("fp_lifecycle_split") or {}
    for k in ("inactive", "exited_ye"):
        if k not in fp_split:
            findings.append(f"missing lifecycle FP split: {k} (11.T7)")
    if "untouched" not in a:
        findings.append("missing untouched-partition line (11.R2)")
    legs = a.get("legs") or {}
    for leg in ("counts", "hit_sets", "scored_readings"):
        if leg not in legs:
            findings.append(f"missing three-legged-test leg: {leg}")
    return findings, None


def check_rejection(a):
    findings = []
    branches = a.get("branches_priced")
    if not branches:
        findings.append("missing/empty branches_priced log (11.M7)")
    elif any("price" not in b for b in branches):
        findings.append("branches_priced entries without a price (11.M7)")
    return findings, None


CHECKS = {"exhaustion": check_exhaustion, "price": check_price,
          "rejection": check_rejection}


def main():
    kind, path = sys.argv[1], sys.argv[2]
    artifact = json.load(open(path))
    findings, earned = CHECKS[kind](artifact)
    print(f"{kind} {path}: findings={len(findings)}")
    for f in findings:
        print(" -", f)
    if kind == "exhaustion" and earned is not None:
        print("claim earned (unpriced_remaining empty):", earned)
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
