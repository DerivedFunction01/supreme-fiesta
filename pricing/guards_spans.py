#!/usr/bin/env python3
"""Lane 09 guard account, pass 1: standalone-base guards priced.

Owner commission (2026-11-29): the standalone bases (option, forward,
derivative + the generator's ambiguous bases lock/cap/floor/put/call/
hedge) mostly fire as FP/noise; separate the valid sense from the
invalid ones with regex guards — acct-cik's exclusion apparatus
inherited under the convergence rule, programme-grown guards named as
such. Priced per (base x class x era) on lane 03's harness surfaces:
the fixed panel's 106 decoded spans with per-span gold labels
(bakeoff_labels_a/b), plus occurrence mass over both held body stores
joined to the register by accession.

An occurrence is a standalone base token. A guard strips an occurrence
when it fires on it ('occ' guards must overlap the token; 'win' guards
fire anywhere in the +-200-char window). A span is kept for a base if
any occurrence survives all guards; stripped if every occurrence is
guarded. Gold valid = present_use.
"""
import csv, json, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path



HERE = Path(__file__).resolve().parent
WIN = 200

BASES = ["option", "forward", "derivative", "lock", "cap", "floor", "put", "call", "hedge"]
BASE_RE = {b: re.compile(rf"\b{b}s?\b", re.I) for b in BASES}

# (guard_id, bases, provenance, kind, pattern)
G = []
def guard(gid, bases, prov, kind, pat):
    G.append((gid, bases, prov, kind, re.compile(pat, re.I)))

# ---- inherited from acct-cik's exclusion apparatus ----
guard("inh_fls", ["forward"], "inherited: exclusion_regex FORWARD_LOOKING", "occ",
      r"forward[-\s]looking")
guard("inh_verb_forward", ["forward"], "inherited: NON_DERIVATIVE other_terms verb forms", "occ",
      r"(?:look|looked|looking|bring|brought|bringing|go|going|gone|carry|carrying|carried|step|stepping|stepped|fast|straight|put|puts|move|moving|moved)\s+forwards?\b")
guard("inh_particle_verb", ["forward", "call", "put", "lock", "cap"], "inherited: NON_DERIVATIVE other_terms particle verbs", "occ",
      r"\b(?:swap|forward|call|put|lock|cap)s?\s+(?:the|a|an|out|off|up)\b")
guard("inh_npns", ["forward"], "inherited: cp_regex NPNS_KEYWORDS", "win",
      r"normal purchases and normal sales|\bNPNS\b|own[-\s]use|physical(?:ly)?\s+(?:delivery|settlement)|normal\s+purchase")
guard("inh_nonderiv_inst", ["option"], "inherited: NON_DERIVATIVE placeholders (stock option)", "occ",
      r"(?:stock|share|employee|incentive|non[-\s]?qualified)\s+options?\b")
guard("inh_warrants_naked", ["option"], "inherited: eq_regex naked options-and-warrants block", "occ",
      r"options?\s+and\s+warrants")
guard("inh_eq_comp", ["option"], "inherited: eq_regex EQUITY_COMP_KEYWORDS", "win",
      r"RSUs?\b|ESPP\b|SARs?\b|stock appreciation|employee stock|restricted stock|incentive plan|stock option plan|vesting|share[-\s]based compensation")
guard("inh_nonderiv_treat", ["derivative", "hedge"], "inherited: NON_DERIVATIVE_TREATMENT phrases", "win",
      r"not\s+(?:a\s+)?derivatives?\b|does\s+not\s+meet\s+the\s+definition\s+of\s+a\s+derivative|exception\s+from\s+derivative\s+accounting|not\s+considered\s+(?:to\s+be\s+)?derivative|derivative\s+(?:classification|accounting)\s+(?:does|did)\s+not\s+apply|no\s+bifurcation\s+(?:is\s+)?(?:required|needed)")
guard("inh_hedge_entity", ["hedge"], "inherited: NON_DERIVATIVE other_terms hedge funds/banks/providers", "occ",
      r"hedges?\s+(?:funds?|banks?|providers?)\b")
guard("inh_econ_hedge", ["hedge"], "inherited: NON_DERIVATIVE other_terms economic hedge", "occ",
      r"economic\s+hedg(?:e|es|ing)\b(?!\s+(?:instruments?|contracts?))")
# ---- programme-grown ----
guard("grw_opt_right", ["option"], "grown: contractual-right prose (pass-1 capability windows)", "occ",
      r"options?\s+to\s+(?:extend|renew|purchase|repay|prepay|terminate|cancel|buy|sell|redeem|accelerate|require)\b")
guard("grw_opt_pricing", ["option"], "grown: option-pricing-model context (pass-1 fv family)", "win",
      r"black[-\s]scholes|option[-\s]pricing|binomial|monte\s+carlo|expected volatility")
guard("grw_deriv_legal", ["derivative"], "grown: shareholder-derivative litigation sense", "occ",
      r"derivatives?\s+(?:suits?|actions?|litigation|claims?|proceedings?)\b|shareholder\s+derivative")
guard("grw_deriv_work", ["derivative"], "grown: copyright derivative-work sense", "occ",
      r"derivatives?\s+works?\b")
guard("grw_deriv_of", ["derivative"], "grown: generic 'a derivative of' sense", "occ",
      r"derivatives?\s+of\s+(?:the|a|an)\b")
guard("grw_lock_up", ["lock"], "grown+inherited: lock-up in NON_DERIV placeholders; lockbox grown", "occ",
      r"lock[-\s]?up\b|lockbox")
guard("grw_cap_mkt", ["cap"], "grown: market-cap / cap-rate / cap-and-trade senses", "occ",
      r"market\s+caps?\b|caps?\s+rate\b|cap[-\s]and[-\s]trade")
guard("grw_cap_limit", ["cap"], "grown: contractual cap-on-amount sense", "occ",
      r"caps?\s+(?:on|of)\s+(?:the\s+)?(?:amount|fees?|costs?|liabilit\w+|damages|price)\b")
guard("grw_floor_plan", ["floor"], "grown: dealer floor-plan financing sense", "occ",
      r"floor\s*plan")
guard("grw_floor_space", ["floor"], "grown: building/trading floor sense", "occ",
      r"(?:first|second|third|ground|top|trading)\s+floors?\b|floors?\s+(?:of|in)\s+the\s+(?:building|facility)")
guard("grw_put_verb", ["put"], "grown: put verb phrases", "occ",
      r"puts?\s+(?:forth|in\s+place|into\s+effect|on\s+hold|off|out|up\s+for|together|down|at\s+risk)\b")
guard("grw_call_conf", ["call"], "grown: conference/earnings call sense", "occ",
      r"(?:conference|earnings|investor|telephone|quarterly|analyst)\s+calls?\b|calls?\s+(?:scheduled|held)\b")
guard("grw_call_feature", ["call"], "grown: issuer call/redemption feature sense", "occ",
      r"callable\b|calls?\s+(?:price|provision|premium|date|protection)\b")

GUARDS_BY_BASE = defaultdict(list)
for gid, bases, prov, kind, pat in G:
    for b in bases:
        GUARDS_BY_BASE[b].append((gid, prov, kind, pat))

def occurrences(text, base):
    return [(m.start(), m.end()) for m in BASE_RE[base].finditer(text)]

def guard_fires(text, occ, base):
    s, e = occ
    win = text[max(0, s - WIN): e + WIN]
    off = s - max(0, s - WIN)
    fired = []
    for gid, prov, kind, pat in GUARDS_BY_BASE[base]:
        for m in pat.finditer(win):
            if kind == "win" or (m.start() <= off + (e - s) and m.end() >= off):
                fired.append(gid)
                break
    return fired

def main():
    spans = json.loads((HERE / "spans.json").read_text())
    labels = {}
    for fn in ("labels_a.json", "labels_b.json"):
        for row in json.loads((HERE / fn).read_text()):
            labels[row["span_key"]] = row["gold_label"]
    # ---- span pricing ----
    span_out = {}
    for base in BASES:
        cells = defaultdict(Counter)   # (cls, era) -> Counter(kept_PU, kept_non, strip_PU, strip_non)
        guard_spans = defaultdict(Counter)  # guard -> gold Counter over spans it fired in
        n_spans = 0
        for sp in spans:
            text = sp["excerpt"]
            occs = occurrences(text, base)
            if not occs:
                continue
            gold = labels.get(sp["span_key"])
            if gold is None:
                continue
            n_spans += 1
            era = "pre2001" if int(sp["fy"]) < 2001 else "post2001"
            kept = False
            fired_here = set()
            for occ in occs:
                f = guard_fires(text, occ, base)
                if f:
                    fired_here.update(f)
                else:
                    kept = True
            cell = cells[(sp["cls"], era)]
            cell[("kept" if kept else "strip") + ("_PU" if gold == "present_use" else "_non")] += 1
            for gid in fired_here:
                guard_spans[gid][gold] += 1
        span_out[base] = {
            "spans_with_base": n_spans,
            "cells": {f"{c}|{e}": dict(v) for (c, e), v in sorted(cells.items())},
            "guard_span_gold": {g: dict(v) for g, v in sorted(guard_spans.items())},
        }
    (HERE / "guards-pass1-spans.json").write_text(json.dumps(span_out, indent=1))
    print("WROTE guards-pass1-spans.json", flush=True)
    (HERE / "guards-spansonly-data.json").write_text(json.dumps({"span_pricing": span_out, "guard_provenance": {gid: prov for gid, _, prov, _, _ in G}}, indent=1))
    print("SPANS-ONLY FORM: body mass deferred (venue body stores trimmed; upload route degraded)")
    return
    # ---- body mass (v2 form: register filings only, first-fire attribution) ----
    reg = {}
    with open(HERE / "knowns.csv") as fh:
        for row in csv.DictReader(fh):
            reg.setdefault(row["accession"], set()).add(row["state"])
    body_out = {b: {"docs": 0, "occ": 0, "kept_occ": 0,
                    "guards": defaultdict(lambda: {"docs": 0, "occ": 0}),
                    "filings_all_stripped": 0, "filings_any_kept": 0,
                    "allstrip_active": 0, "allstrip_nonactive": 0,
                    "anykeep_active": 0, "anykeep_nonactive": 0,
                    "specimens": defaultdict(list)} for b in BASES}
    dctx = zstandard.ZstdDecompressor()
    for dbname in ("fixture.sqlite", "pre2001.sqlite"):
        con = sqlite3.connect(f"file:{HERE / dbname}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        cases = con.execute("SELECT accession, form, filing_date, report_date, body_sha256 FROM cases").fetchall()
        for case in cases:
            if case["accession"] not in reg:
                continue
            blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                               (case["body_sha256"],)).fetchone()
            if not blob:
                continue
            text = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024).decode("utf-8", "replace")
            states = reg.get(case["accession"], set())
            active = "ACTIVE_YE" in states
            for base in BASES:
                occs = occurrences(text, base)
                if not occs:
                    continue
                bo = body_out[base]
                bo["docs"] += 1
                bo["occ"] += len(occs)
                any_kept = False
                fired_doc = set()
                for occ in occs[:400]:
                    f = guard_fires(text, occ, base)[:1]
                    if f:
                        for gid in f:
                            bo["guards"][gid]["occ"] += 1
                            fired_doc.add(gid)
                            if len(bo["specimens"][gid]) < 3:
                                s, e = occ
                                bo["specimens"][gid].append({
                                    "accession": case["accession"],
                                    "window": re.sub(r"\s+", " ", text[max(0, s - 120): e + 120])})
                    else:
                        bo["kept_occ"] += 1
                        any_kept = True
                for gid in fired_doc:
                    bo["guards"][gid]["docs"] += 1
                if any_kept:
                    bo["filings_any_kept"] += 1
                    bo["anykeep_active" if active else "anykeep_nonactive"] += 1
                else:
                    bo["filings_all_stripped"] += 1
                    bo["allstrip_active" if active else "allstrip_nonactive"] += 1
        con.close()
    for b in BASES:
        body_out[b]["guards"] = {g: v for g, v in sorted(body_out[b]["guards"].items())}
        body_out[b]["specimens"] = {g: v for g, v in sorted(body_out[b]["specimens"].items())}
    out = {"span_pricing": span_out, "body_mass": body_out,
           "guard_provenance": {gid: prov for gid, _, prov, _, _ in G}}
    (HERE / "guards-pass2-data.json").write_text(json.dumps(out, indent=1))
    print("WROTE guards-pass2-data.json")
    for b in BASES:
        sp = span_out[b]
        tot = Counter()
        for v in sp["cells"].values():
            tot.update(v)
        print(f"{b}: spans={sp['spans_with_base']} kept PU/non={tot['kept_PU']}/{tot['kept_non']} strip PU/non={tot['strip_PU']}/{tot['strip_non']} bodydocs={body_out[b]['docs']} occ={body_out[b]['occ']} kept_occ={body_out[b]['kept_occ']}")

if __name__ == "__main__":
    sys.exit(main())
