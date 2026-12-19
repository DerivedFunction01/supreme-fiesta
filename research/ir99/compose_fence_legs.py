"""Fence-composition remaining legs: per-carrier sole-face fence signs,
struck in composition (the fp-separators pricing of 2026-12-12 priced
these, not struck). Rules, per carrier sole face only:
  F2/F18 sole -> require F25 ABSENCE; F16 sole -> require F25 ABSENCE;
  F5 sole -> require F4-union PRESENCE; F13 sole -> require F4-union
  PRESENCE; F11 sole -> nothing (no separator exists).
Struck on (a) the calibration gated baseline (instrument check against
the priced 469 TP / 273 FP) and (b) composition variant A (packet-1
restrictions inside F5/F13), the current composed stack.
Output: fence-legs-strike-20261213.json
"""
import duckdb, json, re
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'
con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
ff = json.load(open(f'{R}/fn_features.json'))
drawn = ff['drawn']; doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}

def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r)
    return m.group(1) if m else r

def claiming_forms(d, restrict=None):
    rs = doc_records.get(d, set()); out = set()
    for r in rs:
        if r in POS or r in D1_POS or r == 'P-05::tier0-control':
            if restrict and form_of(r) in restrict and d not in restrict[form_of(r)]: continue
            out.add(form_of(r))
    return out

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

def gated_union(restrict=None):
    claimed = {d for d in drawn if claiming_forms(d, restrict)}
    return {d for d in claimed if N17 in doc_records.get(d, set())}

def apply_sole_fence(claimed, restrict=None):
    out = set()
    for d in claimed:
        forms = claiming_forms(d, restrict)
        if len(forms) == 1:
            f = next(iter(forms)); rs = doc_records.get(d, set())
            if f == 'D3-F2/F18' and F25 in rs: continue
            if f == 'D3-F16' and F25 in rs: continue
            if f == 'D1-F5' and not (rs & F4): continue
            if f == 'D1-F13' and not (rs & F4): continue
        out.add(d)
    return out

base = gated_union()
struck_base = apply_sole_fence(base)
print('baseline + sole-fence (priced: 469/273):', score(struck_base)['tp'], score(struck_base)['fp'], score(struck_base)['P'], score(struck_base)['R'], flush=True)

claimed_sets = json.load(open(f'{R}/composition-claimed-20261213.json'))
varA = set(claimed_sets['variantA']); varB = set(claimed_sets['variantB'])
# sole-fence on variant A/B needs form membership under restriction; restriction
# only narrows F5/F13/F16, and a doc sole-claimed in A via F5/F13 is in the
# restriction set by construction, so baseline form grouping applies.
struck_A = apply_sole_fence(varA)
struck_B = apply_sole_fence(varB)
print('variantA + sole-fence:', score(struck_A)['tp'], score(struck_A)['fp'], score(struck_A)['P'], score(struck_A)['R'], flush=True)
print('variantB + sole-fence:', score(struck_B)['tp'], score(struck_B)['fp'], score(struck_B)['P'], score(struck_B)['R'], flush=True)
out = {'baseline_plus_sole_fence': score(struck_base),
       'variantA_plus_sole_fence': score(struck_A),
       'variantB_plus_sole_fence': score(struck_B)}
json.dump(out, open(f'{R}/fence-legs-strike-20261213.json', 'w'), indent=1)
print('saved', flush=True)
