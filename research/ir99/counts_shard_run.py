#!/usr/bin/env python3
"""Shard runner for the counts fire: fetch, strip, count, report.

One shard of the register frame (frame CSV: cik, fiscal_year,
accession, document). Each filing's text is fetched once from
the SEC Archives, stripped to text, and counted ONCE by the
single-pass instrument (counts_counter.Matcher). Counts write
incrementally: the shard JSON is rewritten after every 50
documents, so a killed run still leaves its counted face.
"""
import csv, json, re, sys, time, urllib.request
from collections import Counter, defaultdict

sys.path.insert(0, '.')
from counts_counter import Matcher

UA = {'User-Agent': 'derivative-user counts research research@example.com'}
TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' '}

def to_text(raw):
    t = TAG.sub(' ', raw)
    for k, v in ENT.items():
        t = t.replace(k, v)
    return t

def main(frame_csv, input_json, out_json, noise_json, shard_id):
    m = Matcher(input_json)
    meta = {}
    with open(frame_csv) as f:
        for row in csv.DictReader(f):
            meta.setdefault((row['cik'], row['fiscal_year']), row)
    docs = sorted(meta.values(), key=lambda r: (r['cik'], r['fiscal_year']))
    per_doc = {}
    fetched = failed = 0
    t0 = time.time()
    for i, row in enumerate(docs):
        acc = row['accession'].replace('-', '')
        url = (f"https://www.sec.gov/Archives/edgar/data/{int(row['cik'])}/"
               f"{acc}/{row['document']}")
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode('utf-8', 'replace')
            counts = m.count_document(to_text(raw))
            per_doc[f"{row['cik']}_{row['fiscal_year']}"] = {
                f"{k[0]}|{k[1]}": v for k, v in counts.items()}
            fetched += 1
        except Exception as e:
            failed += 1
            print(f"FETCH FAIL {row['cik']} {row['fiscal_year']}: {e}", flush=True)
        if (i + 1) % 50 == 0:
            with open(out_json, 'w') as f:
                json.dump({'shard': shard_id, 'docs': per_doc,
                           'fetched': fetched, 'failed': failed}, f)
            print(f"progress {i + 1}/{len(docs)} fetched={fetched} "
                  f"failed={failed} elapsed={time.time() - t0:.0f}s", flush=True)
        time.sleep(0.21)  # ~5 rps, SEC fair access
    with open(out_json, 'w') as f:
        json.dump({'shard': shard_id, 'docs': per_doc,
                   'fetched': fetched, 'failed': failed}, f)
    # noise face: per class, median CORE count and >0 share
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
    print(f"DONE shard {shard_id}: {fetched} fetched, {failed} failed", flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
