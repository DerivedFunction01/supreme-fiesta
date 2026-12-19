"""Packet-2 composition strike: F16 multiplicity combination + F11
multiplicity combination composed over variant A, then sole-fence legs.
F16: claim via F16 only if a F16 unit carries tok.derivative AND the
doc carries >=2 F16 units (32 TP / 1 FP at the M-b gate).
F11: claim via F11 only if a F11 unit carries ctx.risk_topic AND the
doc carries >=2 F11 units (9 TP / 0 FP at the gate).
Output: packet2-strike-20261213.json
"""
import duckdb, json, re
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'; S = '/home/hatch/workspace/scratch-phase3-duckdb'
con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
ff = json.load(open(f'{R}/fn_features.json')); drawn = ff['drawn']; drawn_set = set(drawn)
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}

def pq(p): return f"read_parquet('{p}')"
D3 = [(pq(f'{S}/collected-t201312/postings.parquet'), pq(f'{S}/collected-t201312/postings-legs.parquet')),
      (pq(f'{S}/collected-t185409/postings.parquet'), pq(f'{S}/collected-t185409/postings-legs.parquet'))]

def carrier_units(carrier):
    units = defaultdict(list); dl = defaultdict(set)
    for post, legs in D3:
        u = con.execute(f"SELECT DISTINCT doc_id, sentence_index, unit_start_tok, unit_end_tok FROM {post} WHERE record_id='{carrier}'").fetchall()
        keys = {(d, s, a, b) for d, s, a, b in u if d in drawn_set}
        for d, s, a, b in u:
            if d in drawn_set: units[d].append((s, a, b))
        rows = con.execute(f"SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id FROM {legs} WHERE doc_id IN (SELECT DISTINCT doc_id FROM {post} WHERE record_id='{carrier}')").fetchall()
        for d, s, a, b, leaf in rows:
            if (d, s, a, b) in keys: dl[d].add(leaf)
    return units, dl

u16, dl16 = carrier_units('D3-F16')
u11, dl11 = carrier_units('D3-F11')
restrict16 = {d for d in drawn if 'tok.derivative' in dl16[d] and len(u16[d]) >= 2}
restrict11 = {d for d in drawn if 'ctx.risk_topic' in dl11[d] and len(u11[d]) >= 2}
for name, s in [('F16 mult', restrict16), ('F11 mult', restrict11)]:
    tp = sum(1 for d in s if gold.get(d) == 'ACTIVE_YE'); print(name, len(s), 'tp', tp, 'fp', len(s)-tp, flush=True)

# packet-1 restriction unions for F5/F13 are in composition-claimed via variant A set;
# rebuild variant A claimed set from its saved doc list, then apply packet-2 restrictions
# at the form level: a doc in A claimed ONLY via F16 (resp. F11) and outside the
# restriction set drops; docs claimed via any other form stay.
def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r); return m.group(1) if m else r

def claiming_forms(d):
    rs = doc_records.get(d, set()); out = set()
    for r in rs:
        if r in POS or r in D1_POS or r == 'P-05::tier0-control': out.add(form_of(r))
    return out

claimed_sets = json.load(open(f'{R}/composition-claimed-20261213.json'))
varA = set(claimed_sets['variantA'])

def apply_restrict2(claimed):
    out = set()
    for d in claimed:
        forms = claiming_forms(d)
        stay = False
        for f in forms:
            if f == 'D3-F16':
                if d in restrict16: stay = True
            elif f == 'D3-F11':
                if d in restrict11: stay = True
            else:
                stay = True
            if stay: break
        if stay: out.add(d)
    return out

varC = apply_restrict2(varA)

def era(d):
    y = int(d.rsplit('_', 1)[1])
    return 'pre133' if y <= 2000 else 'fas133' if y <= 2008 else 'fas161' if y <= 2012 else 'offsetting' if y <= 2018 else 'asu2017'
def score(claimed):
    tp = len(claimed & gold_active); fp = len(claimed - gold_active); fn = len(gold_active - claimed)
    eras = {}
    for e in ['pre133','fas133','fas161','offsetting','asu2017']:
        ga = {d for d in gold_active if era(d) == e}; cl = {d for d in claimed if era(d) == e}
        etp = len(cl & ga); efp = len(cl - ga); efn = len(ga - cl)
        eras[e] = {'tp': etp, 'fp': efp, 'fn': efn, 'P': round(etp/(etp+efp), 4) if etp+efp else None, 'R': round(etp/(etp+efn), 4) if etp+efn else None}
    return {'pred': len(claimed), 'tp': tp, 'fp': fp, 'fn': fn, 'P': round(tp/(tp+fp), 4), 'R': round(tp/(tp+fn), 4), 'eras': eras}

def sole_fence(claimed):
    out = set()
    for d in claimed:
        forms = claiming_forms(d)
        if len(forms) == 1:
            f = next(iter(forms)); rs = doc_records.get(d, set())
            if f == 'D3-F2/F18' and F25 in rs: continue
            if f == 'D3-F16' and F25 in rs: continue
            if f == 'D1-F5' and not (rs & F4): continue
            if f == 'D1-F13' and not (rs & F4): continue
        out.add(d)
    return out

sC = score(varC); sCf = score(sole_fence(varC))
print('variant C (A + packet2 restrictions):', sC['tp'], sC['fp'], sC['P'], sC['R'], flush=True)
print('variant C + sole-fence:', sCf['tp'], sCf['fp'], sCf['P'], sCf['R'], flush=True)
json.dump({'variantC': sC, 'variantC_plus_sole_fence': sCf,
           'restrict16': {'docs': len(restrict16), 'tp': sum(1 for d in restrict16 if gold.get(d)=="ACTIVE_YE")},
           'restrict11': {'docs': len(restrict11), 'tp': sum(1 for d in restrict11 if gold.get(d)=="ACTIVE_YE")}},
          open(f'{R}/packet2-strike-20261213.json', 'w'), indent=1)
print('saved', flush=True)
