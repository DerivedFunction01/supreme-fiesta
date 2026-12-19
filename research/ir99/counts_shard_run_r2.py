#!/usr/bin/env python3
"""Shard runner r2 — counts over the cached corpus, no live fetch.

The corpus is staged on the venue (counts_stage_corpus.py,
pin-verified HF bodies parquets). The parent streams the
shard's (doc_id, body) rows from the staged parquets through
duckdb and dispatches bodies to a process pool; each worker
strips the body and counts it in the single pass. Documents
absent from the corpus are a coverage face, not a fetch face:
a shard whose coverage falls under 90% exits non-zero and
terminalizes FAILED. The noise face is computed over covered
documents and carries the coverage face beside it.
"""
import csv, json, re, sys, time
from collections import defaultdict
from multiprocessing import Pool

sys.path.insert(0, '.')
from counts_counter import Matcher

TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' '}
COVER_GATE = 0.90

_M = None

def _init(input_json):
    global _M
    _M = Matcher(input_json)

def _work(item):
    key, body = item
    t = TAG.sub(' ', body)
    for k, v in ENT.items():
        t = t.replace(k, v)
    counts = _M.count_document(t)
    return (key, {f"{k[0]}|{k[1]}": v for k, v in counts.items()})

def main(frame_csv, input_json, corpus_dir, out_json, noise_json,
         shard_id, workers):
    import duckdb
    meta = {}
    with open(frame_csv) as f:
        for row in csv.DictReader(f):
            meta.setdefault(f"{row['cik']}_{row['fiscal_year']}", row)
    keys = sorted(meta)
    con = duckdb.connect()
    con.execute('create temp table want(k varchar)')
    con.executemany('insert into want values (?)', [(k,) for k in keys])
    rows = con.execute(
        f"select b.doc_id, b.body from '{corpus_dir}/bodies-part*.parquet' b "
        'join want w on b.doc_id = w.k').fetchall()
    covered = {r[0] for r in rows}
    missing = [k for k in keys if k not in covered]
    print(f'shard {shard_id}: {len(rows)} bodies for {len(keys)} frame '
          f'docs; missing {len(missing)}', flush=True)
    per_doc = {}
    t0 = time.time()
    with Pool(workers, initializer=_init, initargs=(input_json,)) as pool:
        for i, (key, counts) in enumerate(
                pool.imap_unordered(_work, rows, chunksize=8)):
            per_doc[key] = counts
            if (i + 1) % 50 == 0:
                with open(out_json, 'w') as f:
                    json.dump({'shard': shard_id, 'docs': per_doc,
                               'covered': len(per_doc),
                               'missing': len(missing)}, f)
                print(f'progress {i + 1}/{len(rows)} '
                      f'elapsed={time.time() - t0:.0f}s', flush=True)
    with open(out_json, 'w') as f:
        json.dump({'shard': shard_id, 'docs': per_doc,
                   'covered': len(per_doc), 'missing': len(missing),
                   'missing_keys': missing}, f)
    spec = json.load(open(input_json))
    core = defaultdict(set)
    for e in spec['class_phrases']:
        if e['family'] == 'core':
            core[e['class']].add(e['phrase'])
    coverage = len(per_doc) / len(keys) if keys else 0.0
    face = {'coverage': {'covered': len(per_doc), 'frame_docs': len(keys),
                         'missing': len(missing), 'share': coverage}}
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
    print(f'DONE shard {shard_id}: {len(per_doc)} counted, '
          f'{len(missing)} missing, coverage {coverage:.3f}', flush=True)
    if coverage < COVER_GATE:
        print(f'COVERAGE GATE: {coverage:.3f} < {COVER_GATE} — '
              'shard FAILS', flush=True)
        sys.exit(2)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
         sys.argv[6], int(sys.argv[7]))
