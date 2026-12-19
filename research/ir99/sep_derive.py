"""Unit-level separator derivation inside one carrier form.

For carrier C: drawn-face docs where C fires, split DEV/OOS by a
fixed hash; for every leaf L co-occurring in a C-carrying unit,
price the sub-form C&L and the residual C&~L on DEV; validate the
ranked candidates on OOS and the full face. Output JSON.
Usage: sep_derive.py <carrier> <collection_dir|d1> <out.json>
"""
import duckdb, json, sys, glob, hashlib

carrier, src, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())

def split(doc):
    return 'DEV' if int(hashlib.md5(('lane14-sep-split:'+doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'

if src == 'd1':
    base = '/home/hatch/workspace/scratch-phase3-duckdb/collections/d1-refire-T010000Z/products'
    post = f"read_parquet('{base}/*--postings--delta-*.parquet', union_by_name=true)"
    legs = f"read_parquet('{base}/*--postings--delta-*-legs.parquet', union_by_name=true)"
else:
    post = f"read_parquet('{src}/postings.parquet')"
    legs = f"read_parquet('{src}/postings-legs.parquet')"

# carrier units: (doc_id, unit key) — unit key = sentence_index + span
units = con.execute(f"""
  SELECT DISTINCT doc_id, sentence_index, unit_start_tok, unit_end_tok
  FROM {post} WHERE record_id = '{carrier}'""").fetchall()
unit_keys = {(d, s, a, b) for d, s, a, b in units}
docs = sorted({d for d, *_ in units})
print(f'{carrier}: {len(docs)} drawn docs, {len(units)} units', flush=True)

# leaves co-occurring in carrier units: legs rows whose unit matches
leg_rows = con.execute(f"""
  SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id
  FROM {legs} WHERE doc_id IN (SELECT DISTINCT doc_id FROM {post} WHERE record_id='{carrier}')""").fetchall()
from collections import defaultdict
doc_leaves = defaultdict(set)   # doc -> leaves present in >=1 carrier unit
for d, s, a, b, leaf in leg_rows:
    if (d, s, a, b) in unit_keys:
        doc_leaves[d].add(leaf)
leaves = sorted({l for d in docs for l in doc_leaves[d]})
print(f'{len(leaves)} distinct co-occurring leaves', flush=True)

def face(docset, cond):
    tp = fp = 0
    for d in docset:
        if cond(d):
            if gold.get(d) == 'ACTIVE_YE': tp += 1
            else: fp += 1
    return tp, fp

res = {'carrier': carrier, 'docs': len(docs),
       'base': {}, 'singles': []}
for part in ['DEV', 'OOS', 'ALL']:
    ds = [d for d in docs if part == 'ALL' or split(d) == part]
    tp, fp = face(ds, lambda d: True)
    res['base'][part] = {'docs': len(ds), 'tp': tp, 'fp': fp,
                         'p': round(tp/(tp+fp), 4) if tp+fp else None}
dev_docs = [d for d in docs if split(d) == 'DEV']
cands = []
for L in leaves:
    tp, fp = face(dev_docs, lambda d, L=L: L in doc_leaves[d])
    if tp + fp >= 4:
        cands.append({'leaf': L, 'dev_tp': tp, 'dev_fp': fp,
                      'dev_p': round(tp/(tp+fp), 4) if tp+fp else None})
cands.sort(key=lambda c: (-(c['dev_p'] or 0), -c['dev_tp']))
top = cands[:12]
for c in top:
    L = c['leaf']
    for part in ['OOS', 'ALL']:
        ds = [d for d in docs if part == 'ALL' or split(d) == part]
        tp, fp = face(ds, lambda d, L=L: L in doc_leaves[d])
        rtp, rfp = face(ds, lambda d, L=L: L not in doc_leaves[d])
        c[part.lower()] = {'tp': tp, 'fp': fp, 'p': round(tp/(tp+fp), 4) if tp+fp else None,
                           'resid_tp': rtp, 'resid_fp': rfp,
                           'resid_p': round(rtp/(rtp+rfp), 4) if rtp+rfp else None}
res['singles'] = top
# pairs among the top 6 DEV singles
top_leaves = [c['leaf'] for c in top[:6]]
pairs = []
for i in range(len(top_leaves)):
    for j in range(i+1, len(top_leaves)):
        L1, L2 = top_leaves[i], top_leaves[j]
        tp, fp = face(dev_docs, lambda d, a=L1, b=L2: a in doc_leaves[d] and b in doc_leaves[d])
        if tp + fp >= 4 and (tp/(tp+fp) if tp+fp else 0) >= 0.85:
            oos_tp, oos_fp = face([d for d in docs if split(d) == 'OOS'],
                                  lambda d, a=L1, b=L2: a in doc_leaves[d] and b in doc_leaves[d])
            pairs.append({'pair': [L1, L2], 'dev_tp': tp, 'dev_fp': fp,
                          'dev_p': round(tp/(tp+fp), 4), 'oos_tp': oos_tp, 'oos_fp': oos_fp,
                          'oos_p': round(oos_tp/(oos_tp+oos_fp), 4) if oos_tp+oos_fp else None})
res['pairs'] = sorted(pairs, key=lambda c: (-(c['dev_p'] or 0), -c['dev_tp']))[:8]
json.dump(res, open(out_path, 'w'), indent=1)
print(json.dumps(res['base']), flush=True)
for c in top[:6]:
    print(' ', c['leaf'], 'DEV', c['dev_tp'], c['dev_fp'], c['dev_p'], '| OOS', c.get('oos'), flush=True)
for p in res['pairs'][:4]:
    print('  PAIR', p, flush=True)
