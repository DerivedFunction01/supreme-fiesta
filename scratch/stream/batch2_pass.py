#!/usr/bin/env python3
"""Seen-filings pass: producer/reader split over the collected shard universe.

Producer side buffers up: every collected filing not in the register is
deposited into the phase2 buffer (filing-level dedupe by span identity,
R-S4) from its Tier A span map. Reader side scales against the buffer:
the carrying instrument (Liquid d1.2, owner ruling 2026-11-29) decides
every buffered span at its carrying bar 0.70 under the priced form C
assembly (register v6, 6,398 chars, regenerated at run time).

Outputs carry decision-stage provenance only — nothing here enters gold:
  seen/stage-labels.jsonl  per filing x class stage state
  seen/residue.jsonl       classes routed to readers (below-bar spans,
                           undecided spans, zero-span classes flagged)
A filing whose every class resolves on accepted decisions over an
exhausted candidate list skips the reader queue (CORE.md adoption form).

Usage: seen_pass.py <shard-dir> [<shard-dir> ...]   e.g. shard1 shard2
Resumable: decided spans are read back from seen/results-d12.jsonl and
payloads are cached under seen/payload-cache/d12/.
"""
import csv, json, re, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "phase2"))
sys.path.insert(0, str(HERE / "bakeoff/fixed"))
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
import buffer as p2buffer  # noqa: E402
from run_decisions import LEAN, OUTCOMES  # noqa: E402
from dynamic_credentials import add_surrogate_to_request  # noqa: E402

URL = "https://openrouter.ai/api/alpha/decisions"
MODEL = "liquid/d1.2"
BACKUP = "typesafe/jev-1.14"   # different provider (owner ruling, 2026-11-29)
BAR = 0.70                     # d1.2's carrying bar, its own readings
BACKUP_BAR = 0.80              # Jev's bar, the basis of record
SPEND_CAP = 1.50
INSTR = "Decide which single decision type fits the excerpt, applying the adjudication rules given in the state."
BUFFER_DIR = HERE / "phase2/buffer"
OUT_DIR = HERE / "batch2" / "out"
STAGING = HERE / "batch2" / "staging"
CLASSES = ["ir", "fx", "cp", "cr", "eq"]

# Batch 1 (shards 4-7) completes under its ORIGINAL assembly, pinned
# from the run's own payload cache (verified identical first-to-last,
# 6,398 chars): RULES v14's R-D6 v2 text has since flowed into the
# regenerated assembly (6,694), and finishing this batch under a
# different assembly would break its (assembly, instrument, bar)
# provenance. The reassembly is priced separately; the shared
# seen_pass.py keeps its guard for every later batch.
ASSEMBLED = (HERE / "seen47" / "assembled-v6-pinned.txt").read_text()
assert len(ASSEMBLED) == 6398, f"assembly {len(ASSEMBLED)} chars != 6398"

MONTH_NAMES = {i + 1: m for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}


def parse_fye(text, fy):
    m = re.search(r"CONFORMED PERIOD OF REPORT:\s*(\d{8})", text)
    if m:
        s = m.group(1)
        return f"{MONTH_NAMES[int(s[4:6])]} {int(s[6:8])}, {s[:4]}"
    m = re.search(r"fiscal year ended\s+([A-Za-z]+\s+\d{1,2}\s*,\s*\d{4})", text, re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1))
    m = re.search(r"year ended\s+([A-Za-z]+\s+\d{1,2}\s*,\s*\d{4})", text, re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1))
    m = re.search(r"FISCAL YEAR END:\s*(\d{4})", text)
    if m:
        s = m.group(1)
        return f"{MONTH_NAMES[int(s[:2])]} {int(s[2:])}, {fy}"
    return f"December 31, {fy}"


CLASS_HDR = re.compile(r"^## class (\w+) — Tier A \(anchor-carrying\): (\d+)")
SPAN_HDR = re.compile(r"^### (\w+A\d+)\b")


def parse_candidates(path):
    lines = path.read_text(errors="replace").splitlines()
    cells, cls, cur_id, buf, in_a = {}, None, None, [], False

    def flush():
        if cls and cur_id and in_a:
            cells.setdefault(cls, []).append((cur_id, "\n".join(buf).strip()))

    for ln in lines:
        m = CLASS_HDR.match(ln)
        if m:
            flush(); cls, cur_id, buf = m.group(1), None, []
            in_a = int(m.group(2)) > 0
            continue
        m = SPAN_HDR.match(ln)
        if m:
            flush(); cur_id, buf = m.group(1), []
            continue
        if ln.startswith("## ") or ln.startswith("# "):
            flush(); cur_id = None
            if "Tier B" in ln or "Tier C" in ln:
                in_a = False
            continue
        if cur_id:
            buf.append(ln)
    flush()
    return cells


def register_keys():
    cur = {}
    for r in csv.DictReader(open(ROOT / "register/knowns.csv")):
        cur[(r["cik"], int(r["fiscal_year"]))] = True
    return set(cur)


def fill_buffer(_unused=None):
    import gzip, base64
    reg = register_keys()
    filed, skipped_reg = 0, 0
    jobs, seen_spans = [], set()
    for name in ("stream-out-w0.jsonl", "stream-out-w1.jsonl"):
        path = STAGING / name
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            r = json.loads(line)
            cik, fy = str(r["cik"]), int(r["fiscal_year"])
            if (cik, fy) in reg:
                skipped_reg += 1
                continue
            text = gzip.decompress(base64.b64decode(r["text_gz_b64"])).decode("utf-8", errors="replace")
            fye = parse_fye(text, fy)
            spans = []
            for i, s in enumerate(r["spanmap"]):
                if not any(s["anchors"].values()):
                    continue
                excerpt = text[s["start"]:s["end"]]
                for cls in CLASSES:
                    if s["hits"].get(cls, 0) <= 0:
                        continue
                    ident = (cik, fy, cls, s["start"], s["end"])
                    if ident in seen_spans:
                        continue
                    seen_spans.add(ident)
                    spans.append({"span_id": f"{cik}_{fy}_{cls}_A{i}",
                                  "cik": cik, "fy": fy, "cls": cls,
                                  "accession": r["accession"].replace("-", ""),
                                  "role": r.get("role", "primary"),
                                  "text": excerpt})
            for s in spans:
                s["fye"] = fye
                s["span_key"] = s["span_id"]
                s["excerpt"] = s["text"]
            jobs.extend(spans)
            jobs.append({"filing_only": (cik, fy), "fye": fye,
                         "n_spans": len(spans), "text": text,
                         "accession": r["accession"]})
            filed += 1
    print(f"buffer: filed {filed}, registered-skipped {skipped_reg}")
    return jobs


def post(payload):
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.openrouter", allowed_hosts=["openrouter.ai"])
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def build_user(s):
    return (f"Filing: CIK {s['cik']}, fiscal year {s['fy']} (annual report, 10-K). Candidate excerpt retrieved under risk class: {s['cls']}. "
            f"Document role: {s['role']}. ANCHOR - fiscal year-end date: {s['fye']}. present_use means a position held at that year-end date; "
            f"read every date in the excerpt relative to this anchor, never absolutely.\n"
            f"Decide what this excerpt shows about the firm's own derivative positions in class {s['cls']} at the fiscal year-end ({s['fye']}).\n\n"
            f"EXCERPT:\n{s['excerpt']}")


def score(jobs):
    OUT_DIR.mkdir(exist_ok=True)
    out_path = OUT_DIR / "results-d12.jsonl"
    done, spent = {}, 0.0
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            r = json.loads(line)
            if "decision" in r:
                done[r["span_key"]] = r
                spent += r.get("cost") or 0
    spans = [j for j in jobs if "span_key" in j]
    todo = [s for s in spans if s["span_key"] not in done]
    print(f"spans {len(spans)}, decided {len(done)}, todo {len(todo)}, spent ${spent:.4f}", flush=True)
    cache = OUT_DIR / "payload-cache/d12"
    cache.mkdir(parents=True, exist_ok=True)
    bcache = OUT_DIR / "payload-cache/jev114"
    bcache.mkdir(parents=True, exist_ok=True)

    def attempt(s, model, with_instr, cdir):
        q = {"type": "choice", "criteria": dict(LEAN)}
        if with_instr:
            q["instructions"] = INSTR
        payload = {"model": model, "state": ASSEMBLED + "\n\n" + build_user(s),
                   "questions": {"decision": q}}
        (cdir / f"{s['span_key']}.json").write_text(json.dumps(payload, sort_keys=True))
        rec = {"span_key": s["span_key"], "cik": s["cik"], "fy": s["fy"], "cls": s["cls"],
               "instrument": model,
               "bar": BAR if model == MODEL else BACKUP_BAR}
        t0 = time.time()
        try:
            out = post(payload)
            rec["latency_s"] = round(time.time() - t0, 3)
            ans = out["answers"]["decision"]
            rec["decision"] = ans["choice"]
            rec["probabilities"] = {o: (ans.get("probabilities") or {}).get(o, 0) for o in OUTCOMES}
            rec["cost"] = (out.get("usage") or {}).get("cost")
            rec["model_returned"] = out.get("model")
        except Exception as e:
            rec["latency_s"] = round(time.time() - t0, 3)
            rec["error"] = str(e)[:200]
        return rec

    def call_d12(s):
        # pace against d1.2's rate ceiling: bounded backoff on 429;
        # a span still rate-limited after the backoff is handed to the
        # backup instrument (different provider) in the failover pass.
        # Transient transport failures (connection closed / refused /
        # reset, timeouts, 5xx) retry on a steeper backoff ladder —
        # the 2026-11-29 batch death: connection errors were written
        # as dead error rows with no retry, the endpoint began
        # refusing connections outright, and the run died silently.
        # Transport only: payloads, model and bar are untouched, so
        # decisions stay comparable across the optimization.
        rec = attempt(s, MODEL, True, cache)
        tries = 0
        while rec.get("error") and tries < 4:
            err = rec["error"]
            if err.startswith("HTTP Error 429"):
                delay = 5 * (2 ** tries)
            elif err.startswith("HTTP Error 4"):
                break  # permanent client error: do not retry
            else:
                delay = 5 * (3 ** tries)
            time.sleep(delay)
            rec = attempt(s, MODEL, True, cache)
            tries += 1
        if rec.get("error", "").startswith("HTTP Error 429"):
            rec["rate_limited"] = True
        return rec

    rate_limited = []
    cap_stopped = False
    with open(out_path, "a") as fh:
        # Chunked submission (250) with the spend cap checked between
        # chunks: ex.map submits its whole population up front, so a
        # cap break inside the loop cannot stop spend already in
        # flight — the 2026-11-30 batch-2 first fire measured this
        # (76,025 spans against a $1.50 cap) and was killed by hand
        # after 92 decisions ($0.0042, all persisted for resume).
        done_i = 0
        for chunk_at in range(0, len(todo), 250):
            if spent > SPEND_CAP:
                cap_stopped = True
                print(f"SPEND CAP HIT ${spent:.4f} — stopping submission "
                      f"with {len(todo) - done_i} spans undecided", flush=True)
                break
            chunk = todo[chunk_at:chunk_at + 250]
            with ThreadPoolExecutor(max_workers=4) as ex:
                chunk_recs = list(ex.map(call_d12, chunk))
            for rec in chunk_recs:
                done_i += 1
                i = done_i
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                if "decision" in rec:
                    done[rec["span_key"]] = rec
                elif rec.get("rate_limited"):
                    rate_limited.append(rec["span_key"])
                spent += rec.get("cost") or 0
                if i % 250 == 0:
                    _heartbeat("scoring", progress=i, todo=len(todo), spent=round(spent, 4))
                    print(f"[{time.strftime('%H:%M:%S')}] progress "
                          f"{i}/{len(todo)} this run, decided total "
                          f"{len(done)}, spent ${spent:.4f}", flush=True)
        if rate_limited:
            by_key = {s["span_key"]: s for s in todo}
            print(f"failover: {len(rate_limited)} spans rate-limited on d1.2 -> Jev", flush=True)
            with ThreadPoolExecutor(max_workers=8) as ex:
                for rec in ex.map(lambda k: attempt(by_key[k], BACKUP, False, bcache),
                                  rate_limited):
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                    if "decision" in rec:
                        done[rec["span_key"]] = rec
                    spent += rec.get("cost") or 0
    print(f"scoring done. total spent ${spent:.4f}; cap_stopped={cap_stopped}", flush=True)
    score.cap_stopped = cap_stopped
    return done


def rollup(jobs, done):
    filings = {}
    for j in jobs:
        if "filing_only" in j:
            filings[j["filing_only"]] = {"fye": j["fye"], "classes": {},
                                         "dir": j.get("dir")}
    for j in jobs:
        if "span_key" not in j:
            continue
        key = (j["cik"], j["fy"])
        c = filings.setdefault(key, {"fye": j.get("fye"), "classes": {}})["classes"]
        cell = c.setdefault(j["cls"], {"spans": 0, "accepted_pu": 0.0,
                                       "below": 0, "undecided": 0, "instruments": set()})
        cell["spans"] += 1
        r = done.get(j["span_key"])
        if not r or "decision" not in r:
            cell["undecided"] += 1
        else:
            bar_r = r.get("bar", BAR)
            cell["instruments"].add(f"{r.get('instrument', MODEL)} @{bar_r}")
            if r["decision"] == "present_use" and r["probabilities"].get("present_use", 0) >= bar_r:
                cell["accepted_pu"] = max(cell["accepted_pu"], r["probabilities"]["present_use"])
            elif r["probabilities"].get(r["decision"], 0) >= bar_r:
                pass  # accepted non-present decision
            else:
                cell["below"] += 1
    labels, residue = [], []
    for (cik, fy), f in sorted(filings.items()):
        resolved_all = True
        for cls in CLASSES:
            cell = f["classes"].get(cls)
            prov = "decision-stage " + ("; ".join(sorted(cell["instruments"]))
                                        if cell and cell.get("instruments") else f"{MODEL} @{BAR}")
            if cell is None or cell["spans"] == 0:
                labels.append({"cik": cik, "fy": fy, "cls": cls,
                               "stage_state": "INACTIVE", "basis": "zero-span",
                               "provenance": f"decision-stage {MODEL} @{BAR}"})
                continue
            if cell["accepted_pu"]:
                labels.append({"cik": cik, "fy": fy, "cls": cls,
                               "stage_state": "ACTIVE_YE",
                               "max_present_use_p": cell["accepted_pu"],
                               "n_spans": cell["spans"],
                               "provenance": prov})
            elif cell["below"] == 0 and cell["undecided"] == 0:
                labels.append({"cik": cik, "fy": fy, "cls": cls,
                               "stage_state": "INACTIVE",
                               "basis": "all spans accepted non-present",
                               "n_spans": cell["spans"],
                               "provenance": prov})
            else:
                resolved_all = False
                residue.append({"cik": cik, "fy": fy, "cls": cls,
                                "n_spans": cell["spans"], "below_bar": cell["below"],
                                "undecided": cell["undecided"],
                                "route": "reader"})
                labels.append({"cik": cik, "fy": fy, "cls": cls,
                               "stage_state": "RESIDUE", "n_spans": cell["spans"],
                               "provenance": prov})
        f["resolved"] = resolved_all
    with open(OUT_DIR / "stage-labels.jsonl", "w") as fh:
        for r in labels:
            fh.write(json.dumps(r) + "\n")
    with open(OUT_DIR / "residue.jsonl", "w") as fh:
        for r in residue:
            fh.write(json.dumps(r) + "\n")
    n_res = sum(1 for f in filings.values() if f["resolved"])
    print(f"filings {len(filings)}: fully stage-resolved {n_res}, "
          f"with residue {len(filings) - n_res}; residue cells {len(residue)}")
    # Standing actions, carried in the batch's own return so they are
    # acted on at completion rather than re-derived (owner, 2026-11-29):
    print("PIPELINE (standing): the batches pipeline — this batch's "
          "residue reads draining never gate the next batch's decisions; "
          "the next landed tranche fires on its buffer and the stage "
          "balance, in parallel with the drain. This batch's account "
          "states the next batch's processing state in its return.")
    print("NEXT ACTIONS (standing): residue issues to the reader POOL in "
          "parallel — packets claimed concurrently across lanes, never "
          "drained serially. Claim forms by population: unregistered "
          "residue filings via `reg.py claim`; REGISTERED filings (audit "
          "rotation) via `reg.py audit-claim`; `reg.py blind-check` "
          "answers claim state only. NEVER run `reg.py check` on a "
          "filing before a blind read of it — check prints register "
          "states and breaks blindness.")
    from collections import Counter
    print("stage states:", Counter(r["stage_state"] for r in labels))
    # blind packets for every filing carrying a residue cell issue into
    # the shared drain queue, guard-checked (the standing pool form)
    sys.path.insert(0, str(HERE / "stage-store"))
    import packet_guard
    pk = ROOT / "queue" / "seen-pass1" / "packets"
    staged, held = 0, []
    residue_filings = {(r["cik"], r["fy"]) for r in residue}
    by_key = {}
    for j in jobs:
        if "filing_only" in j:
            by_key[j["filing_only"]] = j
    for (cik, fy) in sorted(residue_filings):
        j = by_key.get((cik, fy))
        if not j or not j.get("text"):
            continue
        v = packet_guard.check(cik, fy, j["accession"], j["text"])
        if v["blocks"]:
            held.append((cik, fy, v["blocks"]))
            continue
        out = pk / f"{cik}_{fy}"
        out.mkdir(parents=True, exist_ok=True)
        (out / "packet.txt").write_text(
            f"CIK {cik} FY{fy} accession {j['accession']}\n\n" + j["text"])
        staged += 1
    print(f"blind packets staged: {staged} at {pk}; guard-held: {held}")


def _heartbeat(stage, **kw):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "heartbeat.json").write_text(json.dumps(
        {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "stage": stage, **kw}))


def main():
    t0 = time.time()
    record = {"batch": "batch2", "instrument": MODEL, "bar": BAR,
              "assembly_chars": len(ASSEMBLED), "spend_cap": SPEND_CAP,
              "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        _heartbeat("buffer")
        jobs = fill_buffer()
        record["filings"] = sum(1 for j in jobs if "filing_only" in j)
        record["spans"] = sum(1 for j in jobs if "span_key" in j)
        _heartbeat("scoring", filings=record["filings"], spans=record["spans"])
        done = score(jobs)
        record["decided"] = sum(1 for r in done.values() if "decision" in r)
        record["cap_stopped"] = getattr(score, "cap_stopped", False)
        record["spent"] = round(sum((r.get("cost") or 0) for r in done.values()), 4)
        _heartbeat("rollup")
        rollup(jobs, done)
        record["status"] = "terminal"
    except Exception as e:
        record["status"] = "failed"
        record["error"] = str(e)[:300]
        raise
    finally:
        record["ended"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        record["wall_s"] = round(time.time() - t0, 1)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUT_DIR / "run-record.json").write_text(json.dumps(record, indent=1))
        _heartbeat(record["status"], spent=record.get("spent"))


if __name__ == "__main__":
    main()
