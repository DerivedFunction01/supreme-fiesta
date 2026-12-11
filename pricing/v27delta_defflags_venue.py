"""Lane 11 — v2.7 delta definitional leaves x lane 03 defflags emit:
sentence-level concentration leg. VENUE INSTRUMENT — runs where the
fixture stores live (local-main / msi-hx18, as lane 03's emit did);
never on the Muse VM.

Reads mining/defflags-spans.jsonl (span offsets + is_definitional)
and the two fixture stores' body_text (kmeans_extract), extracts each
span's sentence text, fires the delta's definitional leaf phrases
(production/query_register.json from the v2.7 delta bundle), and
reports per leaf:
  - hits in definitional vs non-definitional sentences
    (concentration vs the 1,580 / 150,754 definitional base rate),
  - fires inside the 5 definition-only cells (the menu's cp/cr
    pre-2001 FP-guard specimens of record),
on the distinct-accession basis (dedupe identical span rows on
(accession, class, sent_start, sent_end) per lane 03's named
duplication). Output: v27delta-defflags-data.json beside this file.
"""
import json, re, sqlite3, sys, collections

DEF_LEAVES = {
    'sh_def_notional_is_v27': ['notional amount is not exchanged', 'notional value represents', 'notional amount is', 'notional value is'],
    'sh_def_deriv_glossary_v27': ['a derivative instrument is', 'derivatives are financial instruments', 'derivatives are contracts', 'legal contract between two parties'],
    'sh_def_scope_v27': ['meets the definition of a derivative', 'definition of a derivative instrument', 'an underlying and a notional amount', 'no initial net investment'],
    'sh_def_non_deriv_v27': ['does not meet the definition of a derivative', 'no bifurcation', 'exception from derivative accounting'],
    'cr_def_cds_is_v27': ['credit default swap is', 'credit default swaps are'],
    'fx_def_curr_is_v27': ['currency swap is', 'forward contract is', 'foreign currency forward contract is'],
    'ir_def_swap_agree_v27': ['interest rate swap is a', 'interest rate swap is an', 'interest rate swaps are agreements'],
    'eq_def_warr_is_v27': ['equity swap is', 'total return swap is', 'warrant is a'],
}
GUARD_ACCESSIONS = {'0000317187-98-000004', '0000912057-99-001712', '0000950144-97-013535'}

def main(spans_path, store_dbs):
    spans, seen = [], set()
    for line in open(spans_path):
        s = json.loads(line)
        key = (s['accession'], s['risk_class'], s['sent_start'], s['sent_end'])
        if key in seen: continue
        seen.add(key); spans.append(s)
    bodies = {}
    for store, db in store_dbs.items():
        con = sqlite3.connect(db)
        for acc, text in con.execute('select accession, body_text from kmeans_extract'):
            bodies[(store, acc)] = text
    out = {lid: {'def_hits': 0, 'nondef_hits': 0, 'guard_fires': []} for lid in DEF_LEAVES}
    n_def = n_all = 0
    for s in spans:
        text = bodies.get((s['store'], s['accession']))
        if text is None: continue
        sent = text[s['sent_start']:s['sent_end']].lower()
        n_all += 1; n_def += bool(s['is_definitional'])
        for lid, phrases in DEF_LEAVES.items():
            if any(p in sent for p in phrases):
                out[lid]['def_hits' if s['is_definitional'] else 'nondef_hits'] += 1
                if s['accession'] in GUARD_ACCESSIONS:
                    out[lid]['guard_fires'].append(f"{s['accession']} {s['risk_class']} def={s['is_definitional']}")
    json.dump({'n_sentences': n_all, 'n_definitional': n_def, 'leaves': out},
              open('v27delta-defflags-data.json', 'w'), indent=1)
    print(json.dumps({'n_sentences': n_all, 'n_definitional': n_def,
                      'leaves': {k: (v['def_hits'], v['nondef_hits'], len(v['guard_fires'])) for k, v in out.items()}}, indent=1))

if __name__ == '__main__':
    # argv: spans_path pre2001_db post2001_db
    main(sys.argv[1], {'pre2001': sys.argv[2], 'post2001': sys.argv[3]})
