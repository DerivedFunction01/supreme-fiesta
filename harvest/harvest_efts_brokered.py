"""EFTS leaf harvest — venue execution form (lane 02).

Count-first, per DISAMBIGUATION-PLAN.md: a count pass reads every
leaf x form x year cell (filing dates 2001-01-01..2025-12-31; forms
10-K, 10-Q, EX-13); cells over the 8,000 safety margin split
quarter -> month -> week until every harvest cell is under the
margin. The harvest then paginates each cell's hits UNFILTERED into
hits.jsonl (accession, CIKs, form, document type, filing date,
period, names). Nothing is filtered at harvest, for any leaf.

Resumable: counts.json / hits.jsonl / progress.json beside this file
are the state; cells recorded complete are skipped on re-fire (the
staging loop re-uploads them). The tranche runs leaves in priced
order (NEAR, then PHRASE, then TERM; classes ir, fx, cp, cr, eq,
gen) and stops at the soft deadline with coverage recorded.

argv: soft_minutes (tranche budget after counts; 0 = counts only)

Brokered form (working state for the coordinator's gate; not yet a
sealed payload): every fetch routes through the host-local SecBroker
(edgar_sec.infra.broker) — the broker owns the one SecHttpClient, whose
rate limiter is the only pacing point. The per-tree 0.22 s pacing
sleeps and the in-job wall backoff of the unconverted form are retired;
the broker's client carries the program User-Agent and its own retry
policy. The socket path comes from EFTS_BROKER_SOCKET, defaulting to
the standing local-main broker.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

BASE = "https://efts.sec.gov/LATEST/search-index"
BROKER_SOCKET = os.environ.get(
    "EFTS_BROKER_SOCKET", "/home/agent/venue-broker/broker.sock")
_BROKER_CLIENT = None
SCRIPT_DIR = Path(__file__).resolve().parent
# Working/output home: the runner's --out directory (argv[2] from the
# wrap) — counts, hits and progress live there so checkpoint pulls
# carry them. Default: beside this file.
HERE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else SCRIPT_DIR
HERE.mkdir(parents=True, exist_ok=True)
FORMS = ["10-K", "10-Q", "EX-13"]
YEARS = list(range(2001, 2026))
MARGIN = 8000
PAGE = 100
SOFT_MIN = float(sys.argv[1]) if len(sys.argv) > 1 else 0
LOG = []


def log(msg):
    LOG.append(msg)
    print(msg, flush=True)


def _broker():
    global _BROKER_CLIENT
    if _BROKER_CLIENT is None:
        from edgar_sec.infra.broker.broker_client import SecBrokerClient
        _BROKER_CLIENT = SecBrokerClient(BROKER_SOCKET)
    return _BROKER_CLIENT


def efts(q, form, start, end, frm=0, size=1):
    params = {"q": q, "dateRange": "custom", "startdt": start, "enddt": end,
              "forms": form, "from": frm, "size": size}
    url = BASE + "?" + urllib.parse.urlencode(params)
    res = _broker().fetch(url)
    if res.get("status") == "ok":
        return json.loads(res["payload"].decode("utf-8"))
    code = res.get("status_code")
    if code is not None:
        raise urllib.error.HTTPError(
            url, code, res.get("error") or "broker fetch failed", None, None)
    raise RuntimeError(f"broker fetch failed: {res.get('error')}")


def efts_retry(q, form, start, end, frm=0, size=1, tries=4):
    # Brokered form: no sleeps anywhere in this wrapper. The broker's
    # rate limiter is the only pacing point, and the broker's client
    # already retries throttles, 5xx and network errors internally
    # before a failure returns here as data. What remains is the
    # outcome bounds of the unconverted form, kept as counts, not
    # delays: a 400 raises at once; a 403/429 that survives the
    # broker's internal retries is a wall event, counted to the same
    # bound of 10 and then raised, so the phases record it exactly as
    # the unconverted form recorded a wall-exhausted raise; other
    # errors retry to the same count of 4 and then raise.
    wall_tries = 0
    i = 0
    while True:
        try:
            return efts(q, form, start, end, frm, size)
        except urllib.error.HTTPError as exc:
            if exc.code == 400:
                raise
            if exc.code in (403, 429):
                wall_tries += 1
                if wall_tries > 10:
                    raise
                log(f"EFTS {exc.code} (fair-access wall) via broker; wall try {wall_tries}")
                continue
            i += 1
            if i >= tries:
                raise
        except Exception:
            i += 1
            if i >= tries:
                raise


def total_of(data):
    t = data.get("hits", {}).get("total", {})
    return t.get("value", 0), t.get("relation", "eq")


def count_cell(leaf, form, start, end):
    data = efts_retry(leaf["query"], form, start, end, 0, 1)
    return total_of(data)


def split_cells(start, end, level):
    """Split [start,end] into sub-cells at the next level down."""
    s = date.fromisoformat(start)
    e = date.fromisoformat(end)
    cells = []
    if level == "quarter":
        cur = s
        while cur <= e:
            q_end_month = (cur.month - 1) // 3 * 3 + 3
            qe = date(cur.year, q_end_month, 1) + timedelta(days=32)
            qe = qe.replace(day=1) - timedelta(days=1)
            cells.append((cur.isoformat(), min(qe, e).isoformat()))
            cur = qe + timedelta(days=1)
    elif level == "month":
        cur = s
        while cur <= e:
            me = (cur.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
            cells.append((cur.isoformat(), min(me, e).isoformat()))
            cur = me + timedelta(days=1)
    elif level == "week":
        cur = s
        while cur <= e:
            we = min(cur + timedelta(days=6), e)
            cells.append((cur.isoformat(), we.isoformat()))
            cur = we + timedelta(days=1)
    return cells


def main():
    leaves_path = HERE / "leaves.json"
    if not leaves_path.exists():
        leaves_path = SCRIPT_DIR / "leaves.json"
    leaves = json.loads(leaves_path.read_text())
    counts_path = HERE / "counts.json"
    counts = json.loads(counts_path.read_text()) if counts_path.exists() else {}
    progress_path = HERE / "efts-progress.json"
    progress = json.loads(progress_path.read_text()) if progress_path.exists() else {"harvested_cells": []}
    harvested = set(progress.get("harvested_cells", []))

    # ---- Phase C1: year counts
    for leaf in leaves:
        lid = leaf["id"]
        counts.setdefault(lid, {})
        if counts[lid].get("query_error"):
            continue
        for form in FORMS:
            counts[lid].setdefault(form, {})
            for y in YEARS:
                if str(y) in counts[lid][form]:
                    continue
                try:
                    v, rel = count_cell(leaf, form, f"{y}-01-01", f"{y}-12-31")
                    counts[lid][form][str(y)] = {"total": v, "relation": rel}
                except urllib.error.HTTPError as exc:
                    counts[lid]["query_error"] = f"HTTP {exc.code}"
                    log(f"{lid}: QUERY ERROR HTTP {exc.code} — leaf skipped")
                    break
                except Exception as exc:
                    counts[lid][form][str(y)] = {"error": f"{type(exc).__name__}: {exc}"}
            counts_path.write_text(json.dumps(counts, indent=1))
        log(f"C1 {lid} done")
    # ---- Phase C2: splits for over-margin cells
    for leaf in leaves:
        lid = leaf["id"]
        if counts.get(lid, {}).get("query_error"):
            continue
        counts[lid].setdefault("splits", {})
        for form in FORMS:
            for y in YEARS:
                cell = counts[lid][form].get(str(y), {})
                if cell.get("total", 0) <= MARGIN and cell.get("relation") != "gte":
                    continue
                key = f"{form}:{y}"
                if key in counts[lid]["splits"]:
                    continue
                try:
                    subs = []
                    for (s, e) in split_cells(f"{y}-01-01", f"{y}-12-31", "quarter"):
                        v, rel = count_cell(leaf, form, s, e)
                        entry = {"start": s, "end": e, "total": v, "relation": rel, "level": "quarter"}
                        if v > MARGIN or rel == "gte":
                            entry["months"] = []
                            for (ms, me) in split_cells(s, e, "month"):
                                mv, mrel = count_cell(leaf, form, ms, me)
                                mentry = {"start": ms, "end": me, "total": mv, "relation": mrel, "level": "month"}
                                if mv > MARGIN or mrel == "gte":
                                    mentry["weeks"] = []
                                    for (ws, we) in split_cells(ms, me, "week"):
                                        wv, wrel = count_cell(leaf, form, ws, we)
                                        mentry["weeks"].append({"start": ws, "end": we, "total": wv, "relation": wrel, "level": "week"})
                                entry["months"].append(mentry)
                        subs.append(entry)
                    counts[lid]["splits"][key] = subs
                    counts_path.write_text(json.dumps(counts, indent=1))
                    log(f"C2 {lid} {key}: split into {len(subs)} quarters")
                except urllib.error.HTTPError as exc:
                    counts[lid].setdefault("split_errors", {})[key] = f"HTTP {exc.code}"
                    log(f"C2 {lid} {key}: QUERY ERROR HTTP {exc.code} - split skipped")
                except Exception as exc:
                    counts[lid].setdefault("split_errors", {})[key] = f"{type(exc).__name__}: {exc}"
                    log(f"C2 {lid} {key}: SPLIT ERROR {type(exc).__name__} - split skipped")
    log("counts phase complete")

    # ---- Phase H: hit harvest tranche (priced order, soft deadline)
    if SOFT_MIN <= 0:
        progress["counts_complete"] = True
        progress_path.write_text(json.dumps(progress, indent=1))
        (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
        return 0
    deadline = time.time() + SOFT_MIN * 60
    kind_rank = {"near": 0, "phrase": 1, "term": 2, "combination": 3}
    class_rank = {"ir": 0, "fx": 1, "cp": 2, "cr": 3, "eq": 4, "gen": 5, "crypto": 6, "sh": 7, "shared": 7}
    ordered = sorted(leaves, key=lambda l: (kind_rank[l["kind"]], class_rank[l["class"]], l["id"]))

    def cells_for(leaf, form, y):
        lid = leaf["id"]
        cell = counts[lid][form].get(str(y), {})
        splits = counts[lid].get("splits", {}).get(f"{form}:{y}")
        if not splits:
            return [(f"{y}-01-01", f"{y}-12-31", cell.get("total", 0))]
        out = []
        for q in splits:
            if q.get("months"):
                for m in q["months"]:
                    if m.get("weeks"):
                        out.extend((w["start"], w["end"], w["total"]) for w in m["weeks"])
                    else:
                        out.append((m["start"], m["end"], m["total"]))
            else:
                out.append((q["start"], q["end"], q["total"]))
        return out

    hits_path = HERE / "hits.jsonl"
    nhits = sum(1 for _ in hits_path.open()) if hits_path.exists() else 0
    hf = hits_path.open("a")
    for leaf in ordered:
        lid = leaf["id"]
        if counts.get(lid, {}).get("query_error"):
            continue
        for form in FORMS:
            for y in YEARS:
                for (s, e, tot) in cells_for(leaf, form, y):
                    ckey = f"{lid}|{form}|{s}|{e}"
                    if ckey in harvested or tot == 0:
                        continue
                    if time.time() > deadline:
                        progress["harvested_cells"] = sorted(harvested)
                        progress["hits_stored"] = nhits
                        progress_path.write_text(json.dumps(progress, indent=1))
                        hf.close()
                        (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
                        log(f"tranche deadline reached; hits stored {nhits}")
                        return 0
                    try:
                        frm = 0
                        while frm < tot:
                            data = efts_retry(leaf["query"], form, s, e, frm, PAGE)
                            page = data.get("hits", {}).get("hits", [])
                            if not page:
                                break
                            for h in page:
                                src = h.get("_source", {})
                                hf.write(json.dumps({
                                    "leaf": lid, "form": form, "cell": f"{s}..{e}",
                                    "id": h.get("_id"), "adsh": src.get("adsh"),
                                    "ciks": src.get("ciks"), "form_doc": src.get("form"),
                                    "file_type": src.get("file_type"),
                                    "file_date": src.get("file_date"),
                                    "period": src.get("period_of_report"),
                                    "names": src.get("display_names"),
                                }) + "\n")
                                nhits += 1
                            frm += len(page)
                        hf.flush()
                        harvested.add(ckey)
                        progress["harvested_cells"] = sorted(harvested)
                        progress["hits_stored"] = nhits
                        progress_path.write_text(json.dumps(progress, indent=1))
                    except urllib.error.HTTPError as exc:
                        hf.flush()
                        progress.setdefault("hit_errors", {})[ckey] = f"HTTP {exc.code}"
                        progress_path.write_text(json.dumps(progress, indent=1))
                        log(f"H {lid} {ckey}: QUERY ERROR HTTP {exc.code} - cell skipped, re-walks on resume")
                    except Exception as exc:
                        hf.flush()
                        progress.setdefault("hit_errors", {})[ckey] = f"{type(exc).__name__}: {exc}"
                        progress_path.write_text(json.dumps(progress, indent=1))
                        log(f"H {lid} {ckey}: FETCH ERROR {type(exc).__name__} - cell skipped, re-walks on resume")
        log(f"H {lid} done; hits {nhits}")
    hf.close()
    progress["hits_stored"] = nhits
    # Leaves carrying a counts-phase query_error are skipped by the hits
    # phase by design; where such a leaf still carries counted (nonzero)
    # cells, those cells stand unwalked and the leaf is a standing gap on
    # the run's face, named here so the completeness flag cannot assert
    # over it.
    qe_leaves = []
    for lid, entry in counts.items():
        if not entry.get("query_error"):
            continue
        has_counted = False
        for form_counts in entry.values():
            if not isinstance(form_counts, dict):
                continue
            for year_counts in form_counts.values():
                if isinstance(year_counts, dict) and year_counts.get("total", 0) > 0:
                    has_counted = True
        if has_counted:
            qe_leaves.append(lid)
    if qe_leaves:
        progress["query_error_leaves"] = sorted(qe_leaves)
    if progress.get("hit_errors") or qe_leaves:
        # Cells the hits-fetch guard skipped stand unharvested and re-walk on
        # resume; a tranche with standing hit_errors is not complete, and the
        # flag must not assert over them (completeness reads would otherwise
        # take the flag alone and miss the gap on the run's own face).
        progress["tranche_complete"] = False
        progress_path.write_text(json.dumps(progress, indent=1))
        (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
        log(f"tranche incomplete; {len(progress.get('hit_errors', {}))} hit-error cells stand for resume; {len(qe_leaves)} query-error leaves stand unwalked; hits stored {nhits}")
        return 0
    progress["tranche_complete"] = True
    progress_path.write_text(json.dumps(progress, indent=1))
    (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
    log(f"tranche complete; hits stored {nhits}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
