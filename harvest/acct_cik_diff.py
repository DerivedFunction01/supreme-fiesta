#!/usr/bin/env python3
"""Hourly mechanical comparison: lane 02's lists vs the acct-cik inventory.

Scripted, zero agent turns (SPEC S7 convergence look). Extracts acct-cik's
per-module term entries from the loose source's checkout, extracts the
programme's lists (leaf vocabulary by class; register self-reference
forms), and diffs both directions per tracked list. Writes a dated diff
artefact under harvest/acct-cik-diffs/ and appends any NEW gap to
harvest/acct-cik-growth-queue.csv (lane 13's growth queues) - a gap is an
item, not a report line. Run: python3 acct_cik_diff.py [acct-cik defs dir]
"""
import ast
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from families.battery import load_phrase_extract  # noqa: E402

DEFS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "workspace/acct-cik-scout2/main/database_filter/defs"

# Lane 02's relevant set (scoping pass, 2026-11-29) - module file names.
RELEVANT = ["ir_regex.py", "fx_regex.py", "cp_regex.py", "cr_regex.py",
            "eq_regex.py", "crypto_regex.py", "gen_regex.py",
            "derivatives_core.py", "derivative_lib.py", "regex_lib.py",
            "prefiltered_lib.py", "shared_context.py", "verb_core.py",
            "verb_regex.py", "exclusion_regex.py", "hypo.py", "regul.py",
            "trading_regex.py", "misc_regex.py", "acct_std.py",
            "contract.py", "table_definitions.py", "refer.py",
            "prefilter_tagging.py", "prefilter_evidence.py"]

# Modules living at the database_filter root rather than under defs/.
ROOT_MODULES = {"prefilter_tagging.py", "prefilter_evidence.py"}


def module_path(name):
    return (DEFS.parent / name) if name in ROOT_MODULES else (DEFS / name)

CURRENCIES = ["euro", "japanese yen", "pound sterling", "canadian dollar",
              "australian dollar", "swiss franc", "mexican peso",
              "chinese yuan", "renminbi", "brazilian real", "korean won",
              "indian rupee"]
COMMODITIES = ["crude oil", "natural gas", "heating oil", "gasoline",
               "gold", "silver", "copper", "aluminum", "corn", "wheat",
               "soybeans", "cattle", "coffee", "electricity", "coal",
               "propane"]
SELF_REF = ["we", "our", "us", "the company", "the registrant",
            "the partnership", "the bank", "the fund", "the trust",
            "the corporation"]
EQ_ACCT_SEEDS = ["conversion option", "bifurcated", "call spread",
                 "capped call", "accelerated share repurchase",
                 "margin loan", "market index", "put warrant",
                 "call warrant"]


def module_text(name):
    p = module_path(name)
    raw = p.read_text(errors="ignore") if p.exists() else ""
    # Normalise regex escapes so plain-term probes match pattern text.
    return raw.replace("\\s+", " ").replace("\\s", " ").replace("\\", "")


def module_lists(name):
    p = module_path(name)
    if not p.exists():
        return {}
    out = {}
    for node in ast.parse(p.read_text(errors="ignore")).body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
            t = node.targets[0]
            if isinstance(t, ast.Name):
                out[t.id] = len(node.value.elts)
    return out


def generator_pool_gaps(leaf_q):
    """Groups pools of derivatives_core.py vs the programme's drawn set."""
    import glob as _glob
    p = module_path("derivatives_core.py")
    if not p.exists():
        return []
    tree = ast.parse(p.read_text(errors="ignore"))
    enums = {}
    pools = {}
    POOL_NAMES = {"CORE_UNAMBIGUOUS_BASES", "AMBIGUOUS_BASES", "TRADING_BASES",
                  "UNAMBIGUOUS_SUFFIXES", "AMBIGUOUS_SUFFIXES", "MISC_SUFFIXES"}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        for stmt in node.body:
            if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                t = stmt.targets[0]
                if isinstance(t, ast.Name):
                    enums[t.id] = stmt.value.value
            if node.name == "Groups" and isinstance(stmt, ast.Assign) and isinstance(stmt.value, (ast.List, ast.Tuple)):
                t = stmt.targets[0]
                if isinstance(t, ast.Name) and t.id in POOL_NAMES:
                    vals = []
                    for elt in stmt.value.elts:
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                            vals.append(elt.value)
                        elif isinstance(elt, ast.Attribute):
                            vals.append(enums.get(elt.attr, elt.attr))
                    pools[t.id] = vals
    battery_text = ""
    for bp in _glob.glob(str(REPO / "battery" / "*.json")):
        battery_text += json.dumps(load_phrase_extract(bp).data).lower()
    drawn = leaf_q + " " + battery_text
    out = []
    for pool, vals in sorted(pools.items()):
        for v in sorted(set(vals)):
            raw = str(v).lower().replace("_", " ")
            terms = [raw]
            m = re.match(r"^([a-z0-9 ]*)\(\?:([^()]*)\)$", raw.strip())
            if m:  # simple alternation fragment: hedge/activit(y|ies) form
                terms = [m.group(1) + b for b in m.group(2).split("|")]
            elif re.search(r"[^a-z0-9 ]", raw):
                continue  # other regex fragments are not seed terms
            for term in terms:
                term = re.sub(r"\s+", " ", term).strip()
                if term and term not in drawn:
                    out.append(("generator-pools", "acct-cik generator only (seed population)", f"{pool}: {term}"))
    return out


def main():
    from datetime import datetime, timezone
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    inv = {m: module_lists(m) for m in RELEVANT}
    fx_text = module_text("fx_regex.py").lower()
    cp_text = module_text("cp_regex.py").lower()
    eq_text = module_text("eq_regex.py").lower()
    subj_text = module_text("shared_context.py").lower()

    sys.path.insert(0, str(HERE))
    from build_leaves import LEAVES
    leaf_q = " ".join(l["query"].lower() for l in LEAVES)

    gaps = []  # (list_name, direction, item)
    for c in CURRENCIES:
        in_acct = c.split()[-1] in fx_text or c in fx_text
        in_prog = c in leaf_q
        if in_acct and not in_prog:
            gaps.append(("currency-specific", "acct-cik only", c))
        if in_prog and not in_acct:
            gaps.append(("currency-specific", "programme only", c))
    for c in COMMODITIES:
        in_acct = c in cp_text or c.rstrip("s") in cp_text
        in_prog = c in leaf_q
        if in_acct and not in_prog:
            gaps.append(("commodity-specific", "acct-cik only", c))
        if in_prog and not in_acct:
            gaps.append(("commodity-specific", "programme only", c))
    subj_forms = {"we": '"we"', "our": "det_opt", "us": '"us"', 
                  "the company": "company", "the registrant": "registrant",
                  "the partnership": "partnership", "the bank": "bank",
                  "the fund": "fund", "the trust": "trust",
                  "the corporation": "corporation"}
    subj_block = subj_text[subj_text.find("subjects ="):subj_text.find("subj =")]
    for form, probe in subj_forms.items():
        in_acct = probe in subj_block
        if not in_acct:
            gaps.append(("self-reference", "acct-cik gap (register carries by specimen)", form))
    # Generator-pool watch (owner seeding rule, 2026-11-29): acct-cik's
    # DerivativeGenerator (defs/derivatives_core.py) is the seeding source
    # of record - its Groups pools x per-class configs produce the full
    # variant space. Pool terms the programme has not drawn (absent from
    # the leaf vocabulary and from the battery extracts, the generator's
    # materialised output programme-side) are the untested seed
    # population and enter the growth queue as items.
    gen_gaps = generator_pool_gaps(leaf_q)
    gaps.extend(gen_gaps)

    for s in EQ_ACCT_SEEDS:
        in_acct = s in eq_text
        in_prog = s in leaf_q
        if in_acct and not in_prog:
            gaps.append(("eq-seeds", "acct-cik only (growth queue)", s))

    outdir = HERE / "acct-cik-diffs"
    outdir.mkdir(exist_ok=True)
    artefact = {"stamp": stamp, "relevant_set": RELEVANT,
                "module_lists": inv, "gaps": gaps}
    (outdir / f"diff-{stamp[:10]}.json").write_text(json.dumps(artefact, indent=1))

    queue = HERE / "acct-cik-growth-queue.csv"
    seen = set()
    if queue.exists():
        seen = {(r[1], r[2], r[3]) for r in csv.reader(open(queue)) if r and r[0] != "stamp"}
    with open(queue, "a", newline="") as f:
        w = csv.writer(f)
        if not seen and queue.stat().st_size == 0:
            w.writerow(["stamp", "list", "direction", "item"])
        for lst, direction, item in gaps:
            if (lst, direction, item) not in seen:
                w.writerow([stamp, lst, direction, item])
    print(f"{stamp}: modules={len(inv)} gaps={len(gaps)}")
    for g in gaps:
        print("GAP", g)


if __name__ == "__main__":
    main()
