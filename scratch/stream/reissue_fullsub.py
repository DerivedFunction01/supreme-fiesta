#!/usr/bin/env python3
"""Re-issue complete-submission capture sets (fullstock5/fulltrio form) as
completed packet sets: verify sha + header CONFORMED SUBMISSION TYPE,
stage primary.bin, guard, amend face with the COMPLETED SET block."""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, 'scratch/stream/stage-store')
sys.path.insert(0, 'mining')
from packet_guard import check as guard_check  # noqa: E402
from mine_pilot import html_to_text  # noqa: E402

SETS = {
    'fullstock5': '/home/hatch/workspace/tmp-lane02-own/store/captures/fullstock5',
    'fulltrio': '/home/hatch/workspace/tmp-lane02-own/store/captures/fulltrio',
}
KEYS = [
    ('fullstock5', 1029199, 2010), ('fullstock5', 1063197, 2009),
    ('fullstock5', 1168325, 2013), ('fullstock5', 1385508, 2015),
    ('fullstock5', 1403528, 2015),
    ('fulltrio', 910679, 2010), ('fulltrio', 912605, 2010),
    ('fulltrio', 929351, 2010), ('fulltrio', 1438231, 2010),
    ('fulltrio', 895464, 2013), ('fulltrio', 1468174, 2015),
    ('fulltrio', 58361, 2018),
]

for setname, cik, fy in KEYS:
    root = SETS[setname]
    caps = [c for c in os.listdir(root) if c.startswith(f'{cik}_{fy}_')]
    assert len(caps) == 1, (cik, fy, caps)
    cdir = os.path.join(root, caps[0])
    man = json.load(open(os.path.join(cdir, 'index-manifest.json')))
    acc = man['accession']
    doc = man['docs'][0]
    path = os.path.join(cdir, doc['filename'])
    data = open(path, 'rb').read()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == doc['sha256'] and len(data) == doc['bytes'], (cik, fy)
    head = data[:4000].decode('utf-8', 'ignore')
    m = re.search(r'CONFORMED SUBMISSION TYPE:\s*(\S+)', head)
    htype = m.group(1) if m else 'NONE'
    assert htype.startswith('10-K'), (cik, fy, htype)
    # Accession-decided assertion (catch-up 628 cure): the accession must
    # not stand DECIDED under any other key.
    import duckdb
    con = duckdb.connect('register/register.duckdb', read_only=True)
    others = con.execute(
        "SELECT DISTINCT cik, fiscal_year FROM entries WHERE accession=? "
        "AND state IN ('ACTIVE_YE','INACTIVE','EXITED_YE') "
        "AND NOT (cik=? AND fiscal_year=?)",
        [acc.replace('-', ''), cik, fy]).fetchall()
    con.close()
    assert not others, (cik, fy, 'accession decided under', others)
    pdir = f'queue/seen-pass1/packets/{cik}_{fy}'
    old = []
    if os.path.isdir(pdir):
        for f in os.listdir(pdir):
            if f.endswith('.bin'):
                b = open(os.path.join(pdir, f), 'rb').read()
                old.append(f'{f} {len(b)} B sha256 {hashlib.sha256(b).hexdigest()[:16]}')
                os.remove(os.path.join(pdir, f))
    else:
        os.makedirs(pdir)
    open(os.path.join(pdir, 'primary.bin'), 'wb').write(data)
    t = html_to_text(data)
    body = t.decode('utf-8', 'ignore') if isinstance(t, bytes) else t
    g = guard_check(cik, fy, acc, body)
    block = f"""
COMPLETED SET (complete submission, {setname} capture at lane 02):
- primary.bin — complete submission {doc['filename']}, {len(data)} B,
  sha256 {sha}; header CONFORMED SUBMISSION TYPE {htype} verified at
  re-issuance (catch-up 614 cure). Superseded packet documents:
  {'; '.join(old) if old else 'none staged'}.
- Guard over the completed set: {g}.
COMPLETION READ: audit-claim, supersede true, read the completed set
whole.
"""
    face_path = os.path.join(pdir, 'PACKET.md')
    if os.path.exists(face_path):
        face = open(face_path).read() + block
    else:
        face = (f'# Packet {cik} FY{fy}\n\nAccession {acc} (complete '
                f'submission, {setname} capture at lane 02).\n' + block)
    open(face_path, 'w').write(face)
    print(cik, fy, acc, htype, 'blocks:', g['blocks'])
print('done')
