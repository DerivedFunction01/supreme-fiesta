"""MINE: candidate mining over the consumer's hit store.
Candidates form from category hits co-occurring inside the declared
window forms of the list data; support is counted from the hit
store only. Models nominate; they never label."""
import json
import pathlib
from concurrent.futures import ThreadPoolExecutor

from . import db
from . import dbstate
from .price import hold_state
from .store import node_hash

LISTS_DIR = pathlib.Path(__file__).parent / "lists"
PAIRS_BUDGET_OBJECT = "candidate compositions evaluated per mining run"
NODE_BUDGET_OBJECT = "candidates evaluated"


def _category(entry_id):
    """One hit row's list category, from its entry identity."""
    return str(entry_id).split(":", 1)[0]


def _proxy_classes(row):
    """One hit row's proxy classes: its slot assignments, or the
    unslotted class when it carries none."""
    return list(row.get("slot_assignments") or []) or ["unslotted"]


def window_forms(lists_dir=None):
    """The declared window forms of the list data: the spans
    stated per category pairing, plus the fallback spans a set
    with no pairings declared carries."""
    lists_dir = pathlib.Path(lists_dir or LISTS_DIR)
    data = json.loads((lists_dir / "windows.json").read_text())
    pairings = {}
    for name, spec in (data.get("pairings") or {}).items():
        cats = tuple(sorted(part.strip() for part in name.split("+")))
        spans = spec.get("governing_spans") or spec.get("between_spans") \
            or []
        pairings[cats] = sorted(spans)
    fallback = sorted(data.get("governing_widths")
                      or data.get("between_widths") or [])
    return {"pairings": pairings, "fallback_spans": fallback}


def _spans_for(cat_a, cat_b, windows):
    """The declared spans for one category pairing, or None when
    the list data declares no window form for the pairing."""
    if windows["pairings"]:
        return windows["pairings"].get(tuple(sorted((cat_a, cat_b))))
    return windows["fallback_spans"] or None


def _support_maps(rows):
    """Distinct-document support over the hit store, per list
    entry, per category, and per proxy class: the nomination
    line's re-derived feature surface, counted once."""
    per_list, per_category, per_proxy = {}, {}, {}
    for row in rows:
        doc = row.get("filing_key") or row.get("doc")
        if doc is None:
            continue
        entry_id = row.get("entry_id") or row.get("form_id")
        per_list.setdefault(entry_id, set()).add(doc)
        per_category.setdefault(_category(entry_id), set()).add(doc)
        for proxy in _proxy_classes(row):
            per_proxy.setdefault(proxy, set()).add(doc)
    counts = lambda m: {k: len(v) for k, v in sorted(m.items())}
    return {"per_list": counts(per_list),
            "per_category": counts(per_category),
            "per_proxy_class": counts(per_proxy)}


def nomination_features(candidate, support):
    """One candidate's nomination features: the support of its list
    entries, its categories, and its proxy classes, each counted
    from the hit store only."""
    return {
        "support": candidate["support"],
        "per_list": {e: support["per_list"].get(e, 0)
                     for e in candidate["entries"]},
        "per_category": {c: support["per_category"].get(c, 0)
                         for c in candidate["categories"]},
        "per_proxy_class": {p: support["per_proxy_class"].get(p, 0)
                            for p in candidate["proxy_classes"]},
    }


def form_candidates(rows, windows, pairs_budget=None):
    """Form candidates from hit rows over the declared window forms.
    Returns (candidates, compositions_evaluated, budget_stopped);
    evaluation stops at the pairs budget bound, in deterministic order."""
    rows = list(rows)
    support = _support_maps(rows)
    by_sentence = {}
    for row in rows:
        doc = row.get("filing_key") or row.get("doc")
        entry_id = row.get("entry_id") or row.get("form_id")
        if doc is None or entry_id is None:
            continue
        key = (doc, row.get("sentence_index", 0))
        by_sentence.setdefault(key, []).append(row)
    evaluated, stopped = 0, False
    seen_compositions = set()
    found = {}
    for key in sorted(by_sentence, key=lambda k: (str(k[0]), k[1])):
        entries = {}
        for row in by_sentence[key]:
            entry_id = row.get("entry_id") or row.get("form_id")
            entries.setdefault(entry_id, []).append(row)
        ids = sorted(entries)
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                composition = (ids[i], ids[j])
                if composition not in seen_compositions:
                    if pairs_budget is not None \
                            and evaluated >= pairs_budget:
                        stopped = True
                        return _finish(found, support), evaluated, stopped
                    seen_compositions.add(composition)
                    evaluated += 1
                spans = _spans_for(_category(ids[i]), _category(ids[j]),
                                   windows)
                if not spans:
                    continue
                width = None
                for row_a in entries[ids[i]]:
                    for row_b in entries[ids[j]]:
                        for pos_a in row_a.get("token_positions") or []:
                            for pos_b in row_b.get("token_positions") or []:
                                dist = abs(int(pos_a) - int(pos_b))
                                cover = next(
                                    (s for s in spans if s >= dist), None)
                                if cover is not None and (
                                        width is None or cover < width):
                                    width = cover
                if width is None:
                    continue
                cand_key = (composition, width)
                cand = found.setdefault(cand_key, {
                    "entries": list(composition),
                    "categories": sorted({_category(ids[i]),
                                          _category(ids[j])}),
                    "width": width, "documents": set(),
                    "occurrences": 0, "proxy_classes": set()})
                cand["documents"].add(key[0])
                cand["occurrences"] += 1
                for entry_id in composition:
                    for row in entries[entry_id]:
                        cand["proxy_classes"].update(_proxy_classes(row))
    return _finish(found, support), evaluated, stopped


def _finish(found, support):
    candidates = []
    for cand in found.values():
        cand = dict(cand)
        cand["support"] = len(cand["documents"])
        cand["documents"] = sorted(cand["documents"])
        cand["proxy_classes"] = sorted(cand["proxy_classes"])
        cand["candidate_id"] = node_hash({
            "entries": cand["entries"], "width": cand["width"]})
        cand["features"] = nomination_features(cand, support)
        candidates.append(cand)
    candidates.sort(key=lambda c: (-c["support"], -c["occurrences"],
                                   c["candidate_id"]))
    return candidates


def nominate(candidates, limit=None):
    """Nominate candidates for evaluation, in score order: hit store
    support, then occurrence count, ties by candidate id. A nomination
    carries features and score, and no label."""
    ordered = sorted(candidates, key=lambda c: (
        -c["support"], -c["occurrences"], c["candidate_id"]))
    if limit is not None:
        ordered = ordered[:limit]
    return [{"candidate_id": c["candidate_id"],
             "score": c["support"],
             "occurrences": c["occurrences"],
             "features": c["features"]} for c in ordered]


def candidate_claims(candidate, rows):
    """The documents one candidate claims, evaluated against the hit
    store: a document is claimed when its two entries hit in one
    sentence at a token distance the candidate's width covers."""
    first, second = candidate["entries"]
    width = candidate["width"]
    by_sentence = {}
    for row in rows:
        entry_id = row.get("entry_id") or row.get("form_id")
        if entry_id not in (first, second):
            continue
        doc = row.get("filing_key") or row.get("doc")
        key = (doc, row.get("sentence_index", 0))
        by_sentence.setdefault(key, {}).setdefault(
            entry_id, []).extend(row.get("token_positions") or [])
    claimed = set()
    for (doc, _sent), hits in by_sentence.items():
        if first not in hits or second not in hits:
            continue
        if any(abs(int(a) - int(b)) <= width
               for a in hits[first] for b in hits[second]):
            claimed.add(doc)
    return sorted(claimed)


def evaluate_serial(candidates, rows):
    """Claim evaluation in candidate order: the serial scan the
    parallel fold reproduces exactly."""
    rows = list(rows)
    return {c["candidate_id"]: candidate_claims(c, rows)
            for c in candidates}


def evaluate_parallel(candidates, rows, workers=4):
    """Claim evaluation in parallel under a serial fold: the fold
    merges results in candidate order, so the folded output is the
    serial scan's exactly. This function writes nothing."""
    rows = list(rows)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        results = list(pool.map(
            lambda c: candidate_claims(c, rows), candidates))
    folded = {}
    for cand, claimed in zip(candidates, results):
        folded[cand["candidate_id"]] = claimed
    return folded


def prune_candidates(candidates, claims):
    """Inclusion pruning over hit store claims, with the anti-narrowing guard:
    a candidate is pruned when another's claimed set strictly covers its own
    at no lower support, and no pairing is pruned to nothing."""
    ordered = sorted(candidates, key=lambda c: (
        -c["support"], -c["occurrences"], c["candidate_id"]))
    pairing_best = {}
    for cand in ordered:
        pairing_best.setdefault(tuple(cand["categories"]),
                                cand["candidate_id"])
    kept, pruned = [], []
    for cand in ordered:
        own = set(claims.get(cand["candidate_id"], []))
        covered = any(
            other["candidate_id"] != cand["candidate_id"]
            and own < set(claims.get(other["candidate_id"], []))
            and other["support"] >= cand["support"]
            for other in ordered)
        if covered and pairing_best[tuple(cand["categories"])] \
                != cand["candidate_id"]:
            pruned.append(cand["candidate_id"])
        else:
            kept.append(cand)
    return kept, pruned


def allocate(nominated_ids, candidates, limit=None):
    """Deficit round-robin allocation with score-driven selection:
    each round every category pairing accrues one unit of deficit
    credit and spends it on its highest-scored remaining candidate."""
    by_id = {c["candidate_id"]: c for c in candidates}
    groups = {}
    for cid in nominated_ids:
        cand = by_id[cid]
        groups.setdefault(tuple(cand["categories"]), []).append(cid)
    for group in groups.values():
        group.sort(key=lambda cid: (
            -by_id[cid]["support"], -by_id[cid]["occurrences"], cid))
    order, served = [], 0
    active = sorted(groups)
    while active:
        remaining = []
        for pairing in active:
            if limit is not None and served >= limit:
                return order
            order.append(groups[pairing].pop(0))
            served += 1
            if groups[pairing]:
                remaining.append(pairing)
        active = remaining
    return order


def hit_rows_from_store(store, hit_root=None, cache_root=None):
    """The hit rows a mining run evaluates: the consumer's hit store
    for its recorded pair identity, or the hit rows the engine's
    intake already loaded into the store."""
    if hit_root is not None:
        from corpus.consumer import store as consumer_store
        config = dbstate.get_config(store)
        return consumer_store.read_local(
            hit_root, config.get("corpus_identity"),
            config.get("list_set_identity"),
            cache_root or (pathlib.Path(store) / "hitcache-read"))
    from . import dbingest
    return [{"filing_key": r["doc"], "entry_id": r["form_id"]}
            for r in dbingest.stream_hits(store)]


def run_mining(store, hit_rows=None, lists_dir=None, pairs_budget=None,
               node_budget=None, workers=4):
    """One mining run over the hit store, landed as one run record
    through one writer. The record states its corpus and list-set
    identities, its budgets, and its stop."""
    hold = hold_state(store)
    if hold.get("price_mine_hold"):
        return {"state": "refused-held", "basis": hold.get("basis")}
    store = pathlib.Path(store)
    config = dbstate.get_config(store)
    hit_doc = dbstate.get_document(store, "hit_store") or {}
    corpus_identity = config.get("corpus_identity") \
        or hit_doc.get("corpus_identity")
    list_set_identity = config.get("list_set_identity") \
        or hit_doc.get("list_set_identity")
    if hit_rows is None:
        hit_rows = hit_rows_from_store(store)
    hit_rows = list(hit_rows)
    declared = config.get("declared_bounds") or {}
    if pairs_budget is None:
        pairs_budget = declared.get("pairs_budget")
    if node_budget is None:
        node_budget = declared.get("node_budget")
    windows = window_forms(lists_dir)
    candidates, evaluated, budget_stopped = form_candidates(
        hit_rows, windows, pairs_budget)
    nominations = nominate(candidates)
    claims = evaluate_parallel(candidates, hit_rows, workers)
    kept, pruned = prune_candidates(candidates, claims)
    kept_ids = {c["candidate_id"] for c in kept}
    nominated_ids = [n["candidate_id"] for n in nominations
                     if n["candidate_id"] in kept_ids]
    order = allocate(nominated_ids, kept, limit=node_budget)
    selected = [c for cid in order
                for c in kept if c["candidate_id"] == cid]
    per_document = {}
    for cand in selected:
        for doc in claims[cand["candidate_id"]]:
            per_document.setdefault(doc, []).append(
                cand["candidate_id"])
    if budget_stopped:
        stop, stopped_by = "bound reached", "pairs_budget"
    elif node_budget is not None and len(order) >= node_budget \
            and len(kept) > len(order):
        stop, stopped_by = "bound reached", "node_budget"
    else:
        stop, stopped_by = "plateau", None
    record = {
        "kind": "mining-run", "state": "mined",
        "corpus_identity": corpus_identity,
        "list_set_identity": list_set_identity,
        "stop": stop, "stopped_by": stopped_by,
        "budgets": {
            "pairs_budget": {"object": PAIRS_BUDGET_OBJECT,
                             "value": pairs_budget,
                             "evaluated": evaluated},
            "node_budget": {"object": NODE_BUDGET_OBJECT,
                            "value": node_budget,
                            "evaluated": len(candidates)},
        },
        "candidates": selected,
        "nominations": [n for n in nominations
                        if n["candidate_id"] in kept_ids],
        "pruned": pruned,
        "allocation_order": order,
        "per_document_hits": {doc: sorted(ids) for doc, ids
                              in sorted(per_document.items())},
        "patterns": sorted(c["candidate_id"] for c in selected),
    }
    with db.Writer(store) as writer:
        writer.append("dispatch", record)
    return record


def mine(store, hit_rows=None, **kwargs):
    """The mining act over a store: run_mining under its short
    name, for the command form."""
    return run_mining(store, hit_rows, **kwargs)
