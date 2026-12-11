"""Lane 11 — phrase-decomposition family 1: entry-verb construction.
v2: occurrence-window architecture (one tokenization per head; every
variant evaluated on the +-12-token window of each verb occurrence).

Owner method: seeds are gold-attested high-precision sentences from
ACTIVE register specimens. Decomposition: (a) anchor exact text,
(b) pairwise NEAR legs, (c) instrument slot alternation per class,
(d) NOT fences. Priced on register-evidence basis (chain heads).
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

def era(y):
    y = int(y)
    return 'pre2001' if y < 2001 else '2001-08' if y <= 2008 else '2009-12' if y <= 2012 else '2013-18' if y <= 2018 else '2019+'

VERBS = [('entered', 'into'), ('enter', 'into'), ('entering', 'into'), ('enters', 'into')]
SLOTS = {
    'ir': ['interest rate swap', 'interest rate swaps', 'swap agreement', 'swap agreements', 'swap contract', 'swap', 'swaps', 'cap', 'caps', 'collar', 'collars', 'floor', 'floors', 'swaption', 'swaptions'],
    'fx': ['forward contract', 'forward contracts', 'foreign exchange contract', 'foreign exchange contracts', 'foreign currency contract', 'currency swap', 'currency swaps', 'forward exchange', 'forward', 'forwards'],
    'cp': ['futures contract', 'futures contracts', 'forward contract', 'forward contracts', 'futures', 'commodity swap', 'commodity swaps'],
    'cr': ['credit default swap', 'credit default swaps', 'credit derivative', 'credit derivatives'],
    'eq': ['warrant', 'warrants', 'option contract', 'option contracts', 'equity swap', 'total return swap'],
}
GENERIC = ['derivative contract', 'derivative contracts', 'derivative instrument', 'derivative instruments', 'derivative agreement', 'derivative agreements', 'derivatives', 'derivative', 'hedging contract', 'hedging contracts', 'hedging instrument', 'hedging instruments', 'agreement', 'agreements', 'contract', 'contracts', 'transaction', 'transactions']
SLOT_TOKS = {c: [s.split() for s in ss] for c, ss in SLOTS.items()}
GEN_TOKS = [s.split() for s in GENERIC]

def slot_hit(win, toks_list, max_gap_after_verb=6):
    """win: tokens starting at verb token0; slot must start within max_gap tokens after the 2-token verb."""
    for toks in toks_list:
        L = len(toks)
        for start in range(2, 2 + max_gap_after_verb + 1):
            if win[start:start + L] == toks: return True
    return False

FENCE_RES = {
    'fence[entered into force]': re.compile(r'\b(?:entered|enters|entering) into force\b'),
    'fence[merger/acquisition]': re.compile(r'\b(?:entered into|enter into|entering into|enters into)\b[^.;]{0,60}(merger agreement|acquisition agreement|purchase agreement|definitive agreement)'),
    'fence[credit facility]': re.compile(r'\b(?:entered into|enter into|entering into|enters into)\b[^.;]{0,60}(credit agreement|loan agreement|credit facility|revolving credit)'),
    'fence[lease/employment/other]': re.compile(r'\b(?:entered into|enter into|entering into|enters into)\b[^.;]{0,60}(lease|employment agreement|license agreement|underwriting agreement|indenture)'),
    'fence[agreement bare]': re.compile(r'\b(?:entered into|enter into|entering into|enters into)\b[^.;]{0,80}agreements?\b'),
}

VARIANTS = ['anchor_exact[entered into]', 'anchor_exact[enter into]', 'anchor_exact[entering into]',
            'anchor_exact[enters into]', 'anchor_exact[any]'] + \
           [f'slot_near6[{c}]' for c in SLOTS] + ['slot_near6[generic]', 'slot_near6[any-class]',
            'pair[verb NEAR4 interest]', 'pair[into NEAR4 interest]', 'pair[verb NEAR4 swap]',
            'exact[entered into an interest rate]', 'exact[verb + a/an + slot-word]',
            'anchor_minus_fences'] + list(FENCE_RES)

hits = {v: [] for v in VARIANTS}
for r in heads:
    text = ev(r)
    if not text: continue
    low = text.lower()
    words = re.findall(r"[a-z][a-z\-]*", low)
    occ = []  # (start_idx, form)
    for i in range(len(words) - 1):
        for vi, (v1, v2) in enumerate(VERBS):
            if words[i] == v1 and words[i + 1] == v2:
                occ.append((i, ' '.join((v1, v2))))
    if occ:
        hits['anchor_exact[any]'].append(r)
        forms = {f for _, f in occ}
        for f in forms: hits[f'anchor_exact[{f}]'].append(r)
        fired = set()
        for i, f in occ:
            win = words[i:i + 14]
            for c, toks in SLOT_TOKS.items():
                if slot_hit(win, toks): fired.add(f'slot_near6[{c}]')
            if slot_hit(win, GEN_TOKS): fired.add('slot_near6[generic]')
            win4 = words[i:i + 7]
            if 'interest' in win4: fired.add('pair[verb NEAR4 interest]')
            if 'interest' in words[i + 1:i + 6]: fired.add('pair[into NEAR4 interest]')
            if 'swap' in win4 or 'swaps' in win4: fired.add('pair[verb NEAR4 swap]')
        if fired & {f'slot_near6[{c}]' for c in SLOTS}: fired.add('slot_near6[any-class]')
        for v in fired: hits[v].append(r)
        if 'entered into an interest rate' in low or 'entered into interest rate' in low:
            hits['exact[entered into an interest rate]'].append(r)
        if re.search(r'\b(?:entered into|enter into|entering into|enters into) an? (interest rate |foreign exchange |foreign currency |currency |credit default |commodity )?(swap|forward|futures|option|cap|collar|floor|warrant)', low):
            hits['exact[verb + a/an + slot-word]'].append(r)
    for name, rx in FENCE_RES.items():
        if rx.search(low): hits[name].append(r)
    if occ and not (FENCE_RES['fence[entered into force]'].search(low) or FENCE_RES['fence[merger/acquisition]'].search(low)):
        hits['anchor_minus_fences'].append(r)

out = {'heads': len(heads), 'variants': {}}
for name in VARIANTS:
    d = {}
    for state in ['INACTIVE', 'ACTIVE_YE', 'EXITED_YE', 'UNRESOLVED']:
        sel = [r for r in hits[name] if r['state'] == state]
        d[state] = {'rows': len(sel),
                    'by_class': dict(collections.Counter(r['risk_class'] for r in sel)),
                    'by_era': dict(collections.Counter(era(r['fiscal_year']) for r in sel)),
                    'specimens': [f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}" for r in sel[:20]]}
    out['variants'][name] = d
json.dump(out, open('pricing/family-entryverb-data.json', 'w'), indent=1)
for name in VARIANTS:
    v = out['variants'][name]
    print(f"{name}: INACT {v['INACTIVE']['rows']} {v['INACTIVE']['by_class']} | ACT {v['ACTIVE_YE']['rows']} {v['ACTIVE_YE']['by_class']} | EXIT {v['EXITED_YE']['rows']} | UNRES {v['UNRESOLVED']['rows']}")
