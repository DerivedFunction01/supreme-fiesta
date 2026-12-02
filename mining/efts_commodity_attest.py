"""EFTS attestation for the acct-cik commodity register.

Owner direction (2026-12-01): the traced acct-cik names beyond the
programme's hand-17 need EFTS evidence — hits near derivative and
hedging terms. Per canonical name, two count legs over EFTS
(10-K + 10-Q, filing dates 2001-01-01..2025-12-31):

  "<name>" NEAR(15) derivative
  "<name>" NEAR(15) hedging

(single-token names unquoted so EFTS stemming covers plurals;
multiword names quoted). For names with derivative-leg hits, one
size-100 page is read for a first-page distinct-CIK count (a lower
bound, labeled as such). 403/429 is fair-access enforcement: long
jittered backoff inside the job, per the harvest discipline; a 400
marks the name's leg errored (no silent zero).

argv: names_json out_json
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Muse research (derivative-user front-side replication) contact: agent@muse.local"}
BASE = "https://efts.sec.gov/LATEST/search-index"
FORMS = "10-K,10-Q"
START, END = "2001-01-01", "2025-12-31"


def efts(q, size=1):
    params = {"q": q, "dateRange": "custom", "startdt": START, "enddt": END,
              "forms": FORMS, "from": 0, "size": size}
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def efts_retry(q, size=1):
    wall = 0
    tries = 0
    while True:
        try:
            return efts(q, size)
        except urllib.error.HTTPError as exc:
            if exc.code == 400:
                raise
            tries += 1
            if exc.code in (403, 429):
                wall += 1
                if wall > 10:
                    raise
                delay = min(480, 60 * (2 ** (wall - 1))) + (wall * 7) % 23
            else:
                if tries > 4:
                    raise
                delay = 5 * tries
            print(f"efts {exc.code} q={q!r} backoff {delay}s", flush=True)
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            # transport failure (reset/timeout): the first azure fire
            # died here uncaught at ~13 min; back off and continue
            tries += 1
            if tries > 6:
                raise
            delay = 10 * tries
            print(f"efts transport {exc!r} q={q!r} backoff {delay}s", flush=True)
            time.sleep(delay)


def term(name):
    return f'"{name}"' if " " in name or "-" in name else name


def _attest_one(rec, row):
    for anchor in ("derivative", "hedging"):
        q = f"{term(rec['name'])} NEAR(15) {anchor}"
        try:
            d = efts_retry(q, size=1)
            row[f"hits_{anchor}"] = d["hits"]["total"]["value"]
            row[f"hits_{anchor}_relation"] = d["hits"]["total"].get("relation")
        except urllib.error.HTTPError as exc:
            row[f"hits_{anchor}"] = None
            row[f"error_{anchor}"] = f"http {exc.code}"
        time.sleep(0.3)
    if row.get("hits_derivative"):
        try:
            d = efts_retry(f"{term(rec['name'])} NEAR(15) derivative", size=100)
            ciks = set()
            for h in d["hits"]["hits"]:
                for c in h["_source"].get("ciks", []):
                    ciks.add(c)
            row["page1_distinct_ciks_derivative"] = len(ciks)
        except urllib.error.HTTPError as exc:
            row["error_ciks"] = f"http {exc.code}"
        time.sleep(0.3)


def main():
    names = json.loads(Path(sys.argv[1]).read_text())["names"]
    out_path = Path(sys.argv[2])
    rows = []
    t0 = time.time()
    for i, rec in enumerate(names):
        row = {"name": rec["name"], "category": rec["category"],
               "source": rec["source"], "in_hand17": rec["in_hand17"]}
        try:
            _attest_one(rec, row)
        except Exception as exc:  # one name never kills the leg
            row["error_row"] = repr(exc)
        rows.append(row)
        if (i + 1) % 50 == 0:
            print(f"{i+1}/{len(names)} names, {time.time()-t0:.0f}s", flush=True)
            out_path.write_text(json.dumps(
                {"instrument": "efts_commodity_attest", "rows": rows,
                 "complete": False}, indent=1))
    out = {"instrument": "efts_commodity_attest",
           "query_form": "<name> NEAR(15) <derivative|hedging>; forms 10-K,10-Q; 2001-01-01..2025-12-31",
           "n_names": len(rows), "wall_s": round(time.time() - t0, 1),
           "complete": True, "rows": rows}
    out_path.write_text(json.dumps(out, indent=1))
    att = sum(1 for r in rows if (r.get("hits_derivative") or 0) >= 100)
    thin = sum(1 for r in rows if 0 < (r.get("hits_derivative") or 0) < 100)
    zero = sum(1 for r in rows if r.get("hits_derivative") == 0)
    print(f"DONE names={len(rows)} attested(>=100)={att} thin(1-99)={thin} "
          f"zero={zero} wall={out['wall_s']}s", flush=True)


if __name__ == "__main__":
    main()
