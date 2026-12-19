#!/usr/bin/env python3
"""Shard runner r4 — the ruled route.

Direct join: the register frame's keys join the staged
phase-3 corpus on doc_id = cik || '_' || fiscal_year. No
catalog, no accession resolution in the main route.

Gate, re-based on the coverage determination (frame coverage
is 81.0% by determination, so the frame is not the coverage
denominator): the runner scans the staged parts' keys for
its slice (the corpus-held set), counts every held body, and
FAILS if any held document goes uncounted. The output face
carries frame / corpus-held / counted / residue (frame minus
held) per shard; the residue is a named separate leg,
reported, never gated per shard. Counting is the single-pass
instrument over a process pool; the noise face stands as
formed.
"""
import csv, json, sys, time
from collections import defaultdict
from multiprocessing import Pool

sys.path.insert(0, '.')
from counts_counter import Matcher

_M = None

def _init(input_json):
    global _M
    _M = Matcher(input_json)

def _work(item):
    key, body = item
    return (key, {f"{k[0]}|{k[1]}": v
                  for k, v in _M.count_document(body).items()})

def main(frame_csv, input_json, corpus_dir, out_json, noise_json,
         shard_id, workers):
    import re
    tag = re.compile(r'<[^>]+>')
    ents = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"',
            '&#39;': "'", '&nbsp;': ' '}
    meta = {}
    with open(frame_csv) as f:
        for row in csv.DictReader(f):
            meta.setdefault((row['cik'], row['fiscal_year']), row)
    keys = sorted(meta)
    key_ids = {f'{c}_{y}' for c, y in keys}
    import duckdb
    con = duckdb.connect()
    held_rows = con.execute(
        f"select distinct doc_id from '{corpus_dir}/bodies-part*.parquet' "
        f"where doc_id in ({','.join(repr(k) for k in key_ids)})"
    ).fetchall()
    held = {r[0] for r in held_rows}
    residue = sorted(key_ids - held)
    print(f'shard {shard_id}: frame {len(key_ids)}, corpus-held '
          f'{len(held)}, residue {len(residue)}', flush=True)
    rows = con.execute(
        f"select b.doc_id, b.body from '{corpus_dir}/bodies-part*.parquet' b "
        f"where b.doc_id in ({','.join(repr(k) for k in held)})").fetchall()
    seen = {}
    null_bodies = []
    for doc_id, body in rows:
        if doc_id in seen or doc_id in null_bodies:
            continue
        if body is None:
            null_bodies.append(doc_id)
            continue
        t = tag.sub(' ', body)
        for k, v in ents.items():
            t = t.replace(k, v)
        seen[doc_id] = t
    items = sorted(seen.items())
    if null_bodies:
        print(f'shard {shard_id}: NULL bodies (held, no text): '
              f'{len(null_bodies)}', flush=True)
    print(f'shard {shard_id}: counting {len(items)} bodies', flush=True)
    per_doc = {}
    t0 = time.time()
    with Pool(workers, initializer=_init, initargs=(input_json,)) as pool:
        for i, (key, counts) in enumerate(
                pool.imap_unordered(_work, items, chunksize=8)):
            per_doc[key] = counts
            if (i + 1) % 50 == 0:
                print(f'progress {i + 1}/{len(items)} '
                      f'elapsed={time.time() - t0:.0f}s', flush=True)
    face = {'frame_docs': len(key_ids), 'corpus_held': len(held),
            'counted': len(per_doc), 'residue': len(residue),
            'null_bodies': len(null_bodies)}
    with open(out_json, 'w') as f:
        json.dump({'shard': shard_id, 'docs': per_doc, **face,
                   'residue_keys': residue,
                   'null_body_keys': sorted(null_bodies)}, f)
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
    print(f'DONE shard {shard_id}: {face}', flush=True)
    if len(per_doc) + len(null_bodies) != len(held):
        print('GATE FAIL — a corpus-held document went unaccounted',
              flush=True)
        sys.exit(2)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
         sys.argv[6], int(sys.argv[7]))
