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

B5 step 2 ports the validation path's nine remaining scanners
into this leg, expression-form over the same record shape:
A (banned NEAR operand: a bare value word bound at width > 1),
B (claim elements not co-bound: disjoint NEAR components, or
intersecting only over a banned leaf), C (a presence leg
carrying state evidence), D (single-instrument scope: a flag,
not a conviction), E (bag of words in a claim-bearing kind),
L (leaf validity: every referenced leaf is defined and its
pattern compiles), R (positional root: no NEAR leg in a
claim-bearing prose kind), S (strict core: a governed product
whose core is not the certified strict head), and G (a registry
name referenced in the record's note/source/flags/composes_with
text that no battery file named on the command line defines).
The path's Y and O scanners stand covered by BARE_FY and
PROVENANCE above. Flags print apart from convictions and never
fail the gate on their own.

Usage: battery_gate.py [--exceptions REGISTER.json] BATTERY.json...
Exit 0 clean, 2 convictions. The battery's home is named by the
caller; this leg carries no workspace path.
"""

import ast
import json
import re
import sys
from collections import defaultdict

NEAR = re.compile(r"NEAR\((\d+)\)")
LEAF = re.compile(
    r"\b(?:tok|inst|verb|state|amt|evt|ctx|tbl|chain|class|date|fv|op|subj|zero)\.[\w.]+"
)
BARE_YEAR = re.compile(r"^\s*\(\?i\)\\b\(?\{?fy\}?\)?\s*$|^\s*\(\?i\)\\bfiscal\b\s*$")
CEILING = 8
NEGS_BUDGET = 12

# --- validation-path primitives (B5 step 2) ---
# Leaf/token forms of the binding audit: dotted leaf names, the
# tok:NAME citation form, and SlotRef(...) wrappers all parse to
# the same two-segment leaf name.
AUDIT_LEAF = re.compile(r"(?:tok:|SlotRef\()?([a-z][a-z0-9_]*\.[a-z0-9_]+)")
AUDIT_TOKEN = re.compile(r"[a-z][a-z0-9_]*\.[a-z0-9_]+|NEAR\(\d+\)|AND|OR")
BARE_WORDS = {
    "value",
    "values",
    "fair",
    "amount",
    "amounts",
    "aggregate",
    "aggregating",
    "total",
    "fv",
    "zero",
    "none",
    "nil",
}
INSTR_TOKS = {
    "tok.swap",
    "tok.cap",
    "tok.floor",
    "tok.collar",
    "tok.forward",
    "tok.fra",
    "tok.lock",
    "tok.swaption",
    "tok.option",
    "tok.future",
    "tok.contract",
}
# Context-office forms: their state leaves are frame elements of
# the table/context kind, exempt from C by office.
CONTEXT_OFFICE = {
    "D3-F20",
    "D3-F21",
    "D3-F22",
    "D4-F15",
    "D4-F16",
    "D4-F17",
    "D4-F19",
    "D3-F8",
}
# Binding-audit review clears: table-kind frame elements, not
# presence legs (C); event forms whose OR alternatives are each
# internally bound (B).
REVIEW_CLEARED_C = {"D1-F17", "D4-F14"}
REVIEW_CLEARED_B = {"D2-F11"}
REGISTRY_REF = re.compile(r"\b([A-Z][A-Z0-9_]*(?:_SET|_PHRASES|_REGISTRY))\b")
REGISTRY_STANDS_IN = re.compile(r"stands? in ([A-Z][A-Z0-9_]{4,})")


def state_assert(leaf):
    return (
        leaf.startswith(("verb.", "op."))
        or leaf == "state.hedge_type"
        or leaf.startswith("state.designation")
    )


def banned_operand(name, pattern):
    """A leaf binds promiscuously when its pattern is a bare value
    word (figure leaves and notional-headed phrases are exempt)."""
    if name in ("amt.notional", "amt.phrase"):
        return False
    if not pattern:
        return name.split(".")[0] in ("fv", "zero")
    p = pattern.replace("\\s+", " ").replace("\\b", "").replace("\\", "")
    if "$" in p or "[\\d" in p or "d," in p or "% " in p or p.strip().endswith("%"):
        return False  # figure leaf
    if "notional" in p:
        return False
    for alt in re.split(r"\|", p):
        a = re.sub(r"[^a-z ]", "", alt).strip()
        if a in BARE_WORDS:
            return True
    return name.split(".")[0] in ("fv", "zero") and "fair" not in p


def parse_expression(expr):
    """(edges, bare leaves, all leaves) over an expression: edges
    are (a, b, width) NEAR triples in token order; a bare leaf is
    one carried by no NEAR edge."""
    leaves = AUDIT_LEAF.findall(expr)
    toks = AUDIT_TOKEN.findall(expr)
    edges = []
    for i, t in enumerate(toks):
        if t.startswith("NEAR") and 0 < i < len(toks) - 1:
            a, b = toks[i - 1], toks[i + 1]
            if "." in a and "." in b:
                edges.append((a, b, int(t[5:-1])))
    in_edge = {x for e in edges for x in e[:2]}
    bare = [leaf for leaf in set(leaves) if leaf not in in_edge]
    return edges, bare, set(leaves)


def components(edges, banned):
    """Leaf -> its NEAR-connected component, with banned leaves
    removed from the graph."""
    adj = defaultdict(set)
    for a, b, *_ in edges:
        if a in banned or b in banned:
            continue
        adj[a].add(b)
        adj[b].add(a)
    seen = {}
    for n in list(adj):
        if n in seen:
            continue
        stack, comp = [n], set()
        while stack:
            x = stack.pop()
            if x in comp:
                continue
            comp.add(x)
            stack.extend(adj[x])
        for x in comp:
            seen[x] = comp
    return seen


def defined_registries(raw_texts):
    """ALL-CAPS registry names defined anywhere in the battery
    files' raw text (a JSON key or an assignment target)."""
    raw = "".join(raw_texts)
    return set(re.findall(r'"([A-Z][A-Z0-9_]{3,})"\s*:', raw)) | set(
        re.findall(r"\b([A-Z][A-Z0-9_]{3,})\s*=\s*[\{\[]", raw)
    )


def load_records(path):
    data = json.load(open(path))
    if isinstance(data, list):
        return data
    return data.get("records") or data.get("forms") or []


def leaf_patterns_of(record):
    lp = record.get("leaf_patterns")
    if isinstance(lp, str):
        try:
            lp = ast.literal_eval(lp)
        except (ValueError, SyntaxError):
            lp = {}
    return lp or {}


def validation_findings(record, pats, registries):
    """The nine ported scanners over one record: (convictions,
    flags), each a formatted finding line."""
    fid = record.get("form_id", "?")
    expr = record.get("expression") or ""
    kind = record.get("kind")
    edges, bare, leaves = parse_expression(expr)
    banned = {leaf for leaf in leaves if banned_operand(leaf, pats.get(leaf, ""))}
    near_operands = {x for e in edges for x in e[:2]}
    convictions, flags = [], []
    # A banned NEAR operand
    a_hits = sorted({x for e in edges if e[2] > 1 for x in e[:2]} & banned)
    if a_hits:
        convictions.append(f"{fid}: A banned NEAR operand {a_hits}")
    # B claim elements not co-bound
    instr = {
        leaf
        for leaf in near_operands
        if leaf.startswith("inst.")
        or leaf.startswith("class.")
        or leaf in INSTR_TOKS
        or leaf in ("tok.chain_head", "tok.chain_tail")
    }
    sz = {
        leaf
        for leaf in near_operands
        if leaf.startswith(("verb.", "op.", "state.")) or leaf in banned
    }

    def co_bound(ban):
        comp = components(edges, ban)
        return any(x in comp and y in comp.get(x, set()) for x in instr for y in sz)

    has_slot = bool({"tok.chain_head", "tok.chain_tail"} & near_operands)
    if instr and sz and not has_slot and fid not in REVIEW_CLEARED_B:
        if not co_bound(set()):
            convictions.append(f"{fid}: B disjoint claim elements")
        elif not co_bound(banned):
            convictions.append(
                f"{fid}: B intersect only over banned leaf {sorted(banned)}"
            )
    # C presence-carried state
    if fid not in CONTEXT_OFFICE and fid not in REVIEW_CLEARED_C:
        c_hits = sorted(leaf for leaf in bare if state_assert(leaf))
        if c_hits:
            convictions.append(f"{fid}: C presence-carried state {c_hits}")
    # D single-instrument scope (flag, not a conviction)
    near_tok = {leaf for leaf in near_operands if leaf in INSTR_TOKS}
    if (
        len(near_tok) == 1
        and not {leaf for leaf in near_operands if leaf.startswith("inst.")}
        and not has_slot
    ):
        flags.append(f"{fid}: D single-instrument scope {sorted(near_tok)}")
    # E bag of words
    if "NEAR(" not in expr and kind in (
        "sentence-path",
        "proximal-pair",
        "governed-product",
    ):
        convictions.append(f"{fid}: E bag of words")
    # L leaf validity
    l_bad = []
    for leaf in sorted(leaves):
        if leaf not in pats:
            l_bad.append(f"{leaf}: undefined")
        else:
            try:
                re.compile(pats[leaf])
            except re.error:
                l_bad.append(f"{leaf}: pattern does not compile")
    if l_bad:
        convictions.append(f"{fid}: L leaf validity {l_bad}")
    # R positional root
    if "NEAR(" not in expr and kind in ("sentence-path", "proximal-pair"):
        convictions.append(f"{fid}: R no positional root")
    # S strict core: product emissions only, certified head swap
    if kind == "governed-product":
        if "tok.swap" not in leaves and not re.search(r"\bswap\b", expr):
            convictions.append(f"{fid}: S product core not the certified strict head")
    # G undefined registry reference
    text = json.dumps(
        {k: record.get(k) for k in ("note", "source", "flags", "composes_with")}
    )
    refs = set(REGISTRY_REF.findall(text)) | set(REGISTRY_STANDS_IN.findall(text))
    g_hits = sorted(x for x in refs if x not in registries)
    if g_hits:
        convictions.append(f"{fid}: G undefined registry reference {g_hits}")
    return convictions, flags


def check(records, exceptions, registries=None):
    """(convictions, flags) over the battery records. When
    registries is None the defined set is derived from the
    records' own JSON text; main() passes the set derived from
    the named files' raw text."""
    if registries is None:
        registries = defined_registries([json.dumps(records)])
    findings, flags = [], []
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
            findings.append(
                f"{fid}: FRAGMENT {len(leaves)} positive leaves, no OR series"
            )
        lp = leaf_patterns_of(r)
        for name, pat in lp.items():
            if isinstance(pat, str) and BARE_YEAR.match(pat):
                findings.append(f"{fid}: BARE_FY positive leaf {name}")
        if not r.get("specimens"):
            findings.append(f"{fid}: PROVENANCE no fixture specimens")
        convictions, record_flags = validation_findings(r, lp, registries)
        findings.extend(convictions)
        flags.extend(record_flags)
    return findings, flags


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
    registries = defined_registries([open(p).read() for p in paths])
    findings, flags = check(records, exceptions, registries)
    print(f"battery gate: {len(records)} records, {len(findings)} convictions")
    for f in findings:
        print(" -", f)
    if flags:
        print(f"battery gate: {len(flags)} flags (not convictions)")
        for f in flags:
            print(" ~", f)
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
