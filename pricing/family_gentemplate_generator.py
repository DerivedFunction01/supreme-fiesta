"""Lane 11 — generative statement template family: generator + dimension pricing.

Template: [subject] [adverb?] [verb] [risk prefix] [derivative core] [suffix].
Slot inventories are gold-attested only (family_gentemplate_extract.py;
ACTIVE_YE chain-head evidence). Generation: verb forms x class
instrument phrases (prefix+core+suffix phrases attested per class).
A generated combination attested verbatim (or in its article form) in
ACTIVE evidence is marked attested with seed keys; all others are
GENERATED-UNATTESTED — the test population, named as such.
Realizations: contiguous -> exact quoted phrase leaf; interrupted ->
bare-token NEAR chain leaf (hop form, terminal anchor = core token).
Prices: register-evidence basis over chain heads, per leaf and per
slot dimension. Subjects are a context dimension only (the register's
self-reference list) and are never crossed into leaves.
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

VERBS = ['entered into', 'enters into', 'use', 'uses', 'hold', 'holds', 'purchase', 'maintain']
ENTRY_VERBS = {'entered into', 'enters into'}
PHRASES = {  # attested instrument phrases per class (extract counts on the register face)
    'ir': ['interest rate swaps', 'interest rate swap agreements', 'interest rate caps', 'interest rate contracts', 'interest rate futures', 'interest rate swap contracts'],
    'fx': ['currency forward contracts', 'foreign currency forward contracts', 'currency swaps', 'foreign exchange contracts', 'currency options', 'foreign currency swaps'],
    'cp': ['commodity contracts', 'commodity futures', 'commodity futures contracts', 'commodity swaps', 'commodity derivative contracts', 'commodity forwards'],
    'cr': ['credit derivatives', 'credit derivative contracts', 'credit default swaps', 'credit default swap agreements'],
    'eq': ['equity swaps', 'equity contracts', 'equity options', 'equity warrants', 'equity derivatives', 'total return swaps'],
}
ADVERBS = ['currently', 'presently']
GENERIC_CORES = ['derivative contracts', 'derivative instruments', 'derivatives']

def leaf_text(verb, phrase):
    if verb in ENTRY_VERBS:
        art = 'an' if phrase[0] in 'aeiou' else 'a'
        return f"{verb} {art} {phrase}" if not phrase.endswith('s') else f"{verb} {phrase}"
    return f"{verb} {phrase}"

# index evidence once: lowercase text per head
TEXT = {id(r): ev(r).lower() for r in heads}
KEY = {id(r): f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}" for r in heads}
STATE = {id(r): r['state'] for r in heads}
CLASS = {id(r): r['risk_class'] for r in heads}

leaf_defs = []
for cls, phrases in PHRASES.items():
    for verb in VERBS:
        for phrase in phrases:
            leaf_defs.append((cls, verb, phrase, leaf_text(verb, phrase)))
ALT = re.compile('|'.join(re.escape(t) for _, _, _, t in leaf_defs))
TEXT2LEAF = {t: i for i, (_, _, _, t) in enumerate(leaf_defs)}
leaf_counts = [collections.Counter() for _ in leaf_defs]
leaf_seeds = [[] for _ in leaf_defs]
for r in heads:
    t = TEXT[id(r)]
    if not t: continue
    found = {m.group(0) for m in ALT.finditer(t)}
    for f in found:
        i = TEXT2LEAF[f]
        leaf_counts[i][STATE[id(r)]] += 1
        if STATE[id(r)] == 'ACTIVE_YE' and len(leaf_seeds[i]) < 3: leaf_seeds[i].append(KEY[id(r)])
leaves = []
for i, (cls, verb, phrase, text) in enumerate(leaf_defs):
    leaves.append({'leaf_id': f"gt_{cls}_{verb.replace(' ', '_')}_{phrase.replace(' ', '_')}",
                   'class': cls, 'verb': verb, 'phrase': phrase, 'form': 'exact',
                   'query': f'"{text}"', 'attested': bool(leaf_seeds[i]), 'seed_keys': leaf_seeds[i],
                   'evidence_price': dict(leaf_counts[i])})
# adverb-lock NEAR leaves: adverb NEAR(3) verb NEAR(4) generic core terminal token
for adv in ADVERBS:
    for verb in ['hold', 'holds', 'use', 'uses', 'maintain']:
        leaves.append({'leaf_id': f"gt_lock_{adv}_{verb.replace(' ', '_')}",
                       'class': 'shared', 'verb': verb, 'phrase': 'derivative (generic)',
                       'form': 'near', 'query': f"{adv} NEAR(3) {verb} NEAR(4) derivative",
                       'attested': False, 'seed_keys': [], 'evidence_price': {}})

def dim_price(pred):
    c = collections.Counter()
    for r in heads:
        if pred(TEXT[id(r)]): c[STATE[id(r)]] += 1
    tot = c['ACTIVE_YE'] + c['INACTIVE'] + c['EXITED_YE']
    return {'counts': dict(c), 'active_share_decided': round(c['ACTIVE_YE'] / tot, 3) if tot else None}

CORE_TOK = 'swap|swaps|forward|forwards|futures|option|options|cap|caps|collar|collars|floor|floors|warrant|warrants|derivative|derivatives'
dims = {'verb': {}, 'adverb_lock': {}, 'phrase_class': {}}
for v in VERBS + ['held', 'utilize', 'utilizes', 'carries', 'employ', 'employs', 'sell', 'sells', 'engage in']:
    dims['verb'][v] = dim_price(lambda t, v=v: re.search(r'\b' + re.escape(v) + r'\b[^.;]{0,40}\b(' + CORE_TOK + r')\b', t) is not None)
for adv in ADVERBS + ['periodically', 'from time to time']:
    dims['adverb_lock'][adv] = dim_price(lambda t, a=adv: re.search(re.escape(a) + r'[^.;]{0,30}\b(hold|holds|use|uses|maintain|have|has)\b[^.;]{0,30}\b(' + CORE_TOK + r')\b', t) is not None)
for cls, phrases in PHRASES.items():
    dims['phrase_class'][cls] = dim_price(lambda t, ps=phrases: any(p in t for p in ps))

out = {'template': '[subject] [adverb?] [verb] [risk prefix] [derivative core] [suffix]',
       'cap': len(leaves), 'leaves': leaves, 'dimensions': dims}
json.dump(out, open('pricing/family-gentemplate-register.json', 'w'), indent=1)
att = sum(1 for l in leaves if l['attested'])
print(f"leaves {len(leaves)} attested {att} generated-unattested {len(leaves) - att}")
for d, dd in dims.items():
    print(f"== {d} ==")
    for k, v in dd.items(): print(k, v)
for l in leaves:
    p = l['evidence_price']
    if p.get('ACTIVE_YE', 0) or p.get('INACTIVE', 0):
        print(l['leaf_id'], 'att' if l['attested'] else 'GEN', p)
