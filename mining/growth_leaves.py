#!/usr/bin/env python3
"""Growth-queue leaf sets (lane 03, owner direction 2026-11-30).

Builds the leaf sets for the remaining untested growth-queue
families — G1 trading-purpose, G5 hypothetical/illustration,
G6 misc, G7 reference/incorporation — plus the generated
compound expansions of the 8 undrawn generator-pool terms
(core option; special futures / special other / special swap;
special spread; trading collar; trading option; activities
suffix), in the battery's leaves.json schema for lane 02's
counts interface (committed pair: this builder's output
mining/growth-leaves.json + mining/growth-counts-note.md).

Term tables are transcribed from acct-cik's defs modules
(snapshot: the 2026-11-29 inventory; scout checkout
defs/trading_regex.py, defs/hypo.py, defs/misc_regex.py,
defs/refer.py, defs/derivatives_core.py Groups/SPEC_BASE).
EFTS constructions only: phrase leaves, NEAR leaves over bare
tokens (never a quoted phrase as a NEAR operand), AND cascades
where a multiword term must pair with a base. Any query already
in the counted battery (harvest/build_leaves.py LEAVES) is
skipped and reported. G1 is class gen by the owner's direction
(never folded into a class); G5/G7 are class-agnostic
refuser/context families; G6 misc underlyings map to no single
class; the pool compounds are unclassed instrument forms.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "growth-leaves.json"
SRC = "growth-queue 2026-11-30 (acct-cik defs snapshot 2026-11-29)"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


leaves = []


_used_ids = set()


def add(fid, cls, kind, query, role, fam):
    base = f"{fid}.{slug(query)}"
    lid, n = base, 2
    while lid in _used_ids:   # hyphen/space variants slugify alike
        lid = f"{base}_{n}"
        n += 1
    _used_ids.add(lid)
    leaves.append({"id": lid, "class": cls,
                   "kind": kind, "query": query,
                   "source": f"{SRC}; {fam}", "role": role})


def phrase(fid, cls, text, role, fam):
    add(fid, cls, "phrase", f'"{text}"', role, fam)


def near(fid, cls, a, b, role, fam, width=6):
    add(fid, cls, "near", f"{a} NEAR({width}) {b}", role, fam)


def cascade(fid, cls, phrase_text, token, role, fam):
    add(fid, cls, "cascade", f'("{phrase_text}" AND {token})', role, fam)


# ---------------------------------------------------------------- G1
# trading_regex: TRADING_CORE_TERMS x (TRADING_BASES + derivative
# + CORE_UNAMBIGUOUS loose set). Class gen, role context — the
# family is a manner-of-use feature, never class evidence.
G1_TERMS_1TOK = ["trading", "speculative", "speculation",
                 "arbitrage", "proprietary", "naked"]
G1_BASES = ["swap", "swaps", "forward", "forwards", "collar",
            "collars", "derivative", "derivatives", "futures",
            "option", "options", "swaption", "straddle", "strangle"]
for t in G1_TERMS_1TOK:
    for b in G1_BASES:
        near("g1", "gen", t, b, "context", "G1 trading-purpose")
for term, bases in (("market making", ["swap", "derivative",
                                       "futures", "option"]),
                    ("short sale", ["swap", "derivative",
                                    "futures", "option"]),
                    ("short sales", ["swap", "derivative",
                                     "futures", "option"])):
    for b in bases:
        cascade("g1", "gen", term, b, "context", "G1 trading-purpose")
for b in ("straddle", "straddles", "strangle", "strangles"):
    phrase("g1", "gen", b, "context", "G1 trading-purpose standalone")

# ---------------------------------------------------------------- G5
# hypo.py tiers. Class gen, role refuser (elimination side);
# the singles tier is density material, role context.
for noun in ("derivative", "derivatives", "position", "positions",
             "trade", "trades", "instrument", "instruments",
             "hedge", "hedges"):
    phrase("g5", "gen", f"hypothetical {noun}", "refuser",
           "G5 hypothetical strict")
for p in ("sensitivity analysis", "value at risk",
          "confidence level", "confidence interval",
          "statistical measure", "statistical model",
          "statistical analysis", "parallel shift",
          "stress testing", "simulation model",
          "market risk measurement", "rate shock", "rate shocks",
          "yield curve shift", "yield curve shifts",
          "immediate shift", "immediate and sustained shift",
          "instantaneous shift", "instantaneous parallel shift",
          "weakening or strengthening", "regression analysis",
          "unobservable input", "unobservable inputs",
          "internally developed model",
          "internally developed models"):
    phrase("g5", "gen", p, "refuser", "G5 hypothetical phrases")
for w in ("increase", "decrease", "change", "shift", "loss",
          "impact", "effect"):
    near("g5", "gen", "hypothetical", w, "refuser",
         "G5 hypothetical gap form")
for w in ("increase", "decrease", "shift", "shock", "change"):
    near("g5", "gen", "basis", w, "refuser",
         "G5 basis-point form (token-pair approximation)")
for t in ("hypothetical", "simulation", "statistical",
          "probability", "probabilities", "probabilistic",
          "assumption", "parameter", "baseline", "variance",
          "unobservable", "estimate"):
    add("g5", "gen", "term", t, "context", "G5 hypothetical singles")
phrase("g5", "gen", "holding constant", "context",
       "G5 hypothetical singles")

# ---------------------------------------------------------------- G6
# misc_regex configs. Class gen, role evidence.
G6_BASES_FULL = ["swap", "collar", "derivative", "futures",
                 "swaption"]
for pre in ("weather", "vix", "vxn", "rvx"):
    for b in G6_BASES_FULL + ["option"]:
        phrase("g6", "gen", f"{pre} {b}", "evidence",
               "G6 misc strong-with-opt")
for pre in ("inflation", "inflation linked", "cpi", "cpi linked",
            "volatility", "variance", "catastrophe",
            "catastrophe linked"):
    for b in G6_BASES_FULL:
        phrase("g6", "gen", f"{pre} {b}", "evidence",
               "G6 misc strong (volatility/variance restriction "
               "named in the counts note)")
for pre in ("longevity", "mortality", "economic"):
    for b in ("swap", "derivative", "futures"):
        phrase("g6", "gen", f"{pre} {b}", "evidence",
               "G6 misc strong")
phrase("g6", "gen", "catastrophe bond", "evidence", "G6 misc")
phrase("g6", "gen", "catastrophe bonds", "evidence", "G6 misc")
for pre in ("property", "land", "real estate"):
    for b in ("derivative", "futures", "swaption"):
        phrase("g6", "gen", f"{pre} {b}", "evidence",
               "G6 misc property (stricter bases)")

# ---------------------------------------------------------------- G7
# refer.py forms. Class gen, role context (document structure).
G7_NOUNS = ["note", "notes", "exhibit", "exhibits", "schedule",
            "schedules", "table", "appendix", "section",
            "sections", "statement", "statements"]
for n in G7_NOUNS:
    phrase("g7", "gen", f"see {n}", "context", "G7 reference")
for p in ("reference is made to", "set forth in",
          "as discussed in", "table below", "schedule below",
          "note below", "accompanying schedule",
          "accompanying statements", "following table",
          "following schedule", "for more information",
          "for further details", "for additional information",
          "for a complete discussion", "for further information",
          "for more details", "shall mean", "shall refer to"):
    phrase("g7", "gen", p, "context", "G7 reference")

# ------------------------------------------------- generator pools
# derivatives_core SPEC_BASE compounds, expanded. Class gen,
# role evidence. The battery's gen.tail_* leaves are the pool
# terms' NAMES as tail probes; these are the generated forms.
for pre in ("forward", "put", "call", "swap", "derivative"):
    for suf in ("option", "options"):
        phrase("gp", "gen", f"{pre} {suf}", "evidence",
               "GP core option")
for pre in ("perpetual", "swap", "forward", "calendar",
            "synthetic", "rolling", "continuous"):
    phrase("gp", "gen", f"{pre} futures", "evidence",
           "GP special futures")
for pre in ("variance", "conditional variance", "total return",
            "back to back", "correlation"):
    for suf in ("swap", "swaps"):
        phrase("gp", "gen", f"{pre} {suf}", "evidence",
               "GP special swap")
for pre in ("quanto", "volatility", "basis", "index", "otc"):
    for b in ("swap", "forward", "collar", "derivative",
              "futures", "option"):
        phrase("gp", "gen", f"{pre} {b}", "evidence",
               "GP special other")
for pre in ("call", "put", "butterfly", "calendar", "vertical",
            "horizontal", "condor", "bull", "bear", "ratio",
            "box", "diagonal"):
    for suf in ("spread", "spreads"):
        phrase("gp", "gen", f"{pre} {suf}", "evidence",
               "GP special spread")
for pre in ("zero cost", "zero-cost", "no cost", "no-cost",
            "low cost", "low-cost", "costless", "covered", "put",
            "call", "option", "put call", "put-call", "forward",
            "reverse", "participating"):
    for suf in ("collar", "collars"):
        phrase("gp", "gen", f"{pre} {suf}", "evidence",
               "GP trading collar")
for pre in ("asian", "bermudan", "european", "american",
            "basket", "rainbow", "lookback", "exotic", "barrier",
            "binary", "digital", "chooser", "cliquet", "compound",
            "capped"):
    for suf in ("option", "options"):
        phrase("gp", "gen", f"{pre} {suf}", "evidence",
               "GP trading option")
for pre in ("forward start", "calendar", "average rate",
            "knock in", "knock out", "shout", "range accrual"):
    phrase("gp", "gen", f"{pre} option", "evidence",
           "GP trading option")
for pre in ("hedging", "trading", "option", "forward",
            "interest rate", "foreign exchange", "commodity"):
    phrase("gp", "gen", f"{pre} activities", "evidence",
           "GP activities suffix")


def main():
    repo = Path(__file__).resolve().parent.parent
    spec = importlib.util.spec_from_file_location(
        "build_leaves", repo / "harvest" / "build_leaves.py")
    bl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bl)
    battery_q = {l["query"] for l in bl.LEAVES}
    seen, kept, skipped = set(), [], []
    for l in leaves:
        if l["query"] in battery_q:
            skipped.append((l["id"], "already in battery"))
            continue
        if l["query"] in seen:
            skipped.append((l["id"], "duplicate in set"))
            continue
        seen.add(l["query"])
        kept.append(l)
    OUT.write_text(json.dumps(kept, indent=1))
    from collections import Counter
    print("kept:", len(kept), "| skipped:", len(skipped))
    print("by family:", Counter(
        l["source"].rsplit("; ", 1)[1].split(" ")[0] for l in kept))
    print("by kind:", Counter(l["kind"] for l in kept))
    for s in skipped:
        print("skip:", s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
