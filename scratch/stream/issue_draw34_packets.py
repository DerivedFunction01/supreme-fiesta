import json, os, sys, hashlib, csv, re
sys.path.insert(0, 'scratch/stream/stage-store')
sys.path.insert(0, 'mining')
os.chdir('/home/hatch/workspace/derivative-user-lifecycle')
from packet_guard import check
from mine_pilot import html_to_text

rows = list(csv.DictReader(open('register/knowns.csv')))
heads = {}
for r in rows:
    heads[(r['cik'], r['fiscal_year'], r['risk_class'])] = r['state']
DECIDED = ('ACTIVE_YE', 'INACTIVE', 'EXITED_YE')

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

TRANCHES = [
    ('draw34-c1', 'draws 3-4 capture tranche 1, run derivative-capture-draw34-c1-20261201T011141Z'),
    ('draw34-t2a', 'draw 3 tranche 2a, run derivative-capture-draw34-t2a-20261201T105034Z'),
    ('draw34-t2b', 'draw 3 tranche 2b, run derivative-capture-draw34-t2b-20261201T105058Z'),
    ('draw34-t2c', 'draw 3 tranche 2c, run derivative-capture-draw34-t2c-20261201T110444Z'),
    ('draw34-t2d', 'draw 4 tranche 2d, run derivative-capture-draw34-t2d-20261201T110503Z'),
    ('draw34-t2e', 'draw 4 tranche 2e, run derivative-capture-draw34-t2e-20261201T113204Z'),
    ('draw34-t2f', 'draw 4 tranche 2f, run derivative-capture-draw34-t2f-20261201T113231Z'),
    ('draw34-t2g', 'draw 4 tranche 2g, run derivative-capture-draw34-t2g-20261201T114712Z'),
    ('t2cure', 'tranche-2 cure, run derivative-capture-t2cure-20261201T132045Z'),
    ('t2cure-bundle', 'tranche-2 cure bundle re-drive, run derivative-capture-t2cure-bundle-20261201T133319Z'),
    ('t2cure-pins', 'tranche-2 cure pin re-drive, run derivative-capture-t2cure-pins-20261201T133439Z'),
    ('draw5-t01', 'draw 5 tranche 1'),
    ('draw5-t02', 'draw 5 tranche 2'),
    ('draw5-t03', 'draw 5 tranche 3'),
    ('draw5-t04', 'draw 5 tranche 4'),
    ('draw5-t05', 'draw 5 tranche 5'),
    ('draw5-t06', 'draw 5 tranche 6'),
    ('draw5-t07', 'draw 5 tranche 7'),
    ('draw5-t08', 'draw 5 tranche 8'),
    ('draw5-t09', 'draw 5 tranche 9'),
    ('draw5-t10', 'draw 5 tranche 10'),
    ('draw5-t11', 'draw 5 tranche 11'),
    ('draw5-t12', 'draw 5 tranche 12'),
    ('draw6-t01', 'draw 6 tranche 1'),
    ('draw6-t02', 'draw 6 tranche 2'),
    ('draw6-t03', 'draw 6 tranche 3'),
    ('draw6-t04', 'draw 6 tranche 4'),
    ('draw6-t05', 'draw 6 tranche 5'),
    ('draw6-t06', 'draw 6 tranche 6'),
    ('draw6-t07', 'draw 6 tranche 7'),
    ('draw6-t08', 'draw 6 tranche 8'),
    ('draw6-t09', 'draw 6 tranche 9'),
    ('draw6-t10', 'draw 6 tranche 10'),
    ('draw6-t11', 'draw 6 tranche 11'),
    ('draw6-t12', 'draw 6 tranche 12'),
]
summary = {}
for tr, landing in TRANCHES:
    caps = f'store/captures/{tr}/caps'
    issued, override, held, skipped = [], [], [], []
    for key in sorted(os.listdir(caps)):
        src = f'{caps}/{key}'
        if not os.path.exists(f'{src}/doc-1.bin'):
            continue
        _parts = key.split('_')
        cik, fy = _parts[0], _parts[1]
        pdir = f'queue/seen-pass1/packets/{cik}_{fy}'
        if os.path.isdir(pdir):
            skipped.append((key, 'packet exists'))
            continue
        hv = [heads.get((cik, fy, c)) for c in ('ir', 'fx', 'cp', 'cr', 'eq')]
        if all(s in DECIDED for s in hv):
            skipped.append((key, 'fully decided'))
            continue
        man = json.load(open(f'{src}/index-manifest.json'))
        acc = man['resolved']['accession']
        docs = {d['slot']: d for d in man['docs']}
        files = []
        ok = True
        for slot, out in (('doc-1.bin', 'primary.bin'), ('doc-2.bin', 'exhibit.bin')):
            if os.path.exists(f'{src}/{slot}'):
                got = sha256(f'{src}/{slot}')
                want = docs.get(slot, {}).get('sha256')
                if want and got != want:
                    held.append((key, f'{slot} sha mismatch'))
                    ok = False
                    break
                files.append((slot, out, docs.get(slot, {}), got))
        if not ok:
            continue
        raw = open(f'{src}/doc-1.bin', 'rb').read()
        body = raw.decode('utf-8', 'replace')
        v = check(int(cik), int(fy), acc, body)
        blocks = v.get('blocks') or []
        guard_line = None
        if not blocks:
            guard_line = ('Guard: the primary passes clean (declared '
                          f"{v.get('declared_type')}, role {v.get('role')}, no alarms, "
                          'no blocks) — this packet is guard-clean.')
            bucket = issued
        else:
            text = html_to_text(raw)
            low = text.lower()
            substance = (('item 7a' in low or 'quantitative and qualitative' in low)
                         and ('item 8' in low or 'financial statements' in low)
                         and ('statements of operations' in low or 'balance sheet' in low
                              or 'statements of income' in low))
            if substance:
                guard_line = ('Guard: the part-shell block fired on the primary and is '
                              'overridden on content verification (ITEM 7A and ITEM 8 '
                              'markers and statements substance present on the tag-stripped '
                              'text) — issued over the block, NOT guard-clean; the override '
                              'is recorded here on the packet\u2019s face.')
                bucket = override
            else:
                held.append((key, f'guard blocks {blocks} and content verification failed'))
                continue
        os.makedirs(pdir, exist_ok=True)
        import shutil
        lines = [f'# Packet {cik} FY{fy} — draws 3-4 supply ({tr})', '',
                 f"Accession {acc} (report date {man['resolved'].get('report_date')}). "
                 f'Captured by {landing}; store at {src}/.', '']
        for slot, out, meta, got in files:
            shutil.copyfile(f'{src}/{slot}', f'{pdir}/{out}')
            lines.append(f"- {out} — {meta.get('document_type', 'document')} "
                         f"{meta.get('filename', slot)}, {os.path.getsize(f'{src}/{slot}')} B, sha256 {got}")
        lines.append('Shas verified against the capture\u2019s index-manifest.json at issuance.')
        lines.append(guard_line)
        lines += ['', 'Read instruction: claim under reg.py claim in claim order; '
                      'the read rests on this packet\u2019s document set.']
        open(f'{pdir}/PACKET.md', 'w').write('\n'.join(lines) + '\n')
        bucket.append(key)
    summary[tr] = (issued, override, held, skipped)
    print(f"{tr}: issued guard-clean {len(issued)}, issued over block {len(override)}, held {len(held)}, skipped {len(skipped)}")
    for k, why in held:
        print(f'  HELD {k}: {why}')
    for k, why in skipped:
        print(f'  SKIPPED {k}: {why}')
    if override:
        print('  over-block:', ', '.join(override))
