#!/usr/bin/env python3
"""Single-pass scan of the collected-t201312 postings face computing:
(a) the hedge-family census (units + docs per form), and
(b) the FRA preceding-word table (forward rate / forward exchange rate forms).
Results are written incrementally to face-scan-results.json."""
import duckdb, re, json
from collections import Counter, defaultdict

OUT = '/home/hatch/workspace/ir99-research/face-scan-results.json'
con = duckdb.connect()
con.execute("SET memory_limit='2500MB'"); con.execute("SET threads=1")
con.execute("SET preserve_insertion_order=false")
cur = con.execute("select doc_id, unit_text from read_parquet("
                  "'/home/hatch/workspace/scratch-phase3-duckdb/collected-t201312/postings.parquet')")

HEDGE_FORMS = ['hedging instrument', 'hedging instruments', 'hedging derivative',
 'hedging activities', 'hedging relationship', 'hedging strategy',
 'designated as a hedging instrument', 'designated as hedging instruments',
 'designated as a hedge', 'designated hedge', 'hedge designation',
 'hedge accounting', 'hedged item', 'hedged transaction', 'hedged risk',
 'dedesignated', 'de-designated', 'dedesignation', 'de-designation',
 'instruments are designated', 'contracts are designated',
 'designated as hedges', 'hedge of the net investment', 'net investment hedge',
 'cash flow hedge', 'fair value hedge', 'ineffective portion',
 'hedging', 'hedged', 'designated']
h_units = Counter(); h_docs = defaultdict(set)
fra_pat = re.compile(r'([a-z][a-z\-]+(?: [a-z][a-z\-]+){0,2}) forward '
                     r'(rate|exchange rate) (agreement|contract|option)s?\b')
fra_prev = Counter(); fra_span = Counter(); fra_forms = Counter()
fra_total = 0; fra_units = 0; scanned = 0

while True:
    batch = cur.fetchmany(200)
    if not batch:
        break
    for doc_id, txt in batch:
        scanned += 1
        if not txt:
            continue
        low = txt.lower()
        if 'hedg' in low or 'designat' in low:
            for f in HEDGE_FORMS:
                if f in low:
                    h_units[f] += low.count(f)
                    h_docs[f].add(doc_id)
        if 'forward' in low:
            flat = ' ' + re.sub(r'\s+', ' ', low) + ' '
            hits = list(fra_pat.finditer(flat))
            if hits:
                fra_units += 1
            for m in hits:
                fra_total += 1
                fra_forms[m.group(2) + ' ' + m.group(3)] += 1
                w = m.group(1).split()
                fra_prev[w[-1]] += 1
                fra_span[' '.join(w[-2:])] += 1
    if scanned % 20000 == 0:
        print('scanned', scanned, 'fra occ', fra_total, flush=True)

res = {
 'scanned_units': scanned,
 'hedge': {f: {'units_occ': h_units[f], 'docs': len(h_docs[f])}
           for f in HEDGE_FORMS},
 'fra': {'units': fra_units, 'occurrences': fra_total,
         'by_form': fra_forms.most_common(),
         'preceding_word': fra_prev.most_common(25),
         'preceding_span2': fra_span.most_common(15)},
}
with open(OUT, 'w') as fh:
    json.dump(res, fh, indent=1)
print('DONE', OUT, flush=True)
