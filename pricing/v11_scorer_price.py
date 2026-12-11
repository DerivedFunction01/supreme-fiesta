#!/usr/bin/env python3
"""Lane 03 (successor): price the Gemini v1.1 dimension scorer as a
bake-off candidate on the register basis.

Form: per class, a multinomial logistic scorer over (a) our leaf-hit
features for the class (the cascade's input layer: harvest/leaves.json
leaves of the class plus the gen shared leaves, evaluated offline over
the filing's packet text) and (b) the package's 26 dimension features
in four groups (firm 7, reporting 6, prose 7, era 6), ported verbatim
from the package's probe (extract_4dim_extras,
research/probe_4dim_expanded.py in supreme-fiesta-v11-delta).

Protocol (the candidate's own eval form, re-based): sha1(cik) % 5
CIK-grouped folds, out-of-fold scores, gold-only sample weights,
per-class L2 (ir 5.0, else 2.0, the probe's values), ACTIVE
threshold swept 0.25..0.70 (19 steps) on pooled OOF scores and
chosen by Youden's J for ACTIVE_YE vs the rest; EXITED_YE predicted
when p_exited >= 0.45 and the filing is not predicted ACTIVE (the
package's fixed exited rule). Their multi-class J and HMM smoothing
ride unshipped modules (optimal_cascade, combined_efts_model) and
are not reproduced; the price is precision / recall per era x class
against the register's 0.80 headline bar.

Forms priced per class: BASE (leaf features only), FULL (leaves +
all 26 dims), EXPR (leaves + the 24 EFTS-expressible dims; the two
named unexpressible dims -- prose p_cp_matrix, era e_sfas119 --
excluded). Classes fitted: ir, fx, cp, cr. EQ is not fitted: the
candidate's EQ head is a named gap (unfit on the package's own
basis), reported as population only. Boolean baseline on the same
labels: the cascade's leaf-union stage (predict ACTIVE_YE iff at
least one class leaf fires).

Labels: file-order heads keyed (cik, fiscal_year, risk_class) over
the staged current-gold snapshot. Bodies: seen-pass1 packets.
Era split: mining era_of. Pure stdlib (the venue container carries
no numpy); fits and feature extraction parallelize over a process
pool, every fit deterministic (zero init, fixed epochs).
"""
import argparse, csv, hashlib, json, math, re, sys, time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ERAS = ["pre2001", "fas133", "fas161", "offsetting", "asu"]
STATE = {"INACTIVE": 0, "ACTIVE_YE": 1, "EXITED_YE": 2}
CLASSES = ["ir", "fx", "cp", "cr"]
TOKEN_RE = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*")
EPOCHS = 200
LR = 0.5


def era_of(fy):
    if fy <= 2000: return "pre2001"
    if fy <= 2008: return "fas133"
    if fy <= 2012: return "fas161"
    if fy <= 2018: return "offsetting"
    return "asu"


def load_labels(knowns_path):
    heads = {}
    with open(knowns_path, newline="") as fh:
        for row in csv.DictReader(fh):
            key = (row["cik"].lstrip("0") or "0",
                   int(row["fiscal_year"]), row["risk_class"])
            heads[key] = row["state"]
    return heads


# ---------------- leaf query evaluation (offline) ----------------
# Register forms (censused): phrase, bare term, OR of atoms,
# atom NEAR(w) atom. No (A OR B) NEAR C and no parenthesized
# compounds stand in the register (the delta-2 intake's syntax laws).

def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def atom_positions(atom, pos, toks):
    atom = atom.strip()
    if atom.startswith('"') and atom.endswith('"'):
        words = TOKEN_RE.findall(atom[1:-1].lower())
        if not words:
            return []
        out = []
        n = len(toks)
        for s in pos.get(words[0], []):
            if s + len(words) <= n and toks[s:s + len(words)] == words:
                out.append(s)
        return out
    if " OR " in atom:
        out = []
        for part in atom.split(" OR "):
            out.extend(atom_positions(part, pos, toks))
        return sorted(out)
    return list(pos.get(atom.lower(), []))


def split_or(q):
    parts, cur, inq = [], [], False
    for t in q.split(" "):
        if t.count('"') % 2 == 1:
            inq = not inq
        if t == "OR" and not inq:
            parts.append(" ".join(cur)); cur = []
        else:
            cur.append(t)
    parts.append(" ".join(cur))
    return parts


def eval_query(query, pos, toks):
    q = query.strip()
    m = re.match(r"^(.+?)\s+NEAR\((\d+)\)\s+(.+)$", q)
    if m:
        left = atom_positions(m.group(1), pos, toks)
        right = atom_positions(m.group(3), pos, toks)
        if not left or not right:
            return False
        w = int(m.group(2))
        j = 0
        for a in left:
            while j < len(right) and right[j] < a - w:
                j += 1
            if j < len(right) and abs(right[j] - a) <= w:
                return True
        return False
    if " OR " in q:
        return any(eval_query(part, pos, toks) for part in split_or(q))
    if " AND " in q:
        return all(eval_query(part, pos, toks) for part in q.split(" AND "))
    return bool(atom_positions(q, pos, toks))


# ---------------- dimension features ----------------
# Ported verbatim from the package probe's extract_4dim_extras
# (substring features over the lowercased, whitespace-collapsed
# text). Group order: firm(7) reporting(6) prose(7) era(6).

DIM_NAMES = [
    "firm.var_debt", "firm.no_debt", "firm.for_ops", "firm.for_debt",
    "firm.purch_obl", "firm.passthrough", "firm.conv_buyback",
    "rep.deriv_bs", "rep.oci_cfh", "rep.lvl2_fv", "rep.isda_csa",
    "rep.item305_tab", "rep.item305_hypo",
    "prose.eff_fix", "prose.rate_lock", "prose.fx_named",
    "prose.cp_matrix", "prose.tense_fut", "prose.zero_bal",
    "prose.policy_only",
    "era.asu_2017", "era.sfas119", "era.libor_sofr", "era.vppa",
    "era.mod", "era.asu",
]
UNEXPRESSIBLE = {"prose.cp_matrix", "era.sfas119"}


def dim_features(tl, fy):
    f_var_debt = float(any(q in tl for q in ("variable-rate debt", "variable rate debt", "floating-rate debt", "floating rate debt", "revolving credit facility", "senior credit facility")))
    f_no_debt = float(any(q in tl for q in ("no long-term debt", "no borrowings outstanding", "no debt outstanding")))
    f_for_ops = float(any(q in tl for q in ("foreign subsidiaries", "international operations", "foreign currency denominated", "denominated in foreign currencies")))
    f_for_debt = float(any(q in tl for q in ("foreign-denominated debt", "euro-denominated", "yen-denominated", "sterling-denominated")))
    f_purch_obl = float("purchase obligations" in tl or "purchase commitments" in tl)
    f_passthrough = float(any(q in tl for q in ("pass-through", "cost-plus", "escalator clause", "fuel surcharge")))
    f_conv_buyback = float(any(q in tl for q in ("convertible senior notes", "convertible notes", "share repurchase program")))
    r_deriv_bs = float("derivative assets" in tl or "derivative liabilities" in tl)
    r_oci_cfh = float("accumulated other comprehensive" in tl and ("cash flow hedge" in tl or "derivative" in tl))
    r_lvl2_fv = float(("level 2" in tl or "observable inputs" in tl) and ("swap" in tl or "forward" in tl or "derivative" in tl))
    r_isda_csa = float("isda" in tl or "credit support annex" in tl or "master netting" in tl or "variation margin" in tl)
    r_item305_tab = float("weighted-average" in tl or "weighted average" in tl)
    r_item305_hypo = float("hypothetical" in tl and ("100 basis points" in tl or "10%" in tl or "sensitivity analysis" in tl))
    p_eff_fix = float(any(q in tl for q in ("effectively fixed", "effectively convert", "effectively converts", "convert variable-rate", "convert floating-rate", "receive-variable", "pay-fixed", "receive-fixed", "pay-variable")))
    p_rate_lock = float(any(q in tl for q in ("rate lock", "lock agreement", "treasury lock", "interest rate lock", "forward-starting", "forward starting")))
    p_fx_named = float(any(q in tl for q in ("foreign currency exchange", "currency exchange contract", "fx forward", "fx swap", "foreign exchange option", "currency option", "forward exchange contract", "foreign currency hedge", "hedges of forecasted")))
    p_cp_matrix = float(
        any(q in tl for q in ("crude oil", "natural gas", "jet fuel", "heating oil", "diesel", "gasoline", "propane", "electricity", "aluminum", "copper", "gold", "silver", "wheat", "corn", "soybean", "sugar", "coffee", "cotton", "cattle", "lumber"))
        and any(q in tl for q in ("swap", "swaps", "forward", "forwards", "futures", "collar", "collars", "option", "options", "hedg")))
    p_tense_fut = float(any(q in tl for q in ("maturing through", "expire through", "expiring through", "maturing in 20", "matures in 20", "maturing between")))
    p_zero_bal = float(any(q in tl for q in ("no derivative instruments", "not hold any derivative", "no open derivative", "no outstanding derivative", "fair value was zero", "no interest rate swap", "no foreign currency", "no commodity")))
    p_policy_only = float(any(q in tl for q in ("may enter into", "from time to time enter into", "may use derivative", "policy permits")))
    e_asu_2017 = float(any(q in tl for q in ("cumulative basis adjustment", "excluded component", "excluded components", "forward points", "last-of-layer", "portfolio layer", "contractually specified", "qualitative assessment")))
    e_sfas119 = float(fy <= 2000 and ("notional" in tl or "off-balance-sheet" in tl or "off-balance sheet" in tl))
    e_libor_sofr = float(any(q in tl for q in ("sofr", "sonia", "euribor", "libor")) and ("swap" in tl or "collar" in tl or "cap" in tl))
    e_vppa = float("virtual power purchase" in tl or "power purchase agreement" in tl)
    e_era_mod = float(fy >= 2009)
    e_era_asu = float(fy >= 2018)
    return [f_var_debt, f_no_debt, f_for_ops, f_for_debt, f_purch_obl,
            f_passthrough, f_conv_buyback, r_deriv_bs, r_oci_cfh,
            r_lvl2_fv, r_isda_csa, r_item305_tab, r_item305_hypo,
            p_eff_fix, p_rate_lock, p_fx_named, p_cp_matrix,
            p_tense_fut, p_zero_bal, p_policy_only, e_asu_2017,
            e_sfas119, e_libor_sofr, e_vppa, e_era_mod, e_era_asu]


# ---------------- scorer (sparse multinomial logreg) ----------------
# Rows are sparse dicts {feature_index: value}; the bias is a
# separate 3-vector. Full-batch gradient descent, zero init,
# fixed epochs -- deterministic.

def fit_logreg(rows, y, d, reg):
    n = len(rows)
    W = [[0.0] * 3 for _ in range(d)]
    b = [0.0] * 3
    for _ in range(EPOCHS):
        G = [[0.0] * 3 for _ in range(d)]
        gb = [0.0] * 3
        for i in range(n):
            row = rows[i]
            s = [b[0], b[1], b[2]]
            for j, v in row.items():
                wj = W[j]
                s[0] += wj[0] * v; s[1] += wj[1] * v; s[2] += wj[2] * v
            mx = max(s)
            e0, e1, e2 = math.exp(s[0] - mx), math.exp(s[1] - mx), math.exp(s[2] - mx)
            z = e0 + e1 + e2
            p = (e0 / z, e1 / z, e2 / z)
            yi = y[i]
            for c in range(3):
                diff = p[c] - (1.0 if c == yi else 0.0)
                gb[c] += diff
                if diff != 0.0:
                    for j, v in row.items():
                        G[j][c] += diff * v
        step = LR / n
        pen = LR * reg / n
        for j in range(d):
            wj, gj = W[j], G[j]
            wj[0] -= step * gj[0] + pen * wj[0]
            wj[1] -= step * gj[1] + pen * wj[1]
            wj[2] -= step * gj[2] + pen * wj[2]
        b[0] -= step * gb[0]; b[1] -= step * gb[1]; b[2] -= step * gb[2]
    return W, b


def predict_row(row, W, b):
    s = [b[0], b[1], b[2]]
    for j, v in row.items():
        wj = W[j]
        s[0] += wj[0] * v; s[1] += wj[1] * v; s[2] += wj[2] * v
    mx = max(s)
    e = [math.exp(x - mx) for x in s]
    z = sum(e)
    return [x / z for x in e]


def pr_counts(y_true, y_pred):
    tp = fp = fn = tn = 0
    for a, p in zip(y_true, y_pred):
        if p == 1 and a == 1: tp += 1
        elif p == 1: fp += 1
        elif a == 1: fn += 1
        else: tn += 1
    return tp, fp, fn, tn


def pr_pair(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    return p, r


def fit_fold(task):
    rows, y, d, reg, va_pairs = task
    W, b = fit_logreg(rows, y, d, reg)
    return [(i, predict_row(vrow, W, b)) for i, vrow in va_pairs]


def score_form(rows, y, ciks, eras, reg, pool):
    n = len(y)
    d = max((max(r) for r in rows if r), default=-1) + 1
    folds = [int(hashlib.sha1(c.encode()).hexdigest(), 16) % 5 for c in ciks]
    oof = [[0.0, 0.0, 0.0] for _ in range(n)]
    tasks = []
    for k in range(5):
        tr = [i for i in range(n) if folds[i] != k]
        va = [i for i in range(n) if folds[i] == k]
        if len({y[i] for i in tr}) < 2:
            continue
        tasks.append(([rows[i] for i in tr], [y[i] for i in tr], d, reg,
                      [(i, rows[i]) for i in va]))
    results = pool.map(fit_fold, tasks)
    seen = [False] * n
    for res in results:
        for i, p in res:
            oof[i] = p; seen[i] = True
    # rows never validated (degenerate folds) get the prior
    prior = [sum(1 for v in y if v == c) / n for c in range(3)]
    for i in range(n):
        if not seen[i]:
            oof[i] = prior
    best = None
    for step_i in range(19):
        thr = 0.25 + 0.025 * step_i
        pred_a = [1 if oof[i][1] >= thr else 0 for i in range(n)]
        tp, fp, fn, tn = pr_counts(y, pred_a)
        sens = tp / (tp + fn) if tp + fn else 0.0
        spec = tn / (tn + fp) if tn + fp else 0.0
        j = sens + spec - 1.0
        if best is None or j > best[0]:
            best = (j, thr)
    thr = best[1]
    pred = [1 if oof[i][1] >= thr else (2 if oof[i][2] >= 0.45 else 0)
            for i in range(n)]
    out = {"threshold": round(thr, 3), "youden_j_active": round(best[0], 4),
           "overall": {}, "eras": {}}
    for name in ["ALL"] + ERAS:
        idx = [i for i in range(n) if name == "ALL" or eras[i] == name]
        yy = [y[i] for i in idx]; pp = [pred[i] for i in idx]
        tp, fp, fn, tn = pr_counts(yy, [1 if p == 1 else 0 for p in pp])
        p, r = pr_pair(tp, fp, fn)
        tp2 = sum(1 for a, q in zip(yy, pp) if a == 2 and q == 2)
        fp2 = sum(1 for a, q in zip(yy, pp) if a != 2 and q == 2)
        fn2 = sum(1 for a, q in zip(yy, pp) if a == 2 and q != 2)
        p2, r2 = pr_pair(tp2, fp2, fn2)
        cell = {"n": len(idx), "act_n": sum(1 for v in yy if v == 1),
                "act_tp": tp, "act_fp": fp, "act_fn": fn,
                "act_p": None if p is None else round(p, 4),
                "act_r": None if r is None else round(r, 4),
                "ex_n": sum(1 for v in yy if v == 2),
                "ex_p": None if p2 is None else round(p2, 4),
                "ex_r": None if r2 is None else round(r2, 4),
                "bar_act": bool(p is not None and r is not None
                                and p >= 0.80 and r >= 0.80)}
        if name == "ALL":
            out["overall"] = cell
        else:
            out["eras"][name] = cell
    return out


# ---------------- feature extraction (parallel) ----------------

_LEAVES = None
_PDIR = None


def _init(leaves, pdir):
    global _LEAVES, _PDIR
    _LEAVES = leaves
    _PDIR = pdir


def extract_one(item):
    cik, fy, labs = item
    pk = Path(_PDIR) / f"{cik}_{fy}" / "packet.txt"
    text = pk.read_text(errors="replace")
    toks = tokenize(text)
    pos = defaultdict(list)
    for i, t in enumerate(toks):
        pos[t].append(i)
    tl = re.sub(r"\s+", " ", text.lower())
    hits = {}
    for cls, lfs in _LEAVES.items():
        hits[cls] = [1 if eval_query(lf["query"], pos, toks) else 0
                     for lf in lfs]
    return {"cik": cik, "fy": fy, "era": era_of(fy), "labels": labs,
            "dims": dim_features(tl, fy), "hits": hits}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--packets", required=True)
    ap.add_argument("--leaves", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    t0 = time.time()

    heads = load_labels(args.knowns)
    decided = sorted({(c, f) for (c, f, _rc) in heads})
    leaves = json.loads(Path(args.leaves).read_text())
    leaf_by_class = {}
    for lf in leaves:
        leaf_by_class.setdefault(lf["class"], []).append(lf)

    pdir = Path(args.packets)
    items = []
    for (cik, fy) in decided:
        pk = pdir / f"{cik}_{fy}" / "packet.txt"
        if not pk.exists() or pk.stat().st_size <= 500:
            continue
        labs = {}
        ok = True
        for rc in ["ir", "fx", "cp", "cr", "eq"]:
            st = heads.get((cik, fy, rc))
            if st not in STATE:
                ok = False; break
            labs[rc] = STATE[st]
        if ok:
            items.append((cik, fy, labs))
    with Pool(args.workers, initializer=_init,
              initargs=(leaf_by_class, str(pdir))) as pool:
        rows = pool.map(extract_one, items)
    covered = len(rows)
    print(f"docs {covered} wall {time.time()-t0:.1f}s", flush=True)

    expr_idx = [i for i, nm in enumerate(DIM_NAMES) if nm not in UNEXPRESSIBLE]
    result = {
        "population": {
            "decided_filings_register": len(decided),
            "packet_covered_filings": covered,
            "classes_fitted": CLASSES,
            "eq_gap_population": {},
        },
        "forms": {}, "leaf_union_baseline": {},
        "dim_names": DIM_NAMES,
        "unexpressible_dims": sorted(UNEXPRESSIBLE),
    }
    for e in ERAS:
        sel = [r for r in rows if r["era"] == e]
        result["population"]["eq_gap_population"][e] = {
            "n": len(sel),
            "act_n": sum(1 for r in sel if r["labels"]["eq"] == 1),
            "ex_n": sum(1 for r in sel if r["labels"]["eq"] == 2),
        }

    # feature layout per class: [class leaves | gen leaves | dims...]
    for rc in CLASSES:
        reg = 5.0 if rc == "ir" else 2.0
        y = [r["labels"][rc] for r in rows]
        ciks = [r["cik"] for r in rows]
        eras = [r["era"] for r in rows]
        nleaf = len(leaf_by_class.get(rc, [])) + len(leaf_by_class.get("gen", []))
        base_rows, full_rows, expr_rows = [], [], []
        for r in rows:
            leaf_idx = [i for i, v in enumerate(
                r["hits"].get(rc, []) + r["hits"].get("gen", [])) if v]
            brow = {i: 1.0 for i in leaf_idx}
            frow = dict(brow)
            for k, dv in enumerate(r["dims"]):
                if dv:
                    frow[nleaf + k] = dv
            erow = dict(brow)
            for k, di in enumerate(expr_idx):
                if r["dims"][di]:
                    erow[nleaf + k] = r["dims"][di]
            base_rows.append(brow); full_rows.append(frow); expr_rows.append(erow)
        with Pool(args.workers) as pool:
            result["forms"][rc] = {
                "base": score_form(base_rows, y, ciks, eras, reg, pool),
                "full": score_form(full_rows, y, ciks, eras, reg, pool),
                "expr": score_form(expr_rows, y, ciks, eras, reg, pool),
            }
        union = [1 if any(r["hits"].get(rc, [])) else 0 for r in rows]
        base = {"overall": {}, "eras": {}}
        for name in ["ALL"] + ERAS:
            idx = [i for i in range(len(y)) if name == "ALL" or eras[i] == name]
            yy = [y[i] for i in idx]; pp = [union[i] for i in idx]
            tp, fp, fn, tn = pr_counts(yy, pp)
            p, r = pr_pair(tp, fp, fn)
            cell = {"n": len(idx), "act_n": sum(1 for v in yy if v == 1),
                    "act_tp": tp, "act_fp": fp, "act_fn": fn,
                    "act_p": None if p is None else round(p, 4),
                    "act_r": None if r is None else round(r, 4)}
            if name == "ALL":
                base["overall"] = cell
            else:
                base["eras"][name] = cell
        result["leaf_union_baseline"][rc] = base
        print(f"{rc} done wall {time.time()-t0:.1f}s", flush=True)

    Path(args.out_json).write_text(json.dumps(result, indent=1))
    print(f"V11_OK docs {covered} wall {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
