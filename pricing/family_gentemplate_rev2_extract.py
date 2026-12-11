"""Lane 11 — gentemplate rev2: attestation extraction for axes B/C and alias forms.
Counts candidate phrases in ACTIVE_YE evidence (attested marking) and
all-head evidence (context), one alternation pass.
"""
import csv, json, re, collections

rows = list(csv.DictReader(open('register/knowns.csv')))
last = {}
for i, r in enumerate(rows):
    last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = [r for i, r in enumerate(rows)
         if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i]

def ev(r):
    try: f = json.loads(r['features'] or '{}')
    except Exception: return ''
    c = f.get(r['risk_class'], {})
    return c.get('evidence', '') if isinstance(c, dict) else ''

CAND = [
    # axis B (P&L mechanics)
    'unrealized gain on derivative', 'unrealized loss on derivative', 'mark-to-market fair value',
    'gain on derivative instruments', 'loss on derivative instruments', 'gain on derivatives', 'loss on derivatives',
    'change in fair value of derivative', 'changes in fair value of derivatives',
    'derivatives not designated as hedging instruments', 'not designated in a qualifying hedging relationship',
    'ineffective portion', 'hedge ineffectiveness', 'recognized in earnings', 'recorded in earnings',
    'net settlement', 'cash settlements', 'settled in cash',
    # axis C (AOCI mechanics)
    'reclassified from accumulated other comprehensive', 'reclassified from aoci',
    'accumulated other comprehensive income', 'accumulated other comprehensive loss',
    'amounts reclassified', 'reclassification adjustments', 'other comprehensive income',
    # alias introductions
    'collectively referred to as', 'hereinafter referred to as', 'referred to as the',
    '(the "swaps")', '(the "contracts")', '(the "agreements")', '(the "forwards")', '(the "futures")',
    '(collectively, the', 'collectively, the "swaps"', 'the "swaps"', 'the "derivatives"',
]
ALT = re.compile('|'.join(re.escape(c) for c in CAND))
act = collections.Counter(); allc = collections.Counter(); seeds = collections.defaultdict(list)
for r in heads:
    t = ev(r).lower()
    if not t: continue
    found = {m.group(0) for m in ALT.finditer(t)}
    for f in found:
        allc[f] += 1
        if r['state'] == 'ACTIVE_YE':
            act[f] += 1
            if len(seeds[f]) < 2: seeds[f].append(f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}")
for c in CAND:
    print(f"{act[c]:5d} act / {allc[c]:5d} all  {c}  {seeds[c]}")
json.dump({'active': dict(act), 'all': dict(allc), 'seeds': dict(seeds)},
          open('pricing/family-gentemplate-rev2-extract.json', 'w'), indent=1)
