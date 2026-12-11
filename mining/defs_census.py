#!/usr/bin/env python3
"""Defs census (Gemini package commission, item 4):
acct-cik's defs/ modules the Gemini checklist does not
cover, censused against the counted battery — naming
what each carries that the battery lacks, per class.

Method: each module's literal phrase inventory is
extracted from its string constants (AST walk): quoted
literals and regex alternations are split into
alternatives and reduced to plain token forms (1-6
tokens, letters/spaces/hyphens). The battery's inventory
is the counted leaves' quoted phrases and NEAR operands
in the same token form. A module form is MISSING when
its token tuple is not a battery form and not a
contiguous subsequence of one. Missing forms are
class-tagged by the classes whose battery phrases share
the form's instrument token (the class anchor sets);
untagged forms are general vocabulary.

The extraction is literal-only by design: forms built
by concatenation or computation in the modules are
outside the census, named as its bound. Everything
enters loose; the census names inventory, it does not
price usage.
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import re
from collections import defaultdict

CENSUS_MODULES = [
    "contract.py", "derivative_lib.py", "derivatives_core.py",
    "gen_regex.py", "misc_regex.py", "refer.py",
    "regex_lib.py", "regul.py", "table_definitions.py",
    "trading_regex.py",
    "old/derivative_regex.py", "old/derivatives_core_old.py",
]
CHECKLIST_MODULES = [
    "verb_core.py", "hypo.py", "acct_std.py",
    "prefiltered_lib.py", "ir_regex.py", "fx_regex.py",
    "verb_regex.py", "exclusion_regex.py",
]

TOKEN_RE = re.compile(r"[a-z][a-z\-]*[a-z]|[a-z]")
META = set("\\.^$*+?()[]{}|")


def reduce_form(s):
    """Reduce a literal or regex alternative to a plain
    token tuple, or None when it is not a plain phrase."""
    s = s.strip().lower()
    if not s or len(s) > 120:
        return None
    if any(c in META for c in s):
        # strip simple escapes and optional markers
        s = s.replace("\\s", " ").replace("\\b", " ")
        s = s.replace("\\", "")
        if any(c in META for c in s):
            return None
    s = re.sub(r"[^a-z\s\-]", " ", s)
    toks = tuple(t for t in re.split(r"\s+", s) if t)
    if not (1 <= len(toks) <= 6):
        return None
    if any(not TOKEN_RE.fullmatch(t) for t in toks):
        return None
    return toks


def module_forms(path):
    src = open(path, errors="replace").read()
    forms = set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return forms, "syntax-error"
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and \
                isinstance(node.value, str):
            for alt in node.value.split("|"):
                f = reduce_form(alt)
                if f:
                    forms.add(f)
    return forms, "ok"


def load_battery(path):
    spec = importlib.util.spec_from_file_location("bl", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def battery_forms(bl):
    forms = set()
    per_class = defaultdict(set)
    for _lid, cls, _kind, query, _src, _role in bl.L:
        for ph in re.findall(r'"([^"]+)"', query):
            f = reduce_form(ph)
            if f:
                forms.add(f)
                per_class[cls].add(f)
        for tok in re.findall(r"\b[a-z][a-z\-]+\b", query):
            forms.add((tok,))
            per_class[cls].add((tok,))
    return forms, per_class


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--defs-dir", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    bl = load_battery(args.leaves_py)
    bforms, per_class = battery_forms(bl)

    def covered(form):
        if form in bforms:
            return True
        n = len(form)
        return any(form == bf[i:i + n]
                   for bf in bforms if len(bf) >= n
                   for i in range(len(bf) - n + 1))

    import sliding_templates
    anchors = {}
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        toks = set()
        for form in sliding_templates.instrument_forms(bl, cls):
            toks.update(form)
        anchors[cls] = toks

    out = {"instrument": "defs census vs the counted battery",
           "battery_forms": len(bforms),
           "modules": []}
    for group, names in (("census", CENSUS_MODULES),
                         ("checklist", CHECKLIST_MODULES)):
        for name in names:
            path = f"{args.defs_dir}/{name}"
            try:
                forms, status = module_forms(path)
            except FileNotFoundError:
                out["modules"].append({
                    "module": name, "group": group,
                    "status": "absent"})
                continue
            missing = sorted(f for f in forms if not covered(f))
            tagged = defaultdict(list)
            for f in missing:
                hit = [cls for cls, toks in anchors.items()
                       if set(f) & toks]
                tagged["/".join(hit) if hit else "gen"].append(
                    " ".join(f))
            out["modules"].append({
                "module": name, "group": group,
                "status": status,
                "forms_extracted": len(forms),
                "forms_in_battery": len(forms) - len(missing),
                "forms_missing": len(missing),
                "missing_by_class_tag": {
                    k: v for k, v in sorted(tagged.items())},
            })
    json.dump(out, open(args.out_json, "w"), indent=1)
    for m in out["modules"]:
        print(m["module"], m.get("status"),
              "extracted", m.get("forms_extracted"),
              "missing", m.get("forms_missing"))


if __name__ == "__main__":
    main()
