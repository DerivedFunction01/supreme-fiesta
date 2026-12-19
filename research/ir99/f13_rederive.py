"""D1-F13 re-derived: the designation state bound into the path.
Standing form (audit conviction C): the instrument alternation
chain AND verb.designate AND state.hedge_type — the state rides
two bare presence conjuncts. Standing drawn-face face: 418 docs
carrying the record on posting-presence; the form's gross face
303 TP / 115 FP (P .7249) per the audit's record-level count.
Re-derived form, from the designated-form fixture sentences
("interest rate swaps designated as cash flow hedges"): the
designate verb binds to the instrument head inside the unit —
head span within NEAR(W) of a verb.designate span, and the
designate span within NEAR(2) of a state.hedge_type span — one
span path: head — designate — hedge_type. Priced at W in
{2, 4, 6, 10} over the in-hand d1 legs for record D1-F13
(posting-presence hit model, as everywhere). Also re-prices the
packet-1 separator restriction inside the re-derived claim, and
strikes the post-audit frontier with re-derived F13 re-entered.
Output: f13-rederive-20261213.json
"""
import duckdb, json, re, hashlib
from collections import defaultdict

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
def gate(c):
    out = {}
    for part in ('DEV', 'OOS'):
        s = {d for d in c if split(d) == part}
        tp = len(s & gold_active); fp = len(s - gold_active)
        out[part] = (tp, fp, round(tp/(tp+fp), 4) if tp+fp else None)
    return out

legs = con.execute(f"""SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id, start_tok, end_tok, lower(text) AS txt
FROM read_parquet('{S}/collections/d1-refire-T010000Z/products/*--postings--delta-D1-F13-legs.parquet', union_by_name=true)
WHERE doc_id IN (SELECT unnest(?))""", [sorted(drawn)]).fetchall()
units = defaultdict(list)
for d, si, a, b, leaf, s, e, txt in legs: units[(d, si, a, b)].append((leaf, s, e, txt.strip('.,;:()')))
print('F13 units:', len(units), flush=True)
HEAD = {'tok.swap', 'tok.cap', 'tok.floor', 'tok.collar', 'tok.lock', 'tok.fra', 'tok.swaption'}
def gap(s1, e1, s2, e2): return max(s2 - e1, s1 - e2)
def head_spans(spans):
    # instrument head evidence: interest-rate-core adjacency, basis/treasury/forward shapes, or a bare head token
    out = []
    rates = [(s, e) for (l, s, e, t) in spans if l == 'tok.rate']
    for (l, s, e, t) in spans:
        if l in HEAD: out.append((s, e))
        if l == 'tok.chain_tail' and t in ('swaps', 'swap', 'caps', 'cap', 'floors', 'floor', 'collars', 'collar', 'locks', 'lock'):
            if any(gap(s, e, rs, re_) <= 1 for (rs, re_) in rates): out.append((s, e))
    return out
standing = {d for d in drawn if 'D1-F13' in doc_records.get(d, set())}
print('standing F13 (posting-presence):', len(standing), score(standing), flush=True)
results = {}
for W in (2, 4, 6, 10):
    docs = set()
    for (d, si, a, b), spans in units.items():
        hs = head_spans(spans)
        if not hs: continue
        des = [(s, e) for (l, s, e, t) in spans if l == 'verb.designate']
        ht = [(s, e) for (l, s, e, t) in spans if l == 'state.hedge_type']
        if not des or not ht: continue
        if any(gap(hs_, he, ds, de) <= W and gap(ds, de, ts, te) <= 2 for (hs_, he) in hs for (ds, de) in des for (ts, te) in ht):
            docs.add(d)
    results[W] = docs
    print(f're-derived W={W}:', len(docs), score(docs), gate(docs), flush=True)
# packet-1 separators re-priced inside the W=6 claim
PASS13 = [('tok.commitment',), ('verb.receive', 'tok.fixed'), ('tok.fixed',), ('verb.receive',)]
all_legs = con.execute(f"""SELECT doc_id, sentence_index, unit_start_tok, unit_end_tok, leaf_id
FROM read_parquet('{S}/collections/d1-refire-T010000Z/products/*--postings--delta-*-legs.parquet', union_by_name=true)
WHERE doc_id IN (SELECT unnest(?))""", [sorted(drawn)]).fetchall()
unit_leaf = defaultdict(set)
for d, si, a, b, leaf in all_legs: unit_leaf[d].add(leaf)
for W in (4, 6):
    docs = results[W]
    keep = {d for d in docs if any(all(l in unit_leaf[d] for l in cand) for cand in PASS13)}
    print(f'W={W} + packet-1 restriction:', len(keep), score(keep), gate(keep), flush=True)
    results[f'{W}r'] = keep
json.dump({'standing': score(standing), 'rederived': {str(w): score(results[w]) for w in (2, 4, 6, 10)},
           'rederived_gates': {str(w): gate(results[w]) for w in (2, 4, 6, 10)},
           'restricted': {k: score(results[k]) for k in ('4r', '6r')},
           'docs': {str(w): sorted(results[w]) for w in (2, 4, 6, 10)}, 'docs_r': {k: sorted(results[k]) for k in ('4r', '6r')}},
          open(f'{R}/f13-rederive-20261213.json', 'w'), indent=1)
print('saved')
