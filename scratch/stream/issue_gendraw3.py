import json, os, sys, hashlib
sys.path.insert(0, 'scratch/stream/stage-store')
sys.path.insert(0, 'mining')
from packet_guard import check as guard_check
from mine_pilot import html_to_text

raw = json.load(open('/home/hatch/workspace/tmp-lane02-own/scratch/stream/gendraw3-keys.json'))
keys = raw['keys']
root = '/home/hatch/workspace/tmp-lane02-own/store/captures/gendraw3'
ref_face = open('queue/seen-pass1/genpackets/831641_2003/PACKET.md').read().split('\n\n## COMPLETED SET')[0]

def text_of(data):
    t = html_to_text(data)
    return t.decode('utf-8', 'ignore') if isinstance(t, bytes) else t

issued, problems = [], []
for k in keys:
    cik, fy, era, acc = str(k['cik']), int(k['fiscal_year']), k['era'], k['accession']
    key = f'{cik}_{fy}'
    suf = acc.split('-')[-1]
    cdir = os.path.join(root, f'cap-{cik}_{suf}')
    man = json.load(open(os.path.join(cdir, 'index-manifest.json')))
    prim = None
    for d in man['docs']:
        data = open(os.path.join(cdir, d['slot']), 'rb').read()
        sha = hashlib.sha256(data).hexdigest()
        assert sha == d.get('sha256') and len(data) == d.get('bytes'), f'{key} sha mismatch'
        if d.get('role') == 'primary' or prim is None:
            prim = (d, data, sha)
    d, data, sha = prim
    pdir = f'queue/seen-pass1/genpackets/{key}'
    os.makedirs(pdir, exist_ok=True)
    open(os.path.join(pdir, 'primary.bin'), 'wb').write(data)
    g = guard_check(int(cik), fy, acc, text_of(data))
    face = ref_face.replace('831641_2003', key).replace('0001047469-03-041045', acc)
    face = face.replace('era: fas133', f'era: {era}')
    import re
    face = re.sub(r"primary: .*", f"primary: {d.get('filename')} ({len(data)} bytes, sha256 {sha})", face, count=1)
    face = re.sub(r"guard: \{[^}]*\}", f"guard: {g}", face)
    face = face.replace('831641_2003-genread-<lane>.json', f'{key}-genread-<lane>.json')
    open(os.path.join(pdir, 'PACKET.md'), 'w').write(face)
    issued.append((key, era))
    if g.get('blocks'): problems.append((key, g['blocks']))
print('issued:', len(issued), 'guard-blocked:', problems)
# era-mixed round-robin over lanes 07/08/12/14
lanes = ['07', '08', '12', '14']
assign = {l: [] for l in lanes}
for i, (key, era) in enumerate(issued):
    assign[lanes[i % 4]].append(key)
json.dump({'assign': assign, 'blocked': problems}, open('scratch/stream/gendraw3-issuance.json', 'w'), indent=1)
for l in lanes: print(l, len(assign[l]))
