#!/usr/bin/env python3
"""Lane 08 — QUERY-TREE-PLAN Tier 1 fallback pricing, table eras
(record: the tiered-fallback section of pricing/table-pass1.md).

Tier 1 is the Campbell boolean (QUERY-TREE-PLAN.md): USER_ANY —
the filing shows derivative activity at some point in the year —
against NOT_ACTIVE_IN_YEAR. It needs no date anchoring, and it
is the deliverable an era guarantees where Tier 2 (ACTIVE_YE
anchoring) cannot be priced at the bar. Truth from the register:
ACTIVE_YE and EXITED_YE are both USER_ANY (a position held
during the year, at the anchor or exited before it); INACTIVE
is NOT_ACTIVE_IN_YEAR.

Detector (the boolean's local form over linearized bodies):
Tier 1 fires for a class when either
  table form — any of pass 1's six class-targeted table shapes
    fires (table_vocab_score, shared by import), or
  prose form — a sentence in the body names the class (the AOCI
    module's class vocabulary) and carries a derivative stem
    (deriv- / swap / hedg- / futures / forwards / options in a
    contract sense). The prose form is what carries the eras'
    narrative-only users (the 740260 form: a programme stated
    in prose with no table at all).

Priced per era x class: recall on USER_ANY heads, false-fire
rate on INACTIVE heads. The fallback's adoption statement is
per era x class: where Tier 2's anchor detectors price weakest
(pass 1), Tier 1 is the shipped tier, and its price here is
what that shipment rests on.

Venue form: as the other pass modules — staged copies beside
the script win; the fire queues behind the same accession
capture as pass 1. Caller derivative-user:lane-08.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
import aoci_table_score as A  # noqa: E402
import table_vocab_score as T  # noqa: E402

OUT = HERE / "tier1-pass-data.json"

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
DERIV_STEM = re.compile(
    r"deriv|swap|hedg|futures?|forwards?|option contracts?|"
    r"collars?|caps?\b|floors?\b", re.I)
# Prose form v2 (the v1 price is in the pass record: a bare
# class-name + stem sentence false-fires on most INACTIVE heads
# — risk-factor, policy and permission prose). The disciplined
# form requires a use/position verb in a present or past stance
# and excludes modal/permission frames and negations, the
# register's R-B8 / R-B6 distinctions in sentence form.
USE_VERB = re.compile(
    r"\b(us(e|es|ed|ing)|enter(s|ed)? into|hold(s|ing)?|held|"
    r"outstanding|maintain(s|ed)?|employ(s|ed)?|designat\w+|"
    r"engag\w+ in|purchas\w+|sold|wrote|written)\b", re.I)
NONUSE_FRAME = re.compile(
    r"\b(may|might|could|would|shall|will)\b|from time to time|"
    r"\bpolic(y|ies)\b|does not|did not|do not|has not|have not|"
    r"\bno derivatives?\b|not (currently )?(use|using|engag\w+|"
    r"party|hold\w*)|future", re.I)


def prose_activity(text: str, cls: str) -> bool:
    for sent in SENT_SPLIT.split(text):
        if len(sent) > 1200:
            continue
        if cls in A.row_classes(sent) and DERIV_STEM.search(sent) \
                and USE_VERB.search(sent) \
                and not NONUSE_FRAME.search(sent):
            return True
    return False


def main() -> int:
    store = A.load_store()
    heads = T.register_heads()
    texts: dict[str, str | None] = {}
    bodies: dict[str, T.Body | None] = {}
    prose: dict[str, dict[str, bool]] = {}
    tally: dict[tuple, dict[str, list]] = {}
    records, not_held, unresolved = [], 0, 0
    for h in heads:
        state = h["state"]
        if state.startswith("UNRESOLVED"):
            unresolved += 1
            continue
        acc = h["accession"]
        if acc not in texts:
            texts[acc] = A.body_for(acc, store)
        text = texts[acc]
        if text is None:
            not_held += 1
            continue
        fy, cls = int(h["fiscal_year"]), h["risk_class"]
        if acc not in bodies:
            bodies[acc] = T.Body(text, fy)
            prose[acc] = {c: prose_activity(text, c) for c in T.CLASSES}
        body = bodies[acc]
        era = T.era_of(fy)
        table_any = any(fn(body, cls)[0] for fn in T.SHAPES.values())
        fires = table_any or prose[acc][cls]
        truth = "USER_ANY" if state in ("ACTIVE_YE", "EXITED_YE") \
            else "NOT_ACTIVE_IN_YEAR"
        rec = {"cik": h["cik"], "fiscal_year": fy, "class": cls,
               "era": era, "state": state, "tier1": fires,
               "table_any": table_any, "prose": prose[acc][cls]}
        records.append(rec)
        for form, val in (("tier1", fires), ("table_any", table_any),
                          ("prose", prose[acc][cls])):
            t = tally.setdefault((era, cls, form), {
                "USER_ANY": [0, 0], "NOT_ACTIVE_IN_YEAR": [0, 0]})
            t[truth][1] += 1
            if val:
                t[truth][0] += 1
    out = {"tally": {f"{e}|{c}|{f}": v
                     for (e, c, f), v in sorted(tally.items())},
           "population": {"heads_in_eras": len(heads),
                          "scored": len(records),
                          "not_held": not_held,
                          "unresolved_excluded": unresolved},
           "records": records}
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(out["population"], indent=1))
    for (era, cls, form), t in sorted(tally.items()):
        u, n = t["USER_ANY"], t["NOT_ACTIVE_IN_YEAR"]
        print(f"{era:11s} {cls} {form:9s} USER_ANY {u[0]}/{u[1]}  "
              f"NOT_ACTIVE-fire {n[0]}/{n[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
