"""Lane 03 — KMeans feature-extraction pass 1 (owner direction, SPEC S7:
"Feature extraction is ML's job once gold carries it"; commission form
from the coordinator, 2026-11-29).

Per basis, TF-IDF over word n-grams (1-3) of the gold spans, L2-normalized
spherical KMeans (truncated SVD first when the term space needs it),
multiple seeds with the stable (medoid) partition kept. A gold span is the
adjudicated filing's derivative-subject text: +-40-token windows around
subject/instrument token positions in the held body, so the extraction
reads filing vocabulary, not adjudicator prose.

Bases (sufficiency counted on the register census, RECONCILIATION S2):
  A-fx / A-cp : the two at-floor ACTIVE cells' full era x class cells
                (pre-2001 fx: 30 ACTIVE / 41 INACTIVE; pre-2001 cp:
                43 ACTIVE / 27 INACTIVE / 2 EXITED) — clusters priced by
                gold-state purity; mixed clusters are findings about the
                vocabulary, not leaves.
  B-<class>   : the INACTIVE side per class, all eras — absence/context
                feature families (NU shapes, boilerplate, CP frame-vs-
                instrument context). Membership reported by era.
Thin ACTIVE cells are out by the standing rule (specimens, not features).

Nothing is adopted from the clustering: pure clusters emit their top
phrase terms as candidate leaves for the owning class lanes to price.

Requires: zstandard, numpy. Run on a venue (SPEC S7 venue rule).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sqlite3
import sys
from array import array
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import zstandard

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mine_full import INSTR_TOKEN2LEMMA, STOPWORDS, SUBJECT_RE, TOKEN_RE, html_to_text  # noqa: E402

RESOLVED = ("ACTIVE_YE", "INACTIVE", "EXITED_YE")
ABSENCE_MARKERS = {"not", "no", "none", "never", "without", "neither", "nor", "absence"}

# ---------------------------------------------------------------------------
# Token interning (external candidate item 6, lane 03): units loaded
# with intern=True carry uint32 token IDs in toks/windows instead of
# string objects. IDs are assigned in sorted-token order, so tuple
# comparison over ID n-grams reproduces string-tuple order exactly
# and every downstream price is unchanged; consumers translate
# phrase/operand inputs at their boundary and decode terms at
# emission. OOV tokens encode to -1, which no window contains, so an
# out-of-corpus phrase never fires — the string path's behaviour.
# ---------------------------------------------------------------------------
INTERNED = False
TOKEN_IDS: dict = {}
ID_TOKENS: list = []
STOPWORD_IDS: set = set()


def intern_units(units):
    global INTERNED, TOKEN_IDS, ID_TOKENS, STOPWORD_IDS
    vocab = set()
    for u in units:
        vocab.update(u.get("toks") or [])
        for w in u["windows"]:
            vocab.update(w)
    ID_TOKENS = sorted(vocab)
    TOKEN_IDS = {t: i for i, t in enumerate(ID_TOKENS)}
    STOPWORD_IDS = {TOKEN_IDS[w] for w in STOPWORDS if w in TOKEN_IDS}
    INTERNED = True
    for u in units:
        if "toks" in u:
            u["toks"] = array("I", (TOKEN_IDS[t] for t in u["toks"]))
        u["windows"] = [array("I", (TOKEN_IDS[t] for t in w))
                        for w in u["windows"]]
    return units


def encode_tokens(tokens):
    return tuple(TOKEN_IDS.get(t, -1) for t in tokens)


def encode_token(tok):
    return TOKEN_IDS.get(tok, -1)


def decode_gram(gram):
    return " ".join(ID_TOKENS[i] for i in gram)


def decode_token(i):
    return ID_TOKENS[i]


def era_of(fy: int) -> str:
    if fy <= 2000:
        return "pre2001"
    if fy <= 2008:
        return "fas133"
    if fy <= 2012:
        return "fas161"
    if fy <= 2018:
        return "offsetting"
    return "asu"


# ---------------------------------------------------------------------------
# Body access + span extraction
# ---------------------------------------------------------------------------

_DCTX = zstandard.ZstdDecompressor()


def body_text(db_path: str, accession: str, cache: dict) -> str | None:
    if accession in cache:
        return cache[accession]
    text = None
    if db_path and Path(db_path).exists():
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        row = con.execute(
            "SELECT body_sha256 FROM cases WHERE accession = ?", (accession,)
        ).fetchone()
        if row:
            blob = con.execute(
                "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
                (row[0],),
            ).fetchone()
            if blob:
                try:
                    raw = _DCTX.decompress(blob[0], max_output_size=256 * 1024 * 1024)
                    text = html_to_text(raw)
                except Exception:  # noqa: BLE001
                    text = None
        con.close()
    cache[accession] = text
    return text


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


# Year normalization (owner rule, 2026-11-29): in the mining/ML
# tokenization path only, a 4-digit token inside the document's
# own reference window [filing year - 15, filing year + 20]
# normalizes to the special token YEAR_TOKEN; outside the window
# it stays literal (a notional, a section number, a quantity).
# Recognition is a plain 4-digit capture tested by value against
# the window — no century-pattern shape. Spans of record, stored
# text, and every dating/anchoring instrument keep literal years;
# only token streams built through tokenize_years carry the
# normalized form, and settled legs keep the default path.
YEAR_TOKEN = "yr0000"
TOKEN_YEAR_CAPTURE_RE = re.compile(r"[a-z][a-z'\-]*|\d{4}")


def tokenize_years(text: str, fy: int) -> list[str]:
    lo, hi = fy - 15, fy + 20
    out = []
    for t in TOKEN_YEAR_CAPTURE_RE.findall(text.lower()):
        if len(t) == 4 and t.isdigit() and lo <= int(t) <= hi:
            out.append(YEAR_TOKEN)
        else:
            out.append(t)
    return out


# Amount normalization (owner rule extension, 2026-11-29), same
# layer and discipline as years: any NON-ZERO amount normalizes
# to the single special token AMOUNT_TOKEN, so all amounts look
# the same in the vocabulary. Zero stays zero — the zero/non-zero
# boundary is itself evidence in this programme and is never
# erased. Amounts are multi-token surface forms, so the
# recognizer works at text level before token capture:
#   currency forms      $1,000,000   $1.5 million   $ 260
#   accounting parens   $(260)  (260)  ($1,000)
#   scale-word forms    1.5 million  2,500 thousand  five million
#   bare quantities     any remaining non-zero numeric token not
#                       claimed by the year rule (decimals,
#                       comma-grouped, 1-3 or 5+ digit integers)
# Precedence, stated: a bare 4-digit token is the year rule's
# jurisdiction (in-window -> yr0000, outside -> literal); the
# amount forms above claim their spans first, so $1,998 is an
# amount and a bare 2035 maturity year stays literal. Numeric
# identity survives in the vocabulary only as zero vs non-zero
# vs year-window. Stored text and every amount- or date-reading
# instrument keep literals; only token streams built through
# tokenize_normalized carry the normalized form.
AMOUNT_TOKEN = "amt0000"
_SCALE = r"(?:thousand|million|billion|trillion)"
_WORD_NUM = (r"(?:one|two|three|four|five|six|seven|eight|nine|ten|"
             r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
             r"seventeen|eighteen|nineteen|twenty|thirty|forty|"
             r"fifty|sixty|seventy|eighty|ninety|hundred)")
AMOUNT_RE = re.compile(
    r"\$\s*\(?\d[\d,]*(?:\.\d+)?\)?(?:\s*" + _SCALE + r")?"
    r"|\(\s*\$?\s*\d[\d,]*(?:\.\d+)?\s*\)"
    r"|\d[\d,]*(?:\.\d+)?\s+" + _SCALE + r"\b"
    r"|\b" + _WORD_NUM + r"\s+" + _SCALE + r"\b",
    re.IGNORECASE)
ZERO_AMOUNT_RE = re.compile(
    r"\$\s*\(?0(?:\.0+)?\)?|\(\s*\$?\s*0(?:\.0+)?\s*\)"
    r"|\b0(?:\.0+)?\s+" + _SCALE + r"\b", re.IGNORECASE)
_TOKEN_CAPTURE_FULL_RE = re.compile(
    r"amt0000|yr0000|[a-z][a-z'\-]*|\d(?:[\d,]*\d)?(?:\.\d+)?|\d")


def _amount_value(span: str) -> float | None:
    """Numeric value of a digit-bearing amount span (scale words
    applied); None for word-number forms, whose value is not
    needed — they are non-zero by construction (no 'zero million'
    amount form is recognized)."""
    s = span.lower()
    m = re.search(r"\d[\d,]*(?:\.\d+)?", s)
    if not m:
        return None
    v = float(m.group(0).replace(",", ""))
    for word, mult in (("trillion", 1e12), ("billion", 1e9),
                       ("million", 1e6), ("thousand", 1e3)):
        if word in s:
            v *= mult
            break
    return v


# Light inflection layer (owner direction, 2026-11-29): a
# mining-side tokenization variant — plural/singular conflation
# plus possessives, because noun plurals carry the fragmentation
# mass. Named false-friend plurals are NOT conflated (futures is
# a contract class, not the plural of the time word; forwards
# likewise against forward-looking) — the exceptions are part of
# the layer's definition and their would-be mass is counted in
# the variant's price, not hidden. Full stemming (Porter-class)
# prices as a variant leg against this layer, never as the base.
# The layer lives in the tokenization only: mined candidates
# carry their surface-variant sets, EFTS leaf forms enumerate
# surface variants, firing stays literal.
INFLECT_EXCEPTIONS = {"futures", "forwards", "series"}


def inflect_light(tok: str) -> str:
    if tok.endswith("'s"):
        tok = tok[:-2]
    elif tok.endswith("'"):
        tok = tok[:-1]
    if not tok.isalpha() or len(tok) <= 3 or tok in INFLECT_EXCEPTIONS:
        return tok
    if tok.endswith("ies"):
        return tok[:-3] + "y"
    if tok.endswith(("sses", "xes", "zes", "ches", "shes")):
        return tok[:-2]
    if tok.endswith("s") and not tok.endswith(("ss", "us", "is")):
        return tok[:-1]
    return tok


def tokenize_normalized(text: str, fy: int) -> list[str]:
    """Years + non-zero amounts normalized; zero stays '0'."""
    def _sub(m):
        v = _amount_value(m.group(0))
        if v is not None and v == 0:
            return " 0 "
        return " " + AMOUNT_TOKEN + " "
    text = AMOUNT_RE.sub(_sub, text)
    text = ZERO_AMOUNT_RE.sub(" 0 ", text)
    lo, hi = fy - 15, fy + 20
    out = []
    for t in _TOKEN_CAPTURE_FULL_RE.findall(text.lower()):
        if t == AMOUNT_TOKEN or t == YEAR_TOKEN:
            out.append(t)
        elif t[0].isdigit():
            if len(t) == 4 and "," not in t and "." not in t:
                # bare 4-digit token: the year rule's jurisdiction
                out.append(YEAR_TOKEN if lo <= int(t) <= hi else t)
            else:
                # bare quantity: non-zero -> amount; zero -> '0'
                v = float(t.replace(",", ""))
                out.append("0" if v == 0 else AMOUNT_TOKEN)
        else:
            out.append(t)
    return out


def windows_from_toks(toks: list[str], half: int = 40) -> list[list[str]]:
    """Token windows around subject/instrument positions, merged."""
    pos = [i for i, t in enumerate(toks)
           if SUBJECT_RE.match(t) or t in INSTR_TOKEN2LEMMA]
    if not pos:
        return []
    spans = []
    lo = max(0, pos[0] - half)
    hi = min(len(toks), pos[0] + half + 1)
    for p in pos[1:]:
        nlo, nhi = max(0, p - half), min(len(toks), p + half + 1)
        if nlo <= hi:
            hi = max(hi, nhi)
        else:
            spans.append(toks[lo:hi])
            lo, hi = nlo, nhi
    spans.append(toks[lo:hi])
    return spans


def span_windows(text: str, half: int = 40) -> list[list[str]]:
    return windows_from_toks(tokenize(text), half)


# ---------------------------------------------------------------------------
# TF-IDF (hand-rolled: n-grams counted within windows, never across)
# ---------------------------------------------------------------------------

def build_matrix(units, min_df, vocab_cap=6000):
    STOP = STOPWORD_IDS if INTERNED else STOPWORDS
    per_unit = []
    df = Counter()
    tot = Counter()
    for u in units:
        counts = Counter()
        for win in u["windows"]:
            for n in (1, 2, 3):
                for i in range(len(win) - n + 1):
                    gram = tuple(win[i:i + n])
                    if all(w in STOP for w in gram):
                        continue
                    counts[gram] += 1
        per_unit.append(counts)
        for g in counts:
            df[g] += 1
            tot[g] += counts[g]
    vocab = [g for g in df if df[g] >= min_df]
    vocab.sort(key=lambda g: (-df[g], -tot[g], g))
    vocab = vocab[:vocab_cap]
    vidx = {g: i for i, g in enumerate(vocab)}
    n = len(units)
    X = np.zeros((n, len(vocab)), dtype=np.float64)
    for r, counts in enumerate(per_unit):
        for g, c in counts.items():
            j = vidx.get(g)
            if j is not None:
                X[r, j] = (1.0 + math.log(c)) * (math.log((1 + n) / (1 + df[g])) + 1.0)
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return X / norms, vocab


def _count_shard(units):
    STOP = STOPWORD_IDS if INTERNED else STOPWORDS
    per_unit = []
    df = Counter()
    tot = Counter()
    for u in units:
        counts = Counter()
        for win in u["windows"]:
            for n in (1, 2, 3):
                for i in range(len(win) - n + 1):
                    gram = tuple(win[i:i + n])
                    if all(w in STOP for w in gram):
                        continue
                    counts[gram] += 1
        per_unit.append(counts)
        for g in counts:
            df[g] += 1
            tot[g] += counts[g]
    return per_unit, df, tot


def count_units_par(units, workers=8):
    """Per-unit n-gram counts, counted over document shards.

    Counts are integers, so the sharded merge is exact and
    order-independent. This is the shared artifact the TF-IDF
    matrices derive from: two legs that need matrices over
    different row subsets of the same basis (clustering drops
    windowless units; ranking keeps them) count once and derive
    each matrix from these counts.
    """
    from multiprocessing import Pool
    if len(units) < 24 or workers <= 1:
        per_unit, _, _ = _count_shard(units)
        return per_unit
    shards = [units[i::workers] for i in range(workers) if units[i::workers]]
    with Pool(len(shards)) as pool:
        parts = pool.map(_count_shard, shards)
    per_unit = [None] * len(units)
    for si, (pu, _d, _t) in enumerate(parts):
        for k, counts in enumerate(pu):
            per_unit[si + k * workers] = counts
    return per_unit


def matrix_from_counts(per_unit, rows, min_df, vocab_cap=6000):
    """build_matrix's derivation over a selected row subset, from
    precomputed per-unit counts. Over all rows it reproduces
    build_matrix exactly (the optimization proof verifies)."""
    df = Counter()
    tot = Counter()
    for r in rows:
        for g, c in per_unit[r].items():
            df[g] += 1
            tot[g] += c
    vocab = [g for g in df if df[g] >= min_df]
    vocab.sort(key=lambda g: (-df[g], -tot[g], g))
    vocab = vocab[:vocab_cap]
    vidx = {g: i for i, g in enumerate(vocab)}
    n = len(rows)
    X = np.zeros((n, len(vocab)), dtype=np.float64)
    for out_r, r in enumerate(rows):
        for g, c in per_unit[r].items():
            j = vidx.get(g)
            if j is not None:
                X[out_r, j] = (1.0 + math.log(c)) * (math.log((1 + n) / (1 + df[g])) + 1.0)
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return X / norms, vocab


# ---------------------------------------------------------------------------
# Spherical KMeans + stability (ARI medoid over restarts)
# ---------------------------------------------------------------------------

def spherical_kmeans(X, k, rng, iters=60):
    n = X.shape[0]
    # k-means++ seeding under cosine
    cent = [X[rng.integers(n)]]
    d2 = 1.0 - X @ cent[0]
    for _ in range(k - 1):
        probs = np.clip(d2, 0, None)
        s = probs.sum()
        idx = rng.integers(n) if s <= 0 else rng.choice(n, p=probs / s)
        cent.append(X[idx])
        d2 = np.minimum(d2, 1.0 - X @ cent[-1])
    C = np.array(cent)
    labels = np.full(n, -1)
    for _ in range(iters):
        sims = X @ C.T
        new = sims.argmax(axis=1)
        if (new == labels).all():
            break
        labels = new
        for j in range(k):
            members = X[labels == j]
            if len(members):
                c = members.mean(axis=0)
                nrm = np.linalg.norm(c)
                C[j] = c / nrm if nrm > 0 else C[j]
    sims = X @ C.T
    inertia = float((1.0 - sims[np.arange(n), labels]).mean())
    return labels, C, inertia


def ari(a, b):
    n = len(a)
    if n < 2:
        return 1.0
    cont = Counter(zip(a.tolist(), b.tolist()))
    sum_ij = sum(v * (v - 1) / 2 for v in cont.values())
    ca = Counter(a.tolist())
    cb = Counter(b.tolist())
    sum_a = sum(v * (v - 1) / 2 for v in ca.values())
    sum_b = sum(v * (v - 1) / 2 for v in cb.values())
    total = n * (n - 1) / 2
    expected = sum_a * sum_b / total if total else 0.0
    maxidx = 0.5 * (sum_a + sum_b)
    return 1.0 if maxidx == expected else (sum_ij - expected) / (maxidx - expected)


def cluster_basis(X, vocab, k_grid, restarts=20, seed0=20261129):
    """Return (labels, centroids_in_term_space, info) for the chosen k."""
    n = X.shape[0]
    use_svd = X.shape[1] > 1200
    if use_svd:
        r = int(min(80, n - 2))
        gram = X @ X.T
        evals, evecs = np.linalg.eigh(gram)
        order = np.argsort(evals)[::-1][:r]
        evals = np.clip(evals[order], 1e-12, None)
        U = evecs[:, order]
        S = np.sqrt(evals)
        E = U * S  # row embedding
        enorm = np.linalg.norm(E, axis=1, keepdims=True)
        enorm[enorm == 0] = 1.0
        E = E / enorm
        Vt = (X.T @ U) / S  # vocab x r loadings
    else:
        E, Vt = X, None
    grid = {}
    best = None
    for k in k_grid:
        if k >= n:
            continue
        parts = []
        for s in range(restarts):
            rng = np.random.default_rng(seed0 + 1000 * k + s)
            labels, C, inertia = spherical_kmeans(E, k, rng)
            parts.append((labels, C, inertia))
        aris = []
        for i in range(restarts):
            row = [ari(parts[i][0], parts[j][0]) for j in range(restarts) if j != i]
            aris.append(sum(row) / len(row))
        med = int(np.argmax(aris))
        grid[k] = {"mean_ari_medoid": round(float(aris[med]), 4),
                   "inertia": round(float(parts[med][2]), 4)}
        cand = (aris[med], -k, parts[med], k)
        if best is None or cand[0] > best[0] + 0.02 or (
                abs(cand[0] - best[0]) <= 0.02 and k < best[3]):
            best = cand
    _, _, (labels, C, inertia), k = best
    if use_svd:
        Cterms = C @ Vt.T
    else:
        Cterms = C
    info = {"k": k, "k_grid": grid, "svd": use_svd,
            "svd_dims": int(E.shape[1]) if use_svd else None,
            "vocab": int(X.shape[1]), "inertia": round(float(inertia), 4),
            "stability_mean_ari": grid[k]["mean_ari_medoid"]}
    return labels, Cterms, info


# ---------------------------------------------------------------------------
# Bases + inventory
# ---------------------------------------------------------------------------

def load_battery_phrases(leaves_py: str) -> set:
    """Battery surface forms from build_leaves' L list, imported as data
    (a regex over the source mis-pairs quotes and silently under-reads
    the battery — priced on pass 1's first run and cured here)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_leaves", leaves_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    phrases = set()
    for (_id, _cls, _kind, query, _src, _role) in mod.L:
        q = " ".join(query.lower().split())
        phrases.add(q.strip('"'))
        # Split on the RAW query, case-insensitively, before
        # normalization (priced cure, mining/battery-split-
        # pricing.md): EFTS is case-insensitive, so the cured
        # form is the form EFTS itself would honour; splitting
        # the lowercased text with the uppercase patterns
        # never fired. A part with no letter (the zero-value
        # leaves' "0" operand) is dropped by name in the
        # pricing — it is not a phrase.
        for part in re.split(r"\s+OR\s+|\s+NEAR\(\d+\)\s+", query,
                             flags=re.IGNORECASE):
            part = " ".join(part.lower().split()).strip().strip('"')
            if part and any(c.isalpha() for c in part):
                phrases.add(part)
    return phrases


def run_basis(name, units, min_df, kmax, battery, kind, prebuilt=None):
    clustered = [u for u in units if u["windows"]]
    dropped = [u for u in units if not u["windows"]]
    # k kept small against the basis actually clustered (n/k >= ~8 where
    # the basis carries it; the commission's ACTIVE-cell rule, applied
    # to whatever subset of the basis has held bodies).
    kmax_eff = max(3, min(kmax, len(clustered) // 8)) if len(clustered) >= 24 else 3
    k_grid = range(3, kmax_eff + 1)
    out = {"basis": name, "kind": kind,
           "units_in": len(units),
           "units_clustered": len(clustered),
           "units_dropped_no_body": sum(1 for u in units if u.get("no_body")),
           "units_dropped_no_subject": len(dropped) - sum(1 for u in units if u.get("no_body")),
           "distinct_accessions": len({u["accession"] for u in units})}
    if len(clustered) < 12:
        out["verdict"] = "basis too small after drops; not clustered"
        return out
    if prebuilt is not None:
        X, vocab = prebuilt
    else:
        X, vocab = build_matrix(clustered, min_df)
    labels, Cterms, info = cluster_basis(X, vocab, k_grid)
    out.update(info)
    out["n_over_k"] = round(len(clustered) / info["k"], 1)
    clusters = []
    for j in range(info["k"]):
        members = [clustered[i] for i in range(len(clustered)) if labels[i] == j]
        if not members:
            continue
        by_state = Counter(u["state"] for u in members)
        by_era = Counter(u["era"] for u in members)
        purity = max(by_state.values()) / len(members)
        top_idx = np.argsort(Cterms[j])[::-1][:18]
        top_terms = [{"term": decode_gram(vocab[i]) if INTERNED else " ".join(vocab[i]), "w": round(float(Cterms[j][i]), 4),
                      "ngram": len(vocab[i])} for i in top_idx]
        if kind == "cell":
            mixed = purity < 0.70
        else:
            top_words = {t["term"] for t in top_terms[:15]}
            has_absence = any(w in ABSENCE_MARKERS for t in top_words for w in t.split())
            mixed = (not has_absence) and (max(by_era.values()) / len(members) < 0.5)
        cands = []
        if not mixed:
            for t in top_terms:
                if t["ngram"] < 2 or t["term"] in battery:
                    continue
                words = t["term"].split()
                # candidate hygiene: a leaf-shaped phrase carries content
                # at both edges (drops "the company", "interest rate
                # and", "at december" — function-word fragments, named
                # as a noise class in the pass report).
                if words[0] in STOPWORDS or words[-1] in STOPWORDS:
                    continue
                cands.append(t["term"])
                if len(cands) >= 12:
                    break
        clusters.append({
            "cluster": j, "size": len(members),
            "by_state": dict(by_state), "by_era": dict(by_era),
            "purity": round(purity, 3), "mixed": bool(mixed),
            "top_terms": top_terms,
            "candidate_leaves": cands,
            "members": [{"cik": u["cik"], "fy": u["fy"], "accession": u["accession"],
                         "state": u["state"], "era": u["era"]} for u in members],
        })
    clusters.sort(key=lambda c: -c["size"])
    out["clusters"] = clusters
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", default="")
    ap.add_argument("--db-post", default="")
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.knowns)))
    rows = [r for r in rows if r["state"] in RESOLVED]
    battery = load_battery_phrases(args.leaves_py)

    caches = {"pre": {}, "post": {}}
    unit_cache = {}

    def make_unit(r):
        key = (r["accession"], r["risk_class"])
        fy = int(r["fiscal_year"])
        store = "pre" if fy <= 2000 else "post"
        db = args.db_pre if store == "pre" else args.db_post
        text = body_text(db, r["accession"], caches[store])
        u = {"cik": r["cik"], "fy": fy, "accession": r["accession"],
             "class": r["risk_class"], "state": r["state"], "era": era_of(fy),
             "windows": [], "no_body": text is None}
        if text is not None and key not in unit_cache:
            unit_cache[key] = span_windows(text)
        u["windows"] = unit_cache.get(key, [])
        return u

    all_units = [make_unit(r) for r in rows]
    results = []
    for cls in ("fx", "cp"):
        cell = [u for u in all_units if u["class"] == cls and u["era"] == "pre2001"]
        results.append(run_basis(f"A-{cls}-pre2001-cell", cell, min_df=2,
                                 kmax=8, battery=battery, kind="cell"))
    for cls in ("ir", "fx", "cp", "cr", "eq"):
        side = [u for u in all_units if u["class"] == cls and u["state"] == "INACTIVE"]
        results.append(run_basis(f"B-{cls}-inactive", side, min_df=3,
                                 kmax=14, battery=battery, kind="inactive"))
    Path(args.out_json).write_text(json.dumps(
        {"bases": results,
         "form": "TF-IDF word 1-3 grams over +-40-token subject windows; "
                 "L2 spherical KMeans; SVD (Gram form) when vocab > 1200; "
                 "20 restarts per k, ARI medoid partition kept"},
        indent=1))
    for r in results:
        print(r["basis"], "in", r["units_in"], "clustered", r["units_clustered"],
              "no_body", r["units_dropped_no_body"], "no_subj", r["units_dropped_no_subject"],
              "k", r.get("k"), "ari", r.get("stability_mean_ari"),
              "clusters", len(r.get("clusters", [])),
              "mixed", sum(1 for c in r.get("clusters", []) if c["mixed"]),
              "cands", sum(len(c["candidate_leaves"]) for c in r.get("clusters", [])))
    print("DONE")


if __name__ == "__main__":
    main()
