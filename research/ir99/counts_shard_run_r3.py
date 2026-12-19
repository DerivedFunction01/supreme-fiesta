#!/usr/bin/env python3
"""Shard runner r3 — catalog-resolved frame, cached-corpus bodies.

Resolution chain, no hand-built data anywhere:
- frame membership and accessions come from the register
  (the panel's own record);
- each accession resolves through the FILING CATALOG
  (open-edgar-sec/filing-catalog): catalog.sqlite's parts
  registry selects the filing_targets parts covering the
  shard's CIKs by CIK range; those parts are pulled from HF
  and verified against the registry's own sha256 pins; the
  target row for the accession carries the authoritative
  document_path / archive_url / primary_document;
- the body comes from the venue-staged phase-3 corpus
  (pin-verified bodies parquets), keyed by doc_id.

Counting is the single-pass instrument over a process pool.
Faces carried in the output: catalog resolution (resolved /
unresolved per accession) and corpus coverage (bodies present
/ missing). A shard under 90% on either face exits non-zero
and terminalizes FAILED.
"""
import csv, hashlib, json, os, re, sys, time, urllib.request
from collections import defaultdict
from multiprocessing import Pool

sys.path.insert(0, '.')
from counts_counter import Matcher

CATALOG = 'open-edgar-sec/filing-catalog'
UA = {'User-Agent': 'derivative-user counts research research@example.com'}
TAG = re.compile(r'<[^>]+>')
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' '}
GATE = 0.90

_M = None

def _get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read()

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

def _stage_catalog(corpus_dir):
    """catalog.sqlite + the filing_targets parts this shard
    needs, pin-verified, cached in the corpus dir."""
    import sqlite3
    sqlite_path = os.path.join(corpus_dir, 'catalog.sqlite')
    if not os.path.exists(sqlite_path):
        data = _get(f'https://huggingface.co/datasets/{CATALOG}'
                    '/resolve/main/catalog.sqlite')
        with open(sqlite_path, 'wb') as f:
            f.write(data)
    return sqlite_path

def _resolve(corpus_dir, sqlite_path, ciks, accessions):
    """accession -> target row, via the catalog's parts."""
    import duckdb
    import sqlite3
    reg = sqlite3.connect(sqlite_path)
    parts = reg.execute(
        "select part_path, sha256, min_value, max_value from parts "
        "where relation_name = 'filing_targets'").fetchall()
    want_parts = []
    cik_lo = min(ciks)
    cik_hi = max(ciks)
    for path, sha, lo, hi in parts:
        if lo is None or hi is None:
            continue
        if int(lo) <= cik_hi and int(hi) >= cik_lo:
            want_parts.append((path, sha))
    targets_dir = os.path.join(corpus_dir, 'filing_targets')
    os.makedirs(targets_dir, exist_ok=True)
    local = []
    for path, sha in want_parts:
        dest = os.path.join(corpus_dir, path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        ok = False
        if os.path.exists(dest):
            ok = hashlib.sha256(open(dest, 'rb').read()).hexdigest() == sha
        if not ok:
            data = _get(f'https://huggingface.co/datasets/{CATALOG}'
                        f'/resolve/main/{path}')
            if hashlib.sha256(data).hexdigest() != sha:
                print(f'PIN FAIL {path}', flush=True)
                sys.exit(2)
            with open(dest, 'wb') as f:
                f.write(data)
        local.append(dest)
    con = duckdb.connect()
    acc_list = ','.join(f"'{a}'" for a in accessions)
    rows = con.execute(
        f"select accession, document_path, archive_url, "
        f"primary_document, form from '{targets_dir}/part-*.parquet' "
        f'where accession in ({acc_list})').fetchall()
    return {r[0]: {'document_path': r[1], 'archive_url': r[2],
                   'primary_document': r[3], 'form': r[4]}
            for r in rows}

def main(frame_csv, input_json, corpus_dir, out_json, noise_json,
         shard_id, workers):
    import duckdb
    meta = {}
    with open(frame_csv) as f:
        for row in csv.DictReader(f):
            meta.setdefault((row['cik'], row['fiscal_year']), row)
    keys = sorted(meta)
    ciks = sorted({int(r['cik']) for r in meta.values()})
    accessions = sorted({r['accession'] for r in meta.values()})
    sqlite_path = _stage_catalog(corpus_dir)
    targets = _resolve(corpus_dir, sqlite_path, ciks, accessions)
    resolved = {k: targets.get(meta[k]['accession']) for k in keys}
    n_resolved = sum(1 for v in resolved.values() if v)
    print(f'shard {shard_id}: catalog resolved {n_resolved}/{len(keys)}',
          flush=True)
    con = duckdb.connect()
    con.execute('create temp table want(k varchar)')
    con.executemany('insert into want values (?)',
                    [(f'{c}_{y}',) for c, y in keys])
    rows = con.execute(
        f"select b.doc_id, b.body from '{corpus_dir}/bodies-part*.parquet' b "
        'join want w on b.doc_id = w.k').fetchall()
    covered = {r[0] for r in rows}
    missing = [f'{c}_{y}' for c, y in keys if f'{c}_{y}' not in covered]
    print(f'shard {shard_id}: {len(rows)} bodies; missing {len(missing)}',
          flush=True)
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
                               'missing': len(missing),
                               'resolved': n_resolved}, f)
                print(f'progress {i + 1}/{len(rows)} '
                      f'elapsed={time.time() - t0:.0f}s', flush=True)
    with open(out_json, 'w') as f:
        json.dump({'shard': shard_id, 'docs': per_doc,
                   'covered': len(per_doc), 'missing': len(missing),
                   'missing_keys': missing, 'resolved': n_resolved,
                   'targets': {f'{c}_{y}': resolved[(c, y)]
                               for c, y in keys}}, f)
    spec = json.load(open(input_json))
    core = defaultdict(set)
    for e in spec['class_phrases']:
        if e['family'] == 'core':
            core[e['class']].add(e['phrase'])
    coverage = len(per_doc) / len(keys) if keys else 0.0
    resolution = n_resolved / len(keys) if keys else 0.0
    face = {'coverage': {'covered': len(per_doc), 'frame_docs': len(keys),
                         'missing': len(missing), 'share': coverage},
            'resolution': {'resolved': n_resolved,
                           'frame_docs': len(keys), 'share': resolution}}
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
    print(f'DONE shard {shard_id}: {len(per_doc)} counted, coverage '
          f'{coverage:.3f}, resolution {resolution:.3f}', flush=True)
    if coverage < GATE or resolution < GATE:
        print('GATE FAIL — shard FAILS', flush=True)
        sys.exit(2)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
         sys.argv[6], int(sys.argv[7]))
