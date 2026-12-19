"""Heterogeneous conjunction strike over the calibration's FN set.
Features: fence signs x anchored leaves x instrument-core leaves x
packet-1 sub-form leaves x era. Only cross-type ANDs are priced.
Each conjunction is priced over the drawn face as an admission to
the gated stack (471 TP / 348 FP): recovered FN TP vs new FP."""
import json, itertools
from collections import Counter, defaultdict

F = json.load(open('/home/hatch/workspace/ir99-research/fn_features.json'))
import duckdb
con = duckdb.connect()
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())

drawn = F['drawn']; FN = set(F['fn'])
recs = {d: set(rs) for d, rs in F['doc_records'].items()}
leaves = {d: set(ls) for d, ls in F['doc_leaves'].items()}
def era(d):
    fy = int(d.rsplit('_', 1)[1])
    return 'pre133' if fy <= 2000 else 'fas133' if fy <= 2008 else 'fas161' if fy <= 2012 else 'offsetting' if fy <= 2018 else 'asu2017'
FENCE = {'sign:F25': 'D1-F25--fas161', 'sign:N17': 'D4-F18#17', 'sign:G7F1': 'G7-F1',
         'sign:G7F2': 'G7-F2', 'sign:F20': 'D3-F20'}
PKT1 = {'tok.lock', 'tok.commitment', 'verb.receive', 'tok.fixed', 'tok.collar', 'tok.basis', 'tok.treasury'}
def ftype(name):
    if name.startswith('sign:'): return 'sign'
    if name.startswith('era:'): return 'era'
    if name in PKT1: return 'pkt1'
    if name.startswith('inst.'): return 'inst'
    if name.startswith(('chain.', 'ctx.', 'state.')): return 'anchor'
    if name.startswith('tok.'): return 'tok'
    if name.startswith('verb.'): return 'verb'
    return 'other'
def feats(d):
    out = set()
    for nm, rid in FENCE.items():
        if rid in recs.get(d, ()): out.add(nm)
    out |= leaves.get(d, set())
    out.add('era:' + era(d))
    return out
DF = {d: feats(d) for d in drawn}
# gated stack predicted set (rebuilt): union docs among drawn minus none
# (gate removed only FP; for admission pricing, new FP = conjunction docs
#  not gold-ACTIVE and not already claimed by the base union)
POS = set()
base_pos_names = ['D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19','D3-F2::solely','P-01','P-11','P-05::tier0-control']
union_docs = {d for d in drawn if (recs.get(d, set()) & set(base_pos_names)) or any(r.startswith('D1-') and not r.startswith('D1-F25') for r in recs.get(d, ()))}
claimed = union_docs  # docs the stack already predicts (TP or FP)

# candidate features: present in >=3 FN docs, excluding era (always) handled separately
freq = Counter()
for d in FN: freq.update(DF[d])
cand = [f for f, n in freq.items() if n >= 3 and not f.startswith('era:')]
print('FN docs:', len(FN), '| candidate features (>=3 FN):', len(cand))
for f, n in freq.most_common(15): print('  ', f, n)

def price(fs):
    docs = {d for d in drawn if fs <= DF[d]}
    rec = len(docs & FN)
    newfp = len([d for d in docs if d not in claimed and gold.get(d) != 'ACTIVE_YE'])
    return rec, newfp, docs

results = []
def strike(fs, kind):
    fs = frozenset(fs)
    rec, newfp, _ = price(fs)
    if rec >= 2:
        results.append({'conj': sorted(fs), 'kind': kind, 'recovered_tp': rec, 'new_fp': newfp,
                        'fp_per_tp': round(newfp / rec, 3)})
# pairs across differing types
for a, b in itertools.combinations(cand, 2):
    if ftype(a) != ftype(b):
        strike([a, b], 'pair')
# fence/leaf x era
for a in cand:
    for e in ['era:pre133','era:fas133','era:fas161','era:offsetting','era:asu2017']:
        strike([a, e], 'pair-era')
# triples: sign x leaf x era, and sign x leaf x leaf(cross-type)
top = [f for f, _ in freq.most_common(25) if not f.startswith('era:')]
for a, b in itertools.combinations(top, 2):
    if ftype(a) == ftype(b): continue
    for e in ['era:pre133','era:fas133','era:fas161','era:offsetting','era:asu2017']:
        strike([a, b, e], 'triple-era')
for s in [f for f in cand if f.startswith('sign:')]:
    for a, b in itertools.combinations([f for f in top if not f.startswith('sign:')], 2):
        if ftype(a) != ftype(b):
            strike([s, a, b], 'triple')
results.sort(key=lambda r: (-r['recovered_tp'], r['fp_per_tp']))
json.dump(results, open('/home/hatch/workspace/ir99-research/fn_strike_results.json', 'w'), indent=1)
print('conjunctions recovering >=2 TP:', len(results))
for r in results[:25]:
    print(f"  {r['recovered_tp']:3d} TP  {r['new_fp']:3d} newFP  {r['fp_per_tp']:.2f}/TP  {' AND '.join(r['conj'])}")
