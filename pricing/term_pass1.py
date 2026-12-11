"""Lane 10 pass-1: termination set (term.*) priced on register evidence strings.

Basis: corrected chain heads (last row in file order per cik/year/class) of
register/knowns.csv, same basis as lane 11 pass 3 (pricing/nonuse_pass3.py).
Populations: EXITED_YE heads (positive), NU-2 INACTIVE heads (negative, the
boundary population of record), ACTIVE_YE heads (second false side: a closure
verb inside a live book must not read EXITED).
Evidence-string pricing over the register is the local form (lane 11's
operative rule); body-level pricing is venue work and is owed, named in the
pass report. Output pricing/term-pass1-data.json.
"""
import csv, json, re

rows = list(csv.DictReader(open('register/knowns.csv')))
last = {}
for i, r in enumerate(rows):
    last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = [r for i, r in enumerate(rows) if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i]

def ev(r):
    try:
        f = json.loads(r['features'])
    except Exception:
        return ''
    c = f.get(r['risk_class'], {})
    return (c.get('evidence', '') + ' ' + c.get('note', '')) if isinstance(c, dict) else ''

def key(r):
    return f"{r['cik']}/{r['fiscal_year']}/{r['risk_class']}"

NU2 = r'no .{0,60}outstanding|none outstanding|were no derivative financial instruments outstanding'
S1 = r'in-year (use|transaction)|transactions? (were )?(entered|recognised|recognized|realized)|gains? and losses? on .{0,40}(were )?(recognised|recognized)|realized .{0,30}(loss|gain) on|entered into .{0,60}(during|in) (fiscal )?(19|20)\d\d|used .{0,40}through|outstanding at times during|were outstanding at times|held during|in place through'
S2 = r'\b(settled|terminated|matured|expired|cancelled|canceled|discontinued|unwound|exercised)\b'
S3 = r'at (december|september|june|march|february|january) \d+,? (19|20)\d\d .{0,80}(versus|vs\.?|against|compared).{0,60}(\$|amount|asset)|\$--|\$—|zero at .{0,40}(versus|against|a year earlier)|none .{0,30}at (december|september|june) \d+.{0,40}(19|20)\d\d (and|vs)'

FEATS = {
    'S1 in-year transaction (lane11, verbatim)': S1,
    'S2 closure core (lane11, verbatim)': S2,
    'S3 comparative disappearance (lane11, verbatim)': S3,
    # term.* v1 forms (this lane)
    'term.closure_expanded (S2 + completed/finalized/lapsed/ceased/redeemed/liquidated/extinguished/novated)':
        r'\b(settled|terminated|matured|expired|cancelled|canceled|discontinued|unwound|exercised|completed|finalized|finalised|lapsed|ceased|redeemed|liquidated|extinguished|novated)\b',
    'term.completion (completed/finalized/finalised only)':
        r'\b(completed|finalized|finalised)\b',
    'term.causation (closure stated as debt-payoff causation)':
        r'(paid (down|off)|repaid|repayment|payoff|paid in full).{0,80}(cancel|terminat|swap)|(cancel|terminat).{0,80}(paid (down|off)|repaid|term loan)',
    'term.dedesignation language (dedesignated/de-designated/discontinued hedge accounting)':
        r'dedesignat|de-designat|discontinu\w* .{0,40}hedge accounting|hedge accounting .{0,40}discontinu',
    'term.aoci_residue language (reclassif/amortis + closed/discontinued/settled)':
        r'(reclassif|amortis|amortiz).{0,120}(discontinu|settled|terminated|closed)|(discontinu|settled|terminated).{0,120}(reclassif|amortis|amortiz|aoci|other comprehensive)',
    'term.none_at_anchor (none/no ... outstanding at year-end, in evidence)': NU2,
}

exited = [r for r in heads if r['state'] == 'EXITED_YE']
nu2 = [r for r in heads if r['state'] == 'INACTIVE' and re.search(NU2, ev(r), re.I)]
active = [r for r in heads if r['state'] == 'ACTIVE_YE']
inactive_all = [r for r in heads if r['state'] == 'INACTIVE']

out = {
    'basis_heads': len(heads),
    'exited_heads': len(exited), 'exited_keys': [key(r) for r in exited],
    'nu2_inactive_heads': len(nu2),
    'active_heads': len(active), 'inactive_heads': len(inactive_all),
    'dedesignated_heads': [
        {'key': key(r), 'state': r['state']} for r in heads if r['dedesignated'] == 'true'
    ],
    'features': {},
}

def price(pat, pop):
    return [key(r) for r in pop if re.search(pat, ev(r), re.I)]

for name, pat in FEATS.items():
    out['features'][name] = {
        'exited': len(price(pat, exited)), 'exited_keys': price(pat, exited),
        'nu2_inactive': len(price(pat, nu2)), 'nu2_inactive_keys': price(pat, nu2),
        'active': len(price(pat, active)),
        'inactive_all': len(price(pat, inactive_all)),
    }

COMBOS = {
    'S1 & S2 (boundary of record, re-priced)': [S1, S2],
    'S1 & term.closure_expanded': [S1, FEATS['term.closure_expanded (S2 + completed/finalized/lapsed/ceased/redeemed/liquidated/extinguished/novated)']],
    'S1 & (closure_expanded | causation)': [S1, FEATS['term.closure_expanded (S2 + completed/finalized/lapsed/ceased/redeemed/liquidated/extinguished/novated)'] + '|' + FEATS['term.causation (closure stated as debt-payoff causation)']],
    '(S1 & closure_expanded) | S3': None,  # handled below
}
out['combos'] = {}
for name, pats in COMBOS.items():
    if pats is None:
        continue
    e = [r for r in exited if all(re.search(p, ev(r), re.I) for p in pats)]
    n = [r for r in nu2 if all(re.search(p, ev(r), re.I) for p in pats)]
    a = [r for r in active if all(re.search(p, ev(r), re.I) for p in pats)]
    out['combos'][name] = {'exited': len(e), 'exited_keys': [key(r) for r in e],
                           'nu2_inactive': len(n), 'nu2_inactive_keys': [key(r) for r in n],
                           'active': len(a)}
# (S1 & closure_expanded) | S3
ce = FEATS['term.closure_expanded (S2 + completed/finalized/lapsed/ceased/redeemed/liquidated/extinguished/novated)']
def combo_or_s3(pop):
    return [key(r) for r in pop if (re.search(S1, ev(r), re.I) and re.search(ce, ev(r), re.I)) or re.search(S3, ev(r), re.I)]
out['combos']['(S1 & closure_expanded) | S3'] = {
    'exited': len(combo_or_s3(exited)), 'exited_keys': combo_or_s3(exited),
    'nu2_inactive': len(combo_or_s3(nu2)), 'nu2_inactive_keys': combo_or_s3(nu2),
    'active': len(combo_or_s3(active)),
}
# --- Lane 10 v1 combination and the rejected legs (priced, not asserted) ---
COMP = r'\b(completed|finalized|finalised)\b'
CAUS = FEATS['term.causation (closure stated as debt-payoff causation)']
LAPSE_INYEAR = r'outstanding at times during|were outstanding at times|held during|in place through|outstanding during'
NONE_BROAD = r'(did not have any|had no|have no|no|none|not).{0,60}outstanding|none .{0,30}held|nothing outstanding|no unsettled'

def combo_v1(r):
    e = ev(r)
    return bool((re.search(S1, e, re.I) and re.search(ce_pat, e, re.I))
                or re.search(S3, e, re.I) or re.search(COMP, e, re.I)
                or re.search(CAUS, e, re.I))

ce_pat = FEATS['term.closure_expanded (S2 + completed/finalized/lapsed/ceased/redeemed/liquidated/extinguished/novated)']

def lapse_narrow(r):
    e = ev(r)
    return bool(re.search(LAPSE_INYEAR, e, re.I) and re.search(NONE_BROAD, e, re.I)
                and not re.search(ce_pat, e, re.I))

def dated_closure(r):
    e = ev(r); fy = r['fiscal_year']
    return bool(re.search(ce_pat, e, re.I)) and bool(re.search(
        r'\b(january|february|march|april|may|june|july|august|september|october|november|december|q[1-4]|first|second|third|fourth quarter).{0,30}'
        + fy + r'\b|' + fy + r'\b.{0,30}(terminat|settled|expired|matured)', e, re.I))

def acct(name, fn):
    return {'exited': len([r for r in exited if fn(r)]),
            'exited_keys': [key(r) for r in exited if fn(r)],
            'nu2_inactive': len([r for r in nu2 if fn(r)]),
            'nu2_inactive_keys': [key(r) for r in nu2 if fn(r)],
            'active': len([r for r in active if fn(r)]),
            'active_keys': [key(r) for r in active if fn(r)],
            'inactive_all': len([r for r in inactive_all if fn(r)])}

out['combos']['term v1 combination: (S1 & closure_expanded) | S3 | completion | causation'] = acct('v1', combo_v1)
out['combos']['term v1 & none-at-anchor (NU2 pattern)'] = acct(
    'v1+nu2', lambda r: combo_v1(r) and bool(re.search(NU2, ev(r), re.I)))
out['rejected_legs'] = {
    'term.lapse (in-year presence + none-at-anchor, no closure verb) — read-level only':
        acct('lapse', lapse_narrow),
    'term.dated_closure (closure verb + fiscal-year date mention) — rejected':
        acct('dated', dated_closure),
}
out['residue_exited_missed_by_v1_combo'] = [k for k in out['exited_keys']
                                            if k not in set(out['combos']['term v1 combination: (S1 & closure_expanded) | S3 | completion | causation']['exited_keys'])]

json.dump(out, open('pricing/term-pass1-data.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
