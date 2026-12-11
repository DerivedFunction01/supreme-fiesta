"""Lane 11 EXITED hunt draw, form (4): the panel-disagreement band.
Band A (selected): panel class flag=1 at t-1 and 0 at t (the panel-visible
exit pattern), (cik,year,class) not a register head, era x class cell has
adjudicated INACTIVE peers. Systematic sample, 2 per era x class cell.
Symmetry pairing per selected: one feature-negative (flag 0 at t-1 and t)
and one unselected (Band B: flag=1 at t, not selected), same cell.
Output: pricing/nonuse-exited-draw.csv in unseen-ledger columns."""
import csv, collections
krows = list(csv.DictReader(open('register/knowns.csv')))
last = {}
for i, r in enumerate(krows): last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = [r for i, r in enumerate(krows) if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i]
known = {(r['cik'], int(r['fiscal_year']), r['risk_class']) for r in heads}
def era(y): return 'pre-2001' if y <= 2000 else 'FAS 133' if y <= 2008 else 'FAS 161' if y <= 2012 else 'offsetting' if y <= 2016 else 'ASU 2017-12'
inact_ec = {(era(int(r['fiscal_year'])), r['risk_class']) for r in heads if r['state'] == 'INACTIVE'}
panel = {}
for r in csv.DictReader(open('data/oracle/derivatives_data.csv')):
    panel[(r['cik'], int(r['year']))] = r
def flag(cik, y, cls):
    r = panel.get((cik, y))
    return bool(r) and r.get(f'{cls}_user') == '1'
cells = collections.defaultdict(lambda: {'A': [], 'B': [], 'N': []})
for (cik, y) in sorted(panel):
    for cls in ['ir', 'fx', 'cp']:
        if (cik, y, cls) in known or (era(y), cls) not in inact_ec: continue
        f0, f1 = flag(cik, y - 1, cls), flag(cik, y, cls)
        if f0 and not f1: cells[(era(y), cls)]['A'].append((cik, y))
        elif f1: cells[(era(y), cls)]['B'].append((cik, y))
        elif not f0: cells[(era(y), cls)]['N'].append((cik, y))
def pick(pool, n):
    if len(pool) <= n: return pool
    step = len(pool) / n
    return [pool[int(i * step)] for i in range(n)]
# Owner direction (30 -> 100 where idle): selected stratum pushed to 100,
# allocated per cell proportionally to Band A pool (min 2 per cell),
# paired strata scaling 1:1 under the selection-symmetry form.
total_A = sum(len(d['A']) for d in cells.values())
TARGET = 100
alloc = {}
for k, d in cells.items():
    alloc[k] = max(2, round(TARGET * len(d['A']) / total_A)) if total_A else 2
while sum(alloc.values()) > TARGET:
    k = max(alloc, key=lambda k: alloc[k]); alloc[k] -= 1
while sum(alloc.values()) < TARGET:
    k = max(cells, key=lambda k: len(cells[k]['A']) - alloc[k]); alloc[k] += 1
out = []
for (e, cls), d in sorted(cells.items()):
    sel = pick(d['A'], alloc[(e, cls)])
    used_neg, used_uns = set(), set()
    for j, (cik, y) in enumerate(sel):
        negpool = [x for x in d['N'] if x not in used_neg]
        unspool = [x for x in d['B'] if x not in used_uns]
        neg = pick([x for x in negpool if x[1] == y] or negpool, 1)
        uns = pick([x for x in unspool if x[1] == y] or unspool, 1)
        if neg: used_neg.add(neg[0])
        if uns: used_uns.add(uns[0])
        for cat, (c2, y2) in [('feature_selected', (cik, y))] + \
                             [('feature_negative', neg[0]) if neg else []] + \
                             [('unselected', uns[0]) if uns else []]:
            out.append({'specimen_id': f'exited-draw4-{e[:3]}-{cls}-{c2}-{y2}-{cat[:3]}',
                        'source_leaf': 'panel_disagreement_bandA' if cat == 'feature_selected' else 'panel_disagreement_pairing',
                        'cik': c2, 'fiscal_year': y2, 'class_focus': cls,
                        'sample_category': cat, 'neighbour_check': '', 'era': e,
                        'status': 'unseen-unverified', 'stage_prediction': '', 'stage_p': '',
                        'manual_verdict': '', 'manual_reader': '', 'manual_date': '', 'disposition': ''})
with open('pricing/nonuse-exited-draw.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('ledger rows', len(out), collections.Counter(r['sample_category'] for r in out))
print('cells covered', len(cells))
