"""Standing intake builder: given deposit filenames, assert + normalize
each into an audit-entry copy and a todo list. Usage:
  intake_batch.py file1.json file2.json ...
Prints per-file disposition; writes entry-todo-33.json with the
audit-entry filenames that passed assertion."""
import json, sys, os
import duckdb

con = duckdb.connect('register/register.duckdb', read_only=True)
DEC = ('ACTIVE_YE', 'INACTIVE', 'EXITED_YE')

def heads(cik, fy):
    rows = con.execute(
        "SELECT risk_class, state, accession FROM (SELECT *, row_number() OVER "
        "(PARTITION BY risk_class ORDER BY entry_id DESC) rn FROM entries "
        "WHERE cik=? AND fiscal_year=?) WHERE rn=1", [int(cik), int(fy)]).fetchall()
    return {r[0]: (r[1], r[2]) for r in rows}

def acc_keys(acc):
    if not acc: return []
    return con.execute(
        "SELECT DISTINCT cik, fiscal_year FROM entries WHERE replace(accession,'-','')=?",
        [acc.replace('-', '')]).fetchall()

def load(path):
    data = json.load(open(path))
    items = data if isinstance(data, list) else [data]
    return items

todo, report = [], []
for fn in sys.argv[1:]:
    path = f'queue/seen-pass1/deposits/{fn}'
    items = load(path)
    ok_all = True
    out_items = []
    for it in items:
        cik, fy = str(it['cik']), int(it['fiscal_year'])
        acc = it.get('accession') or it.get('accession_number')
        h = heads(cik, fy)
        decided_here = {c: s for c, (s, a) in h.items() if s in DEC}
        # assertion: no decided rows at the content key, accession decided
        # nowhere else. Partial-key completion path (catch-up 631): a key
        # that is NOT fully decided (some class UNRESOLVED) admits a
        # superseding completion deposit carrying audit-claim authority
        # (supersede true); fully decided keys still refuse entire.
        fully_decided = len(decided_here) == 5
        if decided_here and (fully_decided or not it.get('supersede')):
            report.append(f'{fn}: REFUSE — key {cik}_{fy} already decided {decided_here}')
            ok_all = False; continue
        others = [(c, f) for (c, f) in acc_keys(acc) if not (str(c) == cik and int(f) == fy)]
        if others:
            report.append(f'{fn}: REFUSE — accession decided under {others}')
            ok_all = False; continue
        # normalize classes dict -> deposit form reg.py accepts (dict of classes)
        classes = it['classes']
        if isinstance(classes, list):
            classes = {c['risk_class']: c for c in classes}
        norm = {}
        for cls, c in classes.items():
            if cls == 'gen': continue
            row = {'state': c['state'], 'dedesignated': bool(c.get('dedesignated', False)),
                   'evidence': c.get('evidence', '')}
            f = c.get('features') or {}
            nf = {}
            for k, v in f.items():
                if k == 'ccirs': nf[k] = v if isinstance(v, str) else json.dumps(v)
                elif isinstance(v, dict): nf[k] = {kk: str(vv) for kk, vv in v.items()}
                elif isinstance(v, bool): nf[k] = v
                else: nf[k] = str(v)
            if nf: row['features'] = nf
            if c.get('payload') and 'eq.issuer' not in nf and cls == 'eq':
                row['features'] = dict(nf, **{'eq.issuer': str(c['payload'])})
            norm[cls] = row
        out_items.append({'cik': cik, 'fiscal_year': fy, 'accession': acc,
                          'supersede': True, 'classes': norm})
    if ok_all and out_items:
        stem = fn.replace('.json', '')
        base = stem.rsplit('-lane', 1)[0]
        ae = f'{base}-audit-entry-lane13.json'
        json.dump(out_items, open(f'queue/seen-pass1/deposits/{ae}', 'w'), indent=1)
        todo.append(ae)
        report.append(f'{fn}: OK -> {ae}')
    elif not ok_all:
        report.append(f'{fn}: HELD (see refusals above)')
for r in report: print(r)
json.dump(todo, open('scratch/stream/entry-todo-33.json', 'w'))
print('todo:', len(todo))
