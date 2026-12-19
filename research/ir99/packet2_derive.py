"""Generation delta packet 2 derivation surfaces:
(1) F16 re-expression: leaf pairs/triples inside F16 units EXCLUDING
    tok.the (the stopword leg is not derivable) — does a derivable
    form cover the mined pairs' population at the M-b gate?
(2) F2/F18 + F11 unit structure: structural features of the carrier's
    carrying units (count, span widths, sentence position) alone and
    crossed with the carrier's top leaves — packet 1's leaf surface
    found nothing inside these carriers; this prices unit structure.
Gate (M-b, packet 1's): DEV P>=.9, OOS P>=.9, full-face TP>=8.
Read-only over in-hand postings. Output: packet2-derive-20261213.json
"""
import duckdb, json, hashlib
from collections import defaultdict
from itertools import combinations

R = '/home/hatch/workspace/ir99-research'; S = '/home/hatch/workspace/scratch-phase3-duckdb'
con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
drawn = set(json.load(open(f'{R}/fn_features.json'))['drawn'])
def split(doc): return 'DEV' if int(hashlib.md5(('lane14-sep-split:'+doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'

def load_carrier(carrier, parts):
    units = {}  # doc -> list of (sent, start, end)
    dl = defaultdict(set)
    for post, legs in parts:
        u = con.execute(f"SELECT DISTINCT doc_id, sentence_index, unit_start_tok, unit_end_tok FROM {post} WHERE record_id='{carrier}'").fetchall()
        keys = set()
        for d, s, a, b in u:
            if d in drawn: keys.add((d, s, a, b)); units.setdefault(d, []).append((s, a, b))
        rows = con.execute(f"SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id FROM {legs} WHERE doc_id IN (SELECT DISTINCT doc_id FROM {post} WHERE record_id='{carrier}')").fetchall()
        for d, s, a, b, leaf in rows:
            if (d, s, a, b) in keys: dl[d].add(leaf)
    return sorted(units), units, dl

def pq(p): return f"read_parquet('{p}')"
D3 = [(pq(f'{S}/collected-t201312/postings.parquet'), pq(f'{S}/collected-t201312/postings-legs.parquet')),
      (pq(f'{S}/collected-t185409/postings.parquet'), pq(f'{S}/collected-t185409/postings-legs.parquet'))]
F18 = [(pq(f'{S}/collected-t215052/postings.parquet'), pq(f'{S}/collected-t215052/postings-legs.parquet'))]

def face(docs, cond):
    tp = fp = 0
    for d in docs:
        if cond(d):
            if gold.get(d) == 'ACTIVE_YE': tp += 1
            else: fp += 1
    return tp, fp

def gate(docs, cond, label):
    out = {}
    ok = True
    for part in ['DEV', 'OOS', 'ALL']:
        ds = [d for d in docs if part == 'ALL' or split(d) == part]
        tp, fp = face(ds, cond)
        p = tp/(tp+fp) if tp+fp else None
        out[part] = {'tp': tp, 'fp': fp, 'p': round(p, 4) if p is not None else None}
        if part != 'ALL' and (p is None or p < 0.9): ok = False
    if out['ALL']['tp'] < 8: ok = False
    return {'label': label, 'pass': ok, **out}

results = {}

# ---- (1) F16 re-expression ----
docs, units, dl = load_carrier('D3-F16', D3)
print('F16 docs', len(docs), flush=True)
leaves = sorted({l for d in docs for l in dl[d] if l != 'tok.the'})
dev_docs = [d for d in docs if split(d) == 'DEV']
# rank leaves by DEV precision among singles with support>=4
sing = []
for L in leaves:
    tp, fp = face(dev_docs, lambda d, L=L: L in dl[d])
    if tp+fp >= 4: sing.append((tp/(tp+fp) if tp+fp else 0, tp, L))
sing.sort(reverse=True)
top = [L for _, _, L in sing[:10]]
print('F16 top leaves (no tok.the):', top, flush=True)
cands = []
for L in top: cands.append(((L,), lambda d, L=L: L in dl[d]))
for a, b in combinations(top, 2): cands.append(((a, b), lambda d, a=a, b=b: a in dl[d] and b in dl[d]))
for a, b, c in combinations(top, 3): cands.append(((a, b, c), lambda d, a=a, b=b, c=c: a in dl[d] and b in dl[d] and c in dl[d]))
res16 = [gate(docs, cond, ' x '.join(lab)) for lab, cond in cands]
results['F16_reexpression'] = {'passing': [r for r in res16 if r['pass']],
                               'best': sorted(res16, key=lambda r: (-(r['ALL']['p'] or 0), -r['ALL']['tp']))[:6]}

# ---- (2) unit structure for F2, F11 (+F16 for completeness) ----
def struct_feats(units):
    feats = {}
    for d, us in units.items():
        spans = [b-a for _, a, b in us]; sents = [s for s, _, _ in us if s is not None] or [-1]
        feats[d] = {
            'n_units>=2': len(us) >= 2, 'n_units>=3': len(us) >= 3, 'n_units==1': len(us) == 1,
            'max_span>=15': max(spans) >= 15, 'max_span>=25': max(spans) >= 25,
            'max_span<=8': max(spans) <= 8, 'mean_span>=10': sum(spans)/len(spans) >= 10,
            'first_sentence_unit': min(sents) == 0, 'late_unit>=5': max(sents) >= 5,
            'span_total>=40': sum(spans) >= 40,
        }
    return feats

for carrier, parts in [('D3-F2', D3), ('D3-F11', D3), ('D3-F16', D3)]:
    docs, units, dl = load_carrier(carrier, parts)
    feats = struct_feats(units)
    fnames = list(next(iter(feats.values())).keys())
    res = []
    for fn in fnames:
        res.append(gate(docs, lambda d, fn=fn: feats[d][fn], f'struct:{fn}'))
        res.append(gate(docs, lambda d, fn=fn: not feats[d][fn], f'struct:~{fn}'))
    # top leaves crossed with structural features
    dev_docs = [d for d in docs if split(d) == 'DEV']
    sing = []
    for L in sorted({l for d in docs for l in dl[d]}):
        tp, fp = face(dev_docs, lambda d, L=L: L in dl[d])
        if tp+fp >= 8: sing.append((tp/(tp+fp) if tp+fp else 0, tp, L))
    sing.sort(reverse=True); top = [L for _, _, L in sing[:6]]
    for L in top:
        for fn in fnames:
            res.append(gate(docs, lambda d, L=L, fn=fn: L in dl[d] and feats[d][fn], f'{L} x struct:{fn}'))
            res.append(gate(docs, lambda d, L=L, fn=fn: L in dl[d] and not feats[d][fn], f'{L} x struct:~{fn}'))
    passing = [r for r in res if r['pass']]
    results[carrier] = {'docs': len(docs), 'passing': passing,
                        'best': sorted(res, key=lambda r: (-(r['ALL']['p'] or 0), -r['ALL']['tp']))[:6]}
    print(carrier, 'docs', len(docs), 'passing', len(passing), flush=True)

json.dump(results, open(f'{R}/packet2-derive-20261213.json', 'w'), indent=1)
for k, v in results.items():
    print(k, 'PASSING:', [(r['label'], r['ALL']) for r in v['passing']], flush=True)
    print(k, 'best:', [(r['label'], r['ALL'], 'DEV', r['DEV'], 'OOS', r['OOS']) for r in v['best'][:3]], flush=True)
