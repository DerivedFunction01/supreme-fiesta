#!/usr/bin/env python3
"""Lane 05 (FX cascade) — prefixed usage-verb anchor extension.

Prices the prefixed usage-verb anchor family (SPEC S7 NEAR-draw
amendment, commit 0425471) on pass 1's two bases, reusing pass 1's
corpus machinery and pricing function (imported from fx_pass1.py;
the register reference is the current export, the panel and bodies
are pass 1's bases of record).

The family: anchor phrases carry a first-person usage-verb prefix
over the self-reference subjects, so a negated statement cannot
match the positive form. Subjects: "we" and "the company" (the two
subjects the pass's specimens carry; the register's tracked list
names the wider set). Verb phrases (present and perfect forms, as
the specimens carry them): use / have used, enter into / entered
into / have entered into, hold / held / have held, employ /
employed, purchase / purchased / have purchased.

Tiers:
  stem        subject + verb phrase, adjacent tokens only — the
              prefix itself; "we do not use" cannot fire it, by
              construction (the negation intervenes).
  stmt        stem NEAR10 a derivative/hedging token — the usage
              statement form ("we use derivative instruments").
  fxstmt      stem NEAR20 an fx carrier phrase, a currency
              specific, or the foreign currency/exchange context —
              the FX-scoped usage anchor lane 02 composes against
              needed forms.
  negframe    the negated frames themselves ("we do not use",
              "we have not entered into", ...), priced as the
              family's false side: what the prefix excludes.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import fx_pass1 as base  # noqa: E402
import zstandard  # noqa: E402

SUBJECTS = {
    "we": (("we",),),
    "company": (("the", "company"),),
}
VERBS = {
    "use": (("use",), ("uses",), ("have", "used"), ("used",)),
    "enter": (("enter", "into"), ("entered", "into"),
              ("have", "entered", "into")),
    "hold": (("hold",), ("holds",), ("held",), ("have", "held")),
    "employ": (("employ",), ("employs",), ("employed",)),
    "purchase": (("purchase",), ("purchases",), ("purchased",),
                 ("have", "purchased")),
}
NEG_STEMS = [
    ("we", "do", "not", "use"), ("we", "do", "not", "enter", "into"),
    ("we", "have", "not", "entered", "into"), ("we", "have", "not", "used"),
    ("we", "do", "not", "hold"), ("we", "do", "not", "employ"),
    ("we", "never", "use"), ("we", "never", "enter", "into"),
    ("the", "company", "does", "not", "use"),
    ("the", "company", "has", "not", "entered", "into"),
]

DERIV_HEDG = {"derivative", "derivatives", "hedge", "hedges",
              "hedging", "hedged"}


def seq_positions(tokens, seq):
    k = len(seq)
    return [(i, i + k) for i in range(len(tokens) - k + 1)
            if tuple(tokens[i:i + k]) == seq]


def stem_spans(tokens):
    """(family_key, spans) for every prefixed stem occurrence."""
    out = defaultdict(list)
    for subj_name, subj_seqs in SUBJECTS.items():
        for verb_name, verb_seqs in VERBS.items():
            spans = []
            for ss in subj_seqs:
                for vs in verb_seqs:
                    spans += seq_positions(tokens, ss + vs)
            if spans:
                out[f"{subj_name}_{verb_name}"] = spans
                out["any"] += spans
    return out


def process(db_path, panel, register, label):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = con.execute(
        "SELECT accession, form, filing_date, report_date, body_sha256 "
        "FROM cases").fetchall()
    dctx = zstandard.ZstdDecompressor()
    doc_meta, form_docs = {}, defaultdict(set)
    failures = []
    for idx, case in enumerate(cases):
        if idx % 250 == 0:
            print(f"[{label}] {idx}/{len(cases)}", flush=True)
        acc = case["accession"]
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],)).fetchone()
        if blob is None:
            failures.append(acc)
            continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=256 * 1024 * 1024)
        except Exception:
            failures.append(acc)
            continue
        toks = base.TOKEN_RE.findall(base.html_to_text(raw).lower())
        cik = int(acc.split("-")[0])
        fy = int((case["report_date"] or "0000")[:4])
        doc_meta[acc] = {"cik": cik, "fy": fy, "era": base.era_of(fy),
                         "form": case["form"],
                         "panel_fx": panel.get((cik, fy)),
                         "register": register.get(acc, {}).get("state")}
        stems = stem_spans(toks)
        # object-side spans
        deriv_spans = [(i, i + 1) for i, t in enumerate(toks)
                       if t in DERIV_HEDG]
        carrier_spans = []
        for name in base.CARRIER_NAMES:
            spec = base.ALL_PHRASES.get(name)
            if spec:
                carrier_spans += [(i, i + len(spec))
                                  for i in base.phrase_positions(toks, spec)]
        cur_spans = [(i, i + len(spec)) for spec in base.CURRENCIES.values()
                     for i in base.phrase_positions(toks, spec)]
        fx_obj = carrier_spans + cur_spans
        for key, spans in stems.items():
            form_docs[f"stem_{key}"].add(acc)
            if base.near_fires(spans, deriv_spans, 10):
                form_docs[f"stmt_{key}"].add(acc)
            if base.near_fires(spans, fx_obj, 20):
                form_docs[f"fxstmt_{key}"].add(acc)
        for seq in NEG_STEMS:
            if seq_positions(toks, seq):
                form_docs["negframe_any"].add(acc)
                break
    out = {"label": label, "docs": len(doc_meta), "failures": failures,
           "doc_meta": doc_meta,
           "forms": {k: base.price(v, doc_meta)
                     for k, v in sorted(form_docs.items())},
           "register_doc_fired": {k: sorted(a for a in v
                                            if doc_meta[a]["register"])
                                  for k, v in form_docs.items()}}
    return out


def main() -> int:
    panel, register = base.load_refs()
    result = {"bases": {}}
    result["bases"]["A_post2001"] = process(base.FIXTURE_DB, panel,
                                            register, "A")
    result["bases"]["B_pre2001"] = process(base.PRE2001_DB, panel,
                                           register, "B")
    out = Path(os.environ.get("FX_EXT_OUT", "fx-anchor-ext-data.json"))
    out.write_text(json.dumps(result, indent=1, sort_keys=True))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
