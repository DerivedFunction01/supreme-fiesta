"""Lane 11 — v2.7 delta leaf pricing, register-evidence basis.

Fires the delta's definitional, boilerplate and K-hop NEAR leaf
forms (production/query_register.json in the v2.7 delta bundle)
over chain-head register evidence strings. Evidence-string pricing
over the register is this lane's local form; no bodies, no EFTS.
NEAR(w) approximated at word distance over the evidence text.
Output: per-leaf counts by state x class x era + specimen keys.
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
    return (c.get('evidence', '') + ' ' + c.get('note', '')) if isinstance(c, dict) else ''

def era(y):
    y = int(y)
    return 'pre2001' if y < 2001 else '2001-08' if y <= 2008 else '2009-12' if y <= 2012 else '2013-18' if y <= 2018 else '2019+'

qr = json.load(open('scratch/v27delta/production/query_register.json'))
LEAVES = {l['leaf_id']: l['query'] for l in qr}

def parse_query(q):
    """Return matcher fn(text)->bool for phrase-OR, AND, and NEAR-chain queries."""
    q = q.strip()
    if ' AND ' in q and 'NEAR' not in q:
        parts = [p.strip().strip('"') for p in q.split(' AND ')]
        return lambda t: all(p.lower() in t.lower() for p in parts)
    if 'NEAR' in q:
        # token chain: tok NEAR(w) tok NEAR(w) tok (tokens may be multiword? delta uses single tokens)
        toks = re.findall(r'([A-Za-z][A-Za-z\-]*) NEAR\((\d+)\)', q)
        last_tok = re.findall(r'NEAR\(\d+\)\s*([A-Za-z][A-Za-z\-]*)', q)
        seq = [t for t, w in toks] + last_tok
        widths = [int(w) for t, w in toks]
        def near_match(t):
            words = re.findall(r"[a-z][a-z\-]*", t.lower())
            pos = [[i for i, x in enumerate(words) if x == tok.lower()] for tok in seq]
            if any(not p for p in pos): return False
            cur = pos[0]
            for k, w in enumerate(widths):
                nxt = []
                for i in cur:
                    for j in pos[k + 1]:
                        if 0 < j - i <= w + 1: nxt.append(j)
                if not nxt: return False
                cur = nxt
            return True
        return near_match
    parts = [p.strip().strip('"') for p in q.split(' OR ')]
    return lambda t: any(p.lower() in t.lower() for p in parts)

FAMILIES = {
    'def': ['sh_def_notional_is_v27', 'sh_def_deriv_glossary_v27', 'sh_def_scope_v27',
            'sh_def_non_deriv_v27', 'cr_def_cds_is_v27', 'fx_def_curr_is_v27',
            'ir_def_swap_agree_v27', 'eq_def_warr_is_v27'],
    'boil': ['sh_boil_legal_deriv_v27', 'sh_boil_trans133_v27', 'sh_boil_cap_ftt_v27'],
    'khop': [k for k in LEAVES if k.startswith('sh_dr_') and k.endswith('_v27')],
}
out = {'heads': len(heads), 'families': {}}
for fam, leaf_ids in FAMILIES.items():
    out['families'][fam] = {}
    for lid in leaf_ids:
        m = parse_query(LEAVES[lid])
        d = {}
        for state in ['INACTIVE', 'ACTIVE_YE', 'EXITED_YE', 'UNRESOLVED']:
            sel = [r for r in heads if r['state'] == state and m(ev(r))]
            d[state] = {'rows': len(sel),
                        'by_class': dict(collections.Counter(r['risk_class'] for r in sel)),
                        'by_era': dict(collections.Counter(era(r['fiscal_year']) for r in sel)),
                        'specimens': [f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}" for r in sel[:25]]}
        out['families'][fam][lid] = {'query': LEAVES[lid], 'by_state': d}
json.dump(out, open('pricing/v27delta-probe-data.json', 'w'), indent=1)
for fam, leaves in out['families'].items():
    print(f"== {fam} ==")
    for lid, v in leaves.items():
        s = v['by_state']
        print(f"{lid}: INACT {s['INACTIVE']['rows']} {s['INACTIVE']['by_class']} | ACT {s['ACTIVE_YE']['rows']} {s['ACTIVE_YE']['by_class']} | EXIT {s['EXITED_YE']['rows']} | UNRES {s['UNRESOLVED']['rows']}")
