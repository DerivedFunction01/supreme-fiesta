"""Lane 11 — gentemplate revision 2 generator (A4 of the v2.8 augmentation plan).

Changes from revision 1, per R-01/R-02/R-03 of the deep-research register:
(1) every leaf carries the delta compiler's schema fields (era_scope,
    year_lock_scope, slice_id, role, pack_group) plus this programme's
    attested/generated provenance;
(2) the delta's compile-time validators are ported and run before any
    fire (validate_efts_syntax; Gate-7 checklist: modal-bare ban in
    active roles, banned bare phrases, anti-bleed class-token bound,
    census bound) — adapted from fiesta_delta_v28/production/
    build_leaves.py, cited, not copied wholesale;
(3) Wave-5 factored axes B (P&L mechanics) and C (AOCI mechanics)
    added as generation axes;
(4) alias leaves in acct-cik generator2's alias-binding form
    (introduction phrase AND alias phrase, document-level binding);
(5) the revision-1 bare-plural crossing defect is cured: entry verbs
    cross only with suffix-bearing phrases or singular+article shapes.
Prices: register-evidence basis over chain heads, exact forms only
(NEAR leaves carry no evidence price, as before).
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

TEXT = {id(r): ev(r).lower() for r in heads}
KEY = {id(r): f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}" for r in heads}
STATE = {id(r): r['state'] for r in heads}

# ---------- validators (ported from the delta compiler, R-01) ----------
BANNED_BARE_PHRASES = ("from time to time", "may enter", "may hold", "may use", "immaterial",
                       "fair value was zero", "for trading or speculative purposes",
                       "for speculative or trading purposes", "not for trading purposes",
                       "purchase obligations", "cost-plus", "escalator clause",
                       "accommodate the needs of customers")
CENSUS_BOUND_RE = re.compile(r"\b(swap|swaps|forward|forwards|future|futures|option|options|collar|collars|cap|caps|floor|floors|swaption|swaptions|derivative|derivatives|hedg\w*|notional|interest rate|foreign currency|foreign exchange|exchange rate|commodity|credit default|total return|warrant|warrants|aoci|other comprehensive|market risk|asc 815|sfas 133|fas 133|sfas 161|fas 161)\b", re.I)
GEN_CONTEXT_RE = re.compile(r"\b(derivative|derivatives|hedg\w*|notional|swap|swaps|forward|forwards|future|futures|option|options|collar|collars|swaption|swaptions|asc 815|sfas 133|fas 133|sfas 161|fas 161)\b", re.I)
MODAL_BARE_RE = re.compile(r"\b(from time to time|may enter|may hold|may use|might enter|could enter)\b", re.I)
CLASS_TOKEN_MAP = {
    'ir': re.compile(r"\b(interest|rate|sofr|libor|treasury|swaption|cap|floor|collar|swap)\b", re.I),
    'fx': re.compile(r"\b(currency|currencies|foreign exchange|fx|exchange|forward)\b", re.I),
    'cp': re.compile(r"\b(commodity|futures|forward|swap|crude|oil|natural gas|electricity)\b", re.I),
    'cr': re.compile(r"\b(credit|cds|default|credit-linked|protection)\b", re.I),
    'eq': re.compile(r"\b(equity|stock|share|warrant|total return|convertible|put option|call option|collar)\b", re.I),
}
ACTIVE_ROLES = {'positive', 'inst', 'anchor', 'lock'}

def validate(leaf):
    errs = []
    q = leaf['query'].strip(); ql = q.lower(); rc = leaf['class']
    if '(' in q and (' AND ' in q or ' NEAR(' in q) and re.search(r'\([^)]*\bOR\b[^)]*\)', q):
        errs.append('parenthesized OR with AND/NEAR')
    if 'NEAR(' in q and ('"' in q or ' AND ' in q or ' OR ' in q):
        errs.append('NEAR combined with quotes/AND/OR')
    if rc != 'shared' and ql in ('"swap"', '"swaps"', '"forward"', '"forwards"', '"derivative"', '"derivatives"'):
        errs.append('unanchored bare instrument leaf')
    if MODAL_BARE_RE.search(ql):
        if leaf['role'] in ACTIVE_ROLES: errs.append('Item1_modal_in_active_role')
        if not GEN_CONTEXT_RE.search(ql): errs.append('Item1_bare_modal_unanchored')
    stripped = ql.strip('" ')
    if stripped in BANNED_BARE_PHRASES: errs.append(f'Item6_banned_bare_phrase:{stripped}')
    elif not CENSUS_BOUND_RE.search(ql): errs.append('Item6_unbounded_leaf')
    if rc in CLASS_TOKEN_MAP and not CLASS_TOKEN_MAP[rc].search(ql):
        errs.append(f'AntiBleed_missing_{rc}_class_token')
    return errs

# ---------- generation ----------
def L(leaf_id, cls, query, role, pack, form, axis='usage'):
    return {'leaf_id': leaf_id, 'class': cls, 'era_scope': 'all', 'year_lock_scope': 'all',
            'slice_id': 'S2_BRANCH', 'role': role, 'pack_group': pack, 'query': query,
            'form': form, 'axis': axis, 'attested': False, 'seed_keys': [], 'evidence_price': {}}

leaves = []
PHRASES = {
    'ir': ['interest rate swaps', 'interest rate swap agreements', 'interest rate caps', 'interest rate contracts', 'interest rate futures', 'interest rate swap contracts'],
    'fx': ['currency forward contracts', 'foreign currency forward contracts', 'currency swaps', 'foreign exchange contracts', 'currency options', 'foreign currency swaps'],
    'cp': ['commodity contracts', 'commodity futures', 'commodity futures contracts', 'commodity swaps', 'commodity derivative contracts', 'commodity forwards'],
    'cr': ['credit derivatives', 'credit derivative contracts', 'credit default swaps', 'credit default swap agreements'],
    'eq': ['equity swaps', 'equity options', 'equity warrants', 'equity derivatives', 'total return swaps', 'equity swap agreements'],
}
# usage axis: non-entry verbs keep rev1 crossings
for cls, phrases in PHRASES.items():
    for verb in ['use', 'uses', 'hold', 'holds', 'purchase', 'maintain']:
        for ph in phrases:
            leaves.append(L(f"gt2_{cls}_{verb}_{ph.replace(' ', '_')}", cls, f'"{verb} {ph}"', 'positive', 'gt2_usage', 'exact'))
# usage axis: entry verbs CURED — suffix-bearing phrases bare, or singular+article shapes
ENTRY_SHAPES = {
    'ir': ['an interest rate swap', 'an interest rate swap agreement', 'interest rate swap agreements', 'interest rate swap contracts', 'an interest rate cap agreement'],
    'fx': ['a foreign currency forward contract', 'foreign currency forward contracts', 'a currency swap', 'currency swaps', 'a foreign exchange contract'],
    'cp': ['a commodity futures contract', 'commodity futures contracts', 'a commodity forward contract', 'commodity contracts'],
    'cr': ['a credit default swap', 'credit default swap agreements', 'credit derivatives'],
    'eq': ['a total return swap', 'an equity swap', 'equity swap agreements'],
}
for cls, shapes in ENTRY_SHAPES.items():
    for verb in ['entered into', 'enters into']:
        for sh in shapes:
            leaves.append(L(f"gt2_{cls}_{verb.replace(' ', '_')}_{sh.replace(' ', '_')}", cls, f'"{verb} {sh}"', 'positive', 'gt2_usage', 'exact'))
# lock leaves (rev1 form carried)
for adv in ['currently', 'presently']:
    for verb in ['hold', 'holds', 'use', 'uses', 'maintain']:
        leaves.append(L(f"gt2_lock_{adv}_{verb}", 'shared', f"{adv} NEAR(3) {verb} NEAR(4) derivative", 'beacon', 'gt2_lock', 'near', 'lock'))
# axis B — P&L mechanics: attested exact forms (shared) + class NEAR chains
AXIS_B_EXACT = ['unrealized gain on derivative', 'unrealized loss on derivative', 'gain on derivative instruments',
                'loss on derivative instruments', 'loss on derivatives', 'change in fair value of derivative',
                'derivatives not designated as hedging instruments', 'hedge ineffectiveness']
for ph in AXIS_B_EXACT:
    leaves.append(L(f"gt2_b_{ph.replace(' ', '_')}", 'shared', f'"{ph}"', 'positive', 'gt2_axisB', 'exact', 'B'))
AXIS_B_NEAR = [('ir', 'reclassified NEAR(12) swap'), ('ir', 'gain NEAR(8) swap'), ('fx', 'gain NEAR(8) forward'),
               ('fx', 'loss NEAR(8) forward'), ('cp', 'gain NEAR(8) futures'), ('cp', 'loss NEAR(8) futures'),
               ('ir', 'settlements NEAR(6) swap'), ('cp', 'settlements NEAR(6) futures')]
for cls, q in AXIS_B_NEAR:
    leaves.append(L(f"gt2_b_{cls}_{q.replace(' ', '_').replace('(', '').replace(')', '')}", cls, q, 'positive', 'gt2_axisB', 'near', 'B'))
# axis C — AOCI mechanics: attested exact forms + AND-bound form + class NEAR chains
AXIS_C_EXACT = ['reclassified from accumulated other comprehensive', 'reclassified from aoci']
for ph in AXIS_C_EXACT:
    leaves.append(L(f"gt2_c_{ph.replace(' ', '_')}", 'shared', f'"{ph}"', 'positive', 'gt2_axisC', 'exact', 'C'))
leaves.append(L('gt2_c_amounts_reclassified_bound', 'shared', '"amounts reclassified" AND "derivative"', 'positive', 'gt2_axisC', 'and', 'C'))
leaves.append(L('gt2_c_ineffective_portion_bound', 'shared', '"ineffective portion" AND "derivative"', 'positive', 'gt2_axisC', 'and', 'C'))
leaves.append(L('gt2_c_aoci_bound_deriv', 'shared', '"accumulated other comprehensive income" AND "derivative"', 'positive', 'gt2_axisC', 'and', 'C'))
AXIS_C_NEAR = [('ir', 'swap NEAR(15) reclassified'), ('fx', 'forward NEAR(15) reclassified'),
               ('cp', 'futures NEAR(15) reclassified'), ('ir', 'swap NEAR(20) comprehensive'),
               ('fx', 'forward NEAR(20) comprehensive')]
for cls, q in AXIS_C_NEAR:
    leaves.append(L(f"gt2_c_{cls}_{q.replace(' ', '_').replace('(', '').replace(')', '')}", cls, q, 'positive', 'gt2_axisC', 'near', 'C'))
# alias axis — generator2 alias-binding form: introduction phrase AND alias phrase (document-level)
ALIAS = {'ir': [('interest rate swaps', 'the swaps'), ('interest rate swap agreements', 'the agreements')],
         'fx': [('foreign currency forward contracts', 'the contracts'), ('currency swaps', 'the swaps')],
         'cp': [('commodity futures contracts', 'the contracts'), ('commodity contracts', 'the contracts')],
         'cr': [('credit default swaps', 'the swaps')],
         'eq': [('equity warrants', 'the warrants'), ('total return swaps', 'the swaps')]}
for cls, pairs in ALIAS.items():
    for intro, alias in pairs:
        leaves.append(L(f"gt2_alias_{cls}_{intro.replace(' ', '_')}__{alias.replace(' ', '_')}", cls, f'"{intro}" AND "{alias}"', 'positive', 'gt2_alias', 'and', 'alias'))

# ---------- attestation + evidence pricing (exact forms, one alternation pass) ----------
exact = [(i, l['query'].strip('"')) for i, l in enumerate(leaves) if l['form'] == 'exact']
ALT = re.compile('|'.join(re.escape(t) for _, t in exact))
T2I = {t: i for i, t in exact}
counts = {i: collections.Counter() for i, _ in exact}
seeds = {i: [] for i, _ in exact}
for r in heads:
    t = TEXT[id(r)]
    if not t: continue
    for f in {m.group(0) for m in ALT.finditer(t)}:
        i = T2I[f]
        counts[i][STATE[id(r)]] += 1
        if STATE[id(r)] == 'ACTIVE_YE' and len(seeds[i]) < 3: seeds[i].append(KEY[id(r)])
for i, _ in exact:
    leaves[i]['evidence_price'] = dict(counts[i])
    leaves[i]['seed_keys'] = seeds[i]
    leaves[i]['attested'] = bool(seeds[i])

# ---------- validation ----------
fails = {}
for l in leaves:
    e = validate(l)
    if e: fails[l['leaf_id']] = e

out = {'revision': 2, 'cap': len(leaves), 'leaves': leaves,
       'validation_failures': fails,
       'axis_counts': dict(collections.Counter(l['axis'] for l in leaves)),
       'attested': sum(1 for l in leaves if l['attested'])}
json.dump(out, open('pricing/family-gentemplate-rev2-register.json', 'w'), indent=1)
print('leaves', len(leaves), 'attested', out['attested'], 'axes', out['axis_counts'])
print('validation failures:', len(fails))
for k, v in list(fails.items())[:20]: print(' FAIL', k, v)
for l in leaves:
    p = l['evidence_price']
    if p.get('ACTIVE_YE', 0) >= 3 or (l['axis'] in ('B', 'C', 'alias') and p):
        print(l['leaf_id'], 'att' if l['attested'] else 'GEN', p)
