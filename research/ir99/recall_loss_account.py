"""Phrase-level account of the recall losses (owner's question).
For every TP doc lost on the frontier path (gated 471 -> variant A ->
A+sole-fence -> A+sole-fence+pattern vetoes = 457) and separately for
the variant B and variant C faces: the doc, its claiming carriers,
the carrying sentence it bears (with the unit's leaf signature as
the phrase key), and the priced reason it fell. FP bought by each
move/reason group is counted on the same faces. No new fire.
Output: recall-loss-account-20261213.json (+ groups for the report)
"""
import duckdb, json, re
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'; S = '/home/hatch/workspace/scratch-phase3-duckdb'
con = duckdb.connect()
con.execute("SET memory_limit='1200MB'"); con.execute("SET threads=1")
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
ff = json.load(open(f'{R}/fn_features.json')); drawn = ff['drawn']
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}
def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r); return m.group(1) if m else r
def claiming_records(d):
    rs = doc_records.get(d, set())
    return {r for r in rs if r in POS or r in D1_POS or r == 'P-05::tier0-control'}
def claiming_forms(d): return {form_of(r) for r in claiming_records(d)}

cs = json.load(open(f'{R}/composition-claimed-20261213.json'))
gated, varA, varB = set(cs['gated']), set(cs['variantA']), set(cs['variantB'])
def sole_fence(claimed):
    out, dropped = set(), {}
    for d in claimed:
        fs = claiming_forms(d)
        if len(fs) == 1:
            f = next(iter(fs)); rs = doc_records.get(d, set())
            if f == 'D3-F2/F18' and F25 in rs: dropped[d] = 'F2/F18 sole: F25 PRESENCE failed the F25-absence condition'; continue
            if f == 'D3-F16' and F25 in rs: dropped[d] = 'F16 sole: F25 PRESENCE failed the F25-absence condition'; continue
            if f == 'D1-F5' and not (rs & F4): dropped[d] = 'F5 sole: F4-union ABSENCE failed the F4-presence condition'; continue
            if f == 'D1-F13' and not (rs & F4): dropped[d] = 'F13 sole: F4-union ABSENCE failed the F4-presence condition'; continue
        out.add(d)
    return out, dropped
varA_fence, fence_dropped = sole_fence(varA)
sp = json.load(open(f'{R}/shared-patterns-20261213.json'))
veto_pats = {frozenset(v['pattern']) for v in sp['veto_candidates']}
frontier = {d for d in varA_fence if frozenset(claiming_forms(d)) not in veto_pats}
pat_dropped = {d: 'pattern veto: {' + ', '.join(sorted(claiming_forms(d))) + '}' for d in varA_fence - frontier}

# variant C restrictions (recompute keeps from d3 faces)
def pq(p): return f"read_parquet('{p}')"
D3 = [(pq(f'{S}/collected-t201312/postings.parquet'), pq(f'{S}/collected-t201312/postings-legs.parquet')),
      (pq(f'{S}/collected-t185409/postings.parquet'), pq(f'{S}/collected-t185409/postings-legs.parquet'))]
drawn_set = set(drawn)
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
u16, dl16 = carrier_units('D3-F16'); u11, dl11 = carrier_units('D3-F11')
keep16 = {d for d in drawn if 'tok.derivative' in dl16[d] and len(u16[d]) >= 2}
keep11 = {d for d in drawn if 'ctx.risk_topic' in dl11[d] and len(u11[d]) >= 2}
def apply_c(claimed):
    out, dropped = set(), {}
    for d in claimed:
        forms = claiming_forms(d); stay = False; why = []
        for f in forms:
            if f == 'D3-F16':
                if d in keep16: stay = True
                else: why.append('F16 multiplicity restriction: no tok.derivative unit, or <2 F16 units in doc')
            elif f == 'D3-F11':
                if d in keep11: stay = True
                else: why.append('F11 multiplicity restriction: no ctx.risk_topic unit at >=2 F11 units in doc')
            else: stay = True
        if stay: out.add(d)
        else: dropped[d] = '; '.join(sorted(set(why)))
    return out, dropped
varC, c_dropped = apply_c(varA)
varB_fence, _ = sole_fence(varB)
varC_fence, _ = sole_fence(varC)

def counts(c): return (len(c & gold_active), len(c - gold_active))
print('gated', counts(gated), '| varA', counts(varA), '| varA+fence', counts(varA_fence), '| frontier', counts(frontier), flush=True)
print('varB', counts(varB), '| varB+fence', counts(varB_fence), '| varC', counts(varC), '| varC+fence', counts(varC_fence), flush=True)

# lost TP docs per move
moves = {}
moves['M1 gated->A (packet-1 restriction)'] = {d: None for d in (gated - varA) & gold_active}
for d in moves['M1 gated->A (packet-1 restriction)']:
    bad = [f for f in claiming_forms(d) if f in ('D1-F5', 'D1-F13')]
    moves['M1 gated->A (packet-1 restriction)'][d] = 'no passing separator sub-form in ' + '/'.join(sorted(bad)) + ' carrier unit(s); no other claiming carrier'
moves['M2 A->A+fence (sole-face fence signs)'] = {d: fence_dropped[d] for d in (varA - varA_fence) & gold_active}
moves['M3 A+fence->frontier (pattern vetoes)'] = {d: pat_dropped[d] for d in (varA_fence - frontier) & gold_active}
moves['B-only gated->B (F16 mined-pair restriction)'] = {}
for d in ((gated - varB) - (gated - varA)) & gold_active:
    moves['B-only gated->B (F16 mined-pair restriction)'][d] = 'no passing mined pair (tok.the x tok.derivative / tok.the x tok.cash / fv.value x tok.the) in an F16 carrier unit; no other passing claim'
moves['C-only A->C (multiplicity restrictions)'] = {d: c_dropped[d] for d in (varA - varC) & gold_active}
for k, v in moves.items(): print(k, '-> TP lost', len(v), flush=True)

# FP bought per move (same decomposition on the FP side)
fp_moves = {
 'M1': len((gated - varA) - gold_active), 'M2': len((varA - varA_fence) - gold_active),
 'M3': len((varA_fence - frontier) - gold_active),
 'B-only': len(((gated - varB) - (gated - varA)) - gold_active),
 'C-only': len((varA - varC) - gold_active)}
print('FP bought per move:', fp_moves, flush=True)

# carrying units for all lost docs, per unit, with per-unit leaf sets.
# The carrying sentence of record for a doc is the RESPONSIBLE carrier's
# unit with the richest leaf signature (the unit that carried the claim
# this move removed), never an arbitrary unit of the doc.
lost_all = set().union(*[set(v) for v in moves.values()]) if moves else set()
print('total lost TP docs to account:', len(lost_all), flush=True)
def glob(base): return f"read_parquet('{base}/*--postings--delta-*.parquet', union_by_name=true)"
sources = [pq(f'{S}/collected-t201312/postings.parquet'), pq(f'{S}/collected-t185409/postings.parquet'),
           glob(f'{S}/collections/d1-refire-T010000Z/products')]
units = {}   # (doc, record, sent, a, b) -> text
for src in sources:
    cur = con.execute(f"SELECT record_id, doc_id, sentence_index, unit_start_tok, unit_end_tok, unit_text FROM {src} WHERE doc_id IN (SELECT unnest(?))", [sorted(lost_all)])
    while True:
        rows = cur.fetchmany(2000)
        if not rows: break
        for rid, d, si, a, b, txt in rows:
            if rid in claiming_records(d) and txt: units[(d, rid, si, a, b)] = txt
    print('src done', flush=True)
leg_srcs = [pq(f'{S}/collected-t201312/postings-legs.parquet'), pq(f'{S}/collected-t185409/postings-legs.parquet'),
            f"read_parquet('{S}/collections/d1-refire-T010000Z/products/*--postings--delta-*-legs.parquet', union_by_name=true)"]
unit_leaves = defaultdict(set)   # (doc, record, sent, a, b) -> leaves
for src in leg_srcs:
    cur = con.execute(f"SELECT record_id, doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id FROM {src} WHERE doc_id IN (SELECT unnest(?))", [sorted(lost_all)])
    while True:
        rows = cur.fetchmany(5000)
        if not rows: break
        for rid, d, si, a, b, leaf in rows: unit_leaves[(d, rid, si, a, b)].add(leaf)
    print('legs src done', flush=True)

RESP = {
 'M1 gated->A (packet-1 restriction)': ('D1-F5', 'D1-F13'),
 'M2 A->A+fence (sole-face fence signs)': None,   # the sole form's records
 'M3 A+fence->frontier (pattern vetoes)': None,   # all claiming records
 'B-only gated->B (F16 mined-pair restriction)': ('D3-F16',),
 'C-only A->C (multiplicity restrictions)': ('D3-F11', 'D3-F16'),
}
PHRASES = ['interest rate swap agreements', 'interest rate swaps', 'interest rate swap',
           'cross currency swaps', 'cross-currency swaps', 'swap contracts', 'swap transactions',
           'derivative financial instruments', 'derivative instruments', 'financial instruments',
           'interest rate contracts', 'interest rate', 'swaps', 'swap', 'derivatives', 'derivative']
def phrase_key(text):
    t = text.lower()
    for p in PHRASES:
        if p in t: return p
    return '(no instrument phrase in the carrying unit)'
def carrying(d, move, reason):
    resp = RESP[move]
    cands = []
    for (dd, rid, si, a, b), txt in units.items():
        if dd != d: continue
        if resp and form_of(rid) not in resp: continue
        if move.startswith('M2'):
            sole = next(iter(claiming_forms(d)))
            if form_of(rid) != sole: continue
        cands.append((len(unit_leaves.get((dd, rid, si, a, b), ())), txt, sorted(unit_leaves.get((dd, rid, si, a, b), ()))))
    if not cands: return '(carrying unit text not in the in-hand faces)', '(none)', ''
    cands.sort(key=lambda x: -x[0])
    n, txt, leaves = cands[0]
    return txt, phrase_key(txt), ' + '.join(leaves[:10])

account = {}
for move, docs in moves.items():
    groups = defaultdict(list)
    for d, reason in docs.items():
        txt, pk, sig = carrying(d, move, reason)
        groups[(reason, pk)].append({'doc': d, 'carriers': sorted(claiming_forms(d)), 'sentence': txt, 'leaf_signature': sig})
    account[move] = [{'reason': r, 'phrase': p, 'docs': v, 'n': len(v)}
                     for (r, p), v in sorted(groups.items(), key=lambda kv: -len(kv[1]))]
json.dump({'stage_counts': {'gated': counts(gated), 'varA': counts(varA), 'varA_fence': counts(varA_fence),
                            'frontier': counts(frontier), 'varB': counts(varB), 'varB_fence': counts(varB_fence),
                            'varC': counts(varC), 'varC_fence': counts(varC_fence)},
           'fp_bought_per_move': fp_moves, 'account': account},
          open(f'{R}/recall-loss-account-20261213.json', 'w'), indent=1)
print('saved recall-loss-account-20261213.json', flush=True)
