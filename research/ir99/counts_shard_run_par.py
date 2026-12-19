#!/usr/bin/env python3
"""Parallel shard runner for the counts fire.

A process pool (workers sized to the venue's cores) fetches and
counts concurrently: each worker holds its own compiled matcher,
fetches one filing, strips it, counts it in the single pass, and
returns the counts. Fetch pacing is a fleet budget, not a
per-worker one: a shared next-slot timestamp under a lock keeps
the aggregate at or under the job's rate (SEC fair access is
10 rps per egress; co-running jobs take proportional shares).
The parent aggregates incrementally and rewrites the shard JSON
every 50 documents, so a killed run leaves its counted face.
"""
import csv, json, re, sys, time, urllib.request
from collections import defaultdict
from multiprocessing import Pool, Value, Lock

sys.path.insert(0, '.')
from counts_counter import Matcher

UA = {'User-Agent': 'derivative-user counts research research@example.com'}
TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' '}

_M = None
_SLOT = None
_LOCK = None
_RATE = None

def _init(input_json, slot, lock, rate):
    global _M, _SLOT, _LOCK, _RATE
    _M = Matcher(input_json)
    _SLOT, _LOCK, _RATE = slot, lock, rate

def _pace():
    with _LOCK:
        now = time.time()
        start = max(now, _SLOT.value)
        _SLOT.value = start + 1.0 / _RATE
    wait = start - now
    if wait > 0:
        time.sleep(wait)

def _work(row):
    _pace()
    acc = row['accession'].replace('-', '')
    url = (f"https://www.sec.gov/Archives/edgar/data/{int(row['cik'])}/"
           f"{acc}/{row['document']}")
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode('utf-8', 'replace')
        t = TAG.sub(' ', raw)
        for k, v in ENT.items():
            t = t.replace(k, v)
        counts = _M.count_document(t)
        return (f"{row['cik']}_{row['fiscal_year']}",
                {f"{k[0]}|{k[1]}": v for k, v in counts.items()}, None)
    except Exception as e:
        return (f"{row['cik']}_{row['fiscal_year']}", None, str(e))

def main(frame_csv, input_json, out_json, noise_json, shard_id,
         workers, rate):
    meta = {}
    with open(frame_csv) as f:
        for row in csv.DictReader(f):
            meta.setdefault((row['cik'], row['fiscal_year']), row)
    docs = sorted(meta.values(), key=lambda r: (r['cik'], r['fiscal_year']))
    slot = Value('d', 0.0)
    lock = Lock()
    per_doc = {}
    fetched = failed = 0
    t0 = time.time()
    with Pool(workers, initializer=_init,
              initargs=(input_json, slot, lock, rate)) as pool:
        for i, (key, counts, err) in enumerate(
                pool.imap_unordered(_work, docs, chunksize=4)):
            if counts is not None:
                per_doc[key] = counts
                fetched += 1
            else:
                failed += 1
                print(f"FETCH FAIL {key}: {err}", flush=True)
            if (i + 1) % 50 == 0:
                with open(out_json, 'w') as f:
                    json.dump({'shard': shard_id, 'docs': per_doc,
                               'fetched': fetched, 'failed': failed}, f)
                print(f"progress {i + 1}/{len(docs)} fetched={fetched} "
                      f"failed={failed} elapsed={time.time() - t0:.0f}s",
                      flush=True)
    with open(out_json, 'w') as f:
        json.dump({'shard': shard_id, 'docs': per_doc,
                   'fetched': fetched, 'failed': failed}, f)
    spec = json.load(open(input_json))
    core = defaultdict(set)
    for e in spec['class_phrases']:
        if e['family'] == 'core':
            core[e['class']].add(e['phrase'])
    face = {}
    for cls, phrases in core.items():
        vals = sorted(sum(d.get(f'class|{p}', 0) for p in phrases)
                      for d in per_doc.values())
        n = len(vals)
        if n:
            face[cls] = {'median_core': vals[n // 2],
                         'share_gt0': sum(1 for v in vals if v > 0) / n,
                         'docs': n}
    with open(noise_json, 'w') as f:
        json.dump(face, f, indent=1)
    print(f"DONE shard {shard_id}: {fetched} fetched, {failed} failed",
          flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
         int(sys.argv[6]), float(sys.argv[7]))
