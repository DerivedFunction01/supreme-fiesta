#!/usr/bin/env python3
"""Full-run aggregates for the old2 plausibility control (lane 11, Item 3).

Extends analyze_smoke.py's approach to pricing/old2-control-docs/full.jsonl.
Prints: state proof per arm, three-way split per tier (track x class,
form, cascade standing) per arm with arm A pooled and per variant,
the demotion list (cascade-eligible leaves firing on arm A), the
B/M-only watch list, and the arm P differential. Also emits
demotion/watch/differential sections as markdown fragments under
pricing/old2-control-docs/ for the account to include verbatim.
"""
import json, csv, collections
from pathlib import Path

REPO = Path("/home/hatch/workspace/derivative-user-lifecycle")
DOCS = REPO / "pricing" / "old2-control-docs"
recs = [json.loads(l) for l in open(DOCS / "full.jsonl")]
leaves = {r["leaf_id"]: r for r in csv.DictReader(open(REPO / "harvest/query-register.csv"))
          if r["standing"] == "standing"}
TOTAL = len(leaves)

def cascade_group(row):
    c = row["cascade"]
    if c.startswith("cascade-eligible"):
        return "cascade-eligible"
    if c.startswith("cascade candidate"):
        return "cascade candidate"
    return "context/population"

print("=== STATE PROOF PER ARM ===")
for arm in "ABMCP":
    rs = [r for r in recs if r["arm"] == arm]
    if not rs:
        continue
    instr0 = sum(1 for r in rs if r["state"]["n_instruments"] == 0)
    counts0 = sum(1 for r in rs if all(v == 0 for v in r["state"]["exposure_counts_fresh"].values()))
    emap_false = sum(1 for r in rs if not any(r["state"]["exposure_map"].values()))
    emap_true = collections.Counter()
    for r in rs:
        for k, v in r["state"]["exposure_map"].items():
            if v:
                emap_true[k] += 1
    deriv = collections.Counter(r["state"]["json_derivatives_count"] for r in rs)
    mitig_none = sum(1 for r in rs if all(v == "none" for v in r["state"]["json_mitigation"].values()))
    mitig_ev = sum(1 for r in rs if "MitigationEvidence" in r["state"]["evidence_types"])
    words = [r["n_words"] for r in rs]
    print(f"arm {arm}: n={len(rs)} words {min(words)}-{max(words)} mean {sum(words)/len(words):.0f} | "
          f"instruments==0: {instr0}/{len(rs)} | fresh counts all 0: {counts0}/{len(rs)} | "
          f"exposure_map all False: {emap_false}/{len(rs)} (True per cat: {dict(emap_true)}) | "
          f"json derivatives dist: {dict(sorted(deriv.items()))} | mitigation all none: {mitig_none}/{len(rs)} | "
          f"MitigationEvidence present: {mitig_ev}/{len(rs)}")

print("\n=== ARM A PER VARIANT ===")
for var in ("pure", "policy"):
    rs = [r for r in recs if r["arm"] == "A" and r["variant"] == var]
    words = [r["n_words"] for r in rs]
    print(f"A/{var}: n={len(rs)} words {min(words)}-{max(words)} mean {sum(words)/len(words):.0f} "
          f"mean fired/doc {sum(len(r['fired_leaf_ids']) for r in rs)/len(rs):.1f}")

print("\n=== ARM P PER CATEGORY: state vs JSON ===")
for cat in ("IR", "FX", "CP", "EQ", "GEN"):
    rs = [r for r in recs if r["arm"] == "P" and r["variant"] == f"simple_notional_{cat}"]
    deriv = collections.Counter(r["state"]["json_derivatives_count"] for r in rs)
    one = sum(1 for r in rs if r["state"]["n_instruments"] == 1)
    emap_ok = sum(1 for r in rs if [k for k, v in r["state"]["exposure_map"].items() if v] ==
                  [{"IR": "IR", "FX": "FX", "CP": "CP", "EQ": "EQ", "GEN": "GEN"}[cat]])
    print(f"P/{cat}: n={len(rs)} exactly-1-instrument {one}/{len(rs)} exposure_map True only for cat {emap_ok}/{len(rs)} "
          f"json derivatives dist {dict(sorted(deriv.items()))}")

def split_sets(rs):
    prose, instr = set(), set()
    for r in rs:
        prose |= set(r["fired_prose_only"])
        instr |= set(r["fired_with_instrument_leg"])
    return prose, instr

def tier_table(rs, keyfn, label):
    prose, instr = split_sets(rs)
    tiers = collections.defaultdict(lambda: [0, 0, 0, 0])
    for lid, row in leaves.items():
        t = tiers[keyfn(row)]
        t[0] += 1
        if lid in instr:
            t[2] += 1
        elif lid in prose:
            t[1] += 1
        else:
            t[3] += 1
    print(f"-- {label} ({len(rs)} docs): prose_only={len(prose - instr)} with_instr={len(instr)} silent={TOTAL - len(prose | instr)}")
    for key in sorted(tiers, key=str):
        t, p, i, s = tiers[key]
        print(f"   {key}: total={t} prose_only={p} with_instr={i} silent={s}")
    return prose, instr

print("\n=== THREE-WAY SPLIT: TRACK x CLASS ===")
arm_sets = {}
for arm in "ABMCP":
    rs = [r for r in recs if r["arm"] == arm]
    arm_sets[arm] = tier_table(rs, lambda r: (r["track"], r["class"]), f"arm {arm}")
print("\n=== THREE-WAY SPLIT: FORM (kind) ===")
for arm in "ABM":
    rs = [r for r in recs if r["arm"] == arm]
    tier_table(rs, lambda r: r["kind"], f"arm {arm} by form")
print("\n=== THREE-WAY SPLIT: CASCADE STANDING ===")
for arm in "ABM":
    rs = [r for r in recs if r["arm"] == arm]
    tier_table(rs, lambda r: cascade_group(r), f"arm {arm} by cascade")

print("\n=== PER-DOC FIRING MEANS ===")
for arm in "ABMCP":
    rs = [r for r in recs if r["arm"] == arm]
    if rs:
        print(arm, "mean fired/doc", round(sum(len(r['fired_leaf_ids']) for r in rs) / len(rs), 1),
              "prose_only", round(sum(len(r['fired_prose_only']) for r in rs) / len(rs), 1),
              "with_instr", round(sum(len(r['fired_with_instrument_leg']) for r in rs) / len(rs), 1))

# ---------------- demotion list ----------------
A = [r for r in recs if r["arm"] == "A"]
A_pure = [r for r in A if r["variant"] == "pure"]
A_pol = [r for r in A if r["variant"] == "policy"]
A_union = set()
for r in A:
    A_union |= set(r["fired_leaf_ids"])

def variant_stats(rs, lid):
    fired = [r for r in rs if lid in r["fired_leaf_ids"]]
    a = sum(1 for r in fired if lid in r["fired_prose_only"])
    b = sum(1 for r in fired if lid in r["fired_with_instrument_leg"])
    return len(fired), a, b

demoted = [lid for lid in sorted(A_union) if cascade_group(leaves[lid]) == "cascade-eligible"]
cand_fired = [lid for lid in sorted(A_union) if cascade_group(leaves[lid]) == "cascade candidate"]
ctx_fired = [lid for lid in sorted(A_union) if cascade_group(leaves[lid]) == "context/population"]
print(f"\n=== DEMOTION LIST: {len(demoted)} cascade-eligible leaves fired on arm A "
      f"(of {sum(1 for r in leaves.values() if cascade_group(r)=='cascade-eligible')} eligible) ===")
print(f"also fired on A: cascade candidates {len(cand_fired)} {cand_fired}; context/population {len(ctx_fired)} {ctx_fired}")
lines = []
for lid in demoted:
    row = leaves[lid]
    parts = []
    for name, rs in (("pure", A_pure), ("policy", A_pol)):
        n, a, b = variant_stats(rs, lid)
        if n:
            parts.append(f"{name} {n}/{len(rs)} (a:{a} b:{b})")
    lines.append(f"- `{lid}` [{row['track']}/{row['class']}] arm-A: " + "; ".join(parts) +
                 f" — query: `{row['query']}`")
    print(lines[-1])
(DOCS / "demotion-list.md").write_text("\n".join(lines) + "\n")

# ---------------- watch list (B or M only) ----------------
B_union, M_union = set(), set()
for r in recs:
    if r["arm"] == "B":
        B_union |= set(r["fired_leaf_ids"])
    if r["arm"] == "M":
        M_union |= set(r["fired_leaf_ids"])
watch = sorted((B_union | M_union) - A_union)
print(f"\n=== WATCH LIST: {len(watch)} leaves fired only on B or M (not A) ===")
wlines = []
for lid in watch:
    row = leaves[lid]
    nb = sum(1 for r in recs if r["arm"] == "B" and lid in r["fired_leaf_ids"])
    nm = sum(1 for r in recs if r["arm"] == "M" and lid in r["fired_leaf_ids"])
    arms = []
    if nb:
        arms.append(f"B {nb}/120")
    if nm:
        arms.append(f"M {nm}/60")
    wlines.append(f"- `{lid}` [{row['track']}/{row['class']}, {cascade_group(row)}] " + ", ".join(arms) +
                  f" — query: `{row['query']}`")
(DOCS / "watch-list.md").write_text("\n".join(wlines) + "\n")
print(f"watch: B-only-or-M total {len(watch)} (B union {len(B_union)}, M union {len(M_union)}, A union {len(A_union)})")

# ---------------- arm P differential ----------------
print("\n=== ARM P DIFFERENTIAL (silent on A, firing on P of the leaf's class) ===")
plines = []
summary = []
for cls in ("ir", "fx", "cp", "eq", "gen", "cr", "crypto"):
    cat = cls.upper()
    rs = [r for r in recs if r["arm"] == "P" and r["variant"] == f"simple_notional_{cat}"]
    if not rs:
        summary.append(f"- {cls}: no positive-control docs for this class — differential undefined.")
        continue
    p_union = set()
    for r in rs:
        p_union |= set(r["fired_leaf_ids"])
    disc = sorted(lid for lid in p_union
                  if leaves[lid]["class"] == cls and lid not in A_union)
    prec = [lid for lid in disc if leaves[lid]["track"] == "precision"]
    summary.append(f"- {cls}: {len(disc)} discriminator candidates ({len(prec)} precision-track, "
                   f"{len(disc) - len(prec)} recall-track) of {len(p_union)} leaves firing on P/{cat}.")
    for lid in prec:
        row = leaves[lid]
        n = sum(1 for r in rs if lid in r["fired_leaf_ids"])
        plines.append(f"- `{lid}` [{row['track']}/{row['class']}, {cascade_group(row)}] P/{cat} {n}/{len(rs)} "
                      f"— query: `{row['query']}`")
    print(summary[-1])
    for lid in disc:
        print("   ", lid, leaves[lid]["track"])
(DOCS / "p-differential.md").write_text("\n".join(summary) + "\n\nPrecision-track discriminator candidates:\n\n" +
                                       "\n".join(plines) + "\n")
