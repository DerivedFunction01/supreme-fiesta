#!/usr/bin/env python3
"""Extract the acct-cik derivative libraries into structured battery JSON.

Source (read-only): ~/workspace/acct-cik-scout2/main/database_filter/defs/
Output: battery/<class>.json, battery/core.json, battery/_counts.json

Method: import the defs modules and read their live objects (module-level
term lists, context-term builders, compiled instrument patterns). Nothing is
hand-copied. Instrument terms in acct-cik are not plain lists: each class's
build_<class>_regex() assembles DERIVATIVES configs (function-local) into
compiled patterns, so instruments are extracted as the compiled pattern
source plus its top-level alternation branches. Every entry is recorded
with backing="loose" per the programme rule (SPEC.md section 1): acct-cik's
own tier is preserved in acct_cik_tier and confers no backing here.
"""

import dataclasses
import json
import re
import sys
from pathlib import Path

DEFS_DIR = Path.home() / "workspace/acct-cik-scout2/main/database_filter"
sys.path.insert(0, str(DEFS_DIR))

OUT = Path(__file__).resolve().parent

BACKING = "loose"


def entry(term, tier, source):
    return {"term": term, "acct_cik_tier": tier, "backing": BACKING, "source": source}


def entries(terms, tier, source):
    seen, out = set(), []
    for t in terms:
        if isinstance(t, str) and t not in seen:
            seen.add(t)
            out.append(entry(t, tier, source))
    return out


def _scan_split(text):
    parts, depth, in_class, start, i = [], 0, False, 0, 0
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if in_class:
            if c == "]":
                in_class = False
        elif c == "[":
            in_class = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif c == "|" and depth == 0:
            parts.append(text[start:i])
            start = i + 1
        i += 1
    parts.append(text[start:])
    return parts, depth


def _matching_close(text, open_idx):
    depth, in_class, i = 0, False, open_idx
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if in_class:
            if c == "]":
                in_class = False
        elif c == "[":
            in_class = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def split_top_level(pattern: str):
    """Split a regex source on top-level '|' (depth 0, outside char classes).
    Unwraps one outer (?:...) group if it spans the whole pattern (modulo
    leading/trailing \\b or ^ anchors)."""
    body = pattern
    while body.startswith("\\b") or body.startswith("^"):
        body = body[2:]
    while body.endswith("\\b") or body.endswith("$"):
        body = body[:-2] if body.endswith("\\b") else body[:-1]
    if body.startswith("(?:"):
        close = _matching_close(body, 0)
        if close == len(body) - 1:
            inner = body[3:close]
            sub, d = _scan_split(inner)
            if d == 0:
                return sub
    parts, _ = _scan_split(body)
    return parts


def pattern_record(pat, tier, source):
    branches = split_top_level(pat.pattern)
    expanded = []
    for b in branches:
        expanded.extend(split_top_level(b))
    return {
        "acct_cik_tier": tier,
        "backing": BACKING,
        "source": source,
        "pattern_length_chars": len(pat.pattern),
        "top_level_branch_count": len(branches),
        "expanded_branch_count": len(expanded),
        "note": "acct-cik instruments are generated pattern families, not literal phrase lists: "
                "top_level_branches are the builder's alternation parts; expanded_branches unwrap "
                "one further level. Each branch is itself a regex fragment (prefix x base x suffix).",
        "top_level_branches": [
            {"term": b, "acct_cik_tier": tier, "backing": BACKING, "source": source}
            for b in branches
        ],
        "expanded_branches": [
            {"term": b, "acct_cik_tier": tier, "backing": BACKING, "source": source}
            for b in expanded
        ],
        "pattern_source": pat.pattern,
    }


def named_lists(mod, skip_names=()):
    """All module-level lists/tuples/sets of strings (or dataclass rows),
    except the context-triple exports recorded in their own section."""
    out = {}
    for name in sorted(dir(mod)):
        if name.startswith("_"):
            continue
        if name in skip_names:
            continue
        v = getattr(mod, name)
        if isinstance(v, (list, tuple, set)) and v:
            if all(isinstance(x, str) for x in v):
                out[name] = entries(list(v), "supporting_list", f"{mod.__name__}.{name}")
            elif all(dataclasses.is_dataclass(x) for x in v):
                rows = [dataclasses.asdict(x) for x in v]
                out[name] = [
                    {"term": r, "acct_cik_tier": "supporting_list",
                     "backing": BACKING, "source": f"{mod.__name__}.{name}"}
                    for r in rows
                ]
    return out


def risk_generator_record():
    from defs import shared_context as sc

    glue_units = len(sc.GENERIC_RISK_GLUE)
    # cross-product bound: verbs x (0..6 glue units, repetition allowed) x final risk term,
    # plus the second pattern form verbs x tiny-gap x risk term (x required glue per class).
    bound = len(sc.MITIGATION_VERBS) * sum(glue_units ** k for k in range(7)) * len(sc.RISK_TERMS)
    return {
        "builder": "defs.shared_context.build_risk_managment_phrase(required_glue, strict_verbs=False)",
        "structure": (
            "Two alternated forms. Form 1: MITIGATION_VERBS + gap + final filler + RISK alternation, "
            "where gap is 0..6 repetitions of (0..3 filler words + one GENERIC_RISK_GLUE unit) when no "
            "required glue is given, or pre-chain(0..3 glue units) + required-glue unit + post-chain(0..3) "
            "when the class passes required glue. Form 2: MITIGATION_VERBS + tiny gap (0..3 words) + "
            "RISK alternation + optional (tiny gap + required glue)."
        ),
        "inputs": {
            "MITIGATION_VERBS": entries(sc.MITIGATION_VERBS, "risk_generator_input", "defs.shared_context.MITIGATION_VERBS"),
            "MITIGATION_STRICT_VERBS": entries(sc.MITIGATION_STRICT_VERBS, "risk_generator_input", "defs.shared_context.MITIGATION_STRICT_VERBS"),
            "RISK_TERMS": entries(sc.RISK_TERMS, "risk_generator_input", "defs.shared_context.RISK_TERMS"),
            "GENERIC_RISK_GLUE": entries(sc.GENERIC_RISK_GLUE, "risk_generator_input", "defs.shared_context.GENERIC_RISK_GLUE"),
        },
        "enumeration": {
            "enumerated": False,
            "reason": "Cross-product explodes: verbs x glue-unit chains (repetition allowed) x final risk term.",
            "upper_bound_form1": bound,
            "note": "Per class, acct-cik materialises exactly ONE generated pattern string (the class's "
                    "risk_terms list has length 1); that string is recorded verbatim in the class file.",
        },
    }


CLASS_MODULES = {
    "ir": ("defs.ir_regex", "build_ir_regex"),
    "fx": ("defs.fx_regex", "build_fx_regex"),
    "cp": ("defs.cp_regex", "build_cp_regex"),
    "cr": ("defs.cr_regex", "build_cr_regex"),
    "eq": ("defs.eq_regex", "build_eq_regex"),
    "crypto": ("defs.crypto_regex", "build_crypto_regex"),
    "misc": ("defs.misc_regex", "build_misc_regex"),
    "trading": ("defs.trading_regex", "build_trading_regex"),
}


def class_file(cls, modname, builder_name):
    mod = __import__(modname, fromlist=["*"])
    prefix = cls.upper()
    data = {
        "class": cls,
        "source_module": f"database_filter/{modname.replace('.', '/')}.py",
        "backing_default": BACKING,
        "note": "Every entry backing='loose' per programme rule; acct_cik_tier is acct-cik's own filing only.",
    }
    # context triples (module-level exports)
    ctx = {}
    for tier, attr in (("strict", f"{prefix}_STRICT_TERMS"), ("soft", f"{prefix}_SOFT_TERMS"),
                       ("risk", f"{prefix}_RISK_TERMS")):
        v = getattr(mod, attr, None)
        if v is not None:
            ctx[tier] = entries(list(v), f"context_{tier}", f"{modname}.{attr}")
    data["context_terms"] = ctx
    # instrument patterns: builder returns (STRICT, SOFT, LOOSE)
    strict, soft, loose = getattr(mod, builder_name)()
    data["instrument_patterns"] = {
        "strict": pattern_record(strict, "strict", f"{modname}.{builder_name}()[0]"),
        "soft": pattern_record(soft, "soft", f"{modname}.{builder_name}()[1]"),
        "loose": pattern_record(loose, "loose", f"{modname}.{builder_name}()[2]"),
    }
    skip = {f"{prefix}_STRICT_TERMS", f"{prefix}_SOFT_TERMS", f"{prefix}_RISK_TERMS",
            f"{prefix}_CONTEXT_TERMS"}
    data["named_lists"] = named_lists(mod, skip_names=skip)
    return data


def fx_extras(mod):
    return {
        "dynamic_patterns": entries(
            mod.build_fx_dynamic_pattern(), "generated", "defs.fx_regex.build_fx_dynamic_pattern()"),
    }


def gen_file():
    from defs import gen_regex as g

    data = {
        "class": "gen",
        "source_module": "database_filter/defs/gen_regex.py",
        "backing_default": BACKING,
        "note": "General (class-independent) derivative battery. acct-cik files no strict/soft/loose "
                "instrument triple for gen; its generic patterns and term lists are recorded as found.",
        "enum_patterns": {
            "GEN_DERIVATIVE_PATTERNS": [
                {"term": m.value, "acct_cik_tier": "enum_member", "backing": BACKING,
                 "source": f"defs.gen_regex.GEN_DERIVATIVE_PATTERNS.{m.name}"}
                for m in g.GEN_DERIVATIVE_PATTERNS
            ]
        },
        "context_terms": {
            "soft_gen_terms": entries(g.SOFT_GEN_TERMS, "context_soft", "defs.gen_regex.SOFT_GEN_TERMS"),
            "hedging_context_terms": entries(g.HEDGING_CONTEXT_TERMS, "context", "defs.gen_regex.HEDGING_CONTEXT_TERMS"),
            "risk_management_terms": entries(g.RISK_MANAGEMENT_TERMS, "context_risk", "defs.gen_regex.RISK_MANAGEMENT_TERMS"),
            "hedging_terms": entries(g.hedging_terms, "context", "defs.gen_regex.hedging_terms"),
        },
        "instrument_patterns": {
            "generic": pattern_record(g.GENERIC_REGEX, "generic", "defs.gen_regex.GENERIC_REGEX (generic_derivative_regex())"),
            "table": pattern_record(g.TABLE_REGEX, "table", "defs.gen_regex.TABLE_REGEX (build_table_regex())"),
            "strict_context_pair": [
                pattern_record(p, "strict_context", f"defs.gen_regex.build_strict_gen_regex()[{i}]")
                for i, p in enumerate(g.build_strict_gen_regex())
            ],
        },
        "named_lists": named_lists(g, skip_names={"SOFT_GEN_TERMS", "HEDGING_CONTEXT_TERMS",
                                                  "RISK_MANAGEMENT_TERMS", "hedging_terms"}),
    }
    return data


def core_file():
    from defs import derivatives_core as dc

    def enum_rows(enum_cls, group_of):
        rows = []
        for m in enum_cls:
            rows.append({
                "name": m.name,
                "term": m.value,
                "groups": group_of.get(m.name, []),
                "acct_cik_tier": "core_enum",
                "backing": BACKING,
                "source": f"defs.derivatives_core.{enum_cls.__name__}.{m.name}",
            })
        return rows

    group_of = {}
    for gname in dir(dc.Groups):
        if gname.startswith("_"):
            continue
        gv = getattr(dc.Groups, gname)
        if isinstance(gv, list):
            for item in gv:
                if hasattr(item, "name"):
                    group_of.setdefault(item.name, []).append(gname)

    bases = enum_rows(dc.BASE, group_of)
    spec_bases = enum_rows(dc.SPEC_BASE, group_of)
    suffixes = enum_rows(dc.SUFFIX, group_of)

    base_vals = [b.value for b in dc.ALL_BASE_TYPES]
    spec_vals = [b.value for b in dc.SPEC_BASE.__members__.values()]
    suffix_vals = [s.value for s in dc.SUFFIX]
    combos = [
        {"term": f"{b}[- ]{s}", "base": b, "suffix": s,
         "acct_cik_tier": "generated_combo", "backing": BACKING,
         "source": "derivatives_core expansion: ALL_BASE_TYPES x SUFFIX"}
        for b in base_vals for s in suffix_vals
    ]
    spec_combos = [
        {"term": f"{b}[- ]{s}", "base": b, "suffix": s,
         "acct_cik_tier": "generated_combo", "backing": BACKING,
         "source": "derivatives_core expansion: SPEC_BASE x SUFFIX"}
        for b in spec_vals for s in suffix_vals
    ]
    return {
        "class": "core",
        "source_module": "database_filter/defs/derivatives_core.py",
        "backing_default": BACKING,
        "generation_rule": {
            "summary": (
                "DerivativeGenerator(config: DERIVATIVES).generate() assembles, per class config: "
                "Part 1 = (ambiguous bases + strict bases + additional bases) [- ] (suffix pool); "
                "Part 2 = MULTI_BASE patterns (double/triple-base enumerations from MultiBaseGenerator); "
                "Part 3 = standalone strict bases + standalone suffixes. The whole is optionally wrapped "
                "in PREFIX[- ].... With LOOSE=True it returns early as one flat alternation of "
                "PREFIX[- ](all bases + all suffixes + misc suffixes). DERIVATIVES defaults: _BASES = "
                "Groups.CORE_UNAMBIGUOUS_BASES (12), _AMB_BASES = Groups.AMBIGUOUS_BASES (7), SUFFIXES = "
                "UNAMBIGUOUS_SUFFIXES + AMBIGUOUS_SUFFIXES (4), MULTI_BASE = [DOUBLE_BASE, TRIPLE_BASE]. "
                "Class modules instantiate DERIVATIVES configs as function-local variables inside "
                "build_<class>_regex() with class-specific PREFIX / STANDALONE_BASES / STANDALONE_SUFFIXES / "
                "ADDITIONAL_BASES and generate one pattern per tier (strict/soft/loose)."
            ),
            "pools": {
                "ALL_BASE_TYPES_count": len(dc.ALL_BASE_TYPES),
                "BASE_TYPES_count": len(dc.BASE_TYPES),
                "UNAMBIGUOUS_BASE_TYPES_count": len(dc.UNAMBIGUOUS_BASE_TYPES),
                "ALL_SUFFIXES_count": len(dc.ALL_SUFFIXES),
                "SUFFIXES_count": len(dc.SUFFIXES),
            },
            "suffix_lookbehinds": entries(dc.SUFFIX_LOOKBEHINDS, "restriction", "defs.derivatives_core.SUFFIX_LOOKBEHINDS"),
            "verb_lookbehind": dc.VERB_LOOKBEHIND,
            "verb_lookahead": dc.VERB_LOOKAHEAD,
            "multi_base": (
                "MultiBaseGenerator.generate() returns (double_base, triple_base) pattern strings: "
                "starter (suffix-protected or base) + gap + base, optionally repeated with and/or/& "
                "separators; MULTI_BASE also builds UNAMB_START / END_UNAMB / MIXED_DOUBLE variants. "
                "These are pattern families over the base pool, recorded here as a rule, not enumerated "
                "as literal phrases (the enumeration is the pattern itself)."
            ),
        },
        "bases": bases,
        "spec_bases": spec_bases,
        "suffixes": suffixes,
        "expanded_base_x_suffix": combos,
        "expanded_spec_base_x_suffix": spec_combos,
        "risk_phrase_generator": risk_generator_record(),
    }


def shared_context_lists():
    from defs import shared_context as sc

    skip = {"MITIGATION_VERBS", "MITIGATION_STRICT_VERBS", "RISK_TERMS", "GENERIC_RISK_GLUE"}
    return named_lists(sc, skip_names=skip)


def main():
    counts = {}
    for cls, (modname, builder) in CLASS_MODULES.items():
        data = class_file(cls, modname, builder)
        if cls == "fx":
            from defs import fx_regex
            data["generated"] = fx_extras(fx_regex)
        (OUT / f"{cls}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
        counts[cls] = summarise(data)
    gen = gen_file()
    (OUT / "gen.json").write_text(json.dumps(gen, indent=1, ensure_ascii=False))
    counts["gen"] = summarise(gen)
    core = core_file()
    core["shared_context_lists"] = shared_context_lists()
    (OUT / "core.json").write_text(json.dumps(core, indent=1, ensure_ascii=False))
    counts["core"] = summarise(core)
    counts["core"]["shared_context_lists"] = {
        k: len(v) for k, v in core["shared_context_lists"].items()}
    (OUT / "_counts.json").write_text(json.dumps(counts, indent=1))
    print(json.dumps(counts, indent=1))


def summarise(data):
    def n(x):
        if isinstance(x, list):
            return len(x)
        if isinstance(x, dict):
            return {k: n(v) for k, v in x.items()}
        return None

    out = {}
    for key in ("context_terms", "named_lists", "enum_patterns", "generated"):
        if key in data:
            out[key] = n(data[key])
    if "instrument_patterns" in data:
        ip = data["instrument_patterns"]
        if isinstance(ip, dict):
            out["instrument_patterns"] = {
                k: ({"top_level": v.get("top_level_branch_count"),
                     "expanded": v.get("expanded_branch_count")} if isinstance(v, dict) else len(v))
                for k, v in ip.items()
            }
    for key in ("bases", "spec_bases", "suffixes", "expanded_base_x_suffix", "expanded_spec_base_x_suffix"):
        if key in data:
            out[key] = len(data[key])
    return out


if __name__ == "__main__":
    main()
