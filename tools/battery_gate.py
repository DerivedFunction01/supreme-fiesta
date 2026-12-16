#!/usr/bin/env python3
"""Battery gate leg: the derived-form battery's mechanical checks.

Runs the expression-form convictions over every battery record:
WIDTH against the landed 10.11 ceiling (8 for new forms; a
wider hop stands only under a named exception in the register
given by --exceptions), NEGS_TOT against the per-rule budget,
FRAGMENT (a trivial positive fragment with no OR series),
BARE_FY (a positive leaf pinning a bare fiscal year), FORM (a
firing record with no expression), and PROVENANCE (a record
with no fixture specimens). Records declaring themselves not a
firing form are skipped.

Usage: battery_gate.py [--exceptions REGISTER.json] BATTERY.json...
Exit 0 clean, 2 convictions. The battery's home is named by the
caller; this leg carries no workspace path.
"""
import ast
import json
import re
import sys

NEAR = re.compile(r"NEAR\((\d+)\)")
LEAF = re.compile(r"\b(?:tok|inst|verb|state|amt|evt|ctx|tbl|chain|class|date|fv|op|subj|zero)\.[\w.]+")
BARE_YEAR = re.compile(r"^\s*\(\?i\)\\b\(?\{?fy\}?\)?\s*$|^\s*\(\?i\)\\bfiscal\b\s*$")
CEILING = 8
NEGS_BUDGET = 12


def load_records(path):
    data = json.load(open(path))
    if isinstance(data, list):
        return data
    return data.get("records") or data.get("forms") or []


def check(records, exceptions):
    findings = []
    for r in records:
        fid = r.get("form_id", "?")
        if "NOT A FIRING FORM" in str(r.get("flags", "")):
            continue
        expr = r.get("expression") or ""
        if not expr:
            findings.append(f"{fid}: FORM no expression on the record")
            continue
        for n in NEAR.findall(expr):
            allowed = max(CEILING, exceptions.get(fid, 0))
            if int(n) > allowed:
                findings.append(f"{fid}: WIDTH NEAR({n}) > allowed {allowed}")
        negs = expr.count("NOT")
        if negs > NEGS_BUDGET:
            findings.append(f"{fid}: NEGS_TOT {negs} > budget {NEGS_BUDGET}")
        positive = expr.split("NOT")[0]
        leaves = set(LEAF.findall(positive))
        if len(leaves) < 3 and "OR" not in positive:
            findings.append(f"{fid}: FRAGMENT {len(leaves)} positive leaves, no OR series")
        lp = r.get("leaf_patterns")
        if isinstance(lp, str):
            try:
                lp = ast.literal_eval(lp)
            except (ValueError, SyntaxError):
                lp = {}
        for name, pat in (lp or {}).items():
            if isinstance(pat, str) and BARE_YEAR.match(pat):
                findings.append(f"{fid}: BARE_FY positive leaf {name}")
        if not r.get("specimens"):
            findings.append(f"{fid}: PROVENANCE no fixture specimens")
    return findings


def main():
    exceptions, paths = {}, []
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--exceptions":
            exc = json.load(open(args[i + 1]))
            exceptions = exc.get("exceptions", exc)
            i += 2
        else:
            paths.append(args[i])
            i += 1
    if not paths:
        print("battery gate: no battery named; the leg does not pass vacuously")
        return 2
    records = [r for p in paths for r in load_records(p)]
    findings = check(records, exceptions)
    print(f"battery gate: {len(records)} records, {len(findings)} convictions")
    for f in findings:
        print(" -", f)
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
