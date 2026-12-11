"""Lane 11 pass-4a: counts-frame basis. Per class, how the register's
counted features (20 candidate n-grams + per-class battery hits) split
INACTIVE vs ACTIVE_YE heads among counted filings. Class scope only."""
import csv, json, collections, statistics
krows = list(csv.DictReader(open('register/knowns.csv')))
last = {}
for i, r in enumerate(krows): last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = {(r['cik'], r['fiscal_year'], r['risk_class']): r['state']
         for i, r in enumerate(krows) if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i}
crows = list(csv.DictReader(open('register/counts.csv')))
out = {}
for cls in ['ir', 'fx', 'cp', 'cr', 'eq']:
    groups = collections.defaultdict(list)
    for c in crows:
        st = heads.get((c['cik'], c['fiscal_year'], cls))
        if st in ('INACTIVE', 'ACTIVE_YE', 'EXITED_YE'):
            groups[st].append(c)
    if not groups.get('INACTIVE') or not groups.get('ACTIVE_YE'): continue
    feats = {}
    vocab = set()
    for c in crows: vocab.update(json.loads(c['ngram_counts_json']).keys())
    for ng in sorted(vocab):
        d = {}
        for st, gs in groups.items():
            vals = [json.loads(c['ngram_counts_json']).get(ng, 0) for c in gs]
            d[st] = {'filings': len(gs), 'present': sum(1 for v in vals if v > 0),
                     'mean': round(statistics.mean(vals), 2)}
        feats[ng] = d
    hits = {}
    for st, gs in groups.items():
        vals = [int(c[f'{cls}_hits']) for c in gs]
        hits[st] = {'filings': len(gs), 'median_class_hits': statistics.median(vals),
                    'mean_class_hits': round(statistics.mean(vals), 1)}
    out[cls] = {'groups': {st: len(gs) for st, gs in groups.items()}, 'class_hits': hits, 'ngrams': feats}
json.dump(out, open('pricing/nonuse-mlbasis-data.json', 'w'), indent=1)
for cls, d in out.items():
    print(cls, d['groups'], {st: v['median_class_hits'] for st, v in d['class_hits'].items()})
