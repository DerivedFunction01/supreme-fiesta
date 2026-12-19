#!/usr/bin/env python3
"""Mechanized gate checks over this side's surfaces (census B1/B7/B8;
the local equivalent of the fork's Gates 10/12 enforcement, built
genericized per plan rule 12: every input arrives by argv, no
workspace path or setup is hardcoded).

Battery checks (over fireable-record JSON files; a record is a
dict with form_id, expression, leaf_patterns, specimens):
- WIDTH     every NEAR(n) hop within the width ceiling (default
            8; CHECKLIST 10.11 / 10.26 bound)
- NEGS_TOT  per-record negation-leg count against the budget
            (default 12; Gate 10's caps as the reference pricing
            for 11.M8)
- FRAGMENT  TRIVIAL_FRAGMENT: fewer than 3 distinct positive
            leaves and no OR in the expression
- BARE_FY   SENT_POS_BARE_FY: a positive leaf whose pattern is
            a bare fiscal-year token
- PROVENANCE  fixture-sentence provenance present (10.9):
            specimens non-empty

Partition check (B7; 11.T1 mechanized): a run manifest
{selection_doc_ids, seed, mining_parity} — every selection id
must hash (md5(seed + doc_id) % 2) to the mining parity;
contact with the untouched partition convicts the run's price.

Ledger typing (B8; 11.M3 mechanized, E4 definitions): a JSONL
of {segment, new_recall_rules, utp_gained} typed EXPAND
(new_recall_rules > 0 and utp_gained > 0), NARROW
(new_recall_rules == 0 and utp_gained <= 0), HYBRID otherwise;
trailing NARROW counted, a warning at 2 (11.M3's trigger) and
a violation at 3 consecutive (the fork Gate 12 form).

Usage:
  gate_checks.py battery <records.json> [more...] [--ceiling 8] [--negs-budget 12]
  gate_checks.py partition <manifest.json>
  gate_checks.py ledger <ledger.jsonl>
  gate_checks.py sync <repo> <upstream-ref>
Exit 0 = no convictions; 2 = convictions (printed); 3 = the sync
gate's offline state (the upstream ref is not resolvable locally:
the gate does not pass, and does not degrade to a warning).
"""
import ast
import hashlib
import json
import re
import subprocess
import sys

NEAR = re.compile(r"NEAR\((\d+)\)")
LEAF = re.compile(r"\b(?:tok|inst|verb|state|amt|evt|ctx|tbl|chain|class|date|fv|op|subj|zero)\.[\w.]+")
BARE_YEAR = re.compile(r"^\s*\(\?i\)\\b\(?\{?fy\}?\)?\s*$|^\s*\(\?i\)\\bfiscal\\b\s*$")


def load_records(path):
    data = json.load(open(path))
    if isinstance(data, list):
        return data
    return data.get("records") or data.get("forms") or []


def battery_check(records, ceiling=8, negs_budget=12, exceptions=None):
    """WIDTH is a gate on the landed 10.11 form (Form B, ruled
    2026-12-15): a hop above the ceiling convicts unless the
    record carries a named exception at or above that width in
    the exceptions register ({form_id: max_width}); an exception
    whose width is exceeded convicts at the excess."""
    exceptions = exceptions or {}
    findings = []
    for r in records:
        fid = r.get("form_id", "?")
        if "NOT A FIRING FORM" in str(r.get("flags", "")):
            continue  # declared non-firing by construction (e.g. burden specs)
        expr = r.get("expression") or ""
        if not expr:
            findings.append(f"{fid}: FORM no expression on the record")
            continue
        for n in NEAR.findall(expr):
            allowed = max(ceiling, exceptions.get(fid, 0))
            if int(n) > allowed:
                findings.append(
                    f"{fid}: WIDTH NEAR({n}) > allowed {allowed} "
                    f"(ceiling {ceiling}, exception "
                    f"{exceptions.get(fid, 'none')})")
        negs = expr.count("NOT")
        if negs > negs_budget:
            findings.append(f"{fid}: NEGS_TOT {negs} > budget {negs_budget}")
        positive = expr.split("NOT")[0]
        leaves = set(LEAF.findall(positive))
        if len(leaves) < 3 and "OR" not in positive:
            findings.append(
                f"{fid}: FRAGMENT {len(leaves)} positive leaves, no OR series")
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


def partition_check(manifest):
    seed = manifest["seed"]
    parity = int(manifest["mining_parity"])
    bad = [d for d in manifest["selection_doc_ids"]
           if int(hashlib.md5((seed + d).encode()).hexdigest(), 16) % 2 != parity]
    return [f"partition contact: {d} hashes to the untouched partition"
            for d in bad]


def ledger_type(rows):
    out, trailing = [], 0
    for row in rows:
        if row.get("new_recall_rules", 0) > 0 and row.get("utp_gained", 0) > 0:
            kind = "EXPAND"
        elif row.get("new_recall_rules", 0) == 0 and row.get("utp_gained", 0) <= 0:
            kind = "NARROW"
        else:
            kind = "HYBRID"
        trailing = trailing + 1 if kind == "NARROW" else 0
        out.append({**row, "type": kind, "trailing_narrow": trailing})
    return out


def sync_check(repo, upstream_ref):
    """Upstream-sync gate (the local Gate 13 equivalent): HEAD must
    descend from the upstream ref. Offline is a binding state, not
    a warning: an unresolvable ref returns ('offline', ...) and
    the gate does not pass."""
    def git(*args):
        return subprocess.run(["git", "-C", repo, *args],
                              capture_output=True, text=True)
    probe = git("rev-parse", "--verify", "--quiet", upstream_ref)
    if probe.returncode != 0:
        return ("offline", f"upstream ref {upstream_ref} not resolvable "
                           f"in {repo}: sync unverified, gate does not pass")
    upstream = probe.stdout.strip()
    head = git("rev-parse", "HEAD").stdout.strip()
    anc = git("merge-base", "--is-ancestor", upstream_ref, "HEAD")
    ahead = git("rev-list", "--count", f"{upstream_ref}..HEAD").stdout.strip()
    behind = git("rev-list", "--count", f"HEAD..{upstream_ref}").stdout.strip()
    if anc.returncode == 0:
        return ("pass", f"SYNCED: {upstream_ref} ({upstream[:9]}) is an "
                        f"ancestor of HEAD ({head[:9]}); ahead {ahead}, "
                        f"behind {behind}")
    base = git("merge-base", upstream_ref, "HEAD").stdout.strip()
    return ("conviction", f"NOT DESCENDED: HEAD ({head[:9]}) does not "
                          f"descend from {upstream_ref} ({upstream[:9]}); "
                          f"merge-base {base[:9] or 'none'}; ahead {ahead}, "
                          f"behind {behind}")


def main():
    mode = sys.argv[1]
    if mode == "battery":
        ceiling, budget, paths, exceptions = 8, 12, [], {}
        args = sys.argv[2:]
        i = 0
        while i < len(args):
            if args[i] == "--ceiling":
                ceiling = int(args[i + 1]); i += 2
            elif args[i] == "--negs-budget":
                budget = int(args[i + 1]); i += 2
            elif args[i] == "--exceptions":
                exc = json.load(open(args[i + 1]))
                exceptions = exc.get("exceptions", exc); i += 2
            else:
                paths.append(args[i]); i += 1
        records = [r for p in paths for r in load_records(p)]
        findings = battery_check(records, ceiling, budget, exceptions)
        print(f"battery: {len(records)} records, {len(findings)} convictions")
        for f in findings:
            print(" -", f)
        return 2 if findings else 0
    if mode == "partition":
        findings = partition_check(json.load(open(sys.argv[2])))
        print(f"partition: {len(findings)} convictions")
        for f in findings:
            print(" -", f)
        return 2 if findings else 0
    if mode == "ledger":
        rows = [json.loads(l) for l in open(sys.argv[2]) if l.strip()]
        typed = ledger_type(rows)
        for t in typed:
            print(f"{t.get('segment','?')}: {t['type']} "
                  f"(trailing_narrow={t['trailing_narrow']})")
            if t["trailing_narrow"] == 2:
                print("  WARNING: 11.M3 trigger — the next move must expand")
            if t["trailing_narrow"] >= 3:
                print("  VIOLATION: third consecutive NARROW")
        return 2 if any(t["trailing_narrow"] >= 3 for t in typed) else 0
    if mode == "sync":
        state, message = sync_check(sys.argv[2], sys.argv[3])
        print(f"sync: {state}: {message}")
        return {"pass": 0, "conviction": 2, "offline": 3}[state]
    raise SystemExit("usage: gate_checks.py <battery|partition|ledger|sync> ...")


if __name__ == "__main__":
    sys.exit(main())
