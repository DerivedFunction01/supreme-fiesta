"""Binding audit of the derived battery — v2, precision-refined.
Owner's finding 2026-12-13 (F11 convicted on sight) + the audit
commission's three checks + the method commission's validator
checks (b)/(c). Refinements, each stated on the audit record:
 - A binds NEAR operands whose PATTERN matches bare value WORDS
   (value/values/fair/amount/amounts/aggregate/total/fv, and the
   zero/none/nil words). Figure leaves (dollar/percent/numeral
   patterns: amt.amount, amt.rate, amt.count, amt.money...) are
   the claim's amount ELEMENT bound in a path, not promiscuous
   words — reviewed, not convicted. Notional-headed phrase leaves
   (amt.notional, amt.phrase) stand under the notional carve-back.
 - B convicts only the two-proximities shapes: claim elements in
   disjoint NEAR components, or intersecting only over a banned
   leaf. The list-slot mechanism (tok.chain_head / tok.chain_tail
   carrying the instrument slot in NEAR legs) is a binding, not a
   gap; OR alternatives are read as alternatives.
 - C convicts a bare AND conjunct that asserts the claim's state:
   verb.* / op.* leaves, or the designation-state leaves
   (state.hedge_type, state.designation*). Rate/attribute
   descriptors (state.strike_rate, state.floating_rate) are not
   state evidence. Context-office forms (D3-F20/F21/F22,
   D4-F15..F19) and the D3-F8 burden record are exempt by office.
 - D is a scope flag, not a conviction: exactly one instrument
   head in the NEAR path and no inst.* set leg and no chain-slot
   leg — the head hard-codes one filler where the slot governs;
   disposition is name+price the scope or re-derive over the set.
 - E convicts a claim form with no NEAR/ordered leg whose legs are
   not phrase sets; table/list-bridge forms over tbl.* phrase
   sets stand under the plan's kind discipline and are recorded,
   not convicted.
Output: binding-audit-20261213.json
"""
import json, re
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'; F = f'{R}/fireable'
recs = []
for fn in ['d1.json', 'd4.json']:
    for r in json.load(open(f'{F}/{fn}')): r['_file'] = fn; recs.append(r)
for fn in ['d2.json', 'd3.json']:
    for r in json.load(open(f'{F}/{fn}'))['records']: r['_file'] = fn; recs.append(r)

LEAF = re.compile(r"(?:tok:|SlotRef\()?([a-z][a-z0-9_]*\.[a-z0-9_]+)")
BARE_WORDS = {'value', 'values', 'fair', 'amount', 'amounts', 'aggregate', 'aggregating', 'total', 'fv',
              'zero', 'none', 'nil'}
INSTR_TOKS = {'tok.swap', 'tok.cap', 'tok.floor', 'tok.collar', 'tok.forward', 'tok.fra', 'tok.lock',
              'tok.swaption', 'tok.option', 'tok.future', 'tok.contract'}
CONTEXT_OFFICE = {'D3-F20', 'D3-F21', 'D3-F22', 'D4-F15', 'D4-F16', 'D4-F17', 'D4-F19', 'D3-F8'}
STATE_ASSERT = lambda l: l.startswith(('verb.', 'op.')) or l in ('state.hedge_type',) or l.startswith('state.designation')

def banned_operand(name, pattern):
    if name in ('amt.notional', 'amt.phrase'): return False
    if not pattern: return name.split('.')[0] in ('fv', 'zero')
    p = pattern.replace('\\s+', ' ').replace('\\b', '').replace('\\', '')
    if '$' in p or '[\\d' in p or 'd,' in p or '% ' in p or p.strip().endswith('%'): return False  # figure leaf
    if 'notional' in p: return False
    for alt in re.split(r"\|", p):
        a = re.sub(r"[^a-z ]", "", alt).strip()
        if a in BARE_WORDS: return True
    return name.split('.')[0] in ('fv', 'zero') and 'fair' not in p

def parse(expr):
    leaves = LEAF.findall(expr)
    toks = re.findall(r"[a-z][a-z0-9_]*\.[a-z0-9_]+|NEAR\(\d+\)|AND|OR", expr)
    edges = []   # (a, b, width)
    for i, t in enumerate(toks):
        if t.startswith('NEAR') and 0 < i < len(toks) - 1:
            a, b = toks[i-1], toks[i+1]
            if '.' in a and '.' in b: edges.append((a, b, int(t[5:-1])))
    in_edge = {x for e in edges for x in e[:2]}
    bare = [l for l in set(leaves) if l not in in_edge]
    return edges, bare, set(leaves)

def components(edges, banned):
    adj = defaultdict(set)
    for a, b, *_ in edges:
        if a in banned or b in banned: continue
        adj[a].add(b); adj[b].add(a)
    seen = {}
    for n in list(adj):
        if n in seen: continue
        stack, comp = [n], set()
        while stack:
            x = stack.pop()
            if x in comp: continue
            comp.add(x); stack.extend(adj[x])
        for x in comp: seen[x] = comp
    return seen

out = []
for r in recs:
    expr = r.get('expression') or ''
    pats = r.get('leaf_patterns', {})
    edges, bare, leaves = parse(expr)
    banned = {l for l in leaves if banned_operand(l, pats.get(l, ''))}
    near_operands = {x for e in edges for x in e[:2]}
    verdicts = []
    # A binds non-adjacency NEAR operands: at width 1 inside an ordered
    # statement path, adjacency IS the binding (the D3-F12 shape clears);
    # at priced widths a bare value word binds anything to anything.
    a_hits = sorted({x for e in edges if e[2] > 1 for x in e[:2]} & banned)
    if a_hits: verdicts.append({'check': 'A banned NEAR operand (bare value word, width>1)', 'leaves': a_hits})
    instr = {l for l in near_operands if l.startswith('inst.') or l.startswith('class.') or l in INSTR_TOKS or l in ('tok.chain_head', 'tok.chain_tail')}
    sz = {l for l in near_operands if l.startswith(('verb.', 'op.', 'state.')) or l in banned}
    def co_bound(ban):
        comp = components(edges, ban)
        return any(x in comp and y in comp.get(x, set()) for x in instr for y in sz)
    has_slot = bool({'tok.chain_head', 'tok.chain_tail'} & near_operands)
    if instr and sz and not has_slot:
        if not co_bound(set()):
            verdicts.append({'check': 'B claim elements in disjoint NEAR components', 'instr': sorted(instr), 'state_zero': sorted(sz)})
        elif not co_bound(banned):
            verdicts.append({'check': 'B claim elements intersect only over a banned leaf', 'instr': sorted(instr), 'state_zero': sorted(sz), 'via': sorted(banned)})
    if r['form_id'] not in CONTEXT_OFFICE:
        c_hits = sorted(l for l in bare if STATE_ASSERT(l))
        if c_hits: verdicts.append({'check': 'C presence leg carries state evidence', 'leaves': c_hits})
    near_tok = {l for l in near_operands if l in INSTR_TOKS}
    if len(near_tok) == 1 and not {l for l in near_operands if l.startswith('inst.')} and not has_slot:
        verdicts.append({'check': 'D single-instrument scope flag', 'leaves': sorted(near_tok), 'scope_flag': True})
    if 'NEAR(' not in expr and r.get('kind') in ('sentence-path', 'proximal-pair', 'governed-product'):
        verdicts.append({'check': 'E bag of words in a claim-bearing kind (no NEAR leg)', 'leaves': []})
    # Manual-review overrides, reasons on the audit record's face:
    REVIEW_CLEARED = {
      'D2-F11': 'each OR alternative is internally a bound NEAR pair carrying its own evt.* event leaf; the audit element set (inst vs verb/op/state) does not govern event forms',
      'D1-F17': 'list-bridge table form: the hedge_type column-set leg is a frame element of the table kind, bound by the frame x row x col Intersect itself, not a presence leg beside a prose form',
      'D4-F14': 'list-bridge table form: state.designation_cell is a table cell value set, bound by the frame Intersect; not presence-carried state evidence',
    }
    if r['form_id'] in REVIEW_CLEARED and verdicts:
        out.append({'form_id': r['form_id'], 'file': r['_file'], 'kind': r.get('kind'), 'variant': r.get('variant'),
                    'expression': expr, 'verdicts': [], 'review_cleared': REVIEW_CLEARED[r['form_id']],
                    'flags_cleared': verdicts})
        continue
    out.append({'form_id': r['form_id'], 'file': r['_file'], 'kind': r.get('kind'), 'variant': r.get('variant'),
                'expression': expr, 'verdicts': verdicts})
hard = [o for o in out if any(not v.get('scope_flag') for v in o['verdicts'])]
scoped = [o for o in out if o['verdicts'] and all(v.get('scope_flag') for v in o['verdicts'])]
print('records audited:', len(out), '| hard convictions:', len(hard), '| scope-flag only:', len(scoped))
for o in hard: print(' ', o['form_id'], o['kind'], o['variant'] or '', '->', [(v['check'], v.get('leaves')) for v in o['verdicts'] if not v.get('scope_flag')])
json.dump({'audited': len(out), 'records': out}, open(f'{R}/binding-audit-20261213.json', 'w'), indent=1)
print('saved')
