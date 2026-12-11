"""Lane 11 successor-2 pricing: N1c physical-contract sibling branch +
boilerplate-chain register basis.

Reads register/knowns.csv only (adjudicated evidence strings + deposited
boil payloads from whole-document reads); no filing bodies, no SEC/EFTS.
Chain heads = last row per (cik, fiscal_year, risk_class) in file order
(the pass-1 corrected form). Output: JSON counts + specimen lists.
"""
import csv, json, re, collections

rows = list(csv.DictReader(open('register/knowns.csv')))
last = {}
for i, r in enumerate(rows):
    last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = [r for i, r in enumerate(rows)
         if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i]

def feats(r):
    try: return json.loads(r['features'] or '{}')
    except Exception: return {}

def ev(r):
    f = feats(r); c = f.get(r['risk_class'], {})
    return (c.get('evidence', '') + ' ' + c.get('note', '')) if isinstance(c, dict) else ''

def cov(r):
    f = feats(r)
    v = f.get('read', {}).get('coverage', '') if isinstance(f.get('read'), dict) else ''
    if v: return v
    c = f.get(r['risk_class'], {})
    return c.get('read.coverage', '') if isinstance(c, dict) else ''

# ---------- N1c physical-contract family (lane 14 split, queue of record) ----------
PHYS = [
    r'commodity fixed[ -]price contracts?',
    r'commodity price contracts?',
    r'fixed[ -]price contracts?',
    r'electricity forward purchase contracts?',
    r'physical delivery contracts?',
    r'physical forward agreements?',
    r'physical forward contracts?',
]
phys_pat = re.compile('|'.join(PHYS), re.I)
# wider routing variant named in the chains account (generic / obligation forms)
phys_wide_pat = re.compile(
    r'commodity contracts?|fixed[ -]price purchase contracts?|'
    r'supply contracts?|purchase obligations?', re.I)
NPNS_PAT = re.compile(
    r'normal purchases|normal sales|NPNS|normal purchase', re.I)
ELECT_PAT = re.compile(
    r'(qualif\w+|exempt\w*|excluded|election|elects?|designat\w+).{0,80}'
    r'(normal purchases|normal sales|NPNS)|'
    r'(normal purchases|normal sales|NPNS).{0,80}'
    r'(qualif\w+|exempt\w*|excluded|election|elects?|exception)', re.I)

def price(pat, extra=None):
    out = {}
    for state in ['INACTIVE', 'ACTIVE_YE', 'EXITED_YE', 'UNRESOLVED']:
        sel = [r for r in heads if r['state'] == state and pat.search(ev(r))
               and (extra is None or extra(r))]
        out[state] = {
            'rows': len(sel),
            'filings': len(set((r['cik'], r['fiscal_year']) for r in sel)),
            'by_class': dict(collections.Counter(r['risk_class'] for r in sel)),
            'specimens': [f"{r['cik']} FY{r['fiscal_year']} {r['risk_class']}"
                          for r in sel[:40]],
        }
    return out

n1c = {
    'heads': len(heads),
    'legA_physical_form': price(phys_pat),
    'legA_wide_variant': price(phys_wide_pat),
    'combination_physical_and_npns_mention': price(
        phys_pat, lambda r: bool(NPNS_PAT.search(ev(r)))),
    'combination_physical_and_npns_election': price(
        phys_pat, lambda r: bool(ELECT_PAT.search(ev(r)))),
    'npns_mention_all': price(NPNS_PAT),
    'npns_election_all': price(ELECT_PAT),
}

# ---------- Boilerplate chain register basis (deposited boil payloads) ----------
FAM2BRANCH = {
    'def': 'B1-definitional',
    'policy': 'B2-policy', 'fv': 'B2-policy',
    'std': 'B3-standards', 'transition': 'B3-standards', 'aoci': 'B3-standards',
    'capability': 'context-capability', 'doc': 'context-doc',
    'reg': 'context-reg', 'purpose': 'context-purpose',
}
form_fam = {k: v['family'] for k, v in
            json.load(open('pricing/boil-pass1-data.json'))['forms'].items()}

filings = {}
for r in heads:
    filings.setdefault((r['cik'], r['fiscal_year']), []).append(r)

boil_reg = {}
branch_filings = collections.defaultdict(set)
branch_class_rows = collections.defaultdict(collections.Counter)
n_boil_filings = 0
for key, rs in filings.items():
    forms = set()
    for r in rs:
        b = feats(r).get('boil', {})
        s = b.get('forms', '') if isinstance(b, dict) else ''
        for m in re.finditer(r'(boil_[a-z0-9_]+)', s or ''):
            forms.add(m.group(1))
    if not forms: continue
    n_boil_filings += 1
    states = collections.Counter(r['state'] for r in rs)
    profile = ('any_ACTIVE' if states.get('ACTIVE_YE') else
               'any_EXITED' if states.get('EXITED_YE') else
               'all_INACTIVE' if states.get('INACTIVE') else 'other')
    for form in forms:
        fam = form_fam.get(form)
        if fam is None: continue
        br = FAM2BRANCH.get(fam, fam)
        branch_filings[(br, profile)].add(key)
        branch_filings[(br, 'total')].add(key)
    for r in rs:
        for form in forms:
            fam = form_fam.get(form)
            if fam is None: continue
            br = FAM2BRANCH.get(fam, fam)
            if br.startswith('B'):
                branch_class_rows[br][(r['risk_class'], r['state'])] += 0  # placeholder
boil_reg['filings_with_boil_payload'] = n_boil_filings
boil_reg['branch_filing_profiles'] = {
    f'{br}|{prof}': len(s) for (br, prof), s in sorted(branch_filings.items())}

# coverage shapes census (for the lane-13 joint item)
covc = collections.Counter(cov(r) for r in heads if r['state'] == 'INACTIVE')
inact_keys_whole = set(); inact_keys_any = set()
for r in heads:
    if r['state'] != 'INACTIVE': continue
    inact_keys_any.add((r['cik'], r['fiscal_year']))
    if cov(r) == 'whole': inact_keys_whole.add((r['cik'], r['fiscal_year']))

out = {'n1c': n1c, 'boil_register_basis': boil_reg,
       'coverage_probe': {'inactive_head_rows_by_coverage': dict(covc),
                          'inactive_keys_total': len(inact_keys_any),
                          'inactive_keys_with_any_whole_row': len(inact_keys_whole),
                          'inactive_keys_no_whole_row': len(inact_keys_any - inact_keys_whole)}}
json.dump(out, open('pricing/nonuse-n1c-boilchain-data.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
