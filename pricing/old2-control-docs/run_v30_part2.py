#!/usr/bin/env python3
"""v3.0 supplement part 2 driver — lane 11 (2026-12-04).

Three sections:
  A. Non-regression: re-run the 609 standing register leaves over the
     390 full-run documents with the chained-NEAR-extended evaluator
     and diff the fired / prose-only / with-instrument-leg sets
     against the sets recorded in full.jsonl (the pre-extension
     evaluator's output of record). Expected: empty diff.
  B. Verification: hand-computed chain specimens checked against the
     extended evaluator AND an independent matcher (separate lexer,
     separate parser, brute-force occurrence-tuple chain check —
     no shared code path with old2_control.evaluate).
  C. The 16 chained-NEAR _v30 leaves left unevaluated by supplement
     part 1, run through the extended evaluator over the existing
     full-run documents (no regeneration), same arms and three-way
     split as part 1.

Writes pricing/old2-control-docs/v30-supplement-part2.json.
"""

import itertools
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "pricing"))

import old2_control as oc  # noqa: E402

DOCS = HERE
FULL = DOCS / "full.jsonl"
PART1 = DOCS / "v30-supplement.json"
OUT = DOCS / "v30-supplement-part2.json"

GROUPS = [("A_pure", "A", "pure"), ("A_policy", "A", "policy"),
          ("B", "B", None), ("M", "M", None), ("C", "C", None),
          ("P", "P", None)]


def load_full():
    recs = [json.loads(l) for l in open(FULL)]
    for r in recs:
        r["_tokens"] = oc.tokenize((REPO / r["text_file"]).read_text())
    return recs


# ---------------------------------------------------------------------
# A. Non-regression
# ---------------------------------------------------------------------

def nonregression(recs, leaves):
    mismatches = []
    for r in recs:
        fired, prose, instr = [], [], []
        for leaf in leaves:
            f, i = oc.evaluate(leaf["ast"], r["_tokens"])
            if f:
                fired.append(leaf["leaf_id"])
                (instr if i else prose).append(leaf["leaf_id"])
        for field, got in (("fired_leaf_ids", fired),
                           ("fired_prose_only", prose),
                           ("fired_with_instrument_leg", instr)):
            if sorted(got) != sorted(r[field]):
                mismatches.append({
                    "doc_id": r["doc_id"], "field": field,
                    "recorded_only": sorted(set(r[field]) - set(got)),
                    "extended_only": sorted(set(got) - set(r[field])),
                })
    return {
        "docs": len(recs), "leaves": len(leaves),
        "mismatch_records": len(mismatches),
        "mismatches": mismatches[:20],
    }


# ---------------------------------------------------------------------
# B. Independent matcher (separate implementation of the same stated
#    chain semantics; brute force over occurrence tuples)
# ---------------------------------------------------------------------

IND_TERMS = {
    "swap", "swaps", "forward", "forwards", "future", "futures",
    "option", "options", "cap", "caps", "collar", "collars",
    "floor", "floors", "swaption", "swaptions", "contract", "contracts",
    "derivative", "derivatives", "warrant", "warrants",
}
IND_TOK = re.compile(
    r'\s*(?:NEAR\((\d+)\)|(AND|OR)\b|(\()|(\))|"([^"]*)"|([^\s()"]+))')


def ind_lex(q):
    out, pos = [], 0
    while pos < len(q):
        m = IND_TOK.match(q, pos)
        if not m or m.end() == pos:
            raise ValueError(f"ind lex fail at {pos}")
        pos = m.end()
        if m.group(1) is not None:
            out.append(("NEAR", int(m.group(1))))
        elif m.group(2) is not None:
            out.append((m.group(2), None))
        elif m.group(3) is not None:
            out.append(("LP", None))
        elif m.group(4) is not None:
            out.append(("RP", None))
        elif m.group(5) is not None:
            out.append(("W", m.group(5).lower().split()))
        else:
            out.append(("W", [m.group(6).lower()]))
    return out


class IndParser:
    """Precedence-climbing, differently shaped nodes:
    ('PH', words) ('NR', n, l, r) ('CH', ops, bounds)
    ('AND', l, r) ('OR', l, r)."""

    def __init__(self, toks):
        self.toks, self.i = toks, 0

    def peek(self):
        return self.toks[self.i][0] if self.i < len(self.toks) else None

    def parse(self):
        n = self.or_()
        if self.i != len(self.toks):
            raise ValueError("ind trailing tokens")
        return n

    def or_(self):
        n = self.and_()
        while self.peek() == "OR":
            self.i += 1
            n = ("OR", n, self.and_())
        return n

    def and_(self):
        n = self.near_()
        while self.peek() == "AND":
            self.i += 1
            n = ("AND", n, self.near_())
        return n

    def near_(self):
        first = self.prim()
        ops, bounds = [first], []
        while self.peek() == "NEAR":
            bounds.append(self.toks[self.i][1])
            self.i += 1
            ops.append(self.prim())
        if not bounds:
            return first
        if len(bounds) == 1:
            return ("NR", bounds[0], ops[0], ops[1])
        return ("CH", ops, bounds)

    def prim(self):
        if self.peek() == "LP":
            self.i += 1
            n = self.or_()
            if self.peek() != "RP":
                raise ValueError("ind unbalanced paren")
            self.i += 1
            return n
        words = []
        while self.peek() == "W":
            words.extend(self.toks[self.i][1])
            self.i += 1
        if not words:
            raise ValueError("ind expected phrase")
        return ("PH", words)


def ind_occ(tokens, words):
    out, n = [], len(words)
    i = 0
    while i + n <= len(tokens):
        if tokens[i:i + n] == list(words):
            out.append(i)
        i += 1
    return out


def ind_eval(node, tokens):
    k = node[0]
    if k == "PH":
        f = bool(ind_occ(tokens, node[1]))
        return f, f and any(w in IND_TERMS for w in node[1])
    if k == "NR":
        _, n, l, r = node
        if l[0] != "PH" or r[0] != "PH":
            lf, li = ind_eval(l, tokens)
            rf, ri = ind_eval(r, tokens)
            return lf and rf, lf and rf and (li or ri)
        lo, ro = ind_occ(tokens, l[1]), ind_occ(tokens, r[1])
        fired = False
        for a in lo:
            for b in ro:
                if b >= a + len(l[1]):
                    gap = b - (a + len(l[1]))
                elif a >= b + len(r[1]):
                    gap = a - (b + len(r[1]))
                else:
                    gap = 0
                if gap <= n:
                    fired = True
        return fired, fired and any(
            w in IND_TERMS for w in list(l[1]) + list(r[1]))
    if k == "CH":
        _, ops, bounds = node
        occs = [ind_occ(tokens, op[1]) for op in ops]
        fired = False
        if all(occs):
            for combo in itertools.product(*occs):
                ok = True
                for j, n in enumerate(bounds):
                    end = combo[j] + len(ops[j][1])
                    if not (end <= combo[j + 1]
                            and combo[j + 1] - end <= n):
                        ok = False
                        break
                if ok:
                    fired = True
                    break
        return fired, fired and any(
            w in IND_TERMS for op in ops for w in op[1])
    if k == "AND":
        lf, li = ind_eval(node[1], tokens)
        rf, ri = ind_eval(node[2], tokens)
        return lf and rf, lf and rf and (li or ri)
    if k == "OR":
        lf, li = ind_eval(node[1], tokens)
        rf, ri = ind_eval(node[2], tokens)
        return lf or rf, (lf or rf) and (li or ri)
    raise ValueError(k)


# Hand specimens: (name, query, text, expected_fired, expected_leg).
# Gap arithmetic is intervening tokens between successive operands.
SPECIMENS = [
    # hop gaps exactly at both bounds (3, then 4)
    ("exact-bounds", "cap NEAR(3) agreements NEAR(4) swap",
     "cap a b c agreements d e f g swap", True, True),
    # gaps 0, 0 — well inside bounds
    ("inside-bounds", "cap NEAR(3) agreements NEAR(4) swap",
     "cap agreements swap", True, True),
    # hop 1 gap 4 > 3, no other occurrences
    ("past-bound-hop1", "cap NEAR(3) agreements NEAR(4) swap",
     "cap a b c d agreements swap", False, False),
    # hop 2 gap 5 > 4
    ("past-bound-hop2", "cap NEAR(3) agreements NEAR(4) swap",
     "cap agreements a b c d e swap", False, False),
    # operands present but out of written order (binary NEAR would
    # fire pairwise; the chain must not)
    ("wrong-order", "cap NEAR(3) agreements NEAR(4) swap",
     "swap agreements cap", False, False),
    # middle operand absent entirely
    ("missing-middle", "cap NEAR(3) agreements NEAR(4) swap",
     "cap a b swap", False, False),
    # first cap/agreements pair cannot complete (gap to swap 8 > 4);
    # the second cap occurrence rescues the chain — DP must explore
    # more than the earliest occurrences
    ("second-occurrence-rescue", "cap NEAR(3) agreements NEAR(4) swap",
     "cap agreements a b c d e f cap agreements swap", True, True),
    # 4-operand chain, gaps 1/1/1 within 3/3/3
    ("four-operand-pos",
     "warrants NEAR(3) additional NEAR(3) paid NEAR(3) capital",
     "warrants x additional x paid x capital", True, True),
    # 4-operand chain, last hop gap 4 > 3
    ("four-operand-neg-last-hop",
     "warrants NEAR(3) additional NEAR(3) paid NEAR(3) capital",
     "warrants additional paid a b c d capital", False, False),
    # multiword first operand, hop gaps 1 and 0 within 2/2
    ("multiword-pos", '"interest rate" NEAR(2) swap NEAR(2) agreements',
     "interest rate x swap agreements", True, True),
    # multiword first operand, hop 1 gap 3 > 2
    ("multiword-neg", '"interest rate" NEAR(2) swap NEAR(2) agreements',
     "interest rate x x x swap agreements", False, False),
    # same operand three times; occurrences at 0/2/4, gaps 1/1 <= 2
    ("self-chain-pos", "swap NEAR(2) swap NEAR(2) swap",
     "swap x swap x swap", True, True),
    # only two occurrences for a 3-operand self-chain
    ("self-chain-neg", "swap NEAR(2) swap NEAR(2) swap",
     "swap x swap", False, False),
    # chain inside parens under AND, both sides satisfied
    ("chain-and-pos",
     "(cap NEAR(3) agreements NEAR(4) swap) AND hedging",
     "cap agreements swap hedging", True, True),
    # chain satisfied, AND conjunct absent
    ("chain-and-neg",
     "(cap NEAR(3) agreements NEAR(4) swap) AND hedging",
     "cap agreements swap", False, False),
    # OR: chain silent, binary-NEAR branch fires (gap 1 <= 2)
    ("chain-or-branch",
     "(cap NEAR(3) agreements NEAR(4) swap) OR (floor NEAR(2) collar)",
     "floor x collar", True, True),
    # chain with no instrument term in any operand: fires prose-only
    ("prose-only-chain", "policy NEAR(2) reviewed NEAR(2) annually",
     "policy x reviewed annually", True, False),
    # NEAR(0) hop: operands must be adjacent (gap 0); then gap 1 <= 2
    ("zero-bound-hop", "total NEAR(0) return NEAR(2) swap",
     "total return x swap", True, True),
    # a real part-2 leaf query on hand text: gaps 2 <= 3, 1 <= 4
    ("real-leaf-v30_ir_cap_swp", "cap NEAR(3) agreements NEAR(4) swap",
     "cap x x agreements x swap", True, True),
]


def verification():
    rows, agree = [], 0
    for name, q, text, ef, el in SPECIMENS:
        toks = oc.tokenize(text)
        ext = oc.evaluate(oc.Parser(oc.lex_query(q)).parse(), toks)
        ind = ind_eval(IndParser(ind_lex(q)).parse(), toks)
        ok = (ext == (ef, el)) and (ind == (ef, el))
        agree += ok
        rows.append({"name": name, "query": q, "text": text,
                     "expected": [ef, el], "extended": list(ext),
                     "independent": list(ind), "all_agree": ok})
    return {"specimens": len(rows), "all_three_agree": agree,
            "rows": rows}


# ---------------------------------------------------------------------
# C. The 16 chained-NEAR leaves over the full-run documents
# ---------------------------------------------------------------------

def run_leaves(recs):
    part1 = json.load(open(PART1))
    targets = [e for e in part1["check2"] if not e["ports"]]
    assert len(targets) == 16, len(targets)
    groups = {}
    for gname, arm, variant in GROUPS:
        groups[gname] = [r for r in recs if r["arm"] == arm
                         and (variant is None or r["variant"] == variant)]
    out = []
    for e in targets:
        ast = oc.Parser(oc.lex_query(e["query"])).parse()
        assert ast[0] == "NEARCHAIN", (e["leaf_id"], ast[0])
        hops = len(ast[1])
        grows = {}
        for gname, _, _ in GROUPS:
            fired, prose, instr, docs = 0, 0, 0, []
            for r in groups[gname]:
                f, i = oc.evaluate(ast, r["_tokens"])
                if f:
                    fired += 1
                    docs.append(r["doc_id"])
                    if i:
                        instr += 1
                    else:
                        prose += 1
            grows[gname] = {"n_docs": len(groups[gname]),
                            "fired": fired,
                            "with_instrument_leg": instr,
                            "prose_only": prose,
                            "fired_docs": docs}
        out.append({
            "leaf_id": e["leaf_id"], "class": e["class"],
            "query": e["query"],
            "form": f"{hops + 1}-operand / {hops}-hop NEAR chain "
                    f"(LINK REALIZATION form)",
            "hops": hops,
            "demotion_match": e.get("demotion_match", False),
            "groups": grows,
            "fires_arm_A": bool(grows["A_pure"]["fired"]
                                or grows["A_policy"]["fired"]),
        })
    return out


def main():
    recs = load_full()
    leaves = oc.load_leaves()
    nr = nonregression(recs, leaves)
    print(f"non-regression: {nr['docs']} docs x {nr['leaves']} leaves, "
          f"mismatch records = {nr['mismatch_records']}")
    ver = verification()
    print(f"verification: {ver['all_three_agree']}/{ver['specimens']} "
          f"specimens agree (hand / extended / independent)")
    if ver["all_three_agree"] != ver["specimens"]:
        for r in ver["rows"]:
            if not r["all_agree"]:
                print("DISAGREEMENT:", json.dumps(r))
        print("STOP: verification disagreement — leaf run not performed")
        json.dump({"nonregression": nr, "verification": ver,
                   "leaves": None}, open(OUT, "w"), indent=1)
        sys.exit(1)
    lv = run_leaves(recs)
    n_a = sum(1 for e in lv if e["fires_arm_A"])
    print(f"16-leaf run: {n_a}/16 fire on arm A")
    json.dump({
        "extension": {
            "semantics": "adjacent-pair chaining, in written order, "
                         "non-overlapping occurrences; each hop's "
                         "intervening-token gap within its own "
                         "NEAR bound",
            "nonregression": nr,
            "verification": ver,
        },
        "leaves": lv,
    }, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
