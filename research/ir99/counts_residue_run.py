#!/usr/bin/env python3
"""Residue leg runner — the submissions-data fetch layer
re-formed for the residue only (the frame documents the
phase-3 corpus does not hold, accession-keyed through the
register's bridge). Never the frame's route.

Fetch layer + verdict gate as formed for the corrected
live-acquisition route:

Fetch resolution rides the acquisition record, never a
constructed URL: per CIK, the SEC submissions data (recent +
historical filing files) maps accession -> primaryDocument;
the filing is fetched by that name from the accession
directory. Where the accession is absent from the submissions
data, the fallback is the accession directory's complete
submission text, with the document whose <TYPE> matches the
frame row's form selected from the bundle (the pre-2000
route). A frame row whose `document` value is already a
filename is fetched by that name directly.

Verdict gate: the runner exits 2 when the fetch-failure share
exceeds 10%, so a shard that cannot fetch terminalizes FAILED,
never green. The noise face is computed only over fetched
documents and carries the fetch face beside it.
"""
import csv, json, re, sys, time, urllib.request
from collections import defaultdict
from multiprocessing import Pool, Value, Lock

sys.path.insert(0, '.')
from counts_counter import Matcher

UA = {'User-Agent': 'derivative-user counts research research@example.com'}
TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' '}
FAIL_GATE = 0.10

_M = None
_SLOT = None
_LOCK = None
_RATE = None
_PRIMARY = None   # accession -> primaryDocument, per worker cache
_CIK = None

def _fetch(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')

def _submissions_map(cik):
    """accession -> primaryDocument for one CIK, recent + history."""
    out = {}
    base = f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"
    data = json.loads(_fetch(base))
    def absorb(block):
        accs = block.get('accessionNumber', [])
        docs = block.get('primaryDocument', [])
        for a, d in zip(accs, docs):
            if d:
                out[a] = d
    absorb(data['filings']['recent'])
    for extra in data['filings'].get('files', []):
        try:
            sub = json.loads(_fetch(
                f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
                f"{extra['name']}"))
            absorb(sub)
        except Exception:
            pass
    return out

def _init(input_json, slot, lock, rate):
    global _M, _SLOT, _LOCK, _RATE, _PRIMARY, _CIK
    _M = Matcher(input_json)
    _SLOT, _LOCK, _RATE = slot, lock, rate
    _PRIMARY, _CIK = {}, None

def _pace():
    with _LOCK:
        now = time.time()
        start = max(now, _SLOT.value)
        _SLOT.value = start + 1.0 / _RATE
    wait = start - now
    if wait > 0:
        time.sleep(wait)

def _resolve_text(row):
    global _PRIMARY, _CIK
    cik = int(row['cik'])
    acc = row['accession']
    acc_nd = acc.replace('-', '')
    doc = row['document']
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc_nd}"
    if '.' in doc:  # the frame row already names a file
        return _fetch(f"{base}/{doc}")
    if _CIK != cik:
        _pace()
        _PRIMARY = _submissions_map(cik)
        _CIK = cik
    primary = _PRIMARY.get(acc)
    if primary:
        return _fetch(f"{base}/{primary}")
    # bundle fallback: complete submission text, select by <TYPE>
    bundle = _fetch(f"{base}/{acc}.txt")
    parts = re.split(r'<DOCUMENT>', bundle)
    for part in parts[1:]:
        m = re.search(r'<TYPE>([^\n<]+)', part)
        if m and m.group(1).strip().upper() == doc.strip().upper():
            return part
    return bundle  # last resort: count the whole submission

def _work(row):
    _pace()
    key = f"{row['cik']}_{row['fiscal_year']}"
    try:
        raw = _resolve_text(row)
        t = TAG.sub(' ', raw)
        for k, v in ENT.items():
            t = t.replace(k, v)
        counts = _M.count_document(t)
        return (key, {f"{k[0]}|{k[1]}": v for k, v in counts.items()}, None)
    except Exception as e:
        return (key, None, str(e))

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
                pool.imap_unordered(_work, docs, chunksize=16)):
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
    total = fetched + failed
    face = {'fetch': {'fetched': fetched, 'failed': failed,
                      'fail_share': (failed / total) if total else 1.0}}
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
    if total and failed / total > FAIL_GATE:
        print(f"VERDICT GATE: fail share {failed / total:.3f} > "
              f"{FAIL_GATE} — shard FAILS", flush=True)
        sys.exit(2)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
         int(sys.argv[6]), float(sys.argv[7]))
