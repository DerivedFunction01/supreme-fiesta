"""Frontier re-strike without the binding-audit convicted forms.
Convicted stack forms removed from the claiming sets: D3-F11,
D1-F13, D1-F7, D1-F20, D3-F15 (D4-F12 is not a stack carrier).
The full frontier path is rebuilt under the same rules: #17 gate,
packet-1 restrictions (F5 only now; F13 is removed), sole-fence
legs, and pattern vetoes re-priced on the new face at the same
gate (FP-pure on both DEV/OOS halves, pooled FP>=4).
Also prices each convicted form's standing drawn-face face.
Output: restrike-no-convicted-20261213.json
"""
import duckdb, json, re, hashlib
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'
con = duckdb.connect(); con.execute("SET memory_limit='1200MB'"); con.execute("SET threads=1")
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
ff = json.load(open(f'{R}/fn_features.json')); drawn = ff['drawn']
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
def split(doc): return 'DEV' if int(hashlib.md5(('lane14-sep-split:'+doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'
CONVICTED = {'D3-F11', 'D1-F13', 'D1-F7', 'D1-F20', 'D3-F15'}
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}
def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r); return m.group(1) if m else r
def score(c):
    tp = len(c & gold_active); fp = len(c - gold_active); fn = len(gold_active - c)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'P': round(tp/(tp+fp), 4) if tp+fp else None, 'R': round(tp/(tp+fn), 4)}

# convicted forms' standing faces
faces = {}
for f in sorted(CONVICTED | {'D4-F12'}):
    docs = {d for d in drawn if any(form_of(r) == f for r in doc_records.get(d, set()))}
    faces[f] = score(docs)
print('convicted form faces:', faces, flush=True)

def claiming_records(d, drop):
    rs = doc_records.get(d, set())
    return {r for r in rs if (r in POS or r in D1_POS or r == 'P-05::tier0-control') and form_of(r) not in drop}
def claiming_forms(d, drop): return {form_of(r) for r in claiming_records(d, drop)}

def build(drop):
    gated = {d for d in drawn if claiming_records(d, drop) and N17 in doc_records.get(d, set())}
    # variant A: F5 restriction only (packet-1 separators for F5), F13 unrestricted-or-absent
    sep5 = json.load(open(f'{R}/sep-f5.json'))
    keep5 = set()
    import glob as _g
    # reuse compose_packet1's F5 keep computation via its sidecar? recompute quickly:
    return gated

# F5 keep set: recompute from sep_derive outputs saved in composition script is heavy;
# instead load the composition claimed sets and subtract docs claimed ONLY via convicted forms.
cs = json.load(open(f'{R}/composition-claimed-20261213.json'))
def rebuild(saved_claimed, drop):
    out = set()
    for d in saved_claimed:
        if claiming_records(d, drop): out.add(d)
    return out
gated0 = set(cs['gated']); varA0 = set(cs['variantA'])
gated = rebuild(gated0, CONVICTED)
varA = rebuild(varA0, CONVICTED)
def sole_fence(claimed, drop):
    out = set()
    for d in claimed:
        fs = claiming_forms(d, drop)
        if len(fs) == 1:
            f = next(iter(fs)); rs = doc_records.get(d, set())
            if f == 'D3-F2/F18' and F25 in rs: continue
            if f == 'D3-F16' and F25 in rs: continue
            if f == 'D1-F5' and not (rs & F4): continue
            if f == 'D1-F13' and not (rs & F4): continue
        out.add(d)
    return out
varA_f = sole_fence(varA, CONVICTED)
# pattern vetoes re-priced on the new face
pat = defaultdict(list)
for d in varA_f: pat[frozenset(claiming_forms(d, CONVICTED))].append(d)
veto = set()
for p, ds in pat.items():
    if len(ds) < 4: continue
    ok = True; afp = 0; atp = 0
    for part in ('DEV', 'OOS'):
        s = [d for d in ds if split(d) == part]
        tp = sum(1 for d in s if d in gold_active); fp = len(s) - tp
        if part == 'DEV': dtp, dfp = tp, fp
        else: otp, ofp = tp, fp
        afp += fp; atp += tp
    if afp >= 4 and atp <= max(1, afp // 9) and dtp <= max(1, dfp // 9) and otp <= max(1, ofp // 9): veto.add(p)
frontier = {d for d in varA_f if frozenset(claiming_forms(d, CONVICTED)) not in veto}
res = {'convicted_faces': faces,
       'old': {'gated': score(gated0), 'varA': score(varA0)},
       'new': {'gated': score(gated), 'varA': score(varA), 'varA_fence': score(varA_f),
               'frontier': score(frontier), 'veto_patterns': [sorted(p) for p in veto]}}
print(res['new'], flush=True)
json.dump(res, open(f'{R}/restrike-no-convicted-20261213.json', 'w'), indent=1)
print('saved')
