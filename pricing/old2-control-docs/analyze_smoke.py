import json, csv, re, collections, sys
REPO = "/home/hatch/workspace/derivative-user-lifecycle"
recs = [json.loads(l) for l in open(f"{REPO}/pricing/old2-control-docs/smoke.jsonl")]
leaves = {r["leaf_id"]: r for r in csv.DictReader(open(f"{REPO}/harvest/query-register.csv")) if r["standing"] == "standing"}

print("=== STATE PROOF PER ARM ===")
for arm in "ABMCP":
    rs = [r for r in recs if r["arm"] == arm]
    if not rs: continue
    instr0 = sum(1 for r in rs if r["state"]["n_instruments"] == 0)
    counts0 = sum(1 for r in rs if all(v == 0 for v in r["state"]["exposure_counts_fresh"].values()))
    emap_false = sum(1 for r in rs if not any(r["state"]["exposure_map"].values()))
    emap_true_cats = collections.Counter()
    for r in rs:
        for k, v in r["state"]["exposure_map"].items():
            if v: emap_true_cats[k] += 1
    deriv0 = sum(1 for r in rs if r["state"]["json_derivatives_count"] == 0)
    mitig_none = sum(1 for r in rs if all(v == "none" for v in r["state"]["json_mitigation"].values()))
    words = [r["n_words"] for r in rs]
    print(f"arm {arm}: n={len(rs)} words {min(words)}-{max(words)} | instruments==0: {instr0}/{len(rs)} | fresh counts all 0: {counts0}/{len(rs)} | exposure_map all False: {emap_false}/{len(rs)} (True cats: {dict(emap_true_cats)}) | json derivatives==0: {deriv0}/{len(rs)} | mitigation all none: {mitig_none}/{len(rs)}")

print("\n=== POSITIVE ARM DETAIL ===")
for r in recs:
    if r["arm"] == "P":
        s = r["state"]
        print(r["doc_id"], "cats", s["instrument_categories"], "emap True:", [k for k, v in s["exposure_map"].items() if v], "jsonderiv", s["json_derivatives_count"])

print("\n=== THREE-WAY SPLIT (leaves ever firing across arm docs), per track x class ===")
for arm in ("A", "B", "M"):
    rs = [r for r in recs if r["arm"] == arm]
    prose, instr = set(), set()
    for r in rs:
        prose |= set(r["fired_prose_only"]); instr |= set(r["fired_with_instrument_leg"])
    tiers = collections.defaultdict(lambda: [0, 0, 0, 0])  # total, prose_only, with_instr, silent
    for lid, row in leaves.items():
        key = (row["track"], row["class"])
        tiers[key][0] += 1
        if lid in instr: tiers[key][2] += 1
        elif lid in prose: tiers[key][1] += 1
        else: tiers[key][3] += 1
    print(f"-- arm {arm} ({len(rs)} docs): prose_only={len(prose - instr)} with_instr={len(instr)} silent={609 - len(prose | instr)}")
    for key in sorted(tiers):
        t, p, i, s = tiers[key]
        print(f"   {key[0]:9s} {key[1]:6s} total={t:3d} prose_only={p:3d} with_instr={i:3d} silent={s:3d}")

print("\n=== PER-DOC FIRING MEANS BY ARM ===")
for arm in "ABMCP":
    rs = [r for r in recs if r["arm"] == arm]
    if rs:
        print(arm, "mean fired/doc", round(sum(len(r['fired_leaf_ids']) for r in rs) / len(rs), 1),
              "mean prose_only", round(sum(len(r['fired_prose_only']) for r in rs) / len(rs), 1),
              "mean with_instr", round(sum(len(r['fired_with_instrument_leg']) for r in rs) / len(rs), 1))

print("\n=== ARM A FIRED LEAVES (union) ===")
rs = [r for r in recs if r["arm"] == "A"]
union = set()
for r in rs: union |= set(r["fired_leaf_ids"])
for lid in sorted(union):
    row = leaves[lid]
    print(f"  {lid} [{row['track']}/{row['class']}] {row['query']!r} docs={[r['doc_id'] for r in rs if lid in r['fired_leaf_ids']]}")

print("\n=== HAND VERIFICATION (independent checker) ===")
def norm_tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())
def check_phrase(text, phrase):
    toks, ph = norm_tokens(text), norm_tokens(phrase)
    return any(toks[i:i+len(ph)] == ph for i in range(len(toks) - len(ph) + 1))
def check_near(text, a, b, n):
    toks = norm_tokens(text)
    A = [i for i in range(len(toks)) if toks[i:i+len(norm_tokens(a))] == norm_tokens(a)]
    B = [i for i in range(len(toks)) if toks[i:i+len(norm_tokens(b))] == norm_tokens(b)]
    if not A or not B: return False
    la, lb = len(norm_tokens(a)), len(norm_tokens(b))
    return any(max(y - (x + la), x - (y + lb), 0) <= n for x in A for y in B)

# pick checks: from arm A and B records, spanning phrase / NEAR / OR / AND forms
checks = []
for r in recs:
    if r["arm"] not in ("A", "B"): continue
    for lid in r["fired_leaf_ids"]:
        q = leaves[lid]["query"]
        checks.append((lid, r["doc_id"], q, True))
    # also two silent leaves per doc for negative checks
    silent = [lid for lid in leaves if lid not in r["fired_leaf_ids"]]
    for lid in silent[:1]:
        checks.append((lid, r["doc_id"], leaves[lid]["query"], False))
    if len(checks) > 60: break

verified = 0; attempts = 0; details = []
for lid, doc_id, q, expected in checks:
    text = open(f"{REPO}/pricing/old2-control-docs/texts/{doc_id}.txt").read()
    got = None
    m = re.fullmatch(r'"([^"]+)"', q)
    if m: got = check_phrase(text, m.group(1))
    elif re.fullmatch(r"[a-z ]+", q): got = check_phrase(text, q)
    else:
        m = re.fullmatch(r'(.+?) NEAR\((\d+)\) (.+)', q)
        if m: got = check_near(text, m.group(1).strip('"'), m.group(3).strip('"'), int(m.group(2)))
        elif " OR " in q and "NEAR" not in q and "AND" not in q:
            got = any(check_phrase(text, part.strip().strip('"')) for part in q.split(" OR "))
    if got is None: continue
    attempts += 1
    ok = (got == expected)
    verified += ok
    details.append((lid, doc_id, q, expected, got, ok))
    if attempts >= 14: break
for d in details: print("  ", d)
print(f"agreement: {verified}/{attempts}")
