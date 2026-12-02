import json, os, sys, hashlib
sys.path.insert(0, 'scratch/stream/stage-store')
sys.path.insert(0, 'mining')
from packet_guard import check as guard_check
from mine_pilot import html_to_text

ROOT = '/home/hatch/workspace/tmp-lane02-clone/store/captures/b3-t11full'
iss = json.load(open('scratch/stream/b3-t11-issuance.json'))
withdrawn = iss['withdrawn_thin']

def text_of(data):
    t = html_to_text(data)
    return t.decode('utf-8', 'ignore') if isinstance(t, bytes) else t

done, problems = [], []
for key, _n in withdrawn:
    cik, fy = key.split('_')
    caps = [c for c in os.listdir(ROOT) if c.startswith(f'{cik}_{fy}_')]
    assert len(caps) == 1, (key, caps)
    cdir = os.path.join(ROOT, caps[0])
    man = json.load(open(os.path.join(cdir, 'index-manifest.json')))
    acc = man['resolved']['accession']
    prim = None
    for d in man['docs']:
        data = open(os.path.join(cdir, d['slot']), 'rb').read()
        sha = hashlib.sha256(data).hexdigest()
        assert sha == d.get('sha256') and len(data) == (d.get('bytes') or d.get('size')), key
        if d.get('role') == 'primary' or prim is None:
            prim = (d, data, sha)
    d, data, sha = prim
    pdir = f'queue/seen-pass1/packets/{key}'
    os.makedirs(pdir, exist_ok=True)
    for f in os.listdir(pdir):
        if f.endswith('.bin'):
            os.remove(os.path.join(pdir, f))
    open(os.path.join(pdir, 'primary.bin'), 'wb').write(data)
    g = guard_check(int(cik), int(fy), acc, text_of(data))
    face = f"""# Packet {cik} FY{fy} — Batch-3 supply (b3-t11full completed set)

Accession {acc}. The tranche's index-form capture for this key was a
thin/error body and its packet was withdrawn at issuance triage; the
completed set stands staged here in complete-submission form (lane 02
capture set b3-t11full).
- primary.bin — {d.get('filename')}, {len(data)} B, sha256 {sha}
Sha verified against the capture's index-manifest.json at re-issuance.
Guard over the completed set: {g}.

Read instruction: claim under reg.py claim in claim order; the read
rests on this packet's document set.
"""
    open(os.path.join(pdir, 'PACKET.md'), 'w').write(face)
    done.append(key)
    if g.get('blocks'):
        problems.append((key, g['blocks']))
print('re-issued:', len(done), 'guard-blocked:', problems)
