#!/usr/bin/env python3
"""ENear width-tightening sweep (exe-width-sweep; fork
v259-v260 form, re-derived on our frame).

A general expression evaluator over legs spans: battery
expressions (leaf NEAR(w) leaf, AND/OR, parentheses) are
parsed and evaluated per posting unit, a leaf's spans taken
from its legs rows. Every D1 battery entry is priced at its
standing widths and at the tightened widths (every hop
w -> max(2, w-2)); chain forms are additionally priced with
ordered hops at the tightened width. Faces: per-form
DEV/OOS/ALL against gold, plus the stack-isolation face
(the struck stack's gated set with this form's docs
replaced by its tightened docs, overlap honored through
the other records' claims). Selection strictly on DEV:
a tightening is selected when the DEV stack face gains FP
at zero TP loss; adoption requires the OOS face to hold TP
with FP not worse.

Usage: width_sweep.py --legs GLOB [--workers N] [--out P]
"""
import glob as globmod
import hashlib
import json
import os
import re
from collections import defaultdict
from multiprocessing import Pool

R = "/home/hatch/workspace/ir99-research"
REG = "/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb"
TOK = re.compile(r"[a-z]+\.[a-z0-9_]+|NEAR\(\d+\)|AND|OR|\(|\)")


def split(doc):
    return "DEV" if int(hashlib.md5(("lane14-sep-split:" + doc).encode()).hexdigest(), 16) % 2 == 0 else "OOS"


def ekey(rid):
    k = rid.rsplit("--", 1)[0] if "--" in rid else rid
    return k.replace("_", "-")


class P:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, x=None):
        v = self.t[self.i]
        assert x is None or v == x, (x, v)
        self.i += 1
        return v

    def expr(self):
        n = self.and_()
        while self.peek() == "OR":
            self.eat()
            n = ("or", n, self.and_())
        return n

    def and_(self):
        n = self.near()
        while self.peek() == "AND":
            self.eat()
            n = ("and", n, self.near())
        return n

    def near(self):
        n = self.atom()
        while self.peek() and self.peek().startswith("NEAR"):
            w = int(self.eat()[5:-1])
            n = ("near", w, n, self.atom())
        return n

    def atom(self):
        if self.peek() == "(":
            self.eat()
            n = self.expr()
            self.eat(")")
            return n
        return ("leaf", self.eat())


def parse(expression):
    toks = TOK.findall(expression)
    p = P(toks)
    tree = p.expr()
    assert p.i == len(toks), "trailing tokens"
    return tree


def hops(tree, acc=None):
    acc = [] if acc is None else acc
    if tree[0] == "near":
        acc.append(tree[1])
        hops(tree[2], acc)
        hops(tree[3], acc)
    elif tree[0] in ("and", "or"):
        hops(tree[1], acc)
        hops(tree[2], acc)
    return acc


def tighten(tree):
    if tree[0] == "near":
        return ("near", max(2, tree[1] - 2), tighten(tree[2]), tighten(tree[3]))
    if tree[0] in ("and", "or"):
        return (tree[0], tighten(tree[1]), tighten(tree[2]))
    return tree


def expand(tree):
    if tree[0] == "near":
        return ("near", min(8, tree[1] + 2), expand(tree[2]), expand(tree[3]))
    if tree[0] in ("and", "or"):
        return (tree[0], expand(tree[1]), expand(tree[2]))
    return tree


def ev(tree, spans, ordered=False):
    """spans: leaf -> [(a, b)]. Returns a span set (envelopes)."""
    k = tree[0]
    if k == "leaf":
        return list(spans.get(tree[1], ()))
    if k == "or":
        return ev(tree[1], spans, ordered) + ev(tree[2], spans, ordered)
    if k == "and":
        a = ev(tree[1], spans, ordered)
        b = ev(tree[2], spans, ordered)
        return (a + b) if a and b else []
    if k == "near":
        w, a = tree[1], ev(tree[2], spans, ordered)
        b = ev(tree[3], spans, ordered)
        out = []
        for a1, a2 in a:
            for b1, b2 in b:
                if ordered:
                    gap = b1 - a2
                    ok = 0 <= gap <= w or (a1 <= b1 and a2 >= b2)
                else:
                    gap = max(b1 - a2, a1 - b2)
                    ok = gap <= w
                if ok:
                    out.append((min(a1, b1), max(a2, b2)))
        return out
    raise ValueError(k)


def load_spans(job):
    files, drawn = job
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=2")
    con.execute("SET memory_limit='1200MB'")
    units = {}
    for p in files:
        try:
            rows = con.execute(
                f"""SELECT record_id, doc_id, sentence_index, unit_start_tok,
                    unit_end_tok, leaf_id, start_tok, end_tok
                    FROM read_parquet('{p}')""").fetchall()
        except Exception:
            continue
        for rec, d, si, ua, ub, leaf, a, b in rows:
            if d not in drawn:
                continue
            units.setdefault(ekey(rec), {}).setdefault(
                (d, si, ua, ub), defaultdict(list))[leaf].append((a, b))
    return units


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--legs", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--mode", choices=("tighten", "expand"), default="tighten")
    ap.add_argument("--out", default=f"{R}/width-sweep-20261217.json")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))

    def beside(name, fallback):
        p = os.path.join(here, name)
        return p if os.path.exists(p) else fallback

    import duckdb
    if os.path.exists(REG):
        con = duckdb.connect()
        con.execute(f"ATTACH '{REG}' AS reg (READ_ONLY)")
        gold = dict(con.execute(
            "SELECT cik||'_'||fiscal_year, state FROM reg.current_state "
            "WHERE risk_class='ir'").fetchall())
    else:
        gold = json.load(open(beside("gold_ir.json", f"{R}/gold_ir.json")))
    ff = json.load(open(beside("fn_features.json", f"{R}/fn_features.json")))
    drawn = set(ff["drawn"])
    gold_active = {d for d in drawn if gold.get(d) == "ACTIVE_YE"}
    ff_folded = {}
    for d, recs in ff["doc_records"].items():
        for r in recs:
            ff_folded.setdefault(ekey(r), set()).add(d)
    claimed_by = defaultdict(set)
    for r, ds in ff_folded.items():
        for d in ds & drawn:
            claimed_by[d].add(r)
    comp = json.load(open(beside("composition-claimed-20261213.json",
                                 f"{R}/composition-claimed-20261213.json")))
    gated = set(comp["gated"])

    data = json.load(open(beside("fireable/d1.json", f"{R}/fireable/d1.json")))
    entries = {}
    for r in (data if isinstance(data, list) else data["records"]):
        expr = r.get("expression")
        if not expr:
            continue
        key = r["form_id"] + (("::" + r["variant"]) if r.get("variant") else "")
        try:
            entries[ekey(key)] = parse(expr)
        except Exception as e:
            print("parse skip", key, e, flush=True)

    files = sorted(globmod.glob(args.legs))
    shards = [files[i::args.workers] for i in range(args.workers) if files[i::args.workers]]
    with Pool(len(shards)) as pool:
        parts = pool.map(load_spans, [(s, drawn) for s in shards])
    rec_units = {}
    for ru in parts:
        for rec, m in ru.items():
            dst = rec_units.setdefault(rec, {})
            for k, v in m.items():
                dst[k] = v

    def score(c, part):
        ga = gold_active if part == "ALL" else \
            {d for d in gold_active if split(d) == part}
        sel = c if part == "ALL" else {d for d in c if split(d) == part}
        tp = len(sel & ga); fp = len(sel - ga); fn = len(ga - sel)
        return {"tp": tp, "fp": fp, "fn": fn,
                "P": round(tp / (tp + fp), 4) if tp + fp else None,
                "R": round(tp / (tp + fn), 4)}

    def eval_docs(tree, units, ordered=False):
        out = set()
        for (d, si, ua, ub), spans in units.items():
            if ev(tree, spans, ordered):
                out.add(d)
        return out

    results = {}
    for rec, tree in sorted(entries.items()):
        hw = hops(tree)
        if not hw:
            continue
        if args.mode == "tighten" and max(hw) <= 2:
            continue
        if args.mode == "expand" and min(hw) >= 8:
            continue
        units = rec_units.get(rec, {})
        if not units:
            continue
        standing = eval_docs(tree, units)
        tt = tighten(tree) if args.mode == "tighten" else expand(tree)
        if tt == tree:
            continue
        tight = eval_docs(tt, units)
        vname0 = "tightened" if args.mode == "tighten" else "expanded"
        variants = {vname0: tight}
        if args.mode == "tighten" and all(h >= 2 for h in hw):
            variants["tightened_ordered"] = eval_docs(tt, units, ordered=True)
        row = {"max_hop": max(hw), "standing_docs_eval": len(standing),
               "per_form": {"standing": {p: score(standing, p) for p in ("DEV", "OOS", "ALL")}}}
        for vname, vdocs in variants.items():
            if args.mode == "tighten":
                lost = standing - vdocs
                true_loss = {d for d in lost if claimed_by[d] <= {rec}}
                new_stack = gated - true_loss
            else:
                gained = vdocs - standing
                true_loss = set()
                new_stack = gated | gained
            row["per_form"][vname] = {p: score(vdocs, p) for p in ("DEV", "OOS", "ALL")}
            faces = {p: {"before": score(gated, p), "after": score(new_stack, p)}
                     for p in ("DEV", "OOS", "ALL")}
            dev, oos = faces["DEV"], faces["OOS"]
            if args.mode == "tighten":
                selected = (dev["after"]["fp"] < dev["before"]["fp"]
                            and dev["after"]["tp"] == dev["before"]["tp"])
                adopted = bool(selected and oos["after"]["tp"] == oos["before"]["tp"]
                               and oos["after"]["fp"] <= oos["before"]["fp"])
            else:
                # expansion kept only where pure-Pareto: TP gain
                # with FP held, on the stack face, both halves
                selected = (dev["after"]["tp"] > dev["before"]["tp"]
                            and dev["after"]["fp"] <= dev["before"]["fp"])
                adopted = bool(selected and oos["after"]["tp"] > oos["before"]["tp"]
                               and oos["after"]["fp"] <= oos["before"]["fp"])
            row[vname] = {"stack_faces": faces, "selected_dev": selected,
                          "adopted": adopted, "true_loss": len(true_loss)}
            print(f"{rec} {vname}: stack DEV FP {dev['before']['fp']}->{dev['after']['fp']} "
                  f"TP {dev['before']['tp']}->{dev['after']['tp']} | OOS FP "
                  f"{oos['before']['fp']}->{oos['after']['fp']} TP "
                  f"{oos['before']['tp']}->{oos['after']['tp']} | sel {selected} adopt {adopted}",
                  flush=True)
        results[rec] = row
    json.dump({"basis": "legs-span expression evaluation; tightening "
                        "w -> max(2, w-2) on every hop; stack faces on the "
                        "struck gated set, overlap honored",
               "results": results}, open(args.out, "w"), indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
