"""Assemble doc-level features over the drawn face from all in-hand
collections, rebuild the credited union, and verify it against the
calibration baseline (TP 471 / FN 63). Output: fn_features.json."""
import duckdb, json, glob
from collections import defaultdict

con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())

S = '/home/hatch/workspace/scratch-phase3-duckdb'
COLL = {
    'd3a': f'{S}/collected-t201312/postings.parquet',
    'd3b': f'{S}/collected-t185409/postings.parquet',
    'f18': f'{S}/collected-t215052/postings.parquet',
}
LEGS = {
    'd3a': f'{S}/collected-t201312/postings-legs.parquet',
    'd3b': f'{S}/collected-t185409/postings-legs.parquet',
    'f18': f'{S}/collected-t215052/postings-legs.parquet',
}
D1 = f'{S}/collections/d1-refire-T010000Z/products'
G7 = f'{S}/d1g7-collect-T215017Z/products'
FRA = f'{S}/fra-collect-T034427Z/products'
P05 = f'{S}/p05-collect-T114832Z/products'

def postings_glob(base):
    return f"read_parquet('{base}/*--postings--delta-*.parquet', union_by_name=true)"
def legs_glob(base):
    return f"read_parquet('{base}/*--postings--delta-*-legs.parquet', union_by_name=true)"

# drawn docs: the standing draw's own list
drawn = json.load(open(f'{S}/collected-t185409/drawn-docs.json'))['doc_ids']
print('drawn docs assembled:', len(drawn), flush=True)

doc_records = defaultdict(set)   # doc -> records hitting it
doc_leaves = defaultdict(set)    # doc -> leaves in its fired units (doc-level)

def load_postings(name, expr, rid_filter=None):
    q = f"SELECT DISTINCT record_id, doc_id FROM {expr}"
    if rid_filter: q += f" WHERE record_id IN ({rid_filter})"
    for rid, d in con.execute(q).fetchall():
        doc_records[d].add(rid)

def load_legs(name, expr):
    for d, leaf in con.execute(f"SELECT DISTINCT doc_id, leaf_id FROM {expr}").fetchall():
        doc_leaves[d].add(leaf)

for name, p in COLL.items(): load_postings(name, f"read_parquet('{p}')")
for name, p in LEGS.items(): load_legs(name, f"read_parquet('{p}')")
FRA_N = f'{FRA}/derivative-phase3-probe-fra-20261209T034427Z'
for nm, base in [('d1', D1), ('g7', G7), ('fra', FRA_N), ('p05', P05)]:
    try: load_postings(nm, postings_glob(base))
    except Exception as e: print(nm, 'postings ERR', str(e)[:100], flush=True)
    try: load_legs(nm, legs_glob(base))
    except Exception as e: print(nm, 'legs ERR', str(e)[:100], flush=True)
print('docs with records:', len(doc_records), '| docs with leaves:', len(doc_leaves), flush=True)

# credited positives (the calibration's base union composition)
POS = set()
def add_pos(records): POS.update(records)
add_pos(['D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
         'D3-F2::solely','P-01','P-11'])
# d1 credited positives: every firing d1 record except the F25 fence and
# the true zeros (no docs); era suffixes and the F11 caption variant ride.
D1_POS = {r for rs in doc_records.values() for r in rs
          if r.startswith('D1-') and not r.startswith('D1-F25')}
P05_POS = {'P-05::tier0-control'}
union_docs = {d for d, rs in doc_records.items() if (rs & POS) or (rs & D1_POS) or (rs & P05_POS)}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
tp = len(union_docs & gold_active); fn = sorted(gold_active - union_docs)
print(f'union check: docs {len(union_docs)} TP {tp} (calibration: 471) FN {len(fn)} (calibration: 63)', flush=True)

fences = {'F25': 'D1-F25--fas161', 'N17': 'D4-F18#17', 'G7F1': 'G7-F1', 'G7F2': 'G7-F2', 'F20': 'D3-F20'}
out = {'drawn': drawn, 'fn': fn, 'union_tp': tp,
       'doc_records': {d: sorted(rs) for d, rs in doc_records.items()},
       'doc_leaves': {d: sorted(ls) for d, ls in doc_leaves.items()},
       'fences': fences}
json.dump(out, open('/home/hatch/workspace/ir99-research/fn_features.json', 'w'))
print('saved fn_features.json', flush=True)
