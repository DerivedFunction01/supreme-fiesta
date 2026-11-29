"""Lane 11 pass-3: INACTIVE vs EXITED_YE separation among none-outstanding
carriers. Evidence-string basis over corrected chain heads (last-in-file
per cik/year/class). Populations: EXITED_YE heads (positive) and NU-2
INACTIVE heads (negative). Output pricing/nonuse-pass3-data.json."""
import csv, json, re, collections
rows = list(csv.DictReader(open('register/knowns.csv')))
last = {}
for i, r in enumerate(rows): last[(r['cik'], r['fiscal_year'], r['risk_class'])] = i
heads = [r for i, r in enumerate(rows) if last[(r['cik'], r['fiscal_year'], r['risk_class'])] == i]
def ev(r):
    try: f = json.loads(r['features'])
    except Exception: return ''
    c = f.get(r['risk_class'], {})
    return (c.get('evidence', '') + ' ' + c.get('note', '')) if isinstance(c, dict) else ''
NU2 = r'no .{0,60}outstanding|none outstanding|were no derivative financial instruments outstanding'
FEATS = {
 'S1 in-year transaction statement': r'in-year (use|transaction)|transactions? (were )?(entered|recognised|recognized|realized)|gains? and losses? on .{0,40}(were )?(recognised|recognized)|realized .{0,30}(loss|gain) on|entered into .{0,60}(during|in) (fiscal )?(19|20)\d\d|used .{0,40}through|outstanding at times during|were outstanding at times|held during|in place through',
 'S2 closure event (settled/terminated/matured/expired/cancelled/discontinued)': r'\b(settled|terminated|matured|expired|cancelled|canceled|discontinued|unwound|exercised)\b',
 'S3 comparative disappearance (prior amount vs current none/zero)': r'at (december|september|june|march|february|january) \d+,? (19|20)\d\d .{0,80}(versus|vs\.?|against|compared).{0,60}(\$|amount|asset)|\$--|\$—|zero at .{0,40}(versus|against|a year earlier)|none .{0,30}at (december|september|june) \d+.{0,40}(19|20)\d\d (and|vs)',
 'S4 prior-book / past-tense programme reference': r'prior-year|previous year|(19|20)\d\d book|past tense|former(ly)? .{0,30}(programme|program|swap|contract)',
 'S5 explicit no-in-year-use statement': r'no (such )?transactions? .{0,40}(in|during)|no in-year|never entered|did not (enter|use) .{0,40}(in|during) (fiscal )?(19|20)\d\d|no .{0,30}transaction .{0,20}stated',
}
exited = [r for r in heads if r['state'] == 'EXITED_YE']
nu2_inact = [r for r in heads if r['state'] == 'INACTIVE' and re.search(NU2, ev(r), re.I)]
out = {'exited_heads': len(exited), 'nu2_inactive_heads': len(nu2_inact),
       'exited_carrying_nu2': sum(1 for r in exited if re.search(NU2, ev(r), re.I)), 'features': {}}
for name, pat in FEATS.items():
    e = [r for r in exited if re.search(pat, ev(r), re.I)]
    n = [r for r in nu2_inact if re.search(pat, ev(r), re.I)]
    out['features'][name] = {'exited': len(e), 'exited_keys': [f"{r['cik']}/{r['fiscal_year']}/{r['risk_class']}" for r in e],
                             'nu2_inactive': len(n), 'nu2_inactive_keys': [f"{r['cik']}/{r['fiscal_year']}/{r['risk_class']}" for r in n]}
# combination S1 or S2
for combo_name, pats in [('S1|S2', ['S1 in-year transaction statement', 'S2 closure event (settled/terminated/matured/expired/cancelled/discontinued)']),
                          ('S1&S2', ['S1 in-year transaction statement', 'S2 closure event (settled/terminated/matured/expired/cancelled/discontinued)'])]:
    ps = [FEATS[p] for p in pats]
    if combo_name.endswith('|S2'):
        e = sum(1 for r in exited if any(re.search(p, ev(r), re.I) for p in ps)); n = sum(1 for r in nu2_inact if any(re.search(p, ev(r), re.I) for p in ps))
    else:
        e = sum(1 for r in exited if all(re.search(p, ev(r), re.I) for p in ps)); n = sum(1 for r in nu2_inact if all(re.search(p, ev(r), re.I) for p in ps))
    out['features'][combo_name] = {'exited': e, 'nu2_inactive': n}
json.dump(out, open('pricing/nonuse-pass3-data.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
