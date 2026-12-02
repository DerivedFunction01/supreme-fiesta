"""Locate + issue one Batch-3 tranche from lane 02's landed capture sets.
Usage: issue_b3_tranche.py <label> <slice_start> <slice_end> <set1> [set2 ...]
Capture sets are directories under lane 02's store/captures (index form)
or complete-submission dirs (caps form handled by manifest scan)."""
import json, os, sys, hashlib, glob, re
sys.path.insert(0, 'scratch/stream/stage-store')
sys.path.insert(0, 'mining')
from packet_guard import check as guard_check
from mine_pilot import html_to_text
import duckdb

label, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sets = sys.argv[4:]
L02 = '/home/hatch/workspace/tmp-lane02-own/store/captures'
targets = {f"{t['cik']}_{t['fiscal_year']}": t for t in
           json.load(open('/home/hatch/workspace/lane02-scratch/b3-capture-targets.json'))[lo:hi]}

# locate: scan each set's cap-* dirs; key by manifest resolved accession
located = {}
for s in sets:
    root = os.path.join(L02, s)
    if not os.path.isdir(root): print('MISSING SET', s); continue
    for cdir in sorted(glob.glob(os.path.join(root, 'cap-*'))):
        manp = os.path.join(cdir, 'index-manifest.json')
        if not os.path.exists(manp): continue
        man = json.load(open(manp))
        acc = (man.get('resolved') or {}).get('accession')
        if not acc: continue
        for key, t in targets.items():
            if t['accession'] == acc:
                located[key] = cdir
print(f'{label}: located {len(located)} of {len(targets)}')

con = duckdb.connect('register/register.duckdb', read_only=True)
decided_acc = {r[0].replace('-', '') for r in con.execute(
    "SELECT DISTINCT accession FROM entries WHERE accession IS NOT NULL AND state IN ('ACTIVE_YE','INACTIVE','EXITED_YE')").fetchall()}
con.close()

def text_of(data):
    t = html_to_text(data)
    return t.decode('utf-8', 'ignore') if isinstance(t, bytes) else t

issued, skipped, blocked, notlocated = [], [], [], []
for key, t in sorted(targets.items()):
    cik, fy, acc = str(t['cik']), int(t['fiscal_year']), t['accession']
    if acc.replace('-', '') in decided_acc:
        skipped.append((key, 'accession already decided')); continue
    pdir = f'queue/seen-pass1/packets/{key}'
    if os.path.exists(os.path.join(pdir, 'primary.bin')):
        skipped.append((key, 'packet already staged')); continue
    if key not in located:
        notlocated.append(key); continue
    cdir = located[key]
    man = json.load(open(os.path.join(cdir, 'index-manifest.json')))
    docs = []
    for d in man['docs']:
        data = open(os.path.join(cdir, d['slot']), 'rb').read()
        sha = hashlib.sha256(data).hexdigest()
        assert sha == d.get('sha256') and len(data) == d.get('bytes'), f'{key} sha mismatch'
        docs.append((d.get('role') or 'primary', d.get('filename'), data, sha))
    os.makedirs(pdir, exist_ok=True)
    names = {'primary': 'primary.bin', 'ex13': 'exhibit.bin', 'amendment': 'amendment.bin'}
    body, staged = '', []
    used = set()
    for role, fname, data, sha in docs:
        out = names.get(role)
        if out is None or out in used: out = 'exhibit2.bin' if 'primary.bin' in used else 'primary.bin'
        used.add(out)
        open(os.path.join(pdir, out), 'wb').write(data)
        staged.append(f'{out}: {fname} ({len(data)} bytes, sha256 {sha})')
        body += text_of(data) + '\n'
    g = guard_check(int(cik), fy, acc, body)
    face = [f'# Packet {key}', '',
            f'accession: {acc}', f'form: {t.get("form")}', '',
            'Documents staged (sha256 verified against lane 02 index-manifest):']
    face += [f'- {s}' for s in staged]
    face += ['', f'guard: {g}', '',
             'READ INSTRUCTION: read the whole staged set blind and deposit the five-class verdict at',
             f'queue/seen-pass1/deposits/{key}-<lane>.json in the standing deposit form (supersede: true).']
    if g.get('blocks'):
        blocked.append((key, g['blocks']))
    open(os.path.join(pdir, 'PACKET.md'), 'w').write('\n'.join(face) + '\n')
    issued.append(key)
rec = {'issued': issued, 'skipped': skipped, 'blocked': blocked, 'not_located': notlocated}
json.dump(rec, open(f'scratch/stream/b3-{label}-issuance.json', 'w'), indent=1)
print(f'{label}: issued {len(issued)}, skipped {len(skipped)}, blocked {len(blocked)}, not located {len(notlocated)}')
