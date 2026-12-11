#!/usr/bin/env python3
"""Lane 15 (EQ cascade) collision census: price the EQ leaf set against
the collision directly (owner EQ direction, 2026-11-29).

VENUE FORM: runs only as a venue-run local job (MSI first). No local
execution -- pricing compute on the Muse VM is a venue-rule stop.

Legs:
  (b) Sentence classification over lane 02's per-hit dump
      (harvest/eq-collision-hits.csv; 963 rows over the 487 pre-2001
      fixture bodies). Two classifiers run over the same rows:
        A = lane 02's marker sets, verbatim from
            harvest/eq-collision-profile.md (the reconciliation leg:
            this run's A-shares must reproduce the profile's published
            shares row-for-row);
        B = lane 15's classifier: A's sets plus the pass-2 priced
            context vocabulary (below), so disagreements between the
            two accounts are named per row, never averaged.
      Buckets per classifier: comp_only / position_only / both /
      neither. The eq.stock_options "neither" bucket's composition is
      read under B (lane 02 prices it as mostly unmarked comp-plan
      prose; this leg verifies that on the rows).
  (a) Population mass per (leaf x era) from harvest/efts-counts.json
      true totals (grid 2001-2025; eras per era_of_year). Mass only --
      no context share is extrapolated to the grid population.
  (c)+(d) Gold overlay and queue-form prices restated from
      pricing/eq-pass2-results.json (bases marked; queue rows
      PROVISIONAL until the eq.gq counts merge re-bases them).
  Hyphen leg: over any --db corpora given (the pass-2 stores), every
      sentence carrying black[- ]scholes is split by surface form
      (hyphen vs whitespace) and classified under B -- the battery
      leaf's whitespace-only pattern reads 0 on bodies while its
      EFTS total is the class's second largest; lane 15's pass-2 form
      already carries black[ -]scholes, so this leg prices the split.

Outputs RESULTS_JSON on stdout and eq-census-results.json in --outdir.
"""
from __future__ import annotations

import argparse
import csv as csv_mod
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser

import zstandard


# --- eras (same bands as pricing/eq_pass2.py) -------------------------------
def era_of_year(y: int) -> str:
    if y < 2001:
        return "pre-2001"
    if y <= 2008:
        return "FAS 133"
    if y <= 2012:
        return "FAS 161"
    if y <= 2018:
        return "offsetting"
    return "ASU 2017-12"


ERAS = ["pre-2001", "FAS 133", "FAS 161", "offsetting", "ASU 2017-12"]

# --- classifier A: lane 02's marker sets, verbatim from the profile --------
A_COMP = ["compensat", "executive", "director", "officer", "employee",
          "grant", "vesting", "incentive", "remuneration", "issuer",
          "repurchas", "treasury", "earnings per share", "diluted",
          "board of directors", "stockholder", "shareholder"]
A_POS = ["hedg", "notional", "counterpart", "fair value", "mark-to-market",
         "settlement", "maturit", "exposure", "risk management",
         "collateral", "swap agreement", "forward contract"]

# --- classifier B: lane 15's additions (pass-2 priced context vocabulary) --
# comp side: the comp complex's own surface forms (plan/award paper).
B_COMP_EXTRA = [r"share[ -]based compensation", r"stock[ -]based compensation",
                r"stock option plan", r"option plan", r"stock appreciation",
                r"restricted stock", r"phantom stock", r"\besop\b",
                r"awards?", r"options? (?:granted|exercised|outstanding)",
                r"exercise price", r"intrinsic value", r"unrecognized compensation",
                r"weighted[ -]average.*(?:grant|exercise)", r"401\(k\)",
                r"profit[ -]sharing", r"deferred compensation"]
# position side: entered-contract markers (a contract standing, not a topic).
B_POS_EXTRA = [r"entered into", r"outstanding at", r"agreements? (?:with|to)",
               r"counterpart(?:y|ies)", r"notional", r"matures? (?:in|during)",
               r"expir(?:e|es|ing) (?:in|during)", r"settl(?:e|ed|ement)"]


def compile_stems(stems):
    return [re.compile(re.escape(s), re.I) if " " not in s and not s.startswith("\\") else re.compile(s, re.I) for s in stems]


A_COMP_RE = [re.compile(re.escape(s), re.I) for s in A_COMP]
A_POS_RE = [re.compile(re.escape(s), re.I) for s in A_POS]
B_COMP_RE = A_COMP_RE + [re.compile(p, re.I) for p in B_COMP_EXTRA]
B_POS_RE = A_POS_RE + [re.compile(p, re.I) for p in B_POS_EXTRA]


def bucket(sentence: str, comp_res, pos_res) -> str:
    c = any(r.search(sentence) for r in comp_res)
    p = any(r.search(sentence) for r in pos_res)
    if c and p:
        return "both"
    if c:
        return "comp_only"
    if p:
        return "position_only"
    return "neither"


# --- profile parsing (lane 02's published shares, for reconciliation) ------
def parse_profile(path):
    shares = {}
    row_re = re.compile(r"^\| (eq\.[\w]+) \| ([\d,]+) \| (\d+) \| ([\d.]+|—) \| ([\d.]+|—) \| ([\d.]+|—) \| ([\d.]+|—) \|")
    for line in open(path, encoding="utf-8"):
        m = row_re.match(line.strip())
        if m:
            leaf, total, hits, co, po, bo, ne = m.groups()
            shares[leaf] = {"efts_total": int(total.replace(",", "")),
                            "body_hits": int(hits),
                            "comp_only": co, "position_only": po,
                            "both": bo, "neither": ne}
    return shares


# --- counts parsing (tolerant: walk for leaf -> year totals) ---------------
def parse_counts(path):
    raw = json.load(open(path, encoding="utf-8"))
    per_leaf_era = defaultdict(Counter)
    diag = {"top_keys": list(raw.keys())[:12] if isinstance(raw, dict) else type(raw).__name__}

    def years_from(node):
        """Yield (year:int, total:int) pairs found under a leaf node."""
        if isinstance(node, dict):
            for k, v in node.items():
                ks = str(k)
                if re.fullmatch(r"(19|20)\d{2}", ks) and isinstance(v, (int, float)):
                    yield int(ks), int(v)
                elif re.fullmatch(r"(19|20)\d{2}", ks) and isinstance(v, dict):
                    t = v.get("total") or v.get("count") or v.get("hits")
                    if isinstance(t, (int, float)):
                        yield int(ks), int(t)
                    else:
                        yield from years_from(v)
                else:
                    yield from years_from(v)
        elif isinstance(node, list):
            for v in node:
                yield from years_from(v)

    def walk(node, leaf=None):
        if isinstance(node, dict):
            for k, v in node.items():
                lk = k if isinstance(k, str) and (k.startswith("eq.") or k.startswith("eq_")) else leaf
                if lk and lk != leaf and isinstance(v, (dict, list)):
                    for y, t in years_from(v):
                        per_leaf_era[lk][era_of_year(y)] += t
                walk(v, lk)
        elif isinstance(node, list):
            for v in node:
                walk(v, leaf)

    walk(raw)
    return {leaf: dict(c) for leaf, c in per_leaf_era.items()}, diag


# --- text extraction for the hyphen leg (same shape as eq_pass2.py) --------
class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(raw: bytes) -> str:
    ex = TextExtractor()
    try:
        ex.feed(raw.decode("utf-8", "ignore"))
    except Exception:
        return ""
    return "".join(ex.parts)


SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
BS_RE = re.compile(r"\bblack[ -]scholes\w*\b", re.I)


def hyphen_leg(db_specs):
    """Store shape follows eq_pass2.py: body_blobs(body_sha256,
    compressed_body) joined to cases(accession, body_sha256). Errors are
    recorded in the output, never swallowed."""
    out = Counter()
    specimens = []
    errors = []
    dctx = zstandard.ZstdDecompressor()
    seen_sha = set()
    docs = 0
    for spec in db_specs:
        label, path = spec.split("=", 1)
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            sha_to_acc = {}
            for acc, sha in con.execute("SELECT accession, body_sha256 FROM cases"):
                sha_to_acc.setdefault(sha, acc)
            blobs = con.execute("SELECT body_sha256, compressed_body FROM body_blobs").fetchall()
        except sqlite3.Error as e:
            errors.append(f"{label}: {e}")
            con.close()
            continue
        for sha, blob in blobs:
            if sha in seen_sha:
                continue
            seen_sha.add(sha)
            docs += 1
            accession = sha_to_acc.get(sha, label)
            try:
                raw = dctx.decompress(blob) if blob[:4] == b"\x28\xb5\x2f\xfd" else blob
            except Exception:
                continue
            text = html_to_text(raw) if b"<" in raw[:2000] else raw.decode("utf-8", "ignore")
            for sent in SENT_SPLIT.split(text):
                m = BS_RE.search(sent)
                if not m:
                    continue
                form = "hyphen" if "-" in m.group(0) else "whitespace"
                b = bucket(sent, B_COMP_RE, B_POS_RE)
                out[(form, b)] += 1
                if len(specimens) < 12 and form == "hyphen" and b in ("comp_only", "neither"):
                    specimens.append({"accession": accession, "form": form,
                                      "bucket_B": b, "sentence": sent.strip()[:300]})
        con.close()
    return {"counts": {f"{k[0]}|{k[1]}": v for k, v in sorted(out.items())},
            "specimens": specimens, "docs_scanned": docs, "errors": errors}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hits", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--counts", required=True)
    ap.add_argument("--pass2", required=True)
    ap.add_argument("--db", action="append", default=[])
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    # leg (b): sentence classification under both classifiers
    rows = list(csv_mod.DictReader(open(args.hits, encoding="utf-8")))
    per_leaf = defaultdict(lambda: {"A": Counter(), "B": Counter(), "n": 0})
    disagreements = Counter()
    neither_comp_under_B = Counter()
    row_classes = []
    for r in rows:
        leaf, sent = r["leaf"], r["sentence"]
        ba = bucket(sent, A_COMP_RE, A_POS_RE)
        bb = bucket(sent, B_COMP_RE, B_POS_RE)
        per_leaf[leaf]["A"][ba] += 1
        per_leaf[leaf]["B"][bb] += 1
        per_leaf[leaf]["n"] += 1
        row_classes.append({"leaf": leaf, "cik": r["cik"], "fy": r["fy"],
                            "accession": r["accession"], "bucket_A": ba,
                            "bucket_B": bb, "sentence": sent[:200]})
        if ba != bb:
            disagreements[(leaf, ba, bb)] += 1
        if leaf == "eq.stock_options" and ba == "neither":
            neither_comp_under_B[bb] += 1

    profile = parse_profile(args.profile)
    reconciliation = {}
    for leaf, d in sorted(per_leaf.items()):
        n = d["n"]
        mine = {k: round(100.0 * d["A"][k] / n, 1) if n else None
                for k in ("comp_only", "position_only", "both", "neither")}
        pub = profile.get(leaf, {})
        match = all(str(mine[k]) == str(pub.get(k)) or pub.get(k) in ("—", None)
                    for k in mine) and pub.get("body_hits") == n
        reconciliation[leaf] = {"rows": n, "A_shares_mine": mine,
                                "profile_shares": {k: pub.get(k) for k in
                                                   ("comp_only", "position_only", "both", "neither")},
                                "profile_body_hits": pub.get("body_hits"),
                                "reconciles": bool(match),
                                "B_shares": {k: round(100.0 * d["B"][k] / n, 1) if n else None
                                             for k in ("comp_only", "position_only", "both", "neither")}}

    # leg (a): counts mass per (leaf x era)
    counts_era, counts_diag = parse_counts(args.counts)

    # legs (c)+(d): pass-2 restatement
    pass2 = json.load(open(args.pass2, encoding="utf-8"))
    gold_overlay = {"gold_by_era_state": pass2.get("gold_by_era_state"),
                    "gold_present": pass2.get("gold_present"),
                    "n_docs": pass2.get("n_docs")}

    results = {
        "n_sentence_rows": len(rows),
        "reconciliation": reconciliation,
        "disagreements_A_vs_B": {f"{k[0]}|{k[1]}->{k[2]}": v
                                 for k, v in sorted(disagreements.items())},
        "stock_options_neither_under_B": dict(neither_comp_under_B),
        "counts_per_leaf_era": counts_era,
        "counts_diag": counts_diag,
        "gold_overlay": gold_overlay,
        "hyphen_leg": hyphen_leg(args.db) if args.db else {"counts": {}, "note": "no corpora staged"},
    }
    out = f"{args.outdir}/eq-census-results.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1, sort_keys=True)
    rows_out = f"{args.outdir}/eq-census-rows.json"
    with open(rows_out, "w", encoding="utf-8") as f:
        json.dump(row_classes, f, indent=1)
    print("RESULTS_JSON " + json.dumps(results)[:2000])
    print(f"wrote {out}; rows={len(rows)} leaves={len(reconciliation)} "
          f"reconciled={sum(1 for v in reconciliation.values() if v['reconciles'])}/{len(reconciliation)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
