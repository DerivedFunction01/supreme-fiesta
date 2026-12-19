#!/usr/bin/env python3
"""Residue-leg counter — leg2 bodies in hand + live acquisition.

Frame rows carry a source: leg2 rows resolve from the staged
bodies.jsonl.gz (the leg2 residue dataset, sha-pinned by the
job's shell form); live rows resolve through the acquisition
record — per CIK, the SEC submissions data maps accession ->
primaryDocument; where the accession is absent, the complete
submission text is fetched and the document whose <TYPE>
matches the frame row's form is selected (the pre-2000 route).
A frame row whose document value is already a filename is
fetched by that name directly.

Verdict gate: the runner exits 2 when the live fetch-failure
share exceeds 10%, so a leg that cannot fetch terminalizes
FAILED, never green. The face splits the legs: leg2 counted,
live fetched/failed, leg2-missing named beside them; the
noise face is computed over every counted document.
"""
import csv, gzip, json, re, sys, time, urllib.request
from collections import defaultdict
from multiprocessing import Pool, Value, Lock

sys.path.insert(0, '.')
from counts_counter import Matcher

UA = {'User-Agent': 'derivative-user counts research research@example.com'}
TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"',
       '&#39;': "'", '&nbsp;': ' '}
FAIL_GATE = 0.10

_M = None
_SLOT = None
_LOCK = None
_RATE = None
_PRIMARY = None   # accession -> primaryDocument, per worker cache
_CIK = None
_BODIES = {}      # doc_id -> body for leg2 rows (fork-inherited)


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


def _resolve_live(row):
    global _PRIMARY, _CIK
    cik = int(row['cik'])
    acc_nd = row['accession'].replace('-', '')
    # the frame's accession face is dashless; the submissions
    # map's keys and the bundle filename carry the dashed form —
    # the conversion's one home is accession_form (census B3)
    from accession_form import dashed as _dashed
    acc = _dashed(acc_nd) if len(acc_nd) == 18 else row['accession']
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
    key = f"{row['cik']}_{row['fiscal_year']}"
    try:
        if row['source'] == 'leg2':
            raw = _BODIES.get(key)
            if raw is None:
                return (key, None, 'leg2-missing')
        else:
            _pace()
            raw = _resolve_live(row)
        t = TAG.sub(' ', raw)
        for k, v in ENT.items():
            t = t.replace(k, v)
        counts = _M.count_document(t)
        return (key, {f"{k[0]}|{k[1]}": v for k, v in counts.items()},
                None)
    except Exception as e:
        return (key, None, str(e))


def main(frame_csv, bodies_gz, input_json, out_json, noise_json,
         workers, rate):
    global _BODIES
    meta = {}
    with open(frame_csv) as f:
        for row in csv.DictReader(f):
            meta.setdefault((row['cik'], row['fiscal_year']), row)
    docs = sorted(meta.values(),
                  key=lambda r: (r['cik'], r['fiscal_year']))
    leg2_keys = {f"{r['cik']}_{r['fiscal_year']}" for r in docs
                 if r['source'] == 'leg2'}
    with gzip.open(bodies_gz, 'rt', encoding='utf-8',
                   errors='replace') as f:
        for line in f:
            rec = json.loads(line)
            did = rec.get('doc_id')
            if did in leg2_keys:
                _BODIES[did] = rec.get('body') or ''
    print(f"bodies staged for {len(_BODIES)}/{len(leg2_keys)} leg2 "
          f"frame docs", flush=True)
    slot = Value('d', 0.0)
    lock = Lock()
    per_doc = {}
    fetched = failed = leg2_counted = leg2_missing = 0
    failed_keys, missing_keys = [], []
    t0 = time.time()
    with Pool(workers, initializer=_init,
              initargs=(input_json, slot, lock, rate)) as pool:
        for i, (key, counts, err) in enumerate(
                pool.imap_unordered(_work, docs, chunksize=16)):
            src = meta[(key.rsplit('_', 1)[0], key.rsplit('_', 1)[1])]
            if counts is not None:
                per_doc[key] = counts
                if src['source'] == 'leg2':
                    leg2_counted += 1
                else:
                    fetched += 1
            elif err == 'leg2-missing':
                leg2_missing += 1
                missing_keys.append(key)
            else:
                failed += 1
                failed_keys.append(key)
                print(f"FETCH FAIL {key}: {err}", flush=True)
            if (i + 1) % 100 == 0:
                print(f"progress {i + 1}/{len(docs)} counted="
                      f"{len(per_doc)} failed={failed} "
                      f"elapsed={time.time() - t0:.0f}s", flush=True)
    face = {'frame_docs': len(docs),
            'leg2_docs': len(leg2_keys),
            'live_docs': len(docs) - len(leg2_keys),
            'counted': len(per_doc),
            'leg2_counted': leg2_counted,
            'leg2_missing': leg2_missing,
            'fetched_live': fetched,
            'failed_live': failed,
            'fail_share_live': (failed / (fetched + failed)
                                if (fetched + failed) else 1.0),
            'failed_keys': failed_keys,
            'leg2_missing_keys': missing_keys}
    with open(out_json, 'w') as f:
        json.dump({'shard': 'residue', 'docs': per_doc, **face}, f)
    spec = json.load(open(input_json))
    core = defaultdict(set)
    for e in spec['class_phrases']:
        if e['family'] == 'core':
            core[e['class']].add(e['phrase'])
    noise = dict(face)
    for cls, phrases in core.items():
        vals = sorted(sum(d.get(f'class|{p}', 0) for p in phrases)
                      for d in per_doc.values())
        n = len(vals)
        if n:
            noise[cls] = {'median_core': vals[n // 2],
                          'share_gt0': sum(1 for v in vals if v > 0) / n,
                          'docs': n}
    with open(noise_json, 'w') as f:
        json.dump(noise, f, indent=1)
    print(f"DONE residue: counted {len(per_doc)} (leg2 "
          f"{leg2_counted}, live {fetched}), failed {failed}, "
          f"leg2 missing {leg2_missing}", flush=True)
    if fetched + failed and failed / (fetched + failed) > FAIL_GATE:
        print(f"VERDICT GATE: live fail share "
              f"{failed / (fetched + failed):.3f} > {FAIL_GATE} — "
              f"leg FAILS", flush=True)
        sys.exit(2)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4],
         sys.argv[5], int(sys.argv[6]), float(sys.argv[7]))
