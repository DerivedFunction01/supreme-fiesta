"""Shared-doc presence-pattern pricing: over the gated union, group
docs by their exact claiming-form set; price each pattern (DEV/OOS
split, M-b form). A pattern is a veto candidate if it is FP-pure on
both halves at support >=4. Composed effect of vetoing all passing
patterns is struck on variant C + sole-fence (the current frontier).
Output: shared-patterns-20261213.json
"""
import duckdb, json, re, hashlib
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'
con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
ff = json.load(open(f'{R}/fn_features.json')); drawn = ff['drawn']
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
def split(doc): return 'DEV' if int(hashlib.md5(('lane14-sep-split:'+doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}
def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r); return m.group(1) if m else r
def claiming_forms(d):
    rs = doc_records.get(d, set()); out = set()
    for r in rs:
        if r in POS or r in D1_POS or r == 'P-05::tier0-control': out.add(form_of(r))
    return frozenset(out)

gated = {d for d in drawn if claiming_forms(d) and N17 in doc_records.get(d, set())}
pats = defaultdict(list)
for d in gated: pats[claiming_forms(d)].append(d)
rows = []
for p, ds in pats.items():
    def tf(part):
        s = [d for d in ds if part == 'ALL' or split(d) == part]
        tp = sum(1 for d in s if d in gold_active); return tp, len(s)-tp
    dev, oos, allf = tf('DEV'), tf('OOS'), tf('ALL')
    rows.append({'pattern': sorted(p), 'dev': dev, 'oos': oos, 'all': allf})
rows.sort(key=lambda r: -(r['all'][0]+r['all'][1]))
veto_pats = []
for r in rows:
    (dtp, dfp), (otp, ofp), (atp, afp) = r['dev'], r['oos'], r['all']
    # FP-pure veto candidate: precision <= .1 on both halves, support >=4 FP pooled
    if afp >= 4 and atp <= max(1, afp//9) and dtp <= max(1, dfp//9) and otp <= max(1, ofp//9):
        veto_pats.append(r)
print('patterns:', len(rows), '| veto candidates:', len(veto_pats))
for r in veto_pats: print(' VETO', r)
shared = [r for r in rows if len(r['pattern']) >= 2]
print('shared patterns (top):')
for r in shared[:10]: print('  ', r['pattern'], 'all', r['all'], 'dev', r['dev'], 'oos', r['oos'])
json.dump({'patterns': rows, 'veto_candidates': veto_pats}, open(f'{R}/shared-patterns-20261213.json', 'w'), indent=1)
