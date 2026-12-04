#!/usr/bin/env python3
"""Lane 03 pass-1 mining over lane 02's pre-2001 fixture store (487 bodies).

Same machinery and conventions as mining/mine_full.py (the 1,000-doc
post-2001 run), re-pointed at the era that run could not speak for
(store held 1 pre-133 doc). Differences, all era-driven:

  panel join   — register/knowns.csv carries almost no pre-2001
                 adjudication yet, so candidate/leaf behaviour is priced
                 against the draw manifest's panel flags (panel_user /
                 panel_ir / panel_fx / panel_cp per CIK x fiscal year,
                 harvest/pre2001-manifest.csv). The panel is the loose
                 20-hit oracle, NOT ground truth: pre-133 panel user=0
                 is weak evidence (harvest/pre2001-fixtures.md), so
                 splits are reported as panel agreement, never as
                 precision/recall.
  fiscal year  — taken from the manifest (the panel's fiscal year),
                 never from report_date: Jan-May FYE filers collide by
                 one year under the Compustat convention (lane 02's
                 body-label determinations, 27 flagged slots).
  era forms    — digit/hyphen-bearing surface forms the alpha tokenizer
                 drops (SFAS 105/107/119, FAS 133, off-balance-sheet,
                 ISDA) are counted by raw-text regex census, separately
                 labelled, over the un-normalized body text.
  leaves       — all 182 lane-02 harvest leaves (harvest/build_leaves.py)
                 are evaluated locally over each body (TERM / PHRASE /
                 NEAR at the leaf's own width), priced per leaf as doc
                 counts split by the panel flags of its own class.
  sections     — pre-133 has no Item 7A (era fact, pre2001-fixtures.md):
                 segmentation is whole-document plus a notes-heading
                 span ("notes to ... financial statements"); Item 7/7A/8
                 heading shares are still measured so the absence is
                 priced, not asserted.
  EX-13        — the two held exhibits (store/ex13/) are run through the
                 same candidate/leaf evaluation as a separate census.

Venue execution only (SPEC S7 venue rule). Usage:
  python mine_pre2001.py --db fixture.sqlite --manifest pre2001-manifest.csv \
      --knowns knowns.csv --old-candidates old_candidates.json \
      --leaves-dir <dir containing build_leaves.py> \
      --ex13-dir store/ex13 --out-json pre2001-pass1.json --workers 8
Requires: zstandard.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from mine_full import (  # noqa: E402
    ANCHORS, CAND_BY_LEN, CURATED, FF_BASES, GEN_CLASS_RISK, GEN_RISK_TERMS,
    GEN_VERBS, INSTR_TOKEN2LEMMA, SECTION_ORDER, SIGNATURES, STOPWORDS,
    SUBJECT_RE, TEMPLATES, TextExtractor, anchor_positions, ff_senses,
    html_to_text, nearest_dist, phrase_positions, segment_spans, within,
    PhraseMatcher, token_index,
)
import mine_full  # noqa: E402
import zstandard  # noqa: E402

TOKEN_RE = mine_full.TOKEN_RE
TOKEN_YEAR_RE = mine_full.TOKEN_YEAR_RE
YEAR_RE = mine_full.YEAR_RE

# ---------------------------------------------------------------------------
# Era additions: raw-text forms the alpha tokenizer cannot carry
# (label, classes, regex over the raw body text, case-insensitive)
# ---------------------------------------------------------------------------
RAW_FORMS = [
    ("sfas 105", "gen", r"\b(?:sfas|sf\.?a\.?s\.?|statement of financial accounting standards(?: no\.?| number)?)\s*105\b"),
    ("sfas 107", "gen", r"\b(?:sfas|sf\.?a\.?s\.?|statement of financial accounting standards(?: no\.?| number)?)\s*107\b"),
    ("sfas 119", "gen", r"\b(?:sfas|sf\.?a\.?s\.?|statement of financial accounting standards(?: no\.?| number)?)\s*119\b"),
    ("sfas 133", "gen", r"\b(?:sfas|sf\.?a\.?s\.?|statement of financial accounting standards(?: no\.?| number)?)\s*133\b"),
    ("fas 105", "gen", r"\bfas\s*105\b"),
    ("fas 119", "gen", r"\bfas\s*119\b"),
    ("financial accounting standards board", "gen", r"\bfinancial accounting standards board\b"),
    ("off-balance-sheet", "gen", r"\boff[-\s]balance[-\s]sheet\b"),
    ("off-balance-sheet risk", "gen", r"\boff[-\s]balance[-\s]sheet risk\b"),
    ("isda", "gen", r"\bisda\b"),
    ("isda master agreement", "gen", r"\bisda master agreement\b"),
    ("master agreement", "gen", r"\bmaster agreements?\b"),
    ("master netting agreement", "gen", r"\bmaster netting agreements?\b"),
    ("netting agreement", "gen", r"\bnetting agreements?\b"),
    ("swap master agreement", "gen", r"\bswap master agreements?\b"),
    ("cftc", "cp", r"\bcftc\b"),
    ("commodity futures trading commission", "cp", r"\bcommodity futures trading commission\b"),
    ("chicago mercantile exchange", "gen", r"\bchicago mercantile exchange\b"),
    ("chicago board of trade", "gen", r"\bchicago board of trade\b"),
    ("new york mercantile exchange", "cp", r"\bnew york mercantile exchange\b"),
    ("nymex", "cp", r"\bnymex\b"),
    ("cme", "gen", r"\bcme\b"),
    ("notional amount", "gen", r"\bnotional amounts?\b"),
    ("aggregate notional", "gen", r"\baggregate notional\b"),
    ("credit support annex", "gen", r"\bcredit support annex\b"),
]
RAW_COMPILED = [(lab, cls, re.compile(pat, re.IGNORECASE)) for lab, cls, pat in RAW_FORMS]

# token-form era candidates appended to the CURATED census
ERA_CANDIDATES = [
    ("financial instruments", "gen", "era"),
    ("off balance sheet", "gen", "era"),  # unhyphenated token-stream form
    ("futures contracts", "cp", "era"),
    ("forward contracts", "gen", "era"),
    ("option contracts", "gen", "era"),
    ("interest rate and currency swaps", "ir", "era"),
    ("currency and interest rate swaps", "fx", "era"),
    ("foreign exchange forward contracts", "fx", "era"),
    ("foreign currency contracts", "fx", "era"),
    ("commodity futures contracts", "cp", "era"),
    ("financial futures", "cp", "era"),
    ("hedging transactions", "gen", "era"),
    ("derivative transactions", "gen", "era"),
    ("swap transactions", "gen", "era"),
    ("risk management activities", "gen", "era"),
    ("market risk", "gen", "era"),
    ("counterparty credit risk", "cr", "era"),
    ("netting", "gen", "era"),
]

NOTES_HEADING = re.compile(
    r"notes? to (?:the )?(?:consolidated )?financial statements", re.IGNORECASE)

# ---------------------------------------------------------------------------
# Leaf evaluation (harvest/build_leaves.py grammar: term / phrase / near)
# ---------------------------------------------------------------------------

def leaf_operands(query: str):
    """Parse a leaf query into an evaluable form over token streams."""
    m = re.match(r"^(.+?)\s+NEAR\((\d+)\)\s+(.+)$", query)
    if m:
        return ("near", parse_operand(m.group(1)), int(m.group(2)),
                parse_operand(m.group(3)))
    return ("simple", parse_operand(query))


def parse_operand(s: str):
    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        return ("phrase", tuple(TOKEN_YEAR_RE.findall(s[1:-1].lower())))
    if " OR " in s:
        toks = set()
        for part in s.split(" OR "):
            toks.update(TOKEN_YEAR_RE.findall(part.strip().lower()))
        return ("terms", toks)
    return ("terms", {s.lower()})


def operand_positions(toks, op, index=None):
    kind, val = op
    if index is not None:
        if kind == "terms":
            merged: list[int] = []
            for t in val:
                merged.extend(index.get(t, ()))
            merged.sort()
            return merged
        return phrase_positions(toks, val, index=index)
    if kind == "terms":
        return [i for i, t in enumerate(toks) if t in val]
    k = len(val)
    return [i for i in range(len(toks) - k + 1) if tuple(toks[i:i + k]) == val]


def leaf_fires(toks, parsed, cache=None, index=None) -> bool:
    def pos(op):
        if cache is None:
            return operand_positions(toks, op, index=index)
        key = (op[0], op[1] if op[0] == "phrase" else frozenset(op[1]))
        if key not in cache:
            cache[key] = operand_positions(toks, op, index=index)
        return cache[key]

    if parsed[0] == "simple":
        return bool(pos(parsed[1]))
    _, a, width, b = parsed
    pa, pb = pos(a), pos(b)
    if not pa or not pb:
        return False
    for p in pa:
        d = nearest_dist(p, pb)
        if d is not None and d <= width:
            return True
    return False


LEAVES = []          # dicts from build_leaves
LEAF_PARSED = {}     # id -> parsed form

# ---------------------------------------------------------------------------
# Per-document worker
# ---------------------------------------------------------------------------

_DCTX = None
DB_PATH = ""
TEXTS_DB_PATH = ""
PANEL = {}           # accession -> {fy, user, ir, fx, cp, stratum}
KNOWN = {}           # accession -> {class: state}


def init_worker():
    global _DCTX
    _DCTX = zstandard.ZstdDecompressor()


def panel_key(fy: int) -> str:
    return f"fy{fy}"


_MATCHER = None


def _doc_matcher() -> PhraseMatcher:
    """One Aho-Corasick matcher over every phrase form doc_work prices:
    section signatures, candidate phrases, generator risk phrases, the
    phrase anchors, and the two fixed phrases the template leg consults.
    Built once per worker process (the candidate map is final by then)."""
    global _MATCHER
    if _MATCHER is None:
        patterns: set[tuple[str, ...]] = set()
        for _pset in SIG_BY_LEN_MAP.values():
            patterns |= _pset
        for _pset in CAND_BY_LEN_MAP.values():
            patterns |= _pset
        for _phrases in GEN_CLASS_RISK.values():
            for _ph in _phrases:
                patterns.add(tuple(_ph.split()))
        for _spec in ANCHORS.values():
            if _spec[0] == "phrase":
                patterns.add(tuple(_spec[1]))
        patterns.add(("as", "of"))
        patterns.add(("comprehensive", "income"))
        _MATCHER = PhraseMatcher(patterns)
    return _MATCHER


def doc_work(job):
    (capture_id, accession, form, filing_date, report_date, sha) = job
    if TEXTS_DB_PATH:
        # Processed-store path (lane 09's texts store, compressed form
        # of record): accession -> text_zstd, decompressed here; the
        # cleaning is already done. The raw-form census below prices
        # over the cleaned text in this mode — its raw-store form is
        # the store's named exception, and the proof attributes any
        # movement to that section alone.
        con = sqlite3.connect(f"file:{TEXTS_DB_PATH}?mode=ro", uri=True)
        row = con.execute("SELECT text_zstd FROM texts WHERE accession = ?",
                          (accession,)).fetchone()
        con.close()
        if row is None:
            return {"accession": accession, "error": "text missing"}
        try:
            text = _DCTX.decompress(
                row[0], max_output_size=256 * 1024 * 1024).decode("utf-8")
        except Exception as exc:  # noqa: BLE001
            return {"accession": accession, "error": f"text decompress: {exc}"}
        raw_text = text
    else:
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        blob = con.execute("SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                           (sha,)).fetchone()
        con.close()
        if blob is None:
            return {"accession": accession, "error": "blob missing"}
        try:
            raw = _DCTX.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        except Exception as exc:  # noqa: BLE001
            return {"accession": accession, "error": f"decompress: {exc}"}
        raw_text = raw.decode("utf-8", errors="replace")
        text = html_to_text(raw)
    if len(text) < 500:
        return {"accession": accession, "error": "short text"}
    panel = PANEL.get(accession, {})
    fy = int(panel.get("fy") or 0)
    res = {
        "accession": accession, "fy": fy, "form": form,
        "panel": panel, "tokens": 0, "subj_occ": 0,
        "dist": Counter(), "cand": Counter(), "raw": Counter(),
        "ff": Counter(), "ff_tot": Counter(),
        "tmpl": Counter(), "tmpl_year": Counter(),
        "gen": Counter(), "zero": Counter(),
        "subj_grams": defaultdict(Counter), "instr_grams": Counter(),
        "sig": Counter(), "sec_tokens": Counter(),
        "instr_mentions": Counter(), "leaf": Counter(),
        "notes_tokens": 0, "notes_subj": 0, "notes_instr": 0,
        "density": 0,
    }

    # ---- raw-form census over the un-normalized body ----
    for lab, _cls, rx in RAW_COMPILED:
        n = len(rx.findall(raw_text))
        if n:
            res["raw"][lab] += n

    # ---- notes span (heading to end; pre-133 evidence home) ----
    m = NOTES_HEADING.search(text)
    notes_lo = m.start() if m else None

    spans = segment_spans(text)
    for sec in SECTION_ORDER:
        if sec not in spans:
            continue
        s, e = spans[sec]
        toks = TOKEN_RE.findall(text[s:e].lower())
        res["sec_tokens"][sec] += len(toks)

    full_toks = TOKEN_RE.findall(text.lower())
    full_toks_y = TOKEN_YEAR_RE.findall(text.lower())
    res["tokens"] = len(full_toks)

    # ---- shared-path acceleration (identical output; see mine_full) ----
    # One vocabulary-filtered index per token stream + one Aho-Corasick
    # pass replaces every per-form scan below. Wanted sets are assembled
    # from the exact structures the lookups consult, so no requested
    # token can be missing from an index.
    wanted_full: set[str] = set()
    wanted_year: set[str] = set()
    for _spec in ANCHORS.values():
        if _spec[0] == "tok":
            wanted_full |= set(_spec[1])
            wanted_year |= set(_spec[1])
        else:
            wanted_full.add(_spec[1][0])
            wanted_year.add(_spec[1][0])
    for _phrases in GEN_CLASS_RISK.values():
        for _ph in _phrases:
            wanted_full.add(tuple(_ph.split())[0])
    wanted_full |= set(GEN_RISK_TERMS)
    wanted_year |= (
        set(mine_full.STRICT_TOKENS) | set(mine_full.WEAK_SUBJ)
        | set(mine_full.DATE_STATE) | set(mine_full.VERB_TXN)
        | set(mine_full.VERB_USE) | set(mine_full.OUTCOME_VERBS)
        | set(mine_full.LOCATION_NOUNS) | set(INSTR_TOKEN2LEMMA)
        | {"none", "nil", "0"})

    def _collect_op(op, acc):
        if op[0] == "terms":
            acc |= set(op[1])
        else:
            acc.add(op[1][0])

    for _parsed in LEAF_PARSED.values():
        if _parsed[0] == "simple":
            _collect_op(_parsed[1], wanted_year)
        else:
            _collect_op(_parsed[1], wanted_year)
            _collect_op(_parsed[3], wanted_year)
    idx_full = token_index(full_toks, wanted_full)
    idx_year = token_index(full_toks_y, wanted_year)
    matcher = _doc_matcher()
    hits_full = matcher.find_all(full_toks)
    hits_year = matcher.find_all(full_toks_y)
    subj_pos_all = [i for i, t in enumerate(full_toks) if SUBJECT_RE.match(t)]
    res["subj_occ"] = len(subj_pos_all)
    res["density"] = len([t for t in full_toks if SUBJECT_RE.match(t)]) + \
        sum(1 for t in full_toks if t in ("swap", "swaps"))
    instr_pos = [(i, INSTR_TOKEN2LEMMA[t]) for i, t in enumerate(full_toks)
                 if t in INSTR_TOKEN2LEMMA]
    for _, lem in instr_pos:
        res["instr_mentions"][lem] += 1

    if notes_lo is not None:
        ntoks = TOKEN_RE.findall(text[notes_lo:].lower())
        res["notes_tokens"] = len(ntoks)
        res["notes_subj"] = sum(1 for t in ntoks if SUBJECT_RE.match(t))
        res["notes_instr"] = sum(1 for t in ntoks if t in INSTR_TOKEN2LEMMA)

    # ---- anchor distance histograms (whole document) ----
    apos = {name: anchor_positions(full_toks, spec, index=idx_full)
            for name, spec in ANCHORS.items()}
    for i, lem in instr_pos:
        for aname, plist in apos.items():
            d = nearest_dist(i, plist)
            if d is None:
                continue
            bucket = d if d <= 50 else (100 if d <= 100 else 999)
            res["dist"][(lem, aname, bucket)] += 1
            res["dist"][(panel_key(fy), lem, aname, bucket)] += 1

    # ---- n-grams around subject / instrument mentions ----
    if subj_pos_all:
        covered = set()
        for p in subj_pos_all:
            covered.update(range(max(0, p - 15), min(len(full_toks), p + 16)))
        for n in (2, 3, 4):
            for i in range(len(full_toks) - n + 1):
                if all(j in covered for j in range(i, i + n)):
                    gram = tuple(full_toks[i:i + n])
                    if not all(w in STOPWORDS for w in gram):
                        res["subj_grams"]["all"][gram] += 1
    if instr_pos:
        covered = set()
        for p, _ in instr_pos:
            covered.update(range(max(0, p - 10), min(len(full_toks), p + 11)))
        interesting = set(INSTR_TOKEN2LEMMA) | {
            "interest", "foreign", "currency", "commodity", "credit",
            "equity", "rate", "exchange", "price"}
        for n in (2, 3, 4):
            for i in range(len(full_toks) - n + 1):
                if all(j in covered for j in range(i, i + n)):
                    gram = tuple(full_toks[i:i + n])
                    if any(w in interesting or SUBJECT_RE.match(w) for w in gram):
                        if not all(w in STOPWORDS for w in gram):
                            res["instr_grams"][gram] += 1

    # ---- section signatures ----
    for _pset in SIG_BY_LEN_MAP.values():
        for _gram in _pset:
            _n = len(hits_full.get(_gram, ()))
            if _n:
                res["sig"][" ".join(_gram)] += _n

    # ---- false-friend senses ----
    for i, t in enumerate(full_toks):
        if t in FF_BASES or t in ("caps", "calls", "puts", "floors",
                                  "forwards", "futures", "options", "swaps"):
            base = {"caps": "cap", "calls": "call", "puts": "put",
                    "floors": "floor", "forwards": "forward",
                    "futures": "future", "options": "option"}.get(t, t)
            if t == "swaps":
                continue
            res["ff_tot"][base] += 1
            senses = ff_senses(full_toks, i, base)
            if senses:
                for sn in senses:
                    res["ff"][(base, sn)] += 1
            else:
                res["ff"][(base, "other")] += 1

    # ---- tag templates ----
    def _merged(index, tokens):
        merged: list[int] = []
        for t in tokens:
            merged.extend(index.get(t, ()))
        merged.sort()
        return merged

    _op_cache: dict = {}
    _anch_cache: dict = {}

    def op_positions(kind):
        if kind not in _op_cache:
            if kind == "strict":
                _op_cache[kind] = _merged(idx_year, mine_full.STRICT_TOKENS)
            elif kind == "weak":
                _op_cache[kind] = _merged(idx_year, mine_full.WEAK_SUBJ)
            else:
                _op_cache[kind] = _merged(idx_year, INSTR_TOKEN2LEMMA)
        return _op_cache[kind]

    def anch_positions(kind):
        if kind in _anch_cache:
            return _anch_cache[kind]
        if kind in ANCHORS:
            out = anchor_positions(full_toks_y, ANCHORS[kind], index=idx_year)
        elif kind == "date_state":
            pos = _merged(idx_year, mine_full.DATE_STATE)
            pos += hits_year[("as", "of")]
            out = sorted(pos)
        elif kind == "verb_txn":
            out = _merged(idx_year, mine_full.VERB_TXN)
        elif kind == "verb_use":
            out = _merged(idx_year, mine_full.VERB_USE)
        else:
            out = []
        _anch_cache[kind] = out
        return out

    year_pos = [i for i, t in enumerate(full_toks_y) if YEAR_RE.match(t)]
    for (tname, tier, tform, subj_kind, anch_kind, year_req) in TEMPLATES:
        sp = op_positions(subj_kind)
        if not sp:
            continue
        if "+" in anch_kind:
            a1, a2 = anch_kind.split("+")
            p1, p2 = anch_positions(a1), anch_positions(a2)
            hits = [i for i in sp if within(i, p1, 20) and within(i, p2, 20)]
        else:
            plist = anch_positions(anch_kind)
            hits = [i for i in sp if within(i, plist, 20)]
        if hits:
            res["tmpl"][tname] += len(hits)
            if year_req:
                res["tmpl_year"][tname] += len(
                    [i for i in hits if within(i, year_pos, 25)])
    ov = _merged(idx_year, mine_full.OUTCOME_VERBS)
    ln = _merged(idx_year, mine_full.LOCATION_NOUNS)
    ln += hits_year[("comprehensive", "income")]
    bs = sum(1 for i in ov if within(i, ln, 5))
    if bs:
        res["tmpl"]["BS_LOC"] += bs
    zero_pos = _merged(idx_year, {"none", "nil", "0"})
    for an in ("notional", "fair value"):
        ap2 = anchor_positions(full_toks_y, ANCHORS[an], index=idx_year)
        z = sum(1 for i in zero_pos if within(i, ap2, 10))
        if z:
            res["zero"][an] += z

    # ---- generator strata ----
    verb_pos = sorted({i for i, t in enumerate(full_toks)
                       if t in GEN_VERBS or any(
                           t.startswith(v) for v in ("mitigat", "hedg", "manag"))})
    if verb_pos:
        for cls, phrases in GEN_CLASS_RISK.items():
            for ph in phrases:
                pp = hits_full[tuple(ph.split())]
                n_hit = sum(1 for i in pp if within(i, verb_pos, 8))
                if n_hit:
                    res["gen"][("class_risk", cls, ph)] += n_hit
        for rt in GEN_RISK_TERMS:
            rp = idx_full.get(rt, [])
            n_hit = sum(1 for i in rp if within(i, verb_pos, 8))
            if n_hit:
                res["gen"][("risk_term", "gen", rt)] += n_hit

    # ---- candidate phrases ----
    for _pset in CAND_BY_LEN_MAP.values():
        for _gram in _pset:
            _n = len(hits_full.get(_gram, ()))
            if _n:
                res["cand"][" ".join(_gram)] += _n

    # ---- leaves (token-year stream carries the 0 operand) ----
    _cache: dict = {}
    for leaf in LEAVES:
        if leaf_fires(full_toks_y, LEAF_PARSED[leaf["id"]], _cache, index=idx_year):
            res["leaf"][leaf["id"]] += 1

    res["subj_grams"] = {k: dict(v) for k, v in res["subj_grams"].items()}
    return res


SIG_BY_LEN_MAP: dict[int, set] = defaultdict(set)
for _ph in SIGNATURES:
    SIG_BY_LEN_MAP[len(_ph.split())].add(tuple(_ph.split()))
CAND_BY_LEN_MAP: dict[int, set] = defaultdict(set)


def build_cand_map(extra_old):
    cands = list(CURATED) + ERA_CANDIDATES
    seen = {p for p, _, _ in cands}
    for p in extra_old:
        if p not in seen and len(p.split()) >= 2:
            cands.append((p, "gen", "old"))
            seen.add(p)
    for p, _, _ in cands:
        CAND_BY_LEN_MAP[len(p.split())].add(tuple(p.split()))
    return cands


def main() -> int:
    global DB_PATH, TEXTS_DB_PATH, PANEL, KNOWN, LEAVES, LEAF_PARSED
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--texts-db", default="",
                    help="lane 09 processed-text store (texts table); when "
                         "set, bodies resolve accession -> text from it "
                         "instead of blob -> decompress -> clean")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--old-candidates", required=True)
    ap.add_argument("--leaves-py", required=True,
                    help="path to harvest/build_leaves.py")
    ap.add_argument("--ex13-dir", default="")
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    DB_PATH = args.db
    TEXTS_DB_PATH = args.texts_db

    old = json.load(open(args.old_candidates))
    candidates = build_cand_map(old["phrases"])
    cand_meta = {p: {"classes": c, "source": s} for p, c, s in candidates}

    with open(args.manifest) as fh:
        for row in csv.DictReader(fh):
            if row["status"] != "captured" or not row["accession"]:
                continue
            def _i(v):
                return int(v) if v not in ("", None) else None
            PANEL[row["accession"]] = {
                "cik": row["cik"], "fy": _i(row["fiscal_year"]),
                "user": _i(row["panel_user"]), "ir": _i(row["panel_ir"]),
                "fx": _i(row["panel_fx"]), "cp": _i(row["panel_cp"]),
                "stratum": row["stratum"],
            }
    with open(args.knowns) as fh:
        for row in csv.DictReader(fh):
            KNOWN.setdefault(row["accession"], {})[row["risk_class"]] = row["state"]

    sys.path.insert(0, str(Path(args.leaves_py).resolve().parent))
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_leaves", args.leaves_py)
    bl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bl)
    LEAVES = bl.LEAVES
    LEAF_PARSED = {leaf["id"]: leaf_operands(leaf["query"]) for leaf in LEAVES}

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT capture_id, accession, form, filing_date, report_date, body_sha256 "
        "FROM cases ORDER BY filing_date, accession").fetchall()
    jobs = [(c["capture_id"], c["accession"], c["form"], c["filing_date"],
             c["report_date"], c["body_sha256"]) for c in cases]
    con.close()
    print(f"cases={len(jobs)} panel={len(PANEL)} leaves={len(LEAVES)} "
          f"candidates={len(candidates)}", flush=True)

    agg = {
        "docs": 0, "failures": [], "tokens": 0,
        "fy_docs": Counter(), "stratum_docs": Counter(),
        "panel_docs": Counter(), "subj_docs": 0,
        "dist": Counter(), "cand_occ": Counter(), "cand_docs": Counter(),
        "cand_panel": Counter(), "cand_fy": Counter(),
        "raw_occ": Counter(), "raw_docs": Counter(), "raw_panel": Counter(),
        "ff": Counter(), "ff_tot": Counter(),
        "tmpl_occ": Counter(), "tmpl_docs": Counter(), "tmpl_year": Counter(),
        "tmpl_panel": Counter(),
        "gen_occ": Counter(), "gen_docs": Counter(),
        "zero": Counter(), "zero_docs": Counter(),
        "subj_grams": defaultdict(Counter), "instr_grams": Counter(),
        "sig_occ": Counter(), "sig_docs": Counter(),
        "sec_tokens": Counter(), "instr_mentions": Counter(),
        "leaf_docs": Counter(), "leaf_panel": Counter(), "leaf_fy": Counter(),
        "leaf_reg": Counter(),
        "notes_docs": 0, "notes_tokens": 0, "notes_subj_docs": 0,
        "density_by_panel": defaultdict(list),
    }
    with Pool(args.workers, initializer=init_worker) as pool:
        for idx, res in enumerate(pool.imap_unordered(doc_work, jobs, chunksize=4)):
            if idx % 100 == 0:
                print(f"progress {idx}/{len(jobs)}", flush=True)
            if "error" in res:
                agg["failures"].append({k: res[k] for k in ("accession", "error")})
                continue
            agg["docs"] += 1
            agg["tokens"] += res["tokens"]
            panel = res["panel"]
            fy = res["fy"]
            agg["fy_docs"][fy] += 1
            agg["stratum_docs"][panel.get("stratum", "?")] += 1
            agg["panel_docs"][("user", panel.get("user"))] += 1
            if res["subj_occ"]:
                agg["subj_docs"] += 1
            agg["density_by_panel"][panel.get("user")].append(res["density"])
            for key, v in res["dist"].items():
                agg["dist"][key] += v
            agg["sec_tokens"].update(res["sec_tokens"])
            agg["instr_mentions"].update(res["instr_mentions"])
            for sec, grams in res["subj_grams"].items():
                for g, c in grams.items():
                    agg["subj_grams"][sec][tuple(g)] += c
            agg["instr_grams"].update({tuple(k): v for k, v in res["instr_grams"].items()})
            for ph, occ in res["sig"].items():
                agg["sig_occ"][ph] += occ
                agg["sig_docs"][ph] += 1
            agg["ff"].update(res["ff"])
            agg["ff_tot"].update(res["ff_tot"])
            agg["tmpl_occ"].update(res["tmpl"])
            for t in res["tmpl"]:
                agg["tmpl_docs"][t] += 1
                agg["tmpl_panel"][(t, "user", panel.get("user"))] += 1
            agg["tmpl_year"].update(res["tmpl_year"])
            agg["gen_occ"].update(res["gen"])
            for gkey in res["gen"]:
                agg["gen_docs"][gkey] += 1
            agg["zero"].update(res["zero"])
            for z in res["zero"]:
                agg["zero_docs"][z] += 1
            for phrase, occ in res["cand"].items():
                agg["cand_occ"][phrase] += occ
                agg["cand_docs"][phrase] += 1
                agg["cand_fy"][(phrase, fy)] += 1
                for flag in ("user", "ir", "fx", "cp"):
                    agg["cand_panel"][(phrase, flag, panel.get(flag))] += 1
            for lab, occ in res["raw"].items():
                agg["raw_occ"][lab] += occ
                agg["raw_docs"][lab] += 1
                agg["raw_panel"][(lab, "user", panel.get("user"))] += 1
            reg = KNOWN.get(res["accession"], {})
            for lid in res["leaf"]:
                agg["leaf_docs"][lid] += 1
                agg["leaf_fy"][(lid, fy)] += 1
                leaf = next(l for l in LEAVES if l["id"] == lid)
                cls = leaf["class"]
                if cls in ("ir", "fx", "cp"):
                    agg["leaf_panel"][(lid, cls, panel.get(cls))] += 1
                agg["leaf_panel"][(lid, "user", panel.get("user"))] += 1
                if cls in reg:
                    agg["leaf_reg"][(lid, cls, reg[cls])] += 1
            if res["notes_tokens"]:
                agg["notes_docs"] += 1
                agg["notes_tokens"] += res["notes_tokens"]
                if res["notes_subj"]:
                    agg["notes_subj_docs"] += 1

    # ---- EX-13 census (held exhibits, separate small store) ----
    ex13 = {}
    if args.ex13_dir:
        for path in sorted(Path(args.ex13_dir).rglob("*.htm")):
            raw_text = path.read_text(errors="replace")
            text = html_to_text(raw_text.encode("utf-8", errors="replace"))
            toks_y = TOKEN_YEAR_RE.findall(text.lower())
            entry = {"cand": {}, "raw": {}, "leaf": []}
            toks = TOKEN_RE.findall(text.lower())
            for length, pset in CAND_BY_LEN_MAP.items():
                for i in range(len(toks) - length + 1):
                    gram = tuple(toks[i:i + length])
                    if gram in pset:
                        entry["cand"][" ".join(gram)] = \
                            entry["cand"].get(" ".join(gram), 0) + 1
            for lab, _cls, rx in RAW_COMPILED:
                n = len(rx.findall(raw_text))
                if n:
                    entry["raw"][lab] = n
            _cache2: dict = {}
            for leaf in LEAVES:
                if leaf_fires(toks_y, LEAF_PARSED[leaf["id"]], _cache2):
                    entry["leaf"].append(leaf["id"])
            entry["tokens"] = len(toks)
            ex13[str(path.relative_to(args.ex13_dir))] = entry

    def dens_stats(vals):
        if not vals:
            return {}
        s = sorted(vals)
        return {"n": len(s), "p50": s[len(s) // 2],
                "p90": s[int(len(s) * 0.9)], "max": s[-1],
                "ge20": sum(1 for v in s if v >= 20),
                "ge3": sum(1 for v in s if v >= 3),
                "zero": sum(1 for v in s if v == 0)}

    out = {
        "docs": agg["docs"], "failures": agg["failures"],
        "tokens": agg["tokens"],
        "fy_docs": {str(k): v for k, v in agg["fy_docs"].items()},
        "stratum_docs": dict(agg["stratum_docs"]),
        "panel_docs": {str(k): v for k, v in agg["panel_docs"].items()},
        "subj_docs": agg["subj_docs"],
        "density_by_panel": {str(k): dens_stats(v)
                             for k, v in agg["density_by_panel"].items()},
        "dist": {str(k): v for k, v in agg["dist"].items()},
        "cand_occ": dict(agg["cand_occ"]), "cand_docs": dict(agg["cand_docs"]),
        "cand_panel": {str(k): v for k, v in agg["cand_panel"].items()},
        "cand_fy": {str(k): v for k, v in agg["cand_fy"].items()},
        "cand_meta": cand_meta,
        "raw_occ": dict(agg["raw_occ"]), "raw_docs": dict(agg["raw_docs"]),
        "raw_panel": {str(k): v for k, v in agg["raw_panel"].items()},
        "ff": {str(k): v for k, v in agg["ff"].items()},
        "ff_tot": dict(agg["ff_tot"]),
        "tmpl_occ": dict(agg["tmpl_occ"]), "tmpl_docs": dict(agg["tmpl_docs"]),
        "tmpl_year": dict(agg["tmpl_year"]),
        "tmpl_panel": {str(k): v for k, v in agg["tmpl_panel"].items()},
        "gen_occ": {str(k): v for k, v in agg["gen_occ"].items()},
        "gen_docs": {str(k): v for k, v in agg["gen_docs"].items()},
        "zero": dict(agg["zero"]), "zero_docs": dict(agg["zero_docs"]),
        "subj_grams": {s: {" ".join(g): c for g, c in grams.most_common(120)}
                       for s, grams in agg["subj_grams"].items()},
        "instr_grams": {" ".join(g): c for g, c in agg["instr_grams"].most_common(250)},
        "sig_occ": dict(agg["sig_occ"]), "sig_docs": dict(agg["sig_docs"]),
        "sec_tokens": dict(agg["sec_tokens"]),
        "instr_mentions": dict(agg["instr_mentions"]),
        "leaf_docs": dict(agg["leaf_docs"]),
        "leaf_panel": {str(k): v for k, v in agg["leaf_panel"].items()},
        "leaf_fy": {str(k): v for k, v in agg["leaf_fy"].items()},
        "leaf_reg": {str(k): v for k, v in agg["leaf_reg"].items()},
        "leaf_meta": {l["id"]: {"class": l["class"], "kind": l["kind"],
                                "query": l["query"], "source": l["source"],
                                "role": l["role"]} for l in LEAVES},
        "notes": {"docs_with_heading": agg["notes_docs"],
                  "tokens": agg["notes_tokens"],
                  "subj_docs": agg["notes_subj_docs"]},
        "ex13": ex13,
    }
    with open(args.out_json, "w") as fh:
        json.dump(out, fh)
    print(f"DONE docs={agg['docs']} failures={len(agg['failures'])} "
          f"tokens={agg['tokens']} fy={dict(agg['fy_docs'])}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
