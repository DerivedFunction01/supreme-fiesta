"""Composition strike: packet-1 separators inside carriers + FN strike survivors.

Rebuilds the calibration gated union from fn_features.json (verified
471 TP / 348 FP), then composes the packet-1 M-b-gated sub-forms as
restrictions inside their carriers:
  claim via carrier C counts only if the doc carries >=1 passing
  packet-1 sub-form in a C-carrying unit.
FN strike survivors: NONE (fn strike verdict) -> zero admissions added.
Variants:
  A creditable-only: F5 + F13 restricted; F16 unrestricted (its pairs
    carry the re-expression caveat, not creditable as forms).
  B mined-included: F16 also restricted by its three passing pairs
    (sizing only, named uncredited).
Both-signs pricing: for each carrier, the sub-form ABSENCE sign over
the carrier's docs (veto composition: carrier claim minus sub-form
docs) is priced alongside the presence composition.
No new fire: read-only over in-hand postings faces, the calibration's
own instrument. Output: composition-strike-20261213.json
"""
import duckdb, json, hashlib
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'
S = '/home/hatch/workspace/scratch-phase3-duckdb'
con = duckdb.connect()
con.execute(f"ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())

ff = json.load(open(f'{R}/fn_features.json'))
drawn = ff['drawn']; drawn_set = set(drawn)
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}

POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
P05_POS = {'P-05::tier0-control'}
N17 = 'D4-F18#17'

def claiming_records(d):
    rs = doc_records.get(d, set())
    out = set()
    if rs & POS: out |= (rs & POS)
    if rs & D1_POS: out |= (rs & D1_POS)
    if rs & P05_POS: out |= (rs & P05_POS)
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
        eras[e] = {'tp': etp, 'fp': efp, 'fn': efn,
                   'P': round(etp/(etp+efp), 4) if etp+efp else None,
                   'R': round(etp/(etp+efn), 4) if etp+efn else None}
    return {'pred': len(claimed), 'tp': tp, 'fp': fp, 'fn': fn,
            'P': round(tp/(tp+fp), 4) if tp+fp else None,
            'R': round(tp/(tp+fn), 4) if tp+fn else None, 'eras': eras}

# baseline gated union (calibration face of record)
base_claimed = {d for d in drawn if claiming_records(d)}
gated = {d for d in base_claimed if N17 in doc_records.get(d, set())}
base_score = score(gated)
print('baseline gated:', base_score['tp'], base_score['fp'], base_score['P'], base_score['R'], flush=True)
assert (base_score['tp'], base_score['fp']) == (471, 348), 'baseline mismatch vs calibration'

# --- carrier unit leaves (sep_derive method), drawn face only ---
D1 = f'{S}/collections/d1-refire-T010000Z/products'
def d1_expr(kind):
    return f"read_parquet('{D1}/*--postings--delta-*-{kind}.parquet', union_by_name=true)" if kind == 'legs' else f"read_parquet('{D1}/*--postings--delta-*.parquet', union_by_name=true)"

def carrier_unit_leaves(carrier, post_expr, legs_expr):
    units = con.execute(f"SELECT DISTINCT doc_id, sentence_index, unit_start_tok, unit_end_tok FROM {post_expr} WHERE record_id='{carrier}'").fetchall()
    unit_keys = {(d, s, a, b) for d, s, a, b in units if d in drawn_set}
    docs = sorted({d for d, *_ in unit_keys})
    leg_rows = con.execute(f"SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id FROM {legs_expr} WHERE doc_id IN (SELECT DISTINCT doc_id FROM {post_expr} WHERE record_id='{carrier}')").fetchall()
    dl = defaultdict(set)
    for d, s, a, b, leaf in leg_rows:
        if (d, s, a, b) in unit_keys: dl[d].add(leaf)
    return docs, dl

def d3_expr(path, kind):
    return f"read_parquet('{path}/postings{'-legs' if kind=='legs' else ''}.parquet')"

carriers = {}
docs, dl = carrier_unit_leaves('D1-F5--pre133', d1_expr('post'), d1_expr('legs')); carriers['D1-F5--pre133'] = (docs, dl)
docs, dl = carrier_unit_leaves('D1-F13', d1_expr('post'), d1_expr('legs')); carriers['D1-F13'] = (docs, dl)
# F16 rides both d3 collections
docs_all, dl_all = [], defaultdict(set)
for part in ['collected-t201312', 'collected-t185409']:
    docs, dl = carrier_unit_leaves('D3-F16', d3_expr(f'{S}/{part}', 'post'), d3_expr(f'{S}/{part}', 'legs'))
    docs_all += docs
    for d, ls in dl.items(): dl_all[d] |= ls
carriers['D3-F16'] = (sorted(set(docs_all)), dl_all)
for c, (docs, dl) in carriers.items():
    tp = sum(1 for d in docs if gold.get(d) == 'ACTIVE_YE')
    print(c, 'drawn docs', len(docs), 'tp', tp, 'fp', len(docs)-tp, flush=True)

# packet-1 passing candidates (M-b gate: DEV P>=.9, OOS P>=.9, full TP>=8)
PASS = {
 'D1-F5--pre133': [('tok.lock',), ('tok.commitment',), ('verb.receive',), ('tok.treasury',), ('tok.basis',), ('tok.collar',)],
 'D1-F13': [('tok.commitment',), ('verb.receive', 'tok.fixed'), ('tok.fixed',), ('verb.receive',)],
 'D3-F16': [('tok.the', 'tok.derivative'), ('tok.the', 'tok.cash'), ('fv.value', 'tok.the')],
}
restrict = {}
for c, cands in PASS.items():
    docs, dl = carriers[c]
    keep = set()
    per = []
    for cand in cands:
        s = {d for d in docs if all(l in dl[d] for l in cand)}
        keep |= s
        tp = sum(1 for d in s if gold.get(d) == 'ACTIVE_YE')
        per.append({'cand': list(cand), 'docs': len(s), 'tp': tp, 'fp': len(s)-tp})
    restrict[c] = keep
    tp = sum(1 for d in keep if gold.get(d) == 'ACTIVE_YE')
    print(c, 'restriction union:', len(keep), 'tp', tp, 'fp', len(keep)-tp, per, flush=True)

def compose(restrict_map):
    claimed = set()
    for d in drawn:
        crs = claiming_records(d)
        if not crs: continue
        ok = False
        for r in crs:
            if r in restrict_map and d not in restrict_map[r]: continue
            ok = True; break
        if ok: claimed.add(d)
    return {d for d in claimed if N17 in doc_records.get(d, set())}

varA = compose({'D1-F5--pre133': restrict['D1-F5--pre133'], 'D1-F13': restrict['D1-F13']})
varB = compose(restrict)
scoreA, scoreB = score(varA), score(varB)
print('variant A (creditable-only):', scoreA['tp'], scoreA['fp'], scoreA['P'], scoreA['R'], flush=True)
print('variant B (F16 mined incl.):', scoreB['tp'], scoreB['fp'], scoreB['P'], scoreB['R'], flush=True)

# both-signs: absence/veto composition per carrier (remove that carrier's sub-form docs from the gated union entirely)
veto = {}
for c in PASS:
    v = gated - restrict[c]
    s = score(v); veto[c] = s
    print('veto', c, s['tp'], s['fp'], s['P'], s['R'], flush=True)

# residue per carrier on variant A: gated FP/TP still claimed via each carrier
residue = {}
for c in carriers:
    docs, dl = carriers[c]
    inA = {d for d in docs if d in varA}
    tp = sum(1 for d in inA if gold.get(d) == 'ACTIVE_YE')
    residue[c] = {'claimed_docs': len(inA), 'tp': tp, 'fp': len(inA)-tp}
print('residue A per carrier:', residue, flush=True)

json.dump({'gated': sorted(gated), 'variantA': sorted(varA), 'variantB': sorted(varB)},
          open(f'{R}/composition-claimed-20261213.json', 'w'))
out = {'baseline_gated': base_score, 'variantA_creditable_only': scoreA,
       'variantB_f16_mined_included_uncredited': scoreB, 'veto_signs': veto,
       'restriction_unions': {c: {'docs': len(s), 'tp': sum(1 for d in s if gold.get(d)=="ACTIVE_YE"), 'fp': sum(1 for d in s if gold.get(d)!="ACTIVE_YE")} for c, s in restrict.items()},
       'residueA_per_carrier': residue,
       'fn_admissions_from_fn_strike': 0}
json.dump(out, open(f'{R}/composition-strike-20261213.json', 'w'), indent=1)
print('saved composition-strike-20261213.json', flush=True)
