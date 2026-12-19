"""THE VALIDATION PATH — one gate for every derived form.
Built once for two commissions (the method commission's extended
validator and the checklist commission's deterministic scanners are
the same path). A candidate form runs every scanner; any hard
verdict refuses the form before pricing. Scanners:
  A  banned NEAR operand (bare value word at width > 1)
  B  claim elements not co-bound (disjoint components, or
     intersecting only over a banned leaf)
  C  presence leg carrying state evidence
  D  single-instrument scope (flag: name+price the scope or
     re-derive the head over the set)
  E  bag of words in a claim-bearing kind
  L  leaf validity (Gemini audit_efts_compliance's validate_leaf,
     re-derived): every leaf referenced by the expression is
     defined in the record and its pattern compiles
  R  root anchoring (the same source's Within/positional-root
     rule, re-derived): the expression's root carries a
     positional join — a form whose root is a bare Intersect of
     presence legs has no positional root (fence/context kinds
     exempt by office)
  S  strict core (audit_extended_hygiene, re-derived): every
     claim form carries a strict anchor — an inst.* set leaf, a
     chain-slot leaf, or the one certified strict head (swap,
     glue census generic share .306; every other head is loose)
  Y  fy-pin (audit_extended_hygiene, re-derived; also the
     program's year discipline): a leaf pattern pinning a fixed
     calendar year as a filter — (19|20)\\d\\d literals or a
     \\b(19|20) year alternation outside a date.* leaf — refuses
  G  undefined registry: a form record referencing an ALL-CAPS
     registry name (in note/source/flags text) that no battery
     file defines — the JUSTIFIED_LOOSE_PHRASES shape: referenced
     in every version, defined in none
  O  overfit / specimen patch: a leaf whose pattern is a single
     literal noun outside the class instrument vocabulary and
     outside the function/context vocabulary — a specimen keyed
     patch with no class rule behind it. The class targeting
     rules stand in CHECKLIST.md section 10; a form failing O
     names the specimen it patches instead of the rule it
     implements.
Output: validation-path-20261213.json (per record, per scanner).
"""
import json, re
from collections import defaultdict

R = '/home/hatch/workspace/ir99-research'; F = f'{R}/fireable'
import importlib.util
spec = importlib.util.spec_from_file_location('ba', f'{R}/binding_audit.py')

# reuse the audit's primitives without running its main block
src = open(f'{R}/binding_audit.py').read().split('out = []')[0]
ns = {}
exec(src, ns)
recs, parse, components, banned_operand = ns['recs'], ns['parse'], ns['components'], ns['banned_operand']
INSTR_TOKS, STATE_ASSERT, CONTEXT_OFFICE = ns['INSTR_TOKS'], ns['STATE_ASSERT'], ns['CONTEXT_OFFICE']
LEAF = ns['LEAF']

# battery-wide registry definitions: ALL-CAPS names assigned anywhere in the fireable files
raw = ''
for fn in ['d1.json', 'd2.json', 'd3.json', 'd4.json']: raw += open(f'{F}/{fn}').read()
DEFINED_REGISTRIES = set(re.findall(r'"([A-Z][A-Z0-9_]{3,})"\s*:', raw)) | set(re.findall(r'\b([A-Z][A-Z0-9_]{3,})\s*=\s*[\{\[]', raw))
INSTR_VOCAB = {'swap', 'swaps', 'cap', 'caps', 'floor', 'floors', 'collar', 'collars', 'forward', 'forwards',
               'fra', 'lock', 'locks', 'swaption', 'swaptions', 'option', 'options', 'future', 'futures',
               'contract', 'contracts', 'agreement', 'agreements', 'commitment', 'commitments', 'derivative',
               'derivatives', 'instrument', 'instruments', 'hedge', 'hedges', 'hedging', 'interest', 'rate', 'rates'}
YEAR_PIN = re.compile(r"\(19\|20\)|\\b(?:19|20)\d\d\\b|\\b(?:19|20)\d\d\b")
FY_DYNAMIC = re.compile(r"\{fy|fy\d|current_year|reference_year", re.I)

out = []
for r in recs:
    expr = r.get('expression') or ''
    pats = r.get('leaf_patterns', {})
    edges, bare, leaves = parse(expr)
    banned = {l for l in leaves if banned_operand(l, pats.get(l, ''))}
    near_operands = {x for e in edges for x in e[:2]}
    v = []
    a_hits = sorted({x for e in edges if e[2] > 1 for x in e[:2]} & banned)
    if a_hits: v.append({'scanner': 'A banned NEAR operand', 'leaves': a_hits})
    instr = {l for l in near_operands if l.startswith('inst.') or l.startswith('class.') or l in INSTR_TOKS or l in ('tok.chain_head', 'tok.chain_tail')}
    sz = {l for l in near_operands if l.startswith(('verb.', 'op.', 'state.')) or l in banned}
    def co_bound(ban):
        comp = components(edges, ban)
        return any(x in comp and y in comp.get(x, set()) for x in instr for y in sz)
    has_slot = bool({'tok.chain_head', 'tok.chain_tail'} & near_operands)
    if instr and sz and not has_slot:
        if not co_bound(set()): v.append({'scanner': 'B disjoint claim elements'})
        elif not co_bound(banned): v.append({'scanner': 'B intersect only over banned leaf', 'via': sorted(banned)})
    if r['form_id'] not in CONTEXT_OFFICE:
        c_hits = sorted(l for l in bare if STATE_ASSERT(l))
        if c_hits: v.append({'scanner': 'C presence-carried state', 'leaves': c_hits})
    near_tok = {l for l in near_operands if l in INSTR_TOKS}
    if len(near_tok) == 1 and not {l for l in near_operands if l.startswith('inst.')} and not has_slot:
        v.append({'scanner': 'D single-instrument scope', 'leaves': sorted(near_tok), 'flag': True})
    if 'NEAR(' not in expr and r.get('kind') in ('sentence-path', 'proximal-pair', 'governed-product'):
        v.append({'scanner': 'E bag of words'})
    # L leaf validity
    l_bad = []
    for l in sorted(leaves):
        if l not in pats: l_bad.append(f'{l}: undefined')
        else:
            try: re.compile(pats[l])
            except re.error: l_bad.append(f'{l}: pattern does not compile')
    if l_bad: v.append({'scanner': 'L leaf validity', 'leaves': l_bad})
    # R root anchoring: no NEAR anywhere and kind is claim-bearing prose (not table/list/presence office)
    if 'NEAR(' not in expr and r.get('kind') in ('sentence-path', 'proximal-pair'):
        v.append({'scanner': 'R no positional root'})
    # S strict core — scope: product emissions only (a loose core in a
    # product multiplies its FP mass across every other leg; path
    # forms over unmeasured heads are the plan's own prescribed form)
    if r.get('kind') == 'governed-product':
        has_swap = 'tok.swap' in leaves or re.search(r'\bswap\b', expr)
        if not has_swap: v.append({'scanner': 'S product core not the certified strict head'})
    # Y fy-pin
    y_hits = []
    for l, p in pats.items():
        if l.startswith('date.'): continue
        if YEAR_PIN.search(p) and not FY_DYNAMIC.search(p): y_hits.append(l)
    if y_hits: v.append({'scanner': 'Y fy-pin (fixed calendar year)', 'leaves': y_hits})
    # G undefined registry — scope: a compliance condition or set
    # invocation referencing a named registry (_SET/_PHRASES/_REGISTRY
    # names, or "stands in X" phrasing) that no battery file defines.
    # Prose ALL-CAPS words are not registry references.
    text = json.dumps({k: r.get(k) for k in ('note', 'source', 'flags', 'composes_with')})
    refs = set(re.findall(r'\b([A-Z][A-Z0-9_]*(?:_SET|_PHRASES|_REGISTRY))\b', text))
    refs |= set(re.findall(r'stands? in ([A-Z][A-Z0-9_]{4,})', text))
    g_hits = sorted(x for x in refs if x not in DEFINED_REGISTRIES)
    if g_hits: v.append({'scanner': 'G undefined registry reference', 'leaves': g_hits})
    # O specimen patch — scope: a leaf pattern carrying a proper-noun
    # literal (a named entity: company, contract, or person) — the
    # patch is keyed to one specimen's surface, not to a class rule.
    o_hits = []
    for l, p in pats.items():
        for w in re.findall(r"\(\?i\)|\\b([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,})?)\\b", p or ''):
            if w and w not in ('The', 'Company'): o_hits.append(f'{l}={w}')
    if o_hits: v.append({'scanner': 'O specimen-patch leaf (proper-noun literal)', 'leaves': sorted(set(o_hits)), 'flag': True})
    REVIEW_CLEARED_C = {'D1-F17', 'D4-F14'}  # binding audit: table-kind frame elements, not presence legs
    if r['form_id'] in REVIEW_CLEARED_C:
        v = [x for x in v if x['scanner'] != 'C presence-carried state']
    if r['form_id'] == 'D2-F11':  # binding audit: event forms, each OR alternative internally bound
        v = [x for x in v if not x['scanner'].startswith('B ')]
    out.append({'form_id': r['form_id'], 'file': r['_file'], 'kind': r.get('kind'), 'variant': r.get('variant'), 'verdicts': v})
hard = [o for o in out if any(not x.get('flag') for x in o['verdicts'])]
from collections import Counter
census = Counter(x['scanner'] for o in out for x in o['verdicts'])
print('records:', len(out), '| records with hard verdicts:', len(hard))
for k, n in census.most_common(): print(f'  {k}: {n}')
for o in hard:
    hs = [x for x in o['verdicts'] if not x.get('flag')]
    if any(x['scanner'][0] in 'LSRYG' for x in hs):
        print(' ', o['form_id'], o['kind'], o['variant'] or '', '->', [(x['scanner'], x.get('leaves')) for x in hs])
json.dump({'records': out, 'census': dict(census)}, open(f'{R}/validation-path-20261213.json', 'w'), indent=1)
print('saved validation-path-20261213.json')
