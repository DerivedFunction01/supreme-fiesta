#!/usr/bin/env python3
"""Lane 04 — prefixed usage-verb anchor family: extension rows for the
IR anchor set (SPEC S7 amendment 0425471). Values are the digest of
pricing/ir_verbs.py's venue run deriv-ir-verbs-20261129T214009Z
(ir-verbs-data.json, 59,020 B, sha256 15dbe342...e0649f; digest run
deriv-ir-verbs-digest-20261129T215253Z). Basis: fixture population
1,000 docs; panel join 196; register join at scan time 170 docs
(56 ACTIVE / 101 INACTIVE / 4 EXITED / 9 UNRESOLVED) — the register
grew past pass 3's 150-doc join. A form fires where its contiguous
prefixed phrase stands within 35 tokens of an IR instrument token
(swap/cap/floor/collar/swaption family) — the priced width for this
family; NEAR 20 enters undesignated and is counted by lane 02.
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASIS = "ir_verbs run 20261129T214009Z fixture basis (panel join 196; register join 170: 56A/101I/4E/9U); form = prefixed phrase within 35 tokens of an IR instrument token"
ROWS = [
    # family, docs, panel P, panel R, tp, fp, fn, reg A fired/of, I fired/of, E fired/of, note
    ("FAMILY UNION (any prefixed usage-verb form)", 276, 0.8514, 0.7326, 63, 11, 23, "44/56", "18/101", "3/4", "the family's spotting form; anywhere-occurrence without the NEAR composition fires on 927 docs at panel P .4385 and is NOT an anchor form"),
    ("entered into (past)", 193, 0.9615, 0.5814, 50, 2, 36, "32/56", "7/101", "3/4", "strongest family member; carries 3 of the 4 register EXITED joins"),
    ("use (present)", 99, 0.8333, 0.2907, 25, 5, 61, "20/56", "4/101", "1/4", ""),
    ("enter into (present)", 81, 0.8846, 0.2674, 23, 3, 63, "17/56", "4/101", "1/4", ""),
    ("have/has entered into", 67, 1.0, 0.2326, 20, 0, 66, "11/56", "2/101", "1/4", "panel fp 0; per-form: 'we have entered into' 34 docs P 1.000"),
    ("utilize (present)", 45, 0.75, 0.1047, 9, 3, 77, "10/56", "3/101", "0/4", "per-form: 'we utilize' 19 docs P 1.000"),
    ("maintain (present)", 26, 0.4, 0.0233, 2, 3, 84, "2/56", "4/101", "0/4", "priced and weak near instruments — policy-flavoured; stays attested, carries its price"),
    ("held (past of hold)", 17, 0.6667, 0.0233, 2, 1, 84, "5/56", "2/101", "0/4", "per-form: 'the company held' 9 docs P 1.000"),
    ("used (past)", 12, 0.6667, 0.0233, 2, 1, 84, "1/56", "0/101", "0/4", ""),
    ("hold (present)", 12, 0.75, 0.0349, 3, 1, 83, "3/56", "2/101", "0/4", ""),
    ("engage in", 8, 0.0, 0.0, 0, 1, 86, "0/56", "3/101", "0/4", "priced and empty near instruments — generic hedging-activity language; named so the draw does not lean on it"),
    ("utilized (past)", 5, 1.0, 0.0116, 1, 0, 85, "1/56", "0/101", "0/4", ""),
    ("employ (present)", 5, None, 0.0, 0, 0, 86, "1/56", "0/101", "0/4", "attested in register evidence ('the company employs', 55529 FY2007); no panel hits near instruments"),
    ("maintained (past)", 5, 1.0, 0.0116, 1, 0, 85, "1/56", "0/101", "0/4", ""),
    ("engaged in", 1, None, 0.0, 0, 0, 86, "0/56", "0/101", "0/4", ""),
    ("employed (past)", 0, None, 0.0, 0, 0, 86, "0/56", "0/101", "0/4", "in the generated family; unattested near instruments on this basis"),
]
out = []
for fam, docs, p, r, tp, fp, fn, a, i, e, note in ROWS:
    out.append({"family": fam, "form": "subject-prefixed phrase (we / the company / the registrant / the partnership / the bank / the fund + verb, agreement forms) NEAR(35) IR instrument token",
                "docs": docs, "panel_precision": p, "panel_recall": r, "panel_tp": tp, "panel_fp": fp, "panel_fn": fn,
                "reg_ACTIVE_fired": a, "reg_INACTIVE_fired": i, "reg_EXITED_fired": e,
                "price_basis": BASIS, "note": note})
with open(HERE / "ir-anchor-set-verbs.csv", "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(out[0].keys())); wr.writeheader()
    for r in out: wr.writerow(r)
print(f"wrote {len(out)} rows")
