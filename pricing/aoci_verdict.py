#!/usr/bin/env python3
"""Lane 10 — termination-side statement for the AOCI mechanical
signature (joint pass, lanes 08 / 09 / 10; record:
pricing/aoci-signature.md).

Second half of the sibling fire: consumes lane 08's table-side leg
records (aoci-table-legs.json — one record per (filing, class) with
A1/A2/A3 booleans, A4 the matched runoff string or null, and the
module's own signature = A1 AND A2 AND A3) and prices them against
the specimen set's named expectations:

  residue_positive  the signature must fire (the Darling ir form:
                    a closed class still amortising out of AOCI)
  live_negative     must not fire (a live class's AOCI mechanics —
                    Darling's own cp side, same body)
  panel_negative    must not fire, by the distinct route: a class
                    closed in a prior year leaving zero recognition
                    AND zero reclassification in the anchor year —
                    A1 fails, so no residue tail stands (SPX ir)
  panel_live        must not fire (live classes on the panel)

A record whose signature contradicts its role is a contrary
specimen and is named, never smoothed. A1/A2/A3 null (carrying
block absent, leg unreadable) is reported as unreadable, not as a
satisfaction or a failure. Output: aoci-verdicts.json beside the
legs file, plus the printed per-specimen table the joint report
carries. Venue form: staged copies win; run venue-side only as the
joint fire's second step (caller derivative-user:lane-10).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
def _face(rel):
    # Repo trim (2026-12-09): this face's home is the results branch
    # (results/derivative-user:trim-scratch-20261209/<rel>); materialize
    # it into the filesystem cache home on first read.
    # TRIM_FACE_HOME overrides the home.
    import os, subprocess
    home = Path(os.environ.get("TRIM_FACE_HOME") or (Path(__file__).resolve().parent.parent / ".trim-faces"))
    path = home / rel
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.run(
            ["git", "show", f"origin/results/derivative-user:trim-scratch-20261209/{rel}"],
            capture_output=True, check=True).stdout)
    return path
LEGS = _face("pricing/aoci-table-legs.json")
OUT = HERE / "aoci-verdicts.json"

EXPECT_FIRE = {"residue_positive": True, "live_negative": False,
               "panel_negative": False, "panel_live": False,
               # the boundary form: the signature fires by its letters
               # on a case closed before the anchor year (register
               # truth INACTIVE); the cell prices the anchor window,
               # so a fire is the expected, boundary-proving read
               "panel_boundary": True}


def main() -> int:
    data = json.loads(LEGS.read_text())
    verdicts = []
    for r in data["records"]:
        legs = (r["A1"], r["A2"], r["A3"])
        unreadable = any(x is None for x in legs)
        expected = EXPECT_FIRE.get(r["role"])
        if expected is None:
            # panel_mixed: the assembly fixes no per-cell expectation;
            # the legs are reported, the cell is priced by neither
            # tally — named, never forced into an expectation class
            verdict = "unreadable" if unreadable else "no_expectation"
        elif unreadable:
            verdict = "unreadable"
        elif r["role"] == "panel_boundary" and r["signature"] == expected:
            verdict = "boundary_fires"
        elif r["signature"] == expected:
            verdict = "as_expected"
        else:
            verdict = "contrary"
        verdicts.append({
            "cik": r["cik"], "fiscal_year": r["fiscal_year"],
            "accession": r["accession"], "class": r["class"],
            "role": r["role"], "A1": r["A1"], "A2": r["A2"],
            "A3": r["A3"], "A4_present": bool(r["A4"]),
            "signature": r["signature"], "expected_fire": expected,
            # expected is None for no-expectation roles (panel_mixed)
            "verdict": verdict,
            "evidence_locators": r.get("evidence_locators", {})})
    summary = {
        "targets": data["population"]["targets"],
        "scored": data["population"]["scored"],
        "not_held": data["not_held"],
        "as_expected": sum(v["verdict"] == "as_expected" for v in verdicts),
        "boundary_fires": [v for v in verdicts if v["verdict"] == "boundary_fires"],
        "no_expectation": [v for v in verdicts if v["verdict"] == "no_expectation"],
        "contrary": [v for v in verdicts if v["verdict"] == "contrary"],
        "unreadable": [v for v in verdicts if v["verdict"] == "unreadable"],
        "signature_fires": [v for v in verdicts if v["signature"]],
    }
    json.dump({"summary": summary, "verdicts": verdicts},
              open(OUT, "w"), indent=1)
    print(json.dumps({k: summary[k] for k in
                      ("targets", "scored", "as_expected")}, indent=1))
    print("not_held:", len(summary["not_held"]),
          "contrary:", len(summary["contrary"]),
          "unreadable:", len(summary["unreadable"]))
    for v in verdicts:
        print(v["cik"], v["fiscal_year"], v["class"], v["role"],
              "sig", v["signature"], "->", v["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
