#!/usr/bin/env python3
"""Lane 04, pass 4 — the tiered cascade on the coordinator's Tier-2 pick.

The pick (coordinator, 2026-11-29): Tier-2 gate of record = C &
>=2-anchors w35 (precision gate), C & any-anchor w20 retained
beneath it as the recall tier, carrier C as the recall floor. Pass 4
prices that tiered form as a cascade (each doc assigned to the
highest tier it reaches), profiles the decision-stage separation of
the carrier's INACTIVE fires against the tiers, prices lane 03's
"rate swaps" candidate as a combination input, and prices the
pre-2001 tree (designated excluded) on lane 02's pre-2001 store if
the venue holds it. Forms are pass 1's, imported from ir_pass3.
Venue fire only.
"""
from __future__ import annotations
import csv, json, os, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import zstandard

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import ir_pass3 as p3  # form tables + helpers, pass 1 definitions

SCRIPT_DIR = Path(__file__).resolve().parent
REPO = SCRIPT_DIR.parent

def _first(cands):
    for c in cands:
        if c and Path(c).exists():
            return Path(c)
    return None

FIXTURE_DB = _first([os.environ.get("IR_FIXTURE_DB"), SCRIPT_DIR / "fixture.sqlite", Path.cwd() / "fixture.sqlite"])
PANEL_CSV = _first([SCRIPT_DIR / "derivatives_data.csv", REPO / "data/oracle/derivatives_data.csv", Path.cwd() / "derivatives_data.csv"])
REGISTER_CSV = _first([SCRIPT_DIR / "knowns.csv", REPO / "register/knowns.csv", Path.cwd() / "knowns.csv"])
MANIFEST_CSV = _first([SCRIPT_DIR / "pre2001-manifest.csv", REPO / "harvest/pre2001-manifest.csv", Path.cwd() / "pre2001-manifest.csv"])
OUT_JSON = Path(os.environ.get("IR_OUT", SCRIPT_DIR / "ir-pass4-data.json"))
ANCH20 = p3.ANCHORS20
ANCH35 = [f"n_swap_{a}_w35" for a in ("notional", "designated", "fairvalue", "outstanding")]
ANCH35_XD = [f"n_swap_{a}_w35" for a in ("notional", "fairvalue", "outstanding")]  # designated excluded
ANCH20_XD = [f"n_swap_{a}_w20" for a in ("notional", "fairvalue", "outstanding")]

def load_refs():
    panel = {}
    with open(PANEL_CSV) as fh:
        for r in csv.DictReader(fh):
            if r["ir_user"] in ("0", "1") and r["year"]:
                panel[(int(r["cik"]), int(r["year"]))] = int(r["ir_user"])
    register = {}
    n_rows = 0
    with open(REGISTER_CSV) as fh:
        for r in csv.DictReader(fh):
            n_rows += 1
            if r["risk_class"] != "ir":
                continue
            st = r["state"]
            state = ("ACTIVE_YE" if st.startswith("ACTIVE_YE") else "INACTIVE" if st.startswith("INACTIVE")
                     else "EXITED_YE" if st.startswith("EXITED_YE") else "UNRESOLVED")
            register[r["accession"]] = {"state": state, "cik": int(r["cik"]), "fy": int(r["fiscal_year"])}
    return panel, register, n_rows

def scan_store(db_path, panel, register):
    """Return (doc_meta, doc_fired, failures) over one fixture store."""
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute("SELECT accession, form, report_date, body_sha256 FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()
    doc_meta, doc_fired, failures = {}, {}, []
    extra_phrases = {"ph_rateswap": p3.P("rate", ["swap", "swaps"])}
    for idx, case in enumerate(cases):
        if idx % 250 == 0:
            print(f"scan {db_path.name}: {idx}/{len(cases)}", flush=True)
        acc = case["accession"]
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?", (case["body_sha256"],)).fetchone()
        if blob is None:
            failures.append(acc); continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        except Exception:
            failures.append(acc); continue
        toks = p3.TOKEN_RE.findall(p3.html_to_text(raw).lower())
        cik = int(acc.split("-")[0]); fy = int((case["report_date"] or "0000")[:4])
        doc_meta[acc] = {"cik": cik, "fy": fy, "era": p3.era_of(fy), "form": case["form"],
                         "panel_ir": panel.get((cik, fy)), "register": register.get(acc, {}).get("state")}
        fired = set()
        for name, spec in list(p3.PHRASES.items()) + list(extra_phrases.items()):
            if p3.phrase_positions(toks, spec):
                fired.add(name)
        for name, words in p3.TERMS.items():
            if any(t in words for t in toks):
                fired.add(name)
        spans = {op: p3.operand_positions(toks, spec) for op, spec in p3.OPERANDS.items()}
        for name, a, b, w in p3.NEARS:
            if p3.near_fires(spans[a], spans[b], w):
                fired.add(name)
        doc_fired[acc] = fired
    return doc_meta, doc_fired, failures

def price(docset, doc_meta):
    tp = sum(1 for a in docset if doc_meta[a]["panel_ir"] == 1)
    fp = sum(1 for a in docset if doc_meta[a]["panel_ir"] == 0)
    fn = sum(1 for a, m in doc_meta.items() if a not in docset and m["panel_ir"] == 1)
    reg = Counter()
    for a, m in doc_meta.items():
        if m["register"]:
            reg[(m["register"], a in docset)] += 1
    return {"docs": len(docset),
            "panel": {"tp": tp, "fp": fp, "fn": fn,
                      "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                      "recall": round(tp / (tp + fn), 4) if tp + fn else None},
            "register": {f"{k[0]}|{'fired' if k[1] else 'silent'}": v for k, v in sorted(reg.items())}}

def main():
    panel, register, n_reg_rows = load_refs()
    doc_meta, doc_fired, failures = scan_store(FIXTURE_DB, panel, register)
    U = lambda *names: set().union(*[ {a for a, f in doc_fired.items() if n in f} for n in names]) if names else set()
    C = U("n_ir_swap_w6") | U("ph_irs")
    any20 = U(*ANCH20); any35 = U(*ANCH35)
    ge2_35 = {a for a, f in doc_fired.items() if len(f & set(ANCH35)) >= 2}
    ge2_20 = {a for a, f in doc_fired.items() if len(f & set(ANCH20)) >= 2}
    T2P = C & ge2_35            # precision tier (gate of record)
    T2R = C & any20             # recall tier beneath
    RS = U("ph_rateswap")
    out = {"n_docs": len(doc_meta), "failures": failures, "register_csv_rows": n_reg_rows,
           "register_ir_keys": len(register)}

    # --- the tiered cascade ---------------------------------------------
    def tier_of(a):
        if a in T2P: return "precision"
        if a in T2R: return "recall"
        if a in C: return "floor"
        return "silent"
    tiers = {}
    for tname, tset in (("precision (C & >=2-anchors w35)", T2P), ("recall (C & any-anchor w20)", T2R),
                        ("floor (C)", C), ("cascade cum: precision", T2P),
                        ("cascade cum: + recall tier", T2P | T2R), ("cascade cum: + floor (= C)", C)):
        tiers[tname] = price(tset, doc_meta)
    out["tiers"] = tiers
    # per-doc tier for joined docs
    joined = {}
    for a, m in doc_meta.items():
        if m["register"] or m["panel_ir"] is not None:
            joined[a] = {**m, "tier": tier_of(a),
                         "anchors20": sorted(doc_fired[a] & set(ANCH20)),
                         "anchors35": sorted(doc_fired[a] & set(ANCH35))}
    out["joined_tiers"] = joined
    # tier composition: docs whose HIGHEST tier is each level, by truth
    highest = Counter()
    for a, m in doc_meta.items():
        t = tier_of(a)
        lab = m["register"] or (f"panel{m['panel_ir']}" if m["panel_ir"] is not None else "unjoined")
        highest[(t, lab)] += 1
    out["highest_tier_by_truth"] = {f"{k[0]}|{k[1]}": v for k, v in sorted(highest.items())}

    # --- decision-stage separation: carrier INACTIVE fires ---------------
    sep = []
    for a, m in doc_meta.items():
        if m["register"] == "INACTIVE" and a in C:
            sep.append({"acc": a, "cik": m["cik"], "fy": m["fy"], "era": m["era"], "tier": tier_of(a),
                        "anchors20": sorted(doc_fired[a] & set(ANCH20)),
                        "anchors35": sorted(doc_fired[a] & set(ANCH35))})
    out["carrier_inactive_separation"] = sorted(sep, key=lambda r: r["fy"])
    panel0_C = [a for a, m in doc_meta.items() if m["panel_ir"] == 0 and a in C]
    out["panel0_in_carrier"] = {"n": len(panel0_C),
        "by_highest_tier": dict(Counter(tier_of(a) for a in panel0_C))}

    # --- "rate swaps" candidate ------------------------------------------
    out["rate_swaps"] = {
        "alone": price(RS, doc_meta), "C & rs": price(C & RS, doc_meta),
        "rs & any-anchor20": price(RS & any20, doc_meta), "rs & >=2-anchors35": price(RS & ge2_35, doc_meta),
        "C | rs": price(C | RS, doc_meta), "(C | rs) & any-anchor20": price((C | RS) & any20, doc_meta),
        "(C | rs) & >=2-anchors35": price((C | RS) & ge2_35, doc_meta)}

    # --- pre-2001 tree (designated excluded) ------------------------------
    pre = {"ran": False}
    cands = [os.environ.get("IR_PRE2001_DB"), SCRIPT_DIR / "pre2001-fixture.sqlite", Path.cwd() / "pre2001-fixture.sqlite"]
    db = _first([c for c in cands if c])
    if db is None and os.environ.get("IR_PRE2001_CANDIDATES"):
        # run.sh passes a newline list of venue sqlite files; pick the one
        # whose cases overlap the manifest accessions
        man_acc = set()
        if MANIFEST_CSV:
            with open(MANIFEST_CSV) as fh:
                for r in csv.DictReader(fh):
                    man_acc.add(r.get("accession") or r.get("Accession") or "")
        for cand in os.environ["IR_PRE2001_CANDIDATES"].split("\n"):
            cand = cand.strip()
            if not cand or not Path(cand).exists():
                continue
            try:
                cc = sqlite3.connect(f"file:{cand}?mode=ro", uri=True)
                accs = {r[0] for r in cc.execute("SELECT accession FROM cases LIMIT 600")}
                cc.close()
                if len(accs & man_acc) >= 100:
                    db = Path(cand); break
            except Exception:
                continue
    if db is not None:
        m2, f2, fail2 = scan_store(db, panel, register)
        U2 = lambda *names: set().union(*[ {a for a, f in f2.items() if n in f} for n in names]) if names else set()
        C2 = U2("n_ir_swap_w6") | U2("ph_irs")
        any20x = U2(*ANCH20_XD); any35x = U2(*ANCH35_XD)
        ge2_35x = {a for a, f in f2.items() if len(f & set(ANCH35_XD)) >= 2}
        not20 = U2("n_swap_notional_w20")
        tree = {"C": price(C2, m2), "C & notional w20": price(C2 & not20, m2),
                "C & any-anchor-xd w20": price(C2 & any20x, m2), "C & any-anchor-xd w35": price(C2 & any35x, m2),
                "C & >=2-anchors-xd w35": price(C2 & ge2_35x, m2),
                "C & designated w20 (excluded anchor, for the record)": price(C2 & U2("n_swap_designated_w20"), m2)}
        perfy = {}
        for fy in sorted({m["fy"] for m in m2.values()}):
            sub = {a: m for a, m in m2.items() if m["fy"] == fy}
            subC = {a for a in C2 if a in sub}
            subN = {a for a in (C2 & not20) if a in sub}
            perfy[str(fy)] = {"docs": len(sub), "C": price(subC, sub), "C & notional w20": price(subN, sub)}
        pre = {"ran": True, "db": str(db), "n_docs": len(m2), "failures": fail2, "tree": tree, "per_fy": perfy}
    out["pre2001"] = pre

    with open(OUT_JSON, "w") as fh:
        json.dump(out, fh, indent=1)
    print("tiers:", json.dumps({k: (v["docs"], v["panel"]) for k, v in tiers.items()}))
    print("carrier INACTIVE separation:", len(out["carrier_inactive_separation"]))
    print("rate swaps:", json.dumps({k: (v["docs"], v["panel"]) for k, v in out["rate_swaps"].items()}))
    print("pre2001 ran:", pre["ran"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
