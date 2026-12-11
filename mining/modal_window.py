"""Sliding-window pass over the potential-use adverb/modal family
(coordinator commission, owner-directed 2026-12-01: "if we have
the fixtures now mine for its windows — such as words next to
may").

The slidex form with the anchor set changed from instrument
names to potential-use markers, over BOTH fixture stores and ALL
register bodies (no class filter): the vocabulary of potential
use as it actually appears in derivative-bearing prose.

Anchors, two tiers:
(1) seeds — may, might, could, occasionally, periodically,
    opportunistically; the phrases "from time to time",
    "in the future", "in future periods", "when deemed",
    "as deemed";
(2) mined — potential-use-shaped forms recurring inside the
    seed windows (modal auxiliaries, frequency -ly adverbs,
    temporal/discretion phrases from a shape list), counted over
    the whole stream per era x state and entered as candidates
    with their counts, never hand-listed into the inventory.

Splits: every profile by the body's gold state. Body keying:
unit = accession; state = ACTIVE_YE if the accession carries an
ACTIVE_YE register row in any class, else INACTIVE (the register
keys state per class row; the any-class rule is the named keying
for a cross-class family pass). Era from fiscal year, as pass 1.

Outputs: anchor inventory (per anchor x era x state: occurrences
+ docs), positional profiles per anchor, collocate tables per
anchor (tokens within +-5, ACTIVE vs INACTIVE, instrument-term
and action-verb flags), n-gram candidates containing a seed
anchor (pass-1 form), mined-anchor candidates, and candidate
EFTS forms in the guarded shape (anchor NEAR(10) instrument or
class term — never the anchor alone; "may" unguarded is a month
and the corpus's commonest modal).

Stream: the pass-1 normalized stream (years/numbers/dollars
mapped in-instrument). "may" occurrences include month uses;
the profile shows the contamination (yr0000 concentration) and
the counts stand as counted, named in the account.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from collections import Counter, defaultdict

import kmeans_extract as km
from long_phrase_miner import class_anchor_tokens

WINDOW = 20
COLLOC = 5

SEED_TOKENS = ["may", "might", "could", "occasionally",
               "periodically", "opportunistically"]
SEED_PHRASES = ["from time to time", "in the future",
                "in future periods", "when deemed", "as deemed"]
# mined-anchor shape classes: counted in seed windows, then
# inventoried with whole-stream counts where they recur
MINED_TOKENS = ["shall", "will", "would", "can", "should", "must",
                "sometimes", "frequently", "regularly", "rarely",
                "selectively", "generally", "typically", "primarily",
                "continually", "continuously", "periodically",
                "occasionally", "opportunistically", "deemed"]
MINED_PHRASES = ["at any time", "as needed", "as appropriate",
                 "when appropriate", "if deemed", "as deemed necessary",
                 "as deemed advisable", "in its discretion",
                 "at its discretion", "sole discretion",
                 "from time to time", "in the future",
                 "in future periods", "on occasion", "as deemed"]
ACTION_VERBS = {"enter", "entered", "entering", "use", "used",
                "using", "utilize", "utilized", "employ", "engage",
                "purchase", "purchased", "sell", "sold", "hedge",
                "hedged", "designate", "designated", "terminate",
                "effect", "effected", "obtain", "maintain",
                "establish", "established", "invest", "borrow"}
STOP = {"the", "a", "an", "of", "to", "and", "or", "in", "on",
        "for", "with", "by", "as", "at", "is", "are", "be", "been",
        "it", "its", "we", "our", "company", "such", "that", "this",
        "these", "those", "from", "into", "not", "no", "any",
        "other", "yr0000", "num0000", "amt0000"}


def find_occurrences(toks, anchor_toks):
    """Start indices where the anchor token sequence occurs."""
    n = len(anchor_toks)
    if n == 1:
        return [i for i, t in enumerate(toks) if t == anchor_toks[0]]
    return [i for i in range(len(toks) - n + 1)
            if tuple(toks[i:i + n]) == anchor_toks]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", required=True)
    ap.add_argument("--db-pre", required=True)
    ap.add_argument("--db-post", required=True)
    ap.add_argument("--leaves-py", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--min-active-docs", type=int, default=3)
    args = ap.parse_args()
    t0 = time.time()

    anchors = [(a, tuple(km.inflect_light(t) for t in a.split()))
               for a in SEED_TOKENS + SEED_PHRASES]
    mined_shapes = [(a, tuple(km.inflect_light(t) for t in a.split()))
                    for a in MINED_TOKENS + MINED_PHRASES]
    by_class = class_anchor_tokens(args.leaves_py)
    instrument_terms = set()
    for raw in by_class.values():
        instrument_terms |= {km.inflect_light(t) for t in raw}
    instrument_terms |= {"derivative", "derivatives", "hedge",
                         "hedges", "hedging", "swap", "swaps",
                         "forward", "forwards", "future", "futures",
                         "option", "options", "contract", "contracts"}

    # units: one per accession across both stores
    rows = list(csv.DictReader(open(args.knowns)))
    state_of, fy_of = {}, {}
    for r in rows:
        acc = r["accession"]
        if r["state"] == "ACTIVE_YE":
            state_of[acc] = "ACTIVE_YE"
        elif r["state"] == "INACTIVE" and acc not in state_of:
            state_of[acc] = "INACTIVE"
        fy_of[acc] = int(r["fiscal_year"])
    # accessions whose register rows carry neither state (e.g.
    # UNRESOLVED adjudication notes) are excluded, never relabeled
    units = []
    seen = set()
    for db in (args.db_pre, args.db_post):
        cache = {}
        for acc in sorted(state_of):
            if acc in seen:
                continue
            text = km.body_text(db, acc, cache)
            if text is None:
                continue
            seen.add(acc)
            fy = fy_of[acc]
            from sliding_window import num_map
            toks = [num_map(km.inflect_light(t))
                    for t in km.tokenize_normalized(text, fy)]
            units.append({"accession": acc, "fy": fy,
                          "era": km.era_of(fy),
                          "state": state_of[acc], "toks": toks})
    pops = Counter((u["era"], u["state"]) for u in units)

    inventory = Counter()                # (anchor,era,state) -> occ
    inventory_docs = defaultdict(lambda: defaultdict(set))
    profile = defaultdict(lambda: defaultdict(Counter))
    colloc = defaultdict(Counter)        # (anchor,state) -> tok -> occ
    colloc_docs = defaultdict(lambda: defaultdict(set))
    gram_occ = defaultdict(Counter)
    gram_docs = defaultdict(lambda: defaultdict(set))
    in_window = Counter()                # tokens inside seed windows
    mined_occ = Counter()                # (shape,era,state) -> occ
    mined_docs = defaultdict(lambda: defaultdict(set))

    for u in units:
        key = (u["era"], u["state"])
        toks = u["toks"]
        win_mask = [False] * len(toks)
        for name, atoks in anchors:
            occs = find_occurrences(toks, atoks)
            span = len(atoks)
            for p in occs:
                inventory[(name,) + key] += 1
                inventory_docs[(name,) + key][name].add(u["accession"])
                for d in range(-WINDOW, WINDOW + 1):
                    j = p + d
                    if d < 0 and 0 <= j:
                        profile[(name,) + key][d][toks[j]] += 1
                    elif d >= span and j < len(toks):
                        profile[(name,) + key][d - span + 1][toks[j]] += 1
                for d in range(-COLLOC, COLLOC + span):
                    j = p + d
                    if 0 <= j < len(toks) and j not in range(p, p + span):
                        t = toks[j]
                        if t not in STOP:
                            colloc[(name, u["state"])][t] += 1
                            colloc_docs[(name, u["state"])][t].add(
                                u["accession"])
                for j in range(max(0, p - WINDOW),
                               min(len(toks), p + span + WINDOW)):
                    win_mask[j] = True
                for n in range(2, 7):
                    for s in range(max(0, p - n + 1),
                                   min(p + 1, len(toks) - n + 1)):
                        if s + n >= p + span or s <= p:
                            gram = tuple(toks[s:s + n])
                            if any(gram[k:k + span] == atoks
                                   for k in range(0, n - span + 1)):
                                gram_occ[(name,) + key][gram] += 1
                                gram_docs[(name,) + key][gram].add(
                                    u["accession"])
        for j, t in enumerate(toks):
            if win_mask[j]:
                in_window[t] += 1
        for name, atoks in mined_shapes:
            occs = find_occurrences(toks, atoks)
            for _ in occs:
                mined_occ[(name,) + key] += 1
                mined_docs[(name,) + key][name].add(u["accession"])

    inv_out = []
    for (name, era, state), occ in sorted(inventory.items()):
        inv_out.append({"anchor": name, "era": era, "state": state,
                        "occ": occ,
                        "docs": len(inventory_docs[(name, era, state)][name])})
    profile_out = {}
    for (name, era, state), byd in sorted(profile.items()):
        totals = Counter()
        for ctr in byd.values():
            totals.update(ctr)
        conc = []
        for tok, tot in totals.most_common(40):
            best_d, best_c = max(((d, byd[d].get(tok, 0)) for d in byd),
                                 key=lambda x: x[1])
            conc.append({"token": tok, "occ": tot,
                         "dominant_offset": best_d,
                         "concentration": round(best_c / tot, 4) if tot else 0.0})
        profile_out[f"{name}|{era}/{state}"] = {
            "by_offset": {str(d): [{"token": t, "occ": c}
                                   for t, c in byd[d].most_common(15)]
                          for d in sorted(byd)},
            "word_concentration": conc}
    colloc_out = {}
    for (name, state), ctr in sorted(colloc.items()):
        colloc_out[f"{name}|{state}"] = [
            {"token": t, "occ": c,
             "docs": len(colloc_docs[(name, state)][t]),
             "instrument_term": t in instrument_terms,
             "action_verb": t in ACTION_VERBS}
            for t, c in ctr.most_common(40)]
    candidates = []
    for (name, era, state), docs_map in sorted(gram_docs.items()):
        if state != "ACTIVE_YE":
            continue
        ik = (name, era, "INACTIVE")
        for gram, docs in docs_map.items():
            if len(docs) < args.min_active_docs:
                continue
            candidates.append({
                "construction": " ".join(gram), "anchor": name,
                "era": era, "active_occ": gram_occ[(name, era, state)][gram],
                "active_docs": len(docs),
                "inactive_occ": gram_occ[ik].get(gram, 0),
                "inactive_docs": len(gram_docs[ik].get(gram, ()))})
    candidates.sort(key=lambda c: (-c["active_docs"], c["construction"]))
    mined_out = []
    for (name, era, state), occ in sorted(mined_occ.items()):
        docs = len(mined_docs[(name, era, state)][name])
        if occ >= 10:
            rec = {"anchor": name, "era": era,
                   "state": state, "occ": occ, "docs": docs}
            if " " not in name:
                rec["in_seed_windows_occ"] = in_window.get(name, 0)
            mined_out.append(rec)
    # candidate EFTS forms: guarded shape, attested collocates only
    efts_forms = []
    seen_forms = set()
    for (name, state), ctr in sorted(colloc.items()):
        for t, c in ctr.most_common(40):
            if t in instrument_terms and c >= 5:
                form = f"{name} NEAR(10) {t}" if " " not in name \
                    else f"{name} NEAR(10) {t}"
                if form not in seen_forms:
                    seen_forms.add(form)
                    efts_forms.append({
                        "form": form, "anchor": name,
                        "instrument_term": t, "state_basis": state,
                        "collocate_occ": c,
                        "collocate_docs": len(colloc_docs[(name, state)][t])})
    efts_forms.sort(key=lambda f: -f["collocate_occ"])
    out = {"instrument": "modal window pass 1 (potential-use family)",
           "seed_anchors": [a for a, _ in anchors],
           "populations": {f"{e}/{s}": n for (e, s), n
                           in sorted(pops.items())},
           "n_units": len(units),
           "anchor_inventory": inv_out,
           "profile": profile_out,
           "collocates": colloc_out,
           "candidates": candidates,
           "mined_anchors": mined_out,
           "efts_forms": efts_forms,
           "wall_s": round(time.time() - t0, 1)}
    json.dump(out, open(args.out_json, "w"), indent=1)
    print(f"units {len(units)} pops {out['populations']}")
    print(f"inventory rows {len(inv_out)} candidates {len(candidates)} "
          f"mined {len(mined_out)} efts_forms {len(efts_forms)} "
          f"wall {out['wall_s']}s")


if __name__ == "__main__":
    main()
