"""Extract acct-cik's commodity vocabulary into a plain name register.

Source of record: acct-cik's cp_regex.py — COMMODITY_MAP (288 entries
across 10 categories, verified by importing the module) plus the two
dynamic builders build_energy_dynamic_pattern / build_metals_dynamic_
pattern, whose bases lists carry the traded energy and metals names
the map itself holds only as single pattern entries.

Each map entry is a regex fragment (plural markers, alternations).
This extractor expands simple alternations/optionals into surface
forms and records one canonical name per entry, so the register can
feed (a) lane 14's commodity-vocabulary generator as a nomination
source and (b) the EFTS attestation leg (names NEAR derivative /
hedging anchors).

Usage: build_acct_cik_names.py <cp_regex.py> <out.json>
"""
import ast
import itertools
import json
import re
import sys

HAND17 = ["crude oil", "natural gas", "heating oil", "gasoline", "gold",
          "silver", "copper", "aluminum", "corn", "wheat", "soybeans",
          "cattle", "coffee", "electricity", "coal", "propane", "cotton"]
ALIASES = {"crude": "crude oil", "gas": "natural gas", "soybean": "soybeans",
           "soy": "soybeans", "aluminium": "aluminum", "oil": "crude oil"}


def expand(pattern):
    """Expand a small regex fragment into candidate surface strings."""
    p = pattern
    p = re.sub(r"\(\?<!.*?\)", "", p)          # lookbehind: drop
    p = p.replace("[nñ]", "ñ").replace("[- ]", "-")
    # iteratively expand the first alternation / optional group
    for _ in range(6):
        m = re.search(r"\(\?:([^()]*\|[^()]*)\)(\?)?", p)
        if m:
            alts = m.group(1).split("|")
            outs = []
            for a in alts:
                outs += expand(p[:m.start()] + a + p[m.end():])
            if m.group(2):  # optional group: also the without-form
                outs += expand(p[:m.start()] + p[m.end():])
            return outs[:16]
        m = re.search(r"\(\?:([^()|]*)\)\?", p)
        if m:
            return (expand(p[:m.start()] + m.group(1) + p[m.end():])
                    + expand(p[:m.start()] + p[m.end():]))[:16]
        m = re.search(r"\(([^()|]+)\|([^()|]+)\)", p)
        if m:
            return (expand(p[:m.start()] + m.group(1) + p[m.end():])
                    + expand(p[:m.start()] + m.group(2) + p[m.end():]))[:16]
        break
    return [p]


def clean(s):
    s = s.replace("(?:", "").replace(")", "").replace("(", "")
    s = s.replace("?", "").replace("[", "").replace("]", "")
    s = s.replace("\\", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def expand_min(pattern):
    """The pattern author's base form: first alternation branch,
    optional groups excluded, optional plural markers dropped."""
    p = pattern
    p = re.sub(r"\(\?<!.*?\)", "", p)
    p = p.replace("[nñ]", "ñ").replace("[- ]", "-")
    for _ in range(8):
        m = re.search(r"\(\?:([^()]*\|[^()]*)\)\??", p)
        if m:
            p = p[:m.start()] + m.group(1).split("|")[0] + p[m.end():]
            continue
        m = re.search(r"\(\?:([^()|]*)\)\?", p)
        if m:
            p = p[:m.start()] + p[m.end():]
            continue
        m = re.search(r"\(([^()|]+)\|([^()|]+)\)", p)
        if m:
            p = p[:m.start()] + m.group(1) + p[m.end():]
            continue
        break
    p = re.sub(r"s\?$", "", p)
    return clean(p)


def is_plural(a, b):
    return b in (a + "s", a + "es") or a in (b + "s", b + "es")


def main():
    src_path, out_path = sys.argv[1], sys.argv[2]
    tree = ast.parse(open(src_path).read())
    cmap, builders = {}, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "COMMODITY_MAP":
            for k, v in zip(node.value.keys, node.value.values):
                entries = []
                for elt in v.elts:
                    if isinstance(elt, ast.Constant):
                        entries.append(("lit", elt.value))
                    elif isinstance(elt, ast.Call):
                        entries.append(("builder", elt.func.id))
                cmap[k.value] = entries
        if isinstance(node, ast.FunctionDef) and node.name.startswith("build_"):
            for st in ast.walk(node):
                if isinstance(st, ast.Assign) and getattr(st.targets[0], "id", "") == "bases":
                    builders[node.name] = [e.value for e in st.value.elts
                                           if isinstance(e, ast.Constant)]
    names, seen = [], {}
    def add(name, category, source, forms):
        key = name.lower()
        if key in seen:
            seen[key]["surface_forms"] = sorted(set(seen[key]["surface_forms"]) | set(forms))
            return
        rec = {"name": name, "category": category, "source": source,
               "surface_forms": sorted(set(forms)),
               "in_hand17": name.lower() in HAND17 or ALIASES.get(name.lower()) in HAND17}
        seen[key] = rec
        names.append(rec)
    raw_total = 0
    def add_entry(raw, cat, source):
        forms = [clean(f) for f in expand(raw)]
        forms = [f for f in forms if f and len(f) > 1]
        if not forms:
            return
        canon = expand_min(raw)
        if not canon:
            return
        if canon.endswith("i") and any(f == canon[:-1] + "es" for f in forms):
            canon = canon[:-1] + "y"  # anchovi -> anchovy
        add(canon, cat, source, forms)
        for f in forms:  # distinct non-plural variants are names too
            if f != canon and not is_plural(canon, f):
                add(f, cat, source, forms)
    for cat, entries in cmap.items():
        for kind, val in entries:
            raw_total += 1
            if kind == "builder":
                continue
            add_entry(val, cat, "COMMODITY_MAP")
    for fn, bases in builders.items():
        cat = "energy" if "energy" in fn else "metals"
        for b in bases:
            add_entry(b, cat, fn)
    for comp, cat in [("crude oil", "energy"), ("natural gas", "energy"),
                      ("heating oil", "energy"), ("liquefied natural gas", "energy"),
                      ("liquefied petroleum gas", "energy"), ("stainless steel", "metals")]:
        add(comp, cat, "builder composite", [comp])
    out = {"source": "acct-cik cp_regex.py COMMODITY_MAP + dynamic builders",
           "map_entries_total": raw_total,
           "categories": {k: len(v) for k, v in cmap.items()},
           "builder_bases": {k: len(v) for k, v in builders.items()},
           "n_canonical_names": len(names),
           "hand17": HAND17,
           "names": sorted(names, key=lambda r: (r["category"], r["name"]))}
    json.dump(out, open(out_path, "w"), indent=1)
    print(f"map entries {raw_total}; builders {out['builder_bases']}; "
          f"canonical names {len(names)}; hand17 covered "
          f"{sum(1 for n in names if n['in_hand17'])}")


if __name__ == "__main__":
    main()
