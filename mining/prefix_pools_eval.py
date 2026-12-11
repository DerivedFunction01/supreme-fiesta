#!/usr/bin/env python3
"""prefix_pools_eval.py — evaluated prefix-pool capture.

The pass-1 suffix account resolved the class modules' PREFIX
pools by AST (mining/suffix_account.py module_prefix_pools).
Eight pools stayed unresolved there: they are assembled
inside the modules' builder functions from builder calls
(build_fx_dynamic_pattern, build_currency_descriptor_pattern,
commodity_alternation, pay-receive pattern strings) that a
static resolver does not evaluate.

This dumper resolves the pools the generator's own way: by
evaluation. It imports the defs package, patches
DerivativeGenerator.generate to record every config's PREFIX
list as Python itself resolved it, imports each class module
and calls its build_<cls>_regex() entry point, and writes the
captured pools per class. Attribution is by call stack: a
capture belongs to the class whose module is the innermost
class-module frame on the stack when generate() runs;
captures with no class frame land under their defs module's
own name and are reported, never silently pooled.

Run on a venue (venue execution is absolute). Inputs are the
flat defs/*.py file set; the package layout the modules
import through (defs.<module>) is rebuilt in a scratch dir.

Output JSON:
  pools:       {cls: [prefix surface strings, sorted]}
  captures:    {tag: number of generate() calls recorded}
  other_tags:  {defs module: [surfaces]} for non-class tags
  failures:    {cls: error string} for import/build failures
  nonstring:   count of non-string PREFIX items skipped
"""

import argparse
import importlib
import json
import os
import shutil
import sys
import tempfile
import traceback

CLASSES = ("ir", "fx", "cp", "cr", "eq")
CLASS_FILES = {f"{c}_regex.py": c for c in CLASSES}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--defs-dir", required=True,
                    help="directory holding the flat defs/*.py set")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    # Rebuild the package layout: <scratch>/defs/*.py
    scratch = tempfile.mkdtemp(prefix="defs-pkg-")
    pkg = os.path.join(scratch, "defs")
    os.makedirs(pkg)
    for name in sorted(os.listdir(args.defs_dir)):
        if name.endswith(".py"):
            shutil.copy(os.path.join(args.defs_dir, name),
                        os.path.join(pkg, name))
    open(os.path.join(pkg, "__init__.py"), "w").close()
    sys.path.insert(0, scratch)

    pools = {c: set() for c in CLASSES}
    other = {}
    captures = {}
    failures = {}
    state = {"nonstring": 0}

    core = importlib.import_module("defs.derivatives_core")
    orig_generate = core.DerivativeGenerator.generate

    def tag_for_stack():
        stack = traceback.extract_stack()
        fallback = None
        for frame in reversed(stack):
            base = os.path.basename(frame.filename)
            if base in CLASS_FILES:
                return CLASS_FILES[base]
            if fallback is None and base.endswith(".py") \
                    and base != os.path.basename(__file__) \
                    and base != "derivatives_core.py":
                fallback = base[:-3]
        return fallback or "unknown"

    def recording_generate(self):
        tag = tag_for_stack()
        captures[tag] = captures.get(tag, 0) + 1
        for item in (self.config.PREFIX or []):
            if isinstance(item, str):
                if tag in pools:
                    pools[tag].add(item)
                else:
                    other.setdefault(tag, set()).add(item)
            else:
                state["nonstring"] += 1
        return orig_generate(self)

    core.DerivativeGenerator.generate = recording_generate

    for cls in CLASSES:
        try:
            mod = importlib.import_module(f"defs.{cls}_regex")
        except Exception as exc:  # named gap, never a silent skip
            failures[cls] = f"import: {exc!r}"
            continue
        builder = getattr(mod, f"build_{cls}_regex", None)
        if builder is None:
            failures[cls] = "no build entry point"
            continue
        try:
            builder()
        except Exception as exc:
            failures[cls] = f"build: {exc!r}"

    out = {
        "pools": {c: sorted(pools[c]) for c in CLASSES},
        "captures": captures,
        "other_tags": {k: sorted(v) for k, v in sorted(other.items())},
        "failures": failures,
        "nonstring": state["nonstring"],
    }
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print("prefix pools (evaluated):", json.dumps(
        {c: len(pools[c]) for c in CLASSES}), flush=True)
    print("captures:", json.dumps(captures), flush=True)
    if failures:
        print("FAILURES:", json.dumps(failures), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
