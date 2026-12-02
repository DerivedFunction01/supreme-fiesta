"""EFTS attestation, multiword cure leg.

The main leg's quoted-phrase NEAR form returned exactly 0 for all
52 multiword names in the acct-cik register (single-word names
behaved normally) — a query-form failure, not absence. This leg
re-counts the multiword names, probing two forms per name and
recording which form produced the count:

  near-unquoted:  natural gas NEAR(15) derivative
  and-phrase:     "natural gas" AND derivative

near-unquoted is preferred when it returns > 0 (it keeps the
proximity semantics); and-phrase is the fallback (a real count
without proximity, labeled as such). Same anchors, forms, and date
range as the main leg. Transport-error backoff and per-name
isolation as hardened in efts_commodity_attest.

argv: names_json main_attestation_json out_json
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
            tries += 1
            if tries > 6:
                raise
            delay = 10 * tries
            print(f"efts transport {exc!r} q={q!r} backoff {delay}s", flush=True)
            time.sleep(delay)


def count(q):
    try:
        d = efts_retry(q, size=1)
        return d["hits"]["total"]["value"], d["hits"]["total"].get("relation")
    except urllib.error.HTTPError as exc:
        return None, f"http {exc.code}"


def main():
    names = json.loads(Path(sys.argv[1]).read_text())["names"]
    main_att = json.loads(Path(sys.argv[2]).read_text())
    zero_mw = {r["name"] for r in main_att["rows"]
               if (" " in r["name"] or "-" in r["name"])}
    targets = [n for n in names if n["name"] in zero_mw]
    rows = []
    t0 = time.time()
    for rec in targets:
        row = {"name": rec["name"], "category": rec["category"],
               "in_hand17": rec["in_hand17"]}
        for anchor in ("derivative", "hedging"):
            v, rel = count(f"{rec['name']} NEAR(15) {anchor}")
            form = "near-unquoted"
            if not v:
                v2, rel2 = count(f'"{rec["name"]}" AND {anchor}')
                if v2:
                    v, rel, form = v2, rel2, "and-phrase"
            row[f"hits_{anchor}"] = v
            row[f"hits_{anchor}_relation"] = rel
            row[f"form_{anchor}"] = form
            time.sleep(0.3)
        rows.append(row)
        print(f"{rec['name']}: deriv={row['hits_derivative']} ({row['form_derivative']}) "
              f"hedg={row['hits_hedging']} ({row['form_hedging']})", flush=True)
    out = {"instrument": "efts_commodity_attest_mw",
           "note": "cure leg for the main leg's quoted-phrase NEAR form failure (all 52 multiword names scored 0)",
           "n_names": len(rows), "wall_s": round(time.time() - t0, 1),
           "complete": True, "rows": rows}
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1))
    print(f"DONE names={len(rows)} wall={out['wall_s']}s", flush=True)


if __name__ == "__main__":
    main()
