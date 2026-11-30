#!/usr/bin/env python3
"""Restock issuance v2: same fits as first_fill, amendment accessions
excluded (lane 07's tranche-construction defect: a /A packet carries no
evidence-bearing document while its decided cells belong to the original
filing). Skips registered and already-packeted filings."""
import csv, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from packet_guard import check as guard_check
ROOT = Path('/home/hatch/workspace/derivative-user-lifecycle')
reg = {(r['cik'], r['fiscal_year']) for r in csv.DictReader(open(ROOT/'register/knowns.csv'))}
store = list(csv.DictReader(open(ROOT/'register/stage-readings.csv')))
from collections import defaultdict
cells = defaultdict(list)
for r in store:
    k = (r['cik'], r['fiscal_year'])
    if k not in reg: cells[k].append(r)
shard_dirs = [ROOT/f'scratch/stream/shard{i}' for i in range(0, 8)] + [ROOT/'scratch/stream/seen47']
def find_body(cik, fy):
    name = f'{cik}_{fy}'
    for sd in shard_dirs:
        d = sd / name
        if (d / 'text.txt').exists():
            hdr = ''
            cm = d / 'candidates.md'
            if cm.exists(): hdr = cm.read_text(errors='replace').splitlines()[0]
            m = re.search(r'accession (\S+)', hdr)
            acc = m.group(1) if m else 'unknown'
            form = ''
            fm = re.search(r'\b(10-K/A|10-K405/A|NT 10-K)\b', (d/'text.txt').read_text(errors='replace')[:3000])
            return (d/'text.txt').read_text(errors='replace'), acc, bool(fm)
    return None, None, False
tier_rank = {'D': 0, 'S': 1, 'O': 2}
def worst_tier(rows): return min(tier_rank.get(r['tier'], 3) for r in rows)
fits = {'lane07': lambda k, rows: int(k[1]) <= 2008,
        'lane08': lambda k, rows: True,  # round 4: adjacent form — era fit drained; prose-era + cr-bearing depth admitted (all remaining stock)
        'lane12': lambda k, rows: any(r['risk_class'] == 'cr' for r in rows)}
pk = ROOT/'queue/seen-pass1/packets'
issued, skipped_amend, guard_blocked = {}, [], []
taken = set()
for lane, fit in fits.items():
    cand = [(worst_tier(rows), k) for k, rows in cells.items() if fit(k, rows) and k not in taken]
    cand.sort(key=lambda x: (x[0], x[1]))
    got = []
    for _, k in cand:
        if len(got) >= 20: break
        name = f'{k[0]}_{k[1]}'
        if (pk / name).exists(): taken.add(k); continue
        body, acc, amend = find_body(*k)
        if body is None: continue
        if amend: skipped_amend.append(name); taken.add(k); continue
        g = guard_check(k[0], k[1], acc, body)
        if g['blocks']:
            guard_blocked.append((name, g['blocks'])); taken.add(k); continue
        d = pk / name; d.mkdir(exist_ok=True)
        (d / 'packet.txt').write_text(f'CIK {k[0]} FY{k[1]} accession {acc}\n\n{body}')
        got.append(name); taken.add(k)
    issued[lane] = got
prev = json.load(open(ROOT/'scratch/stream/stage-store/first-fill-manifest.json')) if (ROOT/'scratch/stream/stage-store/first-fill-manifest.json').exists() else {}
prev['restock6'] = issued; prev['restock1_skipped_amendments'] = skipped_amend
prev['guard_blocked'] = guard_blocked
json.dump(prev, open(ROOT/'scratch/stream/stage-store/first-fill-manifest.json', 'w'), indent=1)
for lane, got in issued.items(): print(lane, len(got))
print('amendment accessions skipped:', skipped_amend)
