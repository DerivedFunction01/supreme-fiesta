#!/usr/bin/env python3
"""Counts-layer counting instrument — single-pass design.

Each document's text is tokenized ONCE and scanned ONCE against
the whole counted set: all class phrases, entity forms, and
special entries together, indexed by first token. The matching
rule's equivalences are compiled in as surface variants before
the pass (number forms on the head noun, the y/ies and irregular
plurals, the future/futures clause, the hedge-family derivations,
the soybeans singular, the special family's stemmed entries as
token-prefix forms); a variant tallies to its phrase. Documents
stream through one at a time; counts aggregate incrementally;
nothing corpus-scale is held — memory is the compiled index plus
one document's tokens and match spans.

Exclusions: entity-name spans (and the SEC's uncounted spans)
are collected in the same pass; a class occurrence overlapping
an entity span is suppressed in the per-document aggregation
step, and the span tallies to its entity instead.
"""
import json, re
from collections import Counter, defaultdict

TOKEN = re.compile(r"[A-Za-z][A-Za-z'\-]*|\d+")

IRREGULAR = {'index': ['indices', 'indexes'], 'basis': ['bases']}
HEDGE_FORMS = {'hedge': ['hedge', 'hedges', 'hedged', 'hedging']}

def plural_forms(word):
    out = {word}
    if word in IRREGULAR:
        out.update(IRREGULAR[word])
    elif word.endswith('y') and len(word) > 1 and word[-2] not in 'aeiou':
        out.add(word[:-1] + 'ies')
    elif word.endswith(('s', 'x', 'ch', 'sh')):
        out.add(word + 'es')
    else:
        out.add(word + 's')
    return out

def singular_forms(word):
    out = {word}
    if word.endswith('ies'):
        out.add(word[:-3] + 'y')
    if word.endswith('s'):
        out.add(word[:-1])
    return out

def variants(phrase):
    """Surface variants of one listed phrase, as token tuples."""
    toks = phrase.lower().split()
    forms = {tuple(toks)}
    # number equivalence: inflect the head (final) noun both ways
    head = toks[-1]
    alts = plural_forms(head) | singular_forms(head)
    for a in alts:
        forms.add(tuple(toks[:-1] + [a]))
    # future/futures clause on the head
    if head in ('future', 'futures'):
        for a in ('future', 'futures'):
            forms.add(tuple(toks[:-1] + [a]))
    # soybeans anchor singular
    if toks[0] == 'soybeans':
        forms.add(tuple(['soybean'] + toks[1:]))
    # hedge-family derivations on any hedge token
    for i, t in enumerate(toks):
        if t in HEDGE_FORMS:
            for f in HEDGE_FORMS[t]:
                forms.add(tuple(toks[:i] + [f] + toks[i + 1:]))
    return forms

class Matcher:
    def __init__(self, input_path):
        d = json.load(open(input_path))
        self.by_first = defaultdict(list)   # first token -> [(tokens, key)]
        self.prefix_forms = []              # (prefix, key) for stemmed entries
        self.n_phrases = 0
        self.n_variants = 0
        self.case_sensitive = {'ice'}       # ICE counts only capitalized
        def load(entries, kind):
            for e in entries:
                phrase = e['phrase']
                key = (kind, phrase)
                self.n_phrases += 1
                if phrase.endswith('*'):    # stemmed entry: token prefix
                    self.prefix_forms.append((phrase[:-1], key))
                    self.n_variants += 1
                    continue
                vs = variants(phrase)
                self.n_variants += len(vs)
                for v in vs:
                    self.by_first[v[0]].append((v, key))
        load(d['class_phrases'], 'class')
        load(d['entity_forms'], 'entity')
        load(d['special_entries'], 'special')
        self.excl_spans = [tuple(s.lower().split())
                           for s in d['exclusion_spans_uncounted']]
        for sp in self.excl_spans:
            self.by_first[sp[0]].append((sp, ('exclusion', ' '.join(sp))))
        self.max_len = max(len(v) for bucket in self.by_first.values()
                           for v, _ in bucket)

    def count_document(self, text):
        """One pass. Returns Counter over (kind, phrase)."""
        raw = TOKEN.findall(text)
        toks = [t.lower() for t in raw]
        n = len(toks)
        matches = []  # (start, end, key)
        for i in range(n):
            t = toks[i]
            for cand, key in self.by_first.get(t, ()):  # bounded bucket
                L = len(cand)
                if tuple(toks[i:i + L]) == cand:
                    if key[1] == 'ice' and raw[i] != 'ICE':
                        continue
                    matches.append((i, i + L, key))
            for pref, key in self.prefix_forms:
                if t.startswith(pref):
                    matches.append((i, i + 1, key))
        # entity + exclusion spans suppress overlapping class hits
        spans = [(s, e) for s, e, k in matches if k[0] in ('entity', 'exclusion')]
        out = Counter()
        for s, e, key in matches:
            if key[0] == 'class' and any(s < se and ss < e for ss, se in spans):
                continue
            out[key] += 1
        return out

if __name__ == '__main__':
    m = Matcher('/home/hatch/workspace/ir99-research/counts-input-20261214.json')
    print(f"compiled: {m.n_phrases} listed entries, {m.n_variants} surface variants, "
          f"{len(m.by_first)} first-token buckets, max phrase length {m.max_len} tokens")
    tests = [
        ("The fair values of interest rate swaps and forward rate agreements are based on net present value.",
         [('class', 'interest rate swap'), ('class', 'forward rate agreement')]),
        ("Derivative liabilities and derivative assets are carried at fair value; the company uses interest rate futures and cash flow hedging activities.",
         [('class', 'derivative liability'), ('class', 'derivative asset'), ('class', 'interest rate future')]),
        ("Commodity Futures Trading Commission rules govern commodity futures; the firm holds commodity futures for its own book.",
         [('class', 'commodity future')]),
        ("The instruments were designated as hedging instruments and the hedge accounting applied to the hedged item; two swaps were later dedesignated.",
         [('class', 'designated as hedging instruments'), ('class', 'hedge accounting'), ('class', 'hedged item'), ('class', 'dedesignated')]),
    ]
    for text, expect in tests:
        got = m.count_document(text)
        for k in expect:
            assert got.get(k, 0) >= 1, (k, dict(got), text[:60])
        print('OK', [f'{k[1]} x{got[k]}' for k in expect])
    cftc = m.count_document(tests[2][0])
    print('CFTC sentence class hits:', {k[1]: v for k, v in cftc.items() if k[0] == 'class'},
          '| entity hits:', {k[1]: v for k, v in cftc.items() if k[0] == 'entity'})
