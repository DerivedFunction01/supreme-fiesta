#!/usr/bin/env python3
"""G5 anchored re-form (owner anchor rule, 2026-11-30).

The original G5 family's 53 generic leaves (growth-leaves
.json) are unmarked: no derivative/hedging anchor, so their
counts measure nothing about usage or non-usage. This
builder re-issues the family in anchored form only:

- generic PHRASES compound as cascades in the G1 form
  ("phrase" AND derivative) — G5 is class-agnostic, so the
  single generic anchor `derivative` carries the compound;
- generic bare TERMS compound as NEAR(6) with the anchor
  token (NEAR over bare tokens only, per the counts
  interface);
- the 12 NEAR gap forms (hypothetical/basis NEAR a change
  word) RETIRE: a parenthesized NEAR group is an empty
  term on EFTS (lane 02's ndx lesson), so they cannot
  cascade, and re-operanding them would change the
  construction — named here as unexpressible in anchored
  form, not silently dropped;
- the 7 already-anchored leaves (6 hypothetical x
  {derivative, instrument, hedge} + market risk
  measurement under the risk-phrase amendment) carry over
  unchanged, so the pair is the complete G5 family.

Output: mining/growth-g5-anchored-leaves.json (battery
schema) — the corrected counts pair, with
mining/growth-g5-anchored-note.md.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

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
ANCHOR = re.compile(
    r"\b(swap|option|future|forward|cap\b|floor|collar|swaption"
    r"|derivat\w*|hedg\w*|notional|warrant|convertib\w*|call\b"
    r"|put\b|underlying|instrument|market risk)", re.I)


def slug(q):
    return re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")


def main():
    leaves = json.load(open(_face("mining/growth-leaves.json")))
    g5 = [l for l in leaves if l["id"].startswith("g5.")]
    out, retired = [], []
    for l in g5:
        if ANCHOR.search(l["query"]):
            out.append(l)  # already anchored; carries over
            continue
        if l["kind"] == "phrase":
            q = l["query"].strip('"')
            out.append({
                "id": f"g5a.{slug(q)}_and_derivative",
                "class": "gen", "kind": "cascade",
                "query": f'("{q}" AND derivative)',
                "source": "G5 anchored re-form (owner anchor rule "
                          "2026-11-30); supersedes " + l["id"],
                "role": l["role"]})
        elif l["kind"] == "term":
            t = l["query"]
            out.append({
                "id": f"g5a.{slug(t)}_near_6_derivative",
                "class": "gen", "kind": "near",
                "query": f"{t} NEAR(6) derivative",
                "source": "G5 anchored re-form (owner anchor rule "
                          "2026-11-30); supersedes " + l["id"],
                "role": l["role"]})
        elif l["kind"] == "near":
            retired.append(l["id"])
        else:
            raise SystemExit(f"unexpected kind {l['kind']}")
    ids = [l["id"] for l in out]
    assert len(ids) == len(set(ids)), "duplicate ids"
    for l in out:
        assert ANCHOR.search(l["query"]), l["id"]
    json.dump(out, open(ROOT / "growth-g5-anchored-leaves.json", "w"),
              indent=1)
    print(f"g5 anchored pair: {len(out)} leaves "
          f"({sum(1 for l in out if l['kind'] == 'cascade')} cascade, "
          f"{sum(1 for l in out if l['kind'] == 'near')} near, "
          f"{sum(1 for l in out if l['kind'] == 'phrase')} carried "
          f"phrases) | retired unexpressible: {len(retired)}")
    for r in retired:
        print("  retired:", r)


if __name__ == "__main__":
    main()
