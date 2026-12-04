#!/usr/bin/env python3
"""Lane 08 — LIBOR-transition specialist set, scoring module
(record: the LIBOR section of pricing/table-pass1.md).

Prices the benchmark-reform / reference-rate-reform language as
its own set per era x class, on the owed item's own question:
is the language context, feature, or evidence? Each term family
is scored two ways over the register heads whose bodies are
held — raw (the language stands anywhere in the body: the
context reading) and gated (a hit stands within 600 characters
of a derivative stem or inside a derivatives-note region: the
feature reading). A family prices as evidence only if its gated
form separates ACTIVE_YE from INACTIVE heads; a family whose
raw and gated rates track each other across states is context,
however reform-specific its vocabulary.

Families:
  libor_any   any LIBOR mention — the baseline: LIBOR as a rate
              named in debt and swap descriptions across all
              eras, expected context everywhere.
  cessation   LIBOR cessation / discontinuation / phase-out
              language.
  fallback    fallback language/provisions, benchmark
              replacement, replacement rate.
  asc848      reference rate reform, ASU 2020-04, ASC/Topic 848
              — the standard's own vocabulary.
  sofr        SOFR / secured overnight financing rate — the
              successor rate standing in a filing.
  transition  LIBOR transition, transition away from LIBOR,
              IBOR reform.

Era expectation (priced, not assumed): the reform families
concentrate in the ASU 2017-12 era with a late-offsetting
shoulder (FY2017–FY2019); FAS 161-era hits are LIBOR-as-rate
mentions. Population, truth, body resolution and not_held
accounting are table_vocab_score's, shared by import.

Venue form: staged copies beside the script win over repo
paths; the fire queues behind the same accession capture as
pass 1 (the population is the same era heads). Caller
derivative-user:lane-08.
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

OUT = HERE / "libor-pass-data.json"

FAMILIES = {
    "libor_any": re.compile(r"\bLIBOR\b"),
    "cessation": re.compile(
        r"libor[^.]{0,80}(cessation|discontinu|phase[- ]?out|"
        r"unavailable|no longer)|cessation of[^.]{0,30}libor", re.I),
    "fallback": re.compile(
        r"fallback (language|provisions?)|benchmark replacement|"
        r"replacement rate", re.I),
    "asc848": re.compile(
        r"reference rate reform|ASU 2020-04|ASC 848|Topic 848", re.I),
    "sofr": re.compile(r"\bSOFR\b|secured overnight financing", re.I),
    "transition": re.compile(
        r"libor transition|transition(ing)? (away )?from libor|"
        r"IBOR reform", re.I),
}
DERIV_STEM = re.compile(r"deriv|swap|hedg", re.I)
GATE_CHARS = 600


def family_reads(text: str) -> dict[str, dict[str, bool]]:
    """Per family: raw hit, and gated hit (a family hit within
    GATE_CHARS of a derivative stem)."""
    stems = [m.start() for m in DERIV_STEM.finditer(text)]
    out = {}
    for name, rx in FAMILIES.items():
        hits = [m.start() for m in rx.finditer(text)]
        gated = any(
            any(abs(h - s) <= GATE_CHARS for s in stems) for h in hits)
        out[name] = {"raw": bool(hits), "gated": gated}
    return out


def main() -> int:
    store = A.load_store()
    heads = T.register_heads()
    texts: dict[str, str | None] = {}
    reads: dict[str, dict] = {}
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
        if acc not in reads:
            reads[acc] = family_reads(text)
        fy, cls = int(h["fiscal_year"]), h["risk_class"]
        era = T.era_of(fy)
        rec = {"cik": h["cik"], "fiscal_year": fy, "class": cls,
               "era": era, "state": state, "families": reads[acc]}
        records.append(rec)
        for name, r in reads[acc].items():
            for form in ("raw", "gated"):
                t = tally.setdefault((era, cls, name, form), {
                    "ACTIVE_YE": [0, 0], "INACTIVE": [0, 0],
                    "EXITED_YE": [0, 0]})
                if state in t:
                    t[state][1] += 1
                    if r[form]:
                        t[state][0] += 1
    out = {"tally": {f"{e}|{c}|{n}|{f}": v
                     for (e, c, n, f), v in sorted(tally.items())},
           "population": {"heads_in_eras": len(heads),
                          "scored": len(records),
                          "not_held": not_held,
                          "unresolved_excluded": unresolved},
           "records": records}
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(out["population"], indent=1))
    for (era, cls, name, form), t in sorted(tally.items()):
        a, i, x = t["ACTIVE_YE"], t["INACTIVE"], t["EXITED_YE"]
        print(f"{era:11s} {cls} {name:10s} {form:5s} ACTIVE {a[0]}/{a[1]}  "
              f"INACTIVE {i[0]}/{i[1]}  EXITED {x[0]}/{x[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
