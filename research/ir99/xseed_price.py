"""Lifecycle/clearing-event token cross-seed, re-derived on our frame.
ENear(stem, token) width<=8 within a unit, stems from local IR families,
tokens per the watch commission. Standalone faces vs IR gold ACTIVE_YE on
the drawn face (DEV/OOS lane14), plus marginal value vs the standing
record union (fn_features union_tp / doc_records). M-b gate + rule 14."""
import json, re, hashlib, glob as globmod
import duckdb

R = '/home/hatch/workspace/ir99-research'
TOKRE = re.compile(r"[a-z0-9]+(?:['\-][a-z0-9]+)*")
def toks(s): return TOKRE.findall(s.lower())
def split(doc):
    return 'DEV' if int(hashlib.md5(('lane14-sep-split:' + doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'

STEMS = ['interest rate swap', 'interest rate cap', 'interest rate floor',
         'interest rate collar', 'interest rate option', 'interest rate future',
         'interest rate swaption', 'interest rate contract', 'interest rate agreement',
         'interest rate derivative', 'forward rate agreement', 'interest rate lock']
TOKENS = ['cleared', 'clearing', 'unwound', 'extinguishment', 'modification',
          'discontinued', 'bifurcated', 'dedesignated', 'novation', 'restructured',
          'restructuring', 'reclassified', 'canceled', 'collateralized', 'collar']
W = 8
stem_toks = {s: toks(s) for s in STEMS}
first_tok = {s: stem_toks[s][0] for s in STEMS}

ff = json.load(open('/home/hatch/workspace/tmp-gate/v15/fn_features.json'))
drawn = set(ff['drawn'])
union_tp = set(ff['doc_records'])  # docs claimed by >=1 record in the union (fn_features union_tp is the count)
stack_docs = set(ff['doc_records'])
gold = json.load(open(f'{R}/gold_ir.json'))
pos = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
decided = {d for d in drawn if gold.get(d) not in (None, 'UNRESOLVED')}

claims = {(s, t): set() for s in STEMS for t in TOKENS}
def near(tk, st, token):
    n = len(st)
    for i in range(len(tk) - n + 1):
        if tk[i:i+n] == st:
            lo, hi = max(0, i - W - 1), min(len(tk), i + n + W + 1)
            if token in tk[lo:i] or token in tk[i+n:hi]:
                return True
    return False

con = duckdb.connect()
seen = set()
for p in sorted(globmod.glob('/home/hatch/workspace/tmp-gate/ts-stage/postings-*.parquet')):
    cur = con.execute(f"SELECT doc_id, chunk_index, sentence_index, unit_start_tok, unit_end_tok, unit_text FROM read_parquet('{p}') WHERE unit_text IS NOT NULL")
    while True:
        rows = cur.fetchmany(2000)
        if not rows: break
        for d, ci, si, us, ue, t in rows:
            if d not in drawn: continue
            key = (d, ci, si, us, ue)
            if key in seen: continue
            seen.add(key)
            low = t.lower()
            cand = [s for s in STEMS if first_tok[s] in low and s.split()[1] in low]
            if not cand: continue
            tk = toks(low)
            for s in cand:
                if not any(tk[i:i+len(stem_toks[s])] == stem_toks[s] for i in range(len(tk) - len(stem_toks[s]) + 1)):
                    continue
                for token in TOKENS:
                    if token in tk and near(tk, stem_toks[s], token):
                        claims[(s, token)].add(d)
    print('streamed', p.rsplit('/', 1)[-1], flush=True)
assert seen, 'empty postings source'

def face(docs):
    out = {}
    for nm, sub in [('ALL', None), ('DEV', 'DEV'), ('OOS', 'OOS')]:
        dd = docs if sub is None else {d for d in docs if split(d) == sub}
        pp = pos if sub is None else {d for d in pos if split(d) == sub}
        nn = decided if sub is None else {d for d in decided if split(d) == sub}
        tp = len(dd & pp); fp = len(dd & (nn - pp)); fn = len(pp - dd)
        out[nm] = {'tp': tp, 'fp': fp, 'fn': fn,
                   'P': round(tp / (tp + fp), 4) if tp + fp else 0.0,
                   'R': round(tp / (tp + fn), 4) if tp + fn else 0.0}
    return out

rows = []
for (s, t), docs in sorted(claims.items()):
    if not docs: continue
    f = face(docs)
    a = f['ALL']
    marg_tp = len((docs & pos) - union_tp)
    marg_fp = len((docs & (decided - pos)) - stack_docs)
    gate = f['DEV']['P'] >= 0.9 and f['OOS']['P'] >= 0.9 and a['tp'] >= 8
    rows.append({'stem': s, 'token': t, 'claim_docs': len(docs), 'faces': f,
                 'marginal_tp_vs_union': marg_tp, 'marginal_fp_vs_stack': marg_fp,
                 'mb_gate': gate,
                 'pure_pareto_marginal': marg_tp > 0 and marg_fp == 0})
rows.sort(key=lambda r: (-r['faces']['ALL']['tp'], r['faces']['ALL']['fp']))
out = {'form': 'ENear(stem, lifecycle/clearing token) width<=8 within unit, sent form; stems from local IR families; re-derived on our frame, no fork ids or numbers',
       'target': 'IR ACTIVE_YE, drawn face, decided frame excludes UNRESOLVED',
       'pairs_with_claims': len(rows), 'pairs_total': len(STEMS) * len(TOKENS), 'rows': rows}
json.dump(out, open('/home/hatch/workspace/tmp-gate/xs-stage/xseed-price-20261218.json', 'w'), indent=1) if False else None
import os
os.makedirs('/home/hatch/workspace/tmp-gate/xs-stage', exist_ok=True)
json.dump(out, open('/home/hatch/workspace/tmp-gate/xs-stage/xseed-price-20261218.json', 'w'), indent=1)
print('pairs with claims:', len(rows), 'of', len(STEMS) * len(TOKENS))
for r in rows[:15]:
    a = r['faces']['ALL']
    print(f"{r['stem']} x {r['token']}: TP {a['tp']} FP {a['fp']} P {a['P']} | margTP {r['marginal_tp_vs_union']} margFP {r['marginal_fp_vs_stack']} | mb {r['mb_gate']} pareto {r['pure_pareto_marginal']}")
