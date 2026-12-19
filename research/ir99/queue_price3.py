"""Standalone batch pricing on the drawn face, streaming postings form.
Mirrors queue-batch-20261218-0044's basis exactly: substring prefilter,
tokenize anchor-bearing units only; use=ACTIVE_YE, nonuse=INACTIVE,
termination=EXITED_YE, dedesignation=flag over ACTIVE_YE+EXITED_YE;
general priced against IR gold; DEV/OOS lane14 split; decided frame
excludes UNRESOLVED. Gate: M-b (DEV P>=.9, OOS P>=.9, ALL TP>=8)."""
import json, sys, re, hashlib, glob as globmod
import duckdb

R = '/home/hatch/workspace/ir99-research'
TOKRE = re.compile(r"[a-z0-9]+(?:['\-][a-z0-9]+)*")
def split(doc):
    return 'DEV' if int(hashlib.md5(('lane14-sep-split:' + doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'
def has_phrase(toks, ptoks):
    n = len(ptoks)
    return any(toks[i:i+n] == ptoks for i in range(len(toks) - n + 1))

batch = json.load(open(f'{R}/queue-next.json'))
cands = batch['candidates']
ff = json.load(open('/home/hatch/workspace/tmp-gate/v15/fn_features.json'))
drawn = set(ff['drawn'])
golds = {c: json.load(open(f'{R}/gold_{c}.json')) for c in ['ir', 'eq', 'cr', 'cp', 'fx']}
golds['general'] = golds['ir']
TARGET = {'use': {'ACTIVE_YE'}, 'nonuse': {'INACTIVE'}, 'termination': {'EXITED_YE'},
          'dedesignation': {'ACTIVE_YE', 'EXITED_YE'}}

anchors = {}
for c in cands:
    anchors.setdefault(c['risk_anchor'], TOKRE.findall(c['risk_anchor'].lower()))
claims = {c['candidate_id']: set() for c in cands}
by_anchor = {}
for c in cands:
    by_anchor.setdefault(c['risk_anchor'], []).append(c['candidate_id'])

con = duckdb.connect()
files = sorted(globmod.glob('/home/hatch/workspace/tmp-gate/ts-stage/postings-*.parquet'))
seen = set()
for p in files:
    cur = con.execute(f"SELECT doc_id, chunk_index, sentence_index, unit_start_tok, unit_end_tok, unit_text FROM read_parquet('{p}') WHERE unit_text IS NOT NULL")
    while True:
        rows = cur.fetchmany(2000)
        if not rows:
            break
        for d, ci, si, us, ue, t in rows:
            if d not in drawn:
                continue
            key = (d, ci, si, us, ue)
            if key in seen:
                continue
            seen.add(key)
            low = t.lower()
            hit = [a for a in anchors if a in low]
            if not hit:
                continue
            toks = TOKRE.findall(low)
            for a in hit:
                if has_phrase(toks, anchors[a]):
                    for cid in by_anchor[a]:
                        claims[cid].add(d)
    print('streamed', p.rsplit('/', 1)[-1], 'units seen:', len(seen), flush=True)
assert seen, 'empty postings source: no units streamed — refusing to price against an empty corpus'

def face(docs, gold, target):
    tp = fp = fn = 0
    for d in drawn:
        st = gold.get(d)
        if st is None or st == 'UNRESOLVED':
            continue
        pos = st in target
        if d in docs:
            if pos: tp += 1
            else: fp += 1
        elif pos:
            fn += 1
    P = tp / (tp + fp) if tp + fp else 0.0
    Rc = tp / (tp + fn) if tp + fn else 0.0
    return {'tp': tp, 'fp': fp, 'fn': fn, 'P': round(P, 4), 'R': round(Rc, 4)}

verdicts = []
for c in cands:
    gold = golds[c['class']]
    target = TARGET[c['lifecycle']]
    docs = claims[c['candidate_id']]
    faces = {}
    for nm, sub in [('ALL', None), ('DEV', 'DEV'), ('OOS', 'OOS')]:
        dd = docs if sub is None else {d for d in docs if split(d) == sub}
        gg = gold if sub is None else {d: s for d, s in gold.items() if d in drawn and split(d) == sub}
        if sub is None:
            faces[nm] = face(docs, gold, target)
        else:
            tp = sum(1 for d in dd if gold.get(d) in target)
            fp = sum(1 for d in dd if gold.get(d) not in target and gold.get(d) not in (None, 'UNRESOLVED'))
            fn = sum(1 for d, s in gg.items() if s in target and d not in dd)
            faces[nm] = {'tp': tp, 'fp': fp, 'fn': fn,
                         'P': round(tp / (tp + fp), 4) if tp + fp else 0.0,
                         'R': round(tp / (tp + fn), 4) if tp + fn else 0.0}
    a = faces['ALL']
    if a['tp'] == 0 and a['fp'] == 0:
        disp = 'priced_zero_hits'
        note = 'no drawn doc carries the anchor; retest only as a live-EFTS probe form, no desk retest (anchor-presence is the loosest desk form)'
    elif faces['DEV']['P'] >= 0.9 and faces['OOS']['P'] >= 0.9 and a['tp'] >= 8:
        disp = 'adoption_ready'
        note = 'meets the full M-b gate; reported only, never adopted by the pricer'
    else:
        disp = 'priced_not_adopted'
        failed = []
        if faces['DEV']['P'] < 0.9: failed.append('DEV P')
        if faces['OOS']['P'] < 0.9: failed.append('OOS P')
        if a['tp'] < 8: failed.append('ALL TP>=8')
        note = 'fails M-b leg(s): ' + ', '.join(failed)
    verdicts.append({'candidate_id': c['candidate_id'], 'phrase': c['phrase'], 'class': c['class'],
                     'lifecycle': c['lifecycle'], 'risk_anchor': c['risk_anchor'],
                     'claim_docs': len(docs), 'faces': faces, 'claim_docs_list': sorted(docs),
                     'disposition': disp, 'screening_note': note})
    print(c['candidate_id'], a, disp, flush=True)

out = {'batch_id': batch['batch_id'], 'staged_at': batch['staged_at'],
       'basis': 'standalone pricing on the drawn face: streaming postings pass, substring prefilter, tokenize anchor-bearing units only; use=ACTIVE_YE claim, nonuse=INACTIVE claim, termination=EXITED_YE claim, dedesignation=flag over ACTIVE_YE+EXITED_YE; general priced against IR gold; DEV/OOS lane14 split; decided frame excludes UNRESOLVED',
       'gate_basis': 'M-b gate: adoption_ready requires DEV P >= .9 AND OOS P >= .9 AND full-face (ALL) TP >= 8; precision stated before recall (rule 14)',
       'unpriced_remaining': batch.get('source_untested_total', 0) - len(cands) if batch.get('source_untested_total') else None,
       'verdicts': verdicts}
json.dump(out, open(f'{R}/queue-batch-20261218-verdicts.json', 'w'), indent=1)
print('saved queue-batch-20261218-verdicts.json')
