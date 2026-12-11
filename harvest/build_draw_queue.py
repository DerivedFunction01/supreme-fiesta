"""Stratified draw queue for lane 13 — venue execution form (lane 02).

SQL-shaped join: the oracle panel (derivatives_data.csv) joined to
the held 10-K fixture store on CIK x fiscal year (CIK from the
accession prefix; fiscal year from report_date under the Compustat
convention — a fiscal year ends Jun FY .. May FY+1, so report months
01-05 map to FY = year-1). Register filings (knowns.csv) are
excluded at build time; lane 13 also skips them at consume time.

Strata: era x panel reading.
  eras:    pre133 (FY<=2000), fas133 (2001-2008), fas161 (2009-2012),
           offsetting (2013-2018), asu2017 (2019+)
  reading: flags_no_rollup (user=0, some class flag=1),
           user_no_flags (user=1, no class flags),
           user_flags (user=1, some class flag=1),
           nonuser (user=0, no class flags)
Ordering: repeated rounds. Each round walks eras in order and,
within an era, readings in adjacency order (flags_no_rollup,
user_no_flags, user_flags, nonuser), emitting weight-many candidates
per stratum (disagreement shapes weigh 2, others 1) in seeded random
order within the stratum. Top-down consumption therefore yields
era x reading stratified batches; a short stratum's slide stays in
its era first, then reaches neighbouring readings, per the owner's
sliding-window rule. The full unregistered joined population is
queued — depth per stratum is whatever the population holds, and the
summary names any stratum under the 20-deep buffer line.

argv: panel.csv, knowns.csv, fixture.sqlite, out_prefix, seed
Outputs: <out_prefix>.csv, <out_prefix>-summary.json
"""
import csv
import json
import random
import sqlite3
import sys
from pathlib import Path

PANEL, KNOWNS, STORE, OUT_PREFIX, SEED = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])

ERAS = ["pre133", "fas133", "fas161", "offsetting", "asu2017"]
READINGS = ["flags_no_rollup", "user_no_flags", "user_flags", "nonuser"]
WEIGHT = {"flags_no_rollup": 2, "user_no_flags": 2, "user_flags": 1, "nonuser": 1}
BUFFER = 20


def era_of(fy):
    if fy <= 2000:
        return "pre133"
    if fy <= 2008:
        return "fas133"
    if fy <= 2012:
        return "fas161"
    if fy <= 2018:
        return "offsetting"
    return "asu2017"


def reading_of(user, ir, fx, cp):
    any_flag = any(v == 1 for v in (ir, fx, cp))
    if user == 1 and any_flag:
        return "user_flags"
    if user == 1:
        return "user_no_flags"
    if any_flag:
        return "flags_no_rollup"
    return "nonuser"


def main():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE panel (cik INT, user INT, fx INT, ir INT, cp INT, year INT)")
    with open(PANEL) as fh:
        for r in csv.DictReader(fh):
            def num(x):
                return int(x) if x not in ("", None) else None
            con.execute(
                "INSERT INTO panel VALUES (?,?,?,?,?,?)",
                (int(r["cik"]), num(r["user"]), num(r["fx_user"]),
                 num(r["ir_user"]), num(r["cp_user"]), int(r["year"])),
            )
    known = set()
    with open(KNOWNS) as fh:
        for r in csv.DictReader(fh):
            known.add((int(r["cik"]), int(r["fiscal_year"])))
    store = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    store.row_factory = sqlite3.Row
    cases = store.execute(
        "SELECT accession, form, filing_date, report_date FROM cases WHERE form = '10-K'"
    ).fetchall()
    store.close()

    joined, unjoined, no_report_date = [], 0, 0
    for c in cases:
        if not c["report_date"]:
            no_report_date += 1
            continue
        cik = int(c["accession"][:10])
        y = int(c["report_date"][:4])
        m = int(c["report_date"][5:7])
        fy = y - 1 if m <= 5 else y
        row = con.execute(
            "SELECT MAX(user), MAX(COALESCE(fx,0)), MAX(COALESCE(ir,0)), MAX(COALESCE(cp,0)) FROM panel WHERE cik=? AND year=?",
            (cik, fy),
        ).fetchone()
        if row is None or row[0] is None:
            unjoined += 1
            continue
        user, fx, ir, cp = row
        cand = {
            "cik": cik, "fiscal_year": fy, "accession": c["accession"],
            "form": c["form"], "filing_date": c["filing_date"],
            "report_date": c["report_date"], "era": era_of(fy),
            "panel_reading": reading_of(user, ir, fx, cp),
            "panel_user": user, "panel_ir": ir, "panel_fx": fx, "panel_cp": cp,
            "registered": (cik, fy) in known,
        }
        joined.append(cand)

    pool = {}
    registered_excluded = 0
    for cand in joined:
        if cand["registered"]:
            registered_excluded += 1
            continue
        pool.setdefault((cand["era"], cand["panel_reading"]), []).append(cand)
    rng = random.Random(SEED)
    for k in pool:
        rng.shuffle(pool[k])

    queue = []
    remaining = {k: list(v) for k, v in pool.items()}
    while any(remaining.values()):
        for era in ERAS:
            for reading in READINGS:
                k = (era, reading)
                for _ in range(WEIGHT[reading]):
                    if remaining.get(k):
                        queue.append(remaining[k].pop(0))
    fields = ["queue_pos", "cik", "fiscal_year", "accession", "form",
              "filing_date", "report_date", "era", "stratum", "panel_reading",
              "panel_user", "panel_ir", "panel_fx", "panel_cp", "seed"]
    with open(f"{OUT_PREFIX}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for i, cand in enumerate(queue, 1):
            w.writerow({
                "queue_pos": i, "cik": cand["cik"],
                "fiscal_year": cand["fiscal_year"],
                "accession": cand["accession"], "form": cand["form"],
                "filing_date": cand["filing_date"],
                "report_date": cand["report_date"], "era": cand["era"],
                "stratum": f"{cand['era']}:{cand['panel_reading']}",
                "panel_reading": cand["panel_reading"],
                "panel_user": cand["panel_user"], "panel_ir": cand["panel_ir"],
                "panel_fx": cand["panel_fx"], "panel_cp": cand["panel_cp"],
                "seed": SEED,
            })
    depth = {f"{e}:{r}": len(pool.get((e, r), [])) for e in ERAS for r in READINGS}
    summary = {
        "seed": SEED,
        "store_cases_10k": len(cases),
        "no_report_date": no_report_date,
        "joined": len(joined),
        "unjoined_no_panel_row": unjoined,
        "registered_excluded": registered_excluded,
        "queued": len(queue),
        "depth_by_stratum": depth,
        "under_buffer": {k: v for k, v in depth.items() if v < BUFFER},
        "buffer_line": BUFFER,
    }
    Path(f"{OUT_PREFIX}-summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
