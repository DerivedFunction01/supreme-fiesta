"""Re-issue completed sets from a landed fleet capture dir (index form).
Usage: reissue_fleet.py <set-name> <cik_fy> [<cik_fy> ...]
Stages primary.bin (+ exhibit.bin) from lane 02's clone store, verifies
sha against the index-manifest, sweeps stale packet docs, runs the guard,
appends the COMPLETED SET block to the face (or authors a fresh face for
rowless keys). Prints key -> guard blocks."""
import json, os, re, sys, hashlib, glob
sys.path.insert(0, 'scratch/stream/stage-store')
sys.path.insert(0, 'mining')
from packet_guard import check as guard_check
from mine_pilot import html_to_text

setname = sys.argv[1]
root = f'/home/hatch/workspace/tmp-lane02-clone/store/captures/{setname}'

def text_of(data):
    t = html_to_text(data)
    return t.decode('utf-8', 'ignore') if isinstance(t, bytes) else t

for key in sys.argv[2:]:
    key, _, suffix = key.partition('@')
    cik, fy = key.split('_')
    cdir = None
    for cand in glob.glob(os.path.join(root, f'cap-{cik}_*')):
        if suffix and not cand.endswith('_' + suffix):
            continue
        man = json.load(open(os.path.join(cand, 'index-manifest.json')))
        if str((man.get('cik') or cik)) == cik:
            cdir = cand; break
    assert cdir, f'{key}: no capture dir'
    man = json.load(open(os.path.join(cdir, 'index-manifest.json')))
    acc = (man.get('resolved') or {}).get('accession')
    docs = []
    for d in man['docs']:
        data = open(os.path.join(cdir, d['slot']), 'rb').read()
        sha = hashlib.sha256(data).hexdigest()
        assert sha == d.get('sha256') and len(data) == d.get('bytes'), f'{key} sha mismatch'
        docs.append((d.get('role') or 'primary', d.get('filename'), data, sha))
    pdir = f'queue/seen-pass1/packets/{key}'
    os.makedirs(pdir, exist_ok=True)
    stale_txt = os.path.join(pdir, 'packet.txt')
    if os.path.exists(stale_txt): os.remove(stale_txt)
    for old in glob.glob(os.path.join(pdir, '*.bin')):
        os.remove(old)
    names = {'primary': 'primary.bin', 'ex13': 'exhibit.bin', 'amendment': 'amendment.bin'}
    used, staged, body = set(), [], ''
    for role, fname, data, sha in docs:
        out = names.get(role)
        if out is None or out in used: out = 'exhibit2.bin' if 'primary.bin' in used else 'primary.bin'
        used.add(out)
        open(os.path.join(pdir, out), 'wb').write(data)
        staged.append(f'{out}: {fname} ({len(data)} bytes, sha256 {sha})')
        body += text_of(data) + '\n'
    g = guard_check(int(cik), int(fy), acc, body)
    block = ['', '## COMPLETED SET — completion read commissioned (lane 13)', '',
             f'The completed document set stands staged from lane 02 capture set {setname} (accession {acc}):']
    block += [f'- {s}' for s in staged]
    block += [f'Guard over the completed set: {g}.', '',
              'COMPLETION READ: audit-claim where the key stands UNRESOLVED, plain claim where it carries no register rows; supersede true; read the whole set and deposit in the standing form.', '']
    facep = os.path.join(pdir, 'PACKET.md')
    if os.path.exists(facep):
        face = open(facep).read()
        if '## COMPLETED SET' in face: face = face.split('## COMPLETED SET')[0].rstrip() + '\n'
        # the staged set's accession governs the face: rewrite a stale
        # accession line from the superseded packet (850429/1383084 cure)
        face = re.sub(r'^accession: \S+', f'accession: {acc}', face, count=1, flags=re.M)
        open(facep, 'w').write(face + '\n'.join(block))
    else:
        open(facep, 'w').write(f'# Packet {key}\n\naccession: {acc}\n' + '\n'.join(block))
    print(key, 'acc', acc, 'blocks:', g.get('blocks'))
