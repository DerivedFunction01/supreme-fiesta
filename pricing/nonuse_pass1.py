"""Lane 11 pass-1 pricing: non-use forms over chain-head register rows.
Reads register/knowns.csv only (adjudicated evidence strings, deposited by
whole-document reads); no filing bodies, no SEC/EFTS. Output: JSON counts.
"""
import csv, json, re, collections, sys
rows = list(csv.DictReader(open('register/knowns.csv')))
# Chain heads: the register is append-only and a superseding entry is
# appended after the row it replaces, so the head of each
# (cik, fiscal_year, risk_class) chain is its LAST row in file order.
# (Pass-1 as first run instead dropped every row whose key was named in
# any supersedes pointer, which removed heads alongside predecessors —
# 101 chains lost both members; corrected here, delta in pass-3 report.)
last = {}
for i, r in enumerate(rows):
    last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = [r for i, r in enumerate(rows)
         if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i]
# duplicate heads with same key but different accession stay distinct filings
def ev(r):
    try: f = json.loads(r['features'])
    except Exception: return ''
    c = f.get(r['risk_class'], {})
    return (c.get('evidence', '') + ' ' + c.get('note', '')) if isinstance(c, dict) else ''
def cov(r):
    try: return json.loads(r['features']).get('read', {}).get('coverage', '')
    except Exception: return ''
def era(y):
    y = int(y)
    return 'pre-2001' if y < 2001 else '2001-08' if y <= 2008 else '2009-12' if y <= 2012 else '2013-18' if y <= 2018 else '2019+'
FORMS = {
 'NU-1 express non-use': r'does not (use|invest|engage|hold|enter)|do not (use|invest|engage|hold|enter)|did not (use|enter|hold)|express non-use|explicit non-use|non-use statement|do not hold any derivative|does not invest in',
 'NU-2 none-outstanding at anchor': r'no .{0,60}outstanding|none outstanding|no contracts (were )?outstanding|were no derivative financial instruments outstanding',
 'NU-3 NPNS election (true)': r'qualified for the exception related to normal purchases|exempt from SFAS 133 under the normal purchases|normal purchases and sales exception|NPNS contracts are excluded',
 'NU-4 POT potential-only compound': r'potential-only|potential only|may enter into|may use derivative|may utilize',
 'NU-5 programme/permission/practice (R-B5/R-B8)': r'programme language|program language|policy-only|policy language|permissive|from time to time|when appropriate|authorized|standing practice|programme authorization',
 'NU-6 strategic alternative': r'managed .{0,60}through the issuance|mitigates .{0,60}through local production|fixed-rate debt with varying maturities',
 'NU-0 looked-and-absent (no explicit form)': r'^Looked-and-absent',
}
out = {'heads': len(heads), 'forms': {}}
for name, pat in FORMS.items():
    d = {}
    for state in ['INACTIVE', 'ACTIVE_YE', 'EXITED_YE']:
        sel = [r for r in heads if r['state'] == state and re.search(pat, ev(r), re.I)]
        d[state] = {'rows': len(sel), 'filings': len(set((r['cik'], r['fiscal_year']) for r in sel)),
                    'whole': sum(1 for r in sel if cov(r) == 'whole'),
                    'by_era': dict(collections.Counter(era(r['fiscal_year']) for r in sel)),
                    'by_class': dict(collections.Counter(r['risk_class'] for r in sel))}
    out['forms'][name] = d
inact = [r for r in heads if r['state'] == 'INACTIVE']
out['inactive_heads'] = {'rows': len(inact), 'whole': sum(1 for r in inact if cov(r) == 'whole'),
                         'no_coverage_key': sum(1 for r in inact if cov(r) == '')}
json.dump(out, open('pricing/nonuse-pass1-data.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
