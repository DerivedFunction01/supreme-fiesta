"""D1-F5 re-derived under the sentence -> template -> query standard.
Hit model (the program's own, verified against fn_features.py):
a doc carries a form iff it has >=1 posting unit for the record;
the packet-1 restriction keeps the claim iff a passing separator
leaf appears in the carrier's units. The re-derived F5 is priced
on that same model, head-swap only: within F5's posting units, a
doc carries the head iff a unit's legs satisfy the head chain.
  orig head: interest NEAR(1) rate AND rate NEAR(1) swap
  re-derived head: interest NEAR(1) rate AND rate NEAR(1) <core>,
    core in {swap, cap, floor, collar, lock} (chain_tail spans
    bearing those texts), plus the forward-rate-agreement shape.
The swap-only head's FN cost is the TP mass the set head recovers.
Frontier delta: the post-audit composition (convicted forms
removed) with F5's claim swapped orig -> re-derived, gross and
packet-1-restricted. No new fire.
Output: f5-rederive-20261213.json
"""
import duckdb, json, re, hashlib
from collections import defaultdict, Counter

R = '/home/hatch/workspace/ir99-research'; S = '/home/hatch/workspace/scratch-phase3-duckdb'
con = duckdb.connect(); con.execute("SET memory_limit='1500MB'"); con.execute("SET threads=1")
con.execute("ATTACH '/home/hatch/workspace/derivative-user-lifecycle/register/register.duckdb' AS reg (READ_ONLY)")
gold = dict(con.execute("SELECT cik||'_'||fiscal_year, state FROM reg.current_state WHERE risk_class='ir'").fetchall())
ff = json.load(open(f'{R}/fn_features.json')); drawn = set(ff['drawn'])
doc_records = {d: set(rs) for d, rs in ff['doc_records'].items()}
gold_active = {d for d in drawn if gold.get(d) == 'ACTIVE_YE'}
def split(doc): return 'DEV' if int(hashlib.md5(('lane14-sep-split:'+doc).encode()).hexdigest(), 16) % 2 == 0 else 'OOS'
def score(c):
    tp = len(c & gold_active); fp = len(c - gold_active); fn = len(gold_active - c)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'P': round(tp/(tp+fp), 4) if tp+fp else None, 'R': round(tp/(tp+fn), 4)}

legs = con.execute(f"""SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id, start_tok, end_tok, lower(text) AS txt
FROM read_parquet('{S}/collections/d1-refire-T010000Z/products/*--postings--delta-D1-F5--pre133-legs.parquet', union_by_name=true)
WHERE doc_id IN (SELECT unnest(?))""", [sorted(drawn)]).fetchall()
units = defaultdict(list)
for d, si, a, b, leaf, s, e, txt in legs: units[(d, si, a, b)].append((leaf, s, e, txt.strip('.,;:()')))
unit_keys = list(units)
all_legs = con.execute(f"""SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id
FROM read_parquet('{S}/collections/d1-refire-T010000Z/products/*--postings--delta-*-legs.parquet', union_by_name=true)
WHERE doc_id IN (SELECT unnest(?))""", [sorted(drawn)]).fetchall()
pass_leaf = defaultdict(set)
key_set = set(unit_keys)
for d, si, a, b, leaf in all_legs:
    if leaf in ('tok.lock', 'tok.commitment', 'verb.receive', 'tok.treasury', 'tok.basis', 'tok.collar') and (d, si, a, b) in key_set:
        pass_leaf[d].add(leaf)
CORE = {'swap', 'swaps', 'cap', 'caps', 'floor', 'floors', 'collar', 'collars', 'lock', 'locks'}
PASS5 = {'tok.lock', 'tok.commitment', 'verb.receive', 'tok.treasury', 'tok.basis', 'tok.collar'}
def adj(spans, la, lb, w=1):
    return any(max(s2 - e1, s1 - e2) <= w for (l1, s1, e1, t1) in spans if l1 == la
               for (l2, s2, e2, t2) in spans if l2 == lb)
orig_docs, reder_docs, core_of = set(), set(), {}
for (d, si, a, b), spans in units.items():
    if not adj(spans, 'tok.interest', 'tok.rate'): continue
    rates = [(s, e) for (l, s, e, t) in spans if l == 'tok.rate']
    if adj(spans, 'tok.rate', 'tok.swap'): orig_docs.add(d)
    core = None
    for (l, s, e, t) in spans:
        if l in ('tok.swap', 'tok.chain_tail') and t in CORE and any(max(s - re_, rs - e) <= 1 for (rs, re_) in rates):
            core = t.rstrip('s'); break
    fwd = any(t == 'forward' and any(max(s2 - e, s - e2) <= 1 for (l2, s2, e2, t2) in spans if l2 == 'tok.rate')
              for (l, s, e, t) in spans if l == 'tok.chain_head') and adj(spans, 'tok.rate', 'tok.agreement')
    if fwd: core = core or 'forward'
    if core:
        reder_docs.add(d)
        if d not in orig_docs and d not in core_of: core_of[d] = core
standing = {d for d in drawn if 'D1-F5--pre133' in doc_records.get(d, set())}
print('standing F5 docs (posting-presence):', len(standing), score(standing), flush=True)
print('head-orig docs:', len(orig_docs), score(orig_docs), '| head-set docs:', len(reder_docs), score(reder_docs), flush=True)
gained = reder_docs - orig_docs; lost = orig_docs - reder_docs
print('gained by set head:', len(gained), score(gained), Counter(core_of[d] for d in gained), flush=True)
print('gained TP by core:', Counter(core_of[d] for d in gained if d in gold_active), flush=True)
restr_orig = {d for d in standing if pass_leaf[d]}; restr_reder = {d for d in (standing | reder_docs) if pass_leaf[d]}
print('restricted head-orig:', len(restr_orig), score(restr_orig), '| restricted head-set:', len(restr_reder), score(restr_reder), flush=True)

CONV = {'D3-F11', 'D1-F13', 'D1-F7', 'D1-F20', 'D3-F15'}
POS = {'D3-F1','D3-F2','D3-F6','D3-F10','D3-F11','D3-F12','D3-F14','D3-F15','D3-F16','D3-F19',
       'D3-F22','D3-F2--solely-hedging-variant','P-01','P-11'}
D1_POS = {r for rs in doc_records.values() for r in rs if r.startswith('D1-') and not r.startswith('D1-F25')}
N17 = 'D4-F18#17'; F25 = 'D1-F25--fas161'; F4 = {'D3-F4--plan-intend', 'D3-F4--seek'}
def form_of(r):
    if r in ('D3-F2', 'D3-F18') or r.startswith('D3-F2--'): return 'D3-F2/F18'
    m = re.match(r'(D[13]-F\d+)', r); return m.group(1) if m else r
def frontier(f5_gross, f5_restr):
    def claims(d, restricted):
        out = set()
        for r in doc_records.get(d, set()):
            if form_of(r) in CONV: continue
            if r == 'D1-F5--pre133':
                if d in (f5_restr if restricted else f5_gross): out.add('D1-F5')
                continue
            if r in POS or r in D1_POS or r == 'P-05::tier0-control': out.add(form_of(r))
        return out
    gated = {d for d in drawn if claims(d, False) and N17 in doc_records.get(d, set())}
    varA = {d for d in gated if claims(d, True)}
    fenced = set()
    for d in varA:
        fs = claims(d, True)
        if len(fs) == 1:
            f = next(iter(fs)); rs = doc_records.get(d, set())
            if f == 'D3-F2/F18' and F25 in rs: continue
            if f == 'D3-F16' and F25 in rs: continue
            if f == 'D1-F5' and not (rs & F4): continue
        fenced.add(d)
    pat = defaultdict(list)
    for d in fenced: pat[frozenset(claims(d, True))].append(d)
    veto = set()
    for p, ds in pat.items():
        if len(ds) < 4: continue
        halves = {}
        for part in ('DEV', 'OOS'):
            s = [x for x in ds if split(x) == part]
            t_ = sum(1 for x in s if x in gold_active); halves[part] = (t_, len(s) - t_)
        afp = halves['DEV'][1] + halves['OOS'][1]; atp = halves['DEV'][0] + halves['OOS'][0]
        if afp >= 4 and atp <= max(1, afp // 9) and halves['DEV'][0] <= max(1, halves['DEV'][1] // 9) and halves['OOS'][0] <= max(1, halves['OOS'][1] // 9): veto.add(p)
    front = {d for d in fenced if frozenset(claims(d, True)) not in veto}
    return {'gated': score(gated), 'varA': score(varA), 'fence': score(fenced), 'frontier': score(front)}
f_old = frontier(standing, restr_orig); f_new = frontier(standing | reder_docs, restr_reder)
print('frontier orig head:', f_old, flush=True)
print('frontier set head:', f_new, flush=True)
json.dump({'standing_posting_presence': score(standing), 'head_orig': score(orig_docs), 'head_set': score(reder_docs),
           'gained': score(gained), 'gained_by_core': dict(Counter(core_of[d] for d in gained)),
           'gained_tp_by_core': dict(Counter(core_of[d] for d in gained if d in gold_active)),
           'restricted_orig': score(restr_orig), 'restricted_set': score(restr_reder),
           'frontier_orig_head': f_old, 'frontier_set_head': f_new},
          open(f'{R}/f5-rederive-20261213.json', 'w'), indent=1)
print('saved')
