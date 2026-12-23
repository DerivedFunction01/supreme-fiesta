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
staging loop re-uploads them). A cell whose EFTS call fails is
recorded errored in the run's state (query_error in counts for the
year-count leg, errored_cells in progress for the split leg and
the hit phase), skipped for this run, and retried on the next
fire; no one cell's error ends
a run. The tranche runs leaves in priced
order (NEAR, then PHRASE, then TERM; classes ir, fx, cp, cr, eq,
gen) and stops at the soft deadline with coverage recorded.

argv: soft_minutes (tranche budget after counts; 0 = counts only)
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

UA = {"User-Agent": "Muse research (derivative-user front-side replication) contact: agent@muse.local"}
BASE = "https://efts.sec.gov/LATEST/search-index"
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


def efts(q, form, start, end, frm=0, size=1):
    params = {"q": q, "dateRange": "custom", "startdt": start, "enddt": end,
              "forms": form, "from": frm, "size": size}
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def efts_retry(q, form, start, end, frm=0, size=1, tries=4):
    # 403/429 from EFTS is fair-access enforcement, not a transient error:
    # it arrives as a step change when aggregate request volume trips the
    # wall (measured 2026-11-29: a 15-client wave walled simultaneously on
    # both locals; the one client whose remainder finished before the wall
    # completed clean). The cure is a long, jittered backoff that rides the
    # wall out inside the job instead of four quick retries and a fatal
    # raise. Other errors keep the short retry form.
    last = None
    wall_tries = 0
    i = 0
    while True:
        try:
            return efts(q, form, start, end, frm, size)
        except urllib.error.HTTPError as exc:
            if exc.code == 400:
                raise
            last = exc
            if exc.code in (403, 429):
                wall_tries += 1
                if wall_tries > 10:
                    raise
                delay = min(480, 60 * (2 ** (wall_tries - 1))) + (wall_tries * 7) % 23
                log(f"EFTS {exc.code} (fair-access wall); backing off {delay}s (wall try {wall_tries})")
                # Sleep in <=45 s chunks with a heartbeat write: a
                # CPU-delta wedge detector reaped two opal jobs on
                # 2026-11-29 whose only fault was sitting in this
                # designed sleep (reconcile supplement 2). The
                # heartbeat file is the liveness signal a
                # checkpoint-freshness reader can see.
                left = delay
                while left > 0:
                    step = min(45, left)
                    time.sleep(step); left -= step
                    try:
                        (HERE / "efts-heartbeat.json").write_text(
                            json.dumps({"t": time.time(), "state": "wall-backoff",
                                        "wall_tries": wall_tries}))
                    except Exception:
                        pass
                continue
            i += 1
            if i >= tries:
                raise
            time.sleep(5 * i)
        except Exception as exc:
            last = exc
            i += 1
            if i >= tries:
                raise
            time.sleep(5 * i)


def total_of(data):
    t = data.get("hits", {}).get("total", {})
    return t.get("value", 0), t.get("relation", "eq")


def error_text(exc):
    """The one error-record form for both phases: a failure is
    recorded against its unit in the run's JSON state, logged, and
    the run continues — no phase lets a failure kill the run."""
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    return f"{type(exc).__name__}: {exc}"


def count_cell(leaf, form, start, end):
    data = efts_retry(leaf["query"], form, start, end, 0, 1)
    time.sleep(0.22)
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
                    counts[lid]["query_error"] = error_text(exc)
                    log(f"{lid}: QUERY ERROR {error_text(exc)} — leaf skipped")
                    break
                except Exception as exc:
                    counts[lid][form][str(y)] = {"error": error_text(exc)}
            counts_path.write_text(json.dumps(counts, indent=1))
        log(f"C1 {lid} done")
    # ---- Phase C2: splits for over-margin cells
    # Errored split cells ride the hit phase's "errored_cells" record
    # (see Phase H), materialized only when a cell errors.
    errored = progress.get("errored_cells")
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
                ckey = f"{lid}|{key}"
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
                except Exception as exc:
                    # The hit phase's semantics, in the split leg:
                    # record the cell, skip it, continue; the split
                    # stands uncomputed, so a re-fire retries it.
                    if errored is None:
                        errored = progress["errored_cells"] = {}
                    errored[ckey] = error_text(exc)
                    progress_path.write_text(json.dumps(progress, indent=1))
                    log(f"C2 {lid} {key}: CELL ERROR "
                        f"{error_text(exc)} — cell skipped")
                    continue
                counts_path.write_text(json.dumps(counts, indent=1))
                if errored and ckey in errored:
                    del errored[ckey]
                    progress_path.write_text(json.dumps(progress, indent=1))
                log(f"C2 {lid} {key}: split into {len(subs)} quarters")
    log("counts phase complete")

    # ---- Phase H: hit harvest tranche (priced order, soft deadline)
    if SOFT_MIN <= 0:
        progress["counts_complete"] = True
        progress_path.write_text(json.dumps(progress, indent=1))
        if errored:
            log(f"errored cells {len(errored)}: {', '.join(sorted(errored))}")
        (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
        return 0
    deadline = time.time() + SOFT_MIN * 60
    kind_rank = {"near": 0, "phrase": 1, "term": 2}
    class_rank = {"ir": 0, "fx": 1, "cp": 2, "cr": 3, "eq": 4, "gen": 5, "crypto": 6}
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
    # Errored hit cells, recorded in the run's progress state under
    # "errored_cells" — the key materializes only when a cell errors,
    # so an error-free run's outputs keep their standing form exactly.
    errored = progress.get("errored_cells")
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
                        if errored:
                            log(f"errored cells {len(errored)}: "
                                f"{', '.join(sorted(errored))}")
                        (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
                        log(f"tranche deadline reached; hits stored {nhits}")
                        return 0
                    frm = 0
                    try:
                        while frm < tot:
                            data = efts_retry(leaf["query"], form, s, e, frm, PAGE)
                            time.sleep(0.22)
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
                            time.sleep(0.22)
                    except Exception as exc:
                        # The counts phase's semantics, in the hit
                        # phase: record the cell, skip it, continue;
                        # it stays unharvested for a re-fire's retry.
                        hf.flush()
                        if errored is None:
                            errored = progress["errored_cells"] = {}
                        errored[ckey] = error_text(exc)
                        progress["hits_stored"] = nhits
                        progress_path.write_text(json.dumps(progress, indent=1))
                        log(f"H {ckey}: CELL ERROR {error_text(exc)} — cell skipped")
                        continue
                    hf.flush()
                    if errored and ckey in errored:
                        del errored[ckey]
                    harvested.add(ckey)
                    progress["harvested_cells"] = sorted(harvested)
                    progress["hits_stored"] = nhits
                    progress_path.write_text(json.dumps(progress, indent=1))
        log(f"H {lid} done; hits {nhits}")
    hf.close()
    progress["tranche_complete"] = True
    progress["hits_stored"] = nhits
    progress_path.write_text(json.dumps(progress, indent=1))
    if errored:
        log(f"errored cells {len(errored)}: {', '.join(sorted(errored))}")
    (HERE / "efts-harvest-log.txt").write_text("\n".join(LOG))
    log(f"tranche complete; hits stored {nhits}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
