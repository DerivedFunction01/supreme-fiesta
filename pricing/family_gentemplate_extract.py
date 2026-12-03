"""Lane 11 — generative template family: slot-inventory extraction v2.
Gold-attested material only (ACTIVE_YE chain-head evidence).
N-gram architecture: tokenize each head once, count token n-grams
(1..5) per head into presence counters, then read inventories off.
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

ACT = [r for r in heads if r['state'] == 'ACTIVE_YE']
print('ACTIVE heads:', len(ACT), flush=True)

VERBS = ['entered into', 'enters into', 'enter into', 'use', 'uses', 'used', 'utilize', 'utilizes', 'utilized',
         'employ', 'employs', 'employed', 'hold', 'holds', 'held', 'maintain', 'maintains', 'maintained',
         'purchase', 'purchases', 'purchased', 'buy', 'buys', 'bought', 'sell', 'sells', 'sold',
         'engage in', 'engages in', 'participate in', 'carries', 'carry']
ADVERBS = ['currently', 'presently', 'now', 'periodically', 'regularly', 'occasionally', 'from time to time', 'generally', 'primarily', 'actively']
SUBJECTS = ['we', 'the company', 'the corporation', 'the registrant', 'the bank', 'the partnership', 'the fund', 'the trust', 'management']
WANT = set(VERBS + ADVERBS + SUBJECTS)
PREFIX = {'ir': ['interest rate'], 'fx': ['foreign currency', 'foreign exchange', 'currency'],
          'cp': ['commodity'], 'cr': ['credit'], 'eq': ['equity']}
CORE = ['swap', 'swaps', 'forward', 'forwards', 'futures', 'option', 'options', 'cap', 'caps', 'collar', 'collars',
        'floor', 'floors', 'contract', 'contracts', 'derivative', 'derivatives', 'warrant', 'warrants']
SUF = [' agreement', ' agreements', ' contract', ' contracts', ' position', ' positions', ' transaction', ' transactions', '']
PHRASES = {}
for cls, prefs in PREFIX.items():
    for p in prefs:
        for c in CORE:
            for s in SUF:
                PHRASES[f"{p} {c}{s}"] = cls
WANT |= set(PHRASES)

cnt = collections.Counter()
seeds = collections.defaultdict(list)
for r in ACT:
    e = ev(r).lower()
    if not e: continue
    words = re.findall(r"[a-z][a-z\-]*", e)
    grams = set()
    for n in (1, 2, 3, 4, 5):
        for i in range(len(words) - n + 1):
            g = ' '.join(words[i:i + n])
            if g in WANT: grams.add(g)
    for g in grams:
        cnt[g] += 1
        if g in VERBS and len(seeds[g]) < 3:
            seeds[g].append(f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}")

print('VERBS:', [(v, cnt[v]) for v in VERBS if cnt[v]], flush=True)
print('ADVERBS:', [(a, cnt[a]) for a in ADVERBS if cnt[a]], flush=True)
print('SUBJECTS:', [(s, cnt[s]) for s in SUBJECTS if cnt[s]], flush=True)
print('SEEDS:', dict(seeds), flush=True)
ph = sorted(((n, PHRASES[g], g) for g, n in cnt.items() if g in PHRASES), reverse=True)
for n, cls, g in ph[:70]: print(cls, n, g, flush=True)
json.dump({'verb_counts': {v: cnt[v] for v in VERBS}, 'adverb_counts': {a: cnt[a] for a in ADVERBS},
           'subject_counts': {s: cnt[s] for s in SUBJECTS}, 'seeds': dict(seeds),
           'phrase_counts': {g: [PHRASES[g], cnt[g]] for g in PHRASES if cnt[g]}},
          open('pricing/family-gentemplate-inventory.json', 'w'), indent=1)
