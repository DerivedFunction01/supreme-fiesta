"""Phase 2 derivation over the FP docs' carrying sentences.
Frontier face: variant A + sole-fence legs + pattern vetoes
(457 TP / 169 FP). For every frontier doc, its carrying units are
the units of its claiming records across all in-hand collections,
WITH unit_text. Candidate separators are word unigrams/bigrams
occurring in carrying units, priced in both signs at the M-b gate:
  restriction sign: frontier ∧ phrase-present must hold DEV/OOS
    P>=.9 with full-face TP>=8;
  veto sign: phrase-present set FP-pure (P<=.1 both halves, FP>=4).
Composed effects struck for both signs and their union form.
Checklist discipline: candidates are phrases in carrying sentences
(anchored by construction to a claiming carrier's unit); shapes the
checklist convicts (bare interest-rate quantity pairs, stated-intent
and trade-sector positives) are carrier forms already, not mined
phrases, and no mined phrase is credited singly — the composed
restriction is the union over passing phrases, priced as one delta.
Output: sentence-derive-20261213.json
"""
import duckdb, json, re, hashlib
from collections import defaultdict

import os, sys
R = os.environ.get('SD_R', '.'); S = os.environ.get('SD_S', R)
con = duckdb.connect()
gold = json.load(open(f'{R}/gold_ir.json'))
ff = json.load(open(f'{R}/fn_features.json')); drawn = ff['drawn']
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
def split(doc): return 'DEV' if int(hashlib.md5(('lane14-sep-split:'+doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}
def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r); return m.group(1) if m else r
def claiming_records(d):
    rs = doc_records.get(d, set())
    return {r for r in rs if r in POS or r in D1_POS or r == 'P-05::tier0-control'}
def claiming_forms(d): return {form_of(r) for r in claiming_records(d)}

# frontier: variant A is packet-1 restricted; its saved claimed set already
# encodes F5/F13 restrictions. Sole-fence + pattern vetoes apply on top
# using baseline form sets (as struck in packet 2's account).
varA = set(json.load(open(f'{R}/composition-claimed-20261213.json'))['variantA'])
sp = json.load(open(f'{R}/shared-patterns-20261213.json'))
veto_pats = {frozenset(v['pattern']) for v in sp['veto_candidates']}
def sole_fence(claimed):
    out = set()
    for d in claimed:
        fs = claiming_forms(d)
        if len(fs) == 1:
            f = next(iter(fs)); rs = doc_records.get(d, set())
            if f == 'D3-F2/F18' and F25 in rs: continue
            if f == 'D3-F16' and F25 in rs: continue
            if f == 'D1-F5' and not (rs & F4): continue
            if f == 'D1-F13' and not (rs & F4): continue
        out.add(d)
    return out
frontier = {d for d in sole_fence(varA) if frozenset(claiming_forms(d)) not in veto_pats}
ftp = len(frontier & gold_active); ffp = len(frontier - gold_active)
print('frontier:', ftp, 'TP /', ffp, 'FP (expect 457/169)', flush=True)

# carrying units with text, from every collection fn_features used
def pq(p): return f"read_parquet('{p}')"
def glob(base, kind): return f"read_parquet('{base}/*--postings--delta-*-{kind}.parquet', union_by_name=true)" if kind else f"read_parquet('{base}/*--postings--delta-*.parquet', union_by_name=true)"
import glob as _globmod
def files(pattern): return [pq(p) for p in sorted(_globmod.glob(pattern))]
sources = [pq(f'{S}/srcs/{n}') for n in json.load(open(f'{R}/batch_manifest.json'))]
STOP = set('the a an and or of to in for on at by with as is are was were be been it its this that these those from not no'.split())
def phrases(text):
    toks = [t for t in re.findall(r"[a-z][a-z\-']+", text.lower())]
    out = set()
    for t in toks:
        if len(t) >= 3 and t not in STOP: out.add(t)
    for a, b in zip(toks, toks[1:]):
        if a not in STOP and b not in STOP and len(a) >= 3 and len(b) >= 3: out.add(f'{a} {b}')
    return out
con.execute("SET memory_limit='8GB'"); con.execute("SET threads=8")
doc_phr = defaultdict(set)
CACHE = f'{R}/cache-in.json'; CACHE_OUT = f'{R}/cache-out.json'
done_sources = set()
if __import__('os').path.exists(CACHE):
    _c = json.load(open(CACHE))
    for d, ps in _c.get('phrases', {}).items(): doc_phr[d] = set(ps)
    done_sources = set(_c.get('done_sources', []))
    print('phrase cache loaded:', len(doc_phr), 'docs;', len(done_sources), 'sources done', flush=True)
    sources = [s for s in sources if s not in done_sources]
claim_map = {d: claiming_records(d) for d in frontier}
for src in sources:
    try:
        cur = con.execute(f"SELECT record_id, doc_id, unit_text FROM {src} WHERE doc_id IN (SELECT unnest(?))", [sorted(frontier)])
        while True:
            rows = cur.fetchmany(2000)
            if not rows: break
            for rid, d, txt in rows:
                if txt and rid in claim_map.get(d, ()): doc_phr[d] |= phrases(txt)
    except Exception as e:
        print('src ERR', str(e)[:100], flush=True); continue
    print('src done; docs with phrases so far:', len(doc_phr), flush=True)
    done_sources.add(src)
    json.dump({'done_sources': sorted(done_sources), 'phrases': {d: sorted(ps) for d, ps in doc_phr.items()}}, open(CACHE_OUT, 'w'))
if os.environ.get('SD_HARVEST_ONLY'):
    print('HARVEST DONE', flush=True); sys.exit(0)
for d in frontier: doc_phr.setdefault(d, set())
print('frontier docs with carrying units:', sum(1 for d in frontier if doc_phr[d]), 'of', len(frontier), flush=True)
if sources: json.dump({'done_sources': sorted(done_sources), 'phrases': {d: sorted(ps) for d, ps in doc_phr.items()}}, open(CACHE_OUT, 'w'))

def price(docs_present):
    out = {}
    for part in ['DEV', 'OOS', 'ALL']:
        s = [d for d in docs_present if part == 'ALL' or split(d) == part]
        tp = sum(1 for d in s if d in gold_active); out[part] = (tp, len(s)-tp)
    return out
all_phr = defaultdict(set)
for d, ps in doc_phr.items():
    for p in ps: all_phr[p].add(d)
restr, veto = [], []
for p, ds in all_phr.items():
    if len(ds) < 5: continue
    pr = price(ds)
    (dtp, dfp), (otp, ofp), (atp, afp) = pr['DEV'], pr['OOS'], pr['ALL']
    if atp >= 8 and dtp+dfp and otp+ofp and dtp/(dtp+dfp) >= 0.9 and otp/(otp+ofp) >= 0.9:
        restr.append({'phrase': p, 'dev': pr['DEV'], 'oos': pr['OOS'], 'all': pr['ALL']})
    if afp >= 4 and atp <= max(1, afp//9) and dtp <= max(1, dfp//9) and otp <= max(1, ofp//9):
        veto.append({'phrase': p, 'dev': pr['DEV'], 'oos': pr['OOS'], 'all': pr['ALL']})
print('restriction candidates passing:', len(restr), '| veto candidates passing:', len(veto), flush=True)
for r in sorted(restr, key=lambda x: -x['all'][0])[:15]: print('  RESTR', r, flush=True)
for r in sorted(veto, key=lambda x: -x['all'][1])[:15]: print('  VETO', r, flush=True)

def score(c):
    tp = len(c & gold_active); fp = len(c - gold_active); fn = len(gold_active - c)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'P': round(tp/(tp+fp), 4) if tp+fp else None, 'R': round(tp/(tp+fn), 4)}

def score(c):
    tp = len(c & gold_active); fp = len(c - gold_active); fn = len(gold_active - c)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'P': round(tp/(tp+fp), 4) if tp+fp else None, 'R': round(tp/(tp+fn), 4)}
def score_split(c, part):
    gold_p = {d for d in gold_active if split(d) == part}
    s = {d for d in c if split(d) == part}
    tp = len(s & gold_p); fp = len(s - gold_p); fn = len(gold_p - s)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'P': round(tp/(tp+fp), 4) if tp+fp else None, 'R': round(tp/(tp+fn), 4)}
def derive(min_tp):
    dev_frontier = {d for d in frontier if split(d) == 'DEV'}
    cands = []
    for r in restr:
        dtp, dfp = r['dev']
        docs_dev = all_phr[r['phrase']] & dev_frontier
        if len(docs_dev) >= 5 and dtp >= min_tp and (dtp + dfp) and dtp / (dtp + dfp) >= 0.9:
            cands.append(r)
    cands.sort(key=lambda r: (-(r['dev'][0] / max(1, r['dev'][0] + r['dev'][1])), -r['dev'][0]))
    admitted, cur_docs, cur = [], set(), score_split(dev_frontier, 'DEV')
    for r in cands:
        trial = cur_docs | (all_phr[r['phrase']] & dev_frontier)
        s = score_split(trial, 'DEV')
        if s['P'] is not None and cur['P'] is not None and s['P'] >= cur['P']:
            admitted.append(r['phrase']); cur_docs, cur = trial, s
    return admitted

# The veto's office against the floor-15 restriction cell.
base = derive(15)
base_docs = set().union(*[all_phr[p] for p in base]) if base else set()
zero_veto = [r['phrase'] for r in veto if r['all'][0] == 0]
v_docs = set().union(*[all_phr[p] for p in zero_veto]) if zero_veto else set()
a = (frontier & base_docs) - v_docs
b = (frontier - v_docs) & base_docs
print('VETO15 base phrases:', len(base), '| zero-contact veto:', len(zero_veto), flush=True)
print('VETO15 base-only ALL:', score(frontier & base_docs), '| OOS:', score_split(frontier & base_docs, 'OOS'), flush=True)
print('VETO15 restrict-then-veto ALL:', score(a), '| OOS:', score_split(a, 'OOS'), flush=True)
print('VETO15 veto-then-restrict ALL:', score(b), '| OOS:', score_split(b, 'OOS'), flush=True)
import json as _json
# === SINGLE-NEG-CLAUSE LOO DROP PRICING (exe-neg-clause-loo) ===
# Neg-clause population on our frame: the battery carries
# zero boolean-NOT clauses (censused at authoring); the
# claim-level negs are the composed cell's zero-contact
# veto phrases and (via the trim sidecar, when it stands)
# the pattern cell. Each clause is dropped singly and the
# decision-layer composed faces re-priced: core, and
# core + tier2 at k in {1,2,3} (floor-8 evidence counts).
comp = json.load(open(f'{R}/composition-claimed-20261213.json'))
gated = set(comp['gated'])
core = set(a) & gated
base8 = derive(8)
b8_docs = {p: all_phr[p] for p in base8}
rem = gated - core
cnt = {d: sum(1 for p in base8 if d in b8_docs[p]) for d in rem}

def faces(c):
    return {'DEV': score_split(c, 'DEV'), 'OOS': score_split(c, 'OOS'),
            'ALL': score(c)}

def composed(core_set, k):
    return core_set | {d for d in rem if cnt[d] >= k}

def pareto(before, after):
    if after['ALL']['tp'] <= before['ALL']['tp'] or after['ALL']['fp'] != before['ALL']['fp']:
        return False
    return all(after[h]['tp'] >= before[h]['tp'] and after[h]['fp'] <= before[h]['fp']
               for h in ('DEV', 'OOS'))

out = {'basis': 'per-clause LOO drops over the decision layer\'s neg '
                'clauses (zero-contact veto phrases; pattern cell via '
                'the trim sidecar when present); battery NOT census = 0; '
                'pure-Pareto = +TP/+0 FP on ALL with no half worse',
       'base': {'core': faces(core),
                **{f'core+k{k}': faces(composed(core, k)) for k in (1, 2, 3)}},
       'veto_drops': {}, 'pattern_drop': None}
base_core = out['base']['core']
base_tiers = {k: out['base'][f'core+k{k}'] for k in (1, 2, 3)}
for p in zero_veto:
    core_p = ((frontier & base_docs) - (v_docs - all_phr[p])) & gated
    entry = {'core': faces(core_p)}
    entry['pareto_core'] = pareto(base_core, entry['core'])
    for k in (1, 2, 3):
        f = faces(composed(core_p, k))
        entry[f'core+k{k}'] = f
        entry[f'pareto_k{k}'] = pareto(base_tiers[k], f)
    out['veto_drops'][p] = entry
    print('DROP veto', p, entry['core'], 'pareto:', entry['pareto_core'], flush=True)
sidecar_p = f'{S}/trim-sidecar.json'
if os.path.exists(sidecar_p):
    sc = json.load(open(sidecar_p))
    pat = set(sc.get('pattern_cell_excluded', []))
    # the pattern clause's drop returns its excluded docs
    # to the trimmed tiers; priced here on the core face
    # as the clause's standalone LOO against gated
    out['pattern_drop'] = {'excluded_docs': len(pat & gated),
                           'note': 'drop face composes in the decision '
                                   'harness tiers_trimmed read; the clause '
                                   'was adopted OOS-clean, its drop is '
                                   'priced for symmetry of the census'}
json.dump(out, open(f'{R}/neg-clause-loo-20261217.json', 'w'), indent=1)
print('saved neg-clause-loo-20261217.json', flush=True)
