#!/usr/bin/env python3
"""Lane 12 pass-1 follow-on 1: body-firing pass (venue form).

Fires lane 12's pass-1 sets over held bodies — not over evidence text —
and prices each set per era x class against the register's gold heads.
This converts pass 1's evidence-cited prices (resolver-selected, ACTIVE
rates are ceilings) into body-firing prices.

Sets, fired as they compose in the acct-cik prefilter
(acct-cik-scout2/main/database_filter):

  HYPO_T1 / HYPO_T2 / HYPO_T3
      defs/hypo.py tier pattern hits (HYP_STRICT_REGEX / HYP_PHRASE_REGEX
      / HYP_SINGLE_REGEX) anywhere in the body.
  HYPO_NOISE8
      defs/hypo.is_hypothetical_noise(body) at its default threshold (8)
      — the function's own weighted composition (10/2/1).
  HYPO_SCORE_TG
      at least one paragraph earns NoiseReason.HYP_SCORE in the tagging
      stage (is_hypothetical_noise at threshold 2 on the masked
      sentence, prefilter_tagging.py tiers 1/5 — the as-composed form).
  SENS
      the "sensitivity analysis" phrase (a HYPOTHETICAL_PHRASES member,
      defs/hypo.py) anywhere in the body. acct-cik carries no standalone
      sensitivity-table detector (defs/table_definitions.py is a table
      formatter); the phrase is the homed form, stated as such.
  VAR_BARE
      at least one sentence matching the "value[- ]at[- ]risk" phrase
      (HYPOTHETICAL_PHRASES member) — the control.
  VAR_COMBO
      at least one VaR sentence that is anchor-dated AND book-
      referencing (pass 1's carried combination, operationalized at
      sentence level: anchor-dated = the sentence carries a year-end
      date form — "December 31", "year-end", "year end", or a month-day
      date — and any 4-digit year it names is the fiscal year;
      book-referencing = the sentence names derivative / position /
      holdings / portfolio / notional / instrument / securities).
  CPOLICY
      prefilter_tagging.COUNTERPARTY_REGEX hit anywhere in the body
      (the COUNTERPARTY_POLICY_TERMS surface; in composition this is
      what earns a sentence NoiseReason.CREDIT).
  CREDIT_NOISE
      at least one paragraph carries NoiseReason.CREDIT after the
      tagging stage.
  CREDITDQ
      at least one paragraph's final evidence reason out of the
      composed tagging -> evidence pipeline is
      EvidenceReason.CREDITDQ (mark_as_evidence tier 3: CREDIT noise
      survived AND a quant tag present, prefiltered_lib.py).
  CONTRACT_TG
      at least one paragraph earns NoiseReason.CONTRACT in the tagging
      stage (defs/contract.is_contractual_noise at threshold 2, the
      tagging-stage form).
  CONTRACT4
      defs/contract.is_contractual_noise(body) at its default
      threshold 4 (the prefilter_database hard-exclusion form).

Composition: per paragraph, the pipeline's own stage functions in
their production call form —
  prefilter_tagging.tag_paragraph(p, fy, is_nst_warr=convertible_ir(p),
      is_nst_conv=convertible_ir(p))
  prefilter_evidence.tag_paragraph(tagged, fy, same flags)
(prefilter_tagging.process_row / prefilter_evidence.process_row form;
the filing-level NST metadata flags are not held in these stores and
enter as False, stated here as a basis limit). Paragraph grain: the
R-S2 linearization's block units (p/div/li/headings break paragraphs;
tr/td/th/br break lines), fragments under 25 chars merged forward.
Stage 0 (prefilter_database's table extraction) is not re-run; the
held-body linearization is the programme's reading form (lane 11
zero-probe precedent over this same store).

Populations (staged copies beside the script win over repo paths):
  regbodies — scratch/regbodies.sqlite (222 cases, zstd body_blobs)
  store     — store/filings/<cik>-fy<year>/ body files
Scoring: register/knowns.csv heads (latest row per cik/fy/class in
file order). Eras: pre-2001 (FY<=2000), 2001-08, 2009-18, 2019+.

Run venue-side only (caller derivative-user:lane-12). No args.
Optional env: BODYFIRING_LIMIT (per-population body cap, for staged
test slices), BODYFIRING_WORKERS (default cpu-1, cap 8).
Outputs beside the script: bodyfiring-data.json, bodyfiring-results.md.
Nothing writes to the register.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _first_existing(*cands: Path) -> Path:
    for c in cands:
        if c.exists():
            return c
    return cands[-1]


DB = _first_existing(HERE / "regbodies.sqlite", REPO / "scratch" / "regbodies.sqlite")
KNOWNS = _first_existing(HERE / "knowns.csv", REPO / "register" / "knowns.csv")
STORE = _first_existing(HERE / "filings", REPO / "store" / "filings")
OUT_JSON = HERE / "bodyfiring-data.json"
OUT_MD = HERE / "bodyfiring-results.md"

CLASSES = ("ir", "fx", "cp", "cr", "eq")
SETS = (
    "HYPO_T1", "HYPO_T2", "HYPO_T3", "HYPO_NOISE8", "HYPO_SCORE_TG",
    "SENS", "VAR_BARE", "VAR_COMBO", "CPOLICY", "CREDIT_NOISE",
    "CREDITDQ", "CONTRACT_TG", "CONTRACT4",
)


def era_of(fy: int) -> str:
    if fy <= 2000:
        return "pre-2001"
    if fy <= 2008:
        return "2001-08"
    if fy <= 2018:
        return "2009-18"
    return "2019+"


ERAS = ("pre-2001", "2001-08", "2009-18", "2019+")


# --------------------------------------------------------------------------
# acct-cik filter home resolution + imports (worker-init safe)
# --------------------------------------------------------------------------

def find_filter_dir() -> Path:
    env = os.environ.get("ACCT_CIK_FILTER_DIR")
    cands = [
        Path(env) if env else None,
        HERE / "database_filter",
        REPO / "database_filter",
        REPO.parent / "acct-cik-scout2" / "main" / "database_filter",
        Path.home() / "workspace" / "acct-cik-scout2" / "main" / "database_filter",
    ]
    for c in cands:
        if c and (c / "defs" / "hypo.py").exists():
            return c
    raise SystemExit(
        "acct-cik database_filter home not found; set ACCT_CIK_FILTER_DIR"
    )


_G: dict = {}


def worker_init() -> None:
    fdir = find_filter_dir()
    if str(fdir) not in sys.path:
        sys.path.insert(0, str(fdir))
    import zstandard
    from defs.hypo import (
        HYP_PHRASE_REGEX,
        HYP_SINGLE_REGEX,
        HYP_STRICT_REGEX,
        is_hypothetical_noise,
    )
    from defs.contract import is_contractual_noise
    from defs.regex_lib import SENTENCE_SPLIT_PATTERN
    from defs.prefiltered_lib import (
        DEADWEIGHT_TOKEN,
        EVIDENCE_TOKEN,
        SKIP_TOKEN,
        EvidenceReason,
        convertible_ir,
    )
    import prefilter_tagging as tg
    import prefilter_evidence as ev

    _G.update(
        zstd=zstandard,
        hyp_strict=HYP_STRICT_REGEX,
        hyp_phrase=HYP_PHRASE_REGEX,
        hyp_single=HYP_SINGLE_REGEX,
        is_hypo_noise=is_hypothetical_noise,
        is_contract_noise=is_contractual_noise,
        sent_split=SENTENCE_SPLIT_PATTERN,
        tg_tag=tg.tag_paragraph,
        ev_tag=ev.tag_paragraph,
        cpolicy_regex=tg.COUNTERPARTY_REGEX,
        convertible_ir=convertible_ir,
        creditdq_value=EvidenceReason.CREDITDQ.value,
        skip_re=re.compile(re.escape(SKIP_TOKEN) + r"<([A-Z_]+)>"),
        ev_re=re.compile("^" + re.escape(EVIDENCE_TOKEN) + r"<([A-Z_]+)>"),
        dw_prefix=DEADWEIGHT_TOKEN,
        var_re=re.compile(r"value[- ]at[- ]risk", re.IGNORECASE),
        sens_re=re.compile(r"sensitivity\s+analysis", re.IGNORECASE),
        anchor_re=re.compile(
            r"december\s+31|year[- ]end|fiscal\s+year[- ]end|"
            r"(?:january|february|march|april|may|june|july|august|"
            r"september|october|november|december)\s+\d{1,2}\b",
            re.IGNORECASE,
        ),
        book_re=re.compile(
            r"derivative|positions?|holdings?|portfolio|notional|"
            r"instruments?|securities",
            re.IGNORECASE,
        ),
    )


# --------------------------------------------------------------------------
# Body linearization (R-S2 form; paragraph grain made explicit)
# --------------------------------------------------------------------------

class TextExtractor(HTMLParser):
    """Block/table boundaries to newlines; p/div/li/headings end a
    paragraph, tr/td/th/br end a line inside it."""

    PARA = ("p", "div", "li", "h1", "h2", "h3", "h4", "blockquote", "table")
    LINE = ("tr", "td", "th", "br")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in self.PARA:
            self.parts.append("\n\n")
        elif tag in self.LINE:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag in self.PARA:
            self.parts.append("\n\n")
        elif tag in self.LINE:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def linearize(raw: bytes) -> str:
    text = raw.decode("utf-8", errors="replace")
    if "<" not in text[:2000].lower() and "<html" not in text[:20000].lower():
        return text  # already text
    ex = TextExtractor()
    try:
        ex.feed(text)
    except Exception:
        return text
    return "".join(ex.parts)


def paragraphs_of(text: str) -> list[str]:
    paras = []
    for chunk in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
        if not lines:
            continue
        p = " ".join(lines)
        p = re.sub(r"\s+", " ", p).strip()
        if p:
            paras.append(p)
    # merge fragments (<25 chars) forward into the next paragraph
    merged: list[str] = []
    carry = ""
    for p in paras:
        if carry:
            p = carry + " " + p
            carry = ""
        if len(p) < 25:
            carry = p
        else:
            merged.append(p)
    if carry:
        if merged:
            merged[-1] = merged[-1] + " " + carry
        else:
            merged.append(carry)
    return merged


# --------------------------------------------------------------------------
# Per-body firing
# --------------------------------------------------------------------------

def fire_body(job: tuple) -> dict:
    pop, cik, fy, raw = job
    g = _G
    rec = {
        "population": pop, "cik": cik, "fiscal_year": fy,
        "sets": {}, "counts": {}, "errors": 0,
    }
    text = linearize(raw)
    paras = paragraphs_of(text)
    rec["counts"]["paragraphs"] = len(paras)
    rec["counts"]["chars"] = len(text)

    sets = rec["sets"]
    sets["HYPO_T1"] = len(g["hyp_strict"].findall(text)) > 0
    sets["HYPO_T2"] = len(g["hyp_phrase"].findall(text)) > 0
    sets["HYPO_T3"] = len(g["hyp_single"].findall(text)) > 0
    sets["SENS"] = len(g["sens_re"].findall(text)) > 0
    sets["CPOLICY"] = g["cpolicy_regex"].search(text) is not None
    try:
        sets["HYPO_NOISE8"] = bool(g["is_hypo_noise"](text))
    except Exception:
        sets["HYPO_NOISE8"] = False
        rec["errors"] += 1
    try:
        sets["CONTRACT4"] = bool(g["is_contract_noise"](text))
    except Exception:
        sets["CONTRACT4"] = False
        rec["errors"] += 1

    # VaR forms at sentence level
    sentences = [s.strip() for s in g["sent_split"].split(text) if s.strip()]
    rec["counts"]["sentences"] = len(sentences)
    var_sents = [s for s in sentences if g["var_re"].search(s)]
    sets["VAR_BARE"] = len(var_sents) > 0
    combo = False
    for s in var_sents:
        if not g["anchor_re"].search(s):
            continue
        full_years = [int(m.group(0)) for m in re.finditer(r"\b(?:19|20)\d{2}\b", s)]
        if full_years and fy not in full_years:
            continue
        if g["book_re"].search(s):
            combo = True
            break
    sets["VAR_COMBO"] = combo

    # Composed tagging -> evidence pipeline, per paragraph
    noise_seen: set[str] = set()
    creditdq_paras = 0
    for p in paras:
        try:
            local = bool(g["convertible_ir"](p))
        except Exception:
            local = False
        try:
            tagged = g["tg_tag"](p, fy, is_nst_warr=local, is_nst_conv=local)
        except Exception:
            rec["errors"] += 1
            continue
        noise_seen.update(g["skip_re"].findall(tagged))
        try:
            marked, _dbg = g["ev_tag"](
                tagged, fy, is_nst_warr=local, is_nst_conv=local
            )
        except Exception:
            rec["errors"] += 1
            continue
        noise_seen.update(g["skip_re"].findall(marked))
        m = g["ev_re"].match(marked)
        if m and m.group(1) == g["creditdq_value"]:
            creditdq_paras += 1
    sets["HYPO_SCORE_TG"] = "HYP_SCORE" in noise_seen
    sets["CREDIT_NOISE"] = "CREDIT" in noise_seen
    sets["CONTRACT_TG"] = "CONTRACT" in noise_seen
    sets["CREDITDQ"] = creditdq_paras > 0
    rec["counts"]["creditdq_paragraphs"] = creditdq_paras
    return rec


# --------------------------------------------------------------------------
# Population loading
# --------------------------------------------------------------------------

def load_jobs(limit: int | None) -> list[tuple]:
    jobs: list[tuple] = []
    # regbodies
    import zstandard

    db = sqlite3.connect(str(DB))
    dctx = zstandard.ZstdDecompressor()
    rows = db.execute(
        "SELECT c.cik, c.fiscal_year, b.compressed_body "
        "FROM cases c JOIN body_blobs b ON b.body_sha256 = c.body_sha256 "
        "ORDER BY c.cik, c.fiscal_year"
    ).fetchall()
    if limit:
        rows = rows[:limit]
    for cik, fy, blob in rows:
        try:
            raw = dctx.decompress(blob, max_output_size=256 * 1024 * 1024)
        except Exception:
            with dctx.stream_reader(__import__("io").BytesIO(blob)) as r:
                raw = r.read()
        jobs.append(("regbodies", str(cik), int(fy), raw))
    db.close()
    # held store
    dirs = sorted(STORE.iterdir()) if STORE.exists() else []
    store_jobs = []
    for d in dirs:
        m = re.match(r"^(\d+)-fy(\d{4})$", d.name)
        if not m or not d.is_dir():
            continue
        body = None
        for cand in sorted(d.iterdir()):
            if cand.suffix.lower() in (".htm", ".html") and cand.name != "index-manifest.json":
                body = cand
                break
        if body is None:
            for cand in sorted(d.iterdir()):
                if cand.suffix.lower() == ".txt":
                    body = cand
                    break
        if body is not None:
            store_jobs.append(
                ("store", m.group(1), int(m.group(2)), body.read_bytes())
            )
    if limit:
        store_jobs = store_jobs[:limit]
    jobs.extend(store_jobs)
    return jobs


def load_gold() -> dict:
    heads: dict[tuple, str] = {}
    with open(KNOWNS, newline="") as f:
        for row in csv.DictReader(f):
            key = (str(row["cik"]), int(row["fiscal_year"]), row["risk_class"])
            heads[key] = row["state"]  # file order: latest wins
    return heads


# --------------------------------------------------------------------------
# Aggregation + report
# --------------------------------------------------------------------------

def aggregate(records: list[dict], gold: dict) -> dict:
    agg: dict = {}
    for pop in ("regbodies", "store", "all"):
        cells: dict = {}
        recs = [r for r in records if pop == "all" or r["population"] == pop]
        for s in SETS:
            for era in ERAS:
                for cls in CLASSES:
                    matched = fired = f_active = f_inactive = f_exited = f_unres = 0
                    base = base_active = fired_active = 0
                    for r in recs:
                        if era_of(r["fiscal_year"]) != era:
                            continue
                        st = gold.get((r["cik"], r["fiscal_year"], cls))
                        if st is None:
                            continue
                        matched += 1
                        if st == "ACTIVE_YE":
                            base_active += 1
                        if r["sets"].get(s):
                            fired += 1
                            if st == "ACTIVE_YE":
                                f_active += 1
                            elif st == "INACTIVE":
                                f_inactive += 1
                            elif st == "EXITED_YE":
                                f_exited += 1
                            else:
                                f_unres += 1
                    cells[f"{s}|{era}|{cls}"] = {
                        "matched": matched, "fired": fired,
                        "fired_active": f_active, "fired_inactive": f_inactive,
                        "fired_exited": f_exited, "fired_unresolved": f_unres,
                        "base_active": base_active,
                        "active_share": (f_active / fired) if fired else None,
                        "fire_rate_active": (
                            f_active / base_active if base_active else None
                        ),
                    }
        # CREDITDQ context form: fired filings with >=1 ACTIVE host class
        ctx: dict = {}
        for era in ERAS:
            m = f_ = with_host = 0
            for r in recs:
                if era_of(r["fiscal_year"]) != era:
                    continue
                hosts = [
                    gold.get((r["cik"], r["fiscal_year"], c))
                    for c in ("ir", "fx", "cp", "eq")
                ]
                if all(h is None for h in hosts):
                    continue
                m += 1
                if r["sets"].get("CREDITDQ"):
                    f_ += 1
                    if any(h == "ACTIVE_YE" for h in hosts):
                        with_host += 1
            ctx[era] = {
                "matched_filings": m, "fired": f_,
                "fired_with_active_host": with_host,
                "host_share": (with_host / f_) if f_ else None,
            }
        agg[pop] = {"cells": cells, "creditdq_context": ctx}
    return agg


def fmt_pct(x) -> str:
    return "—" if x is None else f"{x:.2f}"


def write_md(records: list[dict], agg: dict, gold_n: int) -> None:
    lines: list[str] = []
    lines.append("# Body-firing pass — results (lane 12, pass-1 follow-on 1)")
    lines.append("")
    lines.append(
        "Basis: sets fired over held bodies (regbodies 222 + store/filings), "
        "composed as the acct-cik prefilter composes them (tagging -> "
        "evidence stage functions in production call form; stage-0 table "
        "extraction not re-run; filing-level NST metadata flags enter as "
        "False). Scored against register gold heads (knowns.csv, latest "
        "row per cik/fy/class). active_share = P(gold ACTIVE_YE | set "
        "fires) over gold-matched filings; fire_rate_active = share of "
        "gold-ACTIVE filings the set fires on. Eras: pre-2001 / 2001-08 "
        "/ 2009-18 / 2019+."
    )
    lines.append("")
    lines.append(
        f"Bodies fired: {len(records)} "
        f"(regbodies {sum(1 for r in records if r['population'] == 'regbodies')}, "
        f"store {sum(1 for r in records if r['population'] == 'store')}); "
        f"gold head rows: {gold_n}; "
        f"paragraph errors: {sum(r['errors'] for r in records)}."
    )
    lines.append("")
    for pop in ("regbodies", "store", "all"):
        lines.append(f"## Population: {pop}")
        lines.append("")
        lines.append(
            "| set | era | class | matched | fired | fired ACTIVE | "
            "fired INACTIVE | fired EXITED | active_share | fire_rate_active |"
        )
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        cells = agg[pop]["cells"]
        for s in SETS:
            for era in ERAS:
                for cls in CLASSES:
                    c = cells[f"{s}|{era}|{cls}"]
                    if c["matched"] == 0:
                        continue
                    lines.append(
                        f"| {s} | {era} | {cls} | {c['matched']} | {c['fired']} "
                        f"| {c['fired_active']} | {c['fired_inactive']} "
                        f"| {c['fired_exited']} | {fmt_pct(c['active_share'])} "
                        f"| {fmt_pct(c['fire_rate_active'])} |"
                    )
        lines.append("")
        lines.append("CREDITDQ as creditdq.context (filing-level: fired "
                     "filings with >=1 ACTIVE host class among ir/fx/cp/eq):")
        lines.append("")
        lines.append("| era | matched filings | fired | fired w/ ACTIVE host | host_share |")
        lines.append("|---|---|---|---|---|")
        for era in ERAS:
            c = agg[pop]["creditdq_context"][era]
            lines.append(
                f"| {era} | {c['matched_filings']} | {c['fired']} "
                f"| {c['fired_with_active_host']} | {fmt_pct(c['host_share'])} |"
            )
        lines.append("")
    lines.append(
        "Verdict lines (kept / eliminated / carried) are lane 12's pricing "
        "act on these measurements and land in the pass account on the "
        "run's hand-back; this file is the measurement record."
    )
    lines.append("")
    OUT_MD.write_text("\n".join(lines))


def main() -> None:
    limit = int(os.environ["BODYFIRING_LIMIT"]) if os.environ.get(
        "BODYFIRING_LIMIT"
    ) else None
    workers = int(
        os.environ.get("BODYFIRING_WORKERS", max(1, (os.cpu_count() or 2) - 1))
    )
    workers = max(1, min(workers, 8))
    gold = load_gold()
    jobs = load_jobs(limit)
    print(f"bodyfiring: {len(jobs)} bodies, workers={workers}", flush=True)
    records: list[dict] = []
    if workers > 1 and len(jobs) > 1:
        with ProcessPoolExecutor(
            max_workers=workers, initializer=worker_init
        ) as ex:
            for i, rec in enumerate(ex.map(fire_body, jobs, chunksize=4)):
                records.append(rec)
                if (i + 1) % 50 == 0:
                    print(f"  {i + 1}/{len(jobs)}", flush=True)
    else:
        worker_init()
        for i, job in enumerate(jobs):
            records.append(fire_body(job))
            if (i + 1) % 50 == 0:
                print(f"  {i + 1}/{len(jobs)}", flush=True)
    records.sort(key=lambda r: (r["population"], r["cik"], r["fiscal_year"]))
    agg = aggregate(records, gold)
    OUT_JSON.write_text(
        json.dumps({"records": records, "aggregate": agg}, indent=1)
    )
    write_md(records, agg, len(gold))
    print(f"bodyfiring: wrote {OUT_JSON.name}, {OUT_MD.name}", flush=True)


if __name__ == "__main__":
    main()
