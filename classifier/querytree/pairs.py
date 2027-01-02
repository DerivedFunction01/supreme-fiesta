"""Pair extraction: the generative stage's mining act, in rounds.

Pairs key on the normalized construction; surface variants ride as
data. Extraction serves anchors in deficit round-robin order, and
a budget-stopped round's statistics carry the span marking.
"""
import pathlib

from . import db
from . import dbread
from .measure import measure_face, scan
from .store import node_hash


def _pair_id(anchor, form, width):
    return node_hash({"anchor": anchor, "form": form, "width": width})


def _serve(anchor, di, i, shared, pairs, budget=None):
    """Serve one anchor occurrence from the shared scan's per-document
    form hits. Returns True when the pair budget is reached by a
    recorded hit; the fold path passes no budget."""
    toks = shared.tokens(di)
    for form, j, n in shared.form_hits[di]:
        if shared.forms[form][0] == anchor:
            continue
        dist = min(abs(j - i), abs(j + n - 1 - i))
        width = next((w for w in shared.widths if w >= dist), None)
        if width is None:
            continue
        pid = _pair_id(anchor, form, width)
        rec = pairs.setdefault(pid, {
            "pair_id": pid, "anchor": anchor, "form": form,
            "width": width, "hits": 0, "docs": set(),
            "variants": set()})
        rec["hits"] += 1
        rec["docs"].add(di)
        rec["variants"].add(" ".join(toks[j:j + n]))
        if budget is not None and len(pairs) >= budget:
            return True
    return False


def extract(store, rows, budget):
    """Extract candidate pairs over a slice, to the pair budget."""
    store = pathlib.Path(store)
    shared = scan(store, rows)
    anchors = shared.anchors
    occurrences = shared.occurrences
    face = measure_face(shared)
    pairs = {}
    served = set()
    cursors = {a: 0 for a in anchors}
    stopped = False
    active = [a for a in anchors if occurrences[a]]
    while active and not stopped:
        remaining = []
        for anchor in active:
            di, i = occurrences[anchor][cursors[anchor]]
            cursors[anchor] += 1
            served.add(anchor)
            if _serve(anchor, di, i, shared, pairs, budget):
                stopped = True
            if cursors[anchor] < len(occurrences[anchor]):
                remaining.append(anchor)
            if stopped:
                break
        active = remaining
    out = []
    for rec in pairs.values():
        rec = dict(rec)
        rec["docs"] = sorted(rec["docs"])
        rec["spread"] = len(rec["docs"])
        rec["variants"] = sorted(rec["variants"])
        out.append(rec)
    out.sort(key=lambda r: r["pair_id"])
    return {
        "anchors_total": face["anchors_total"],
        "anchors_served": len(served),
        "pairs_emitted": len(out),
        "measured_bound": face["pairs_upper_bound"],
        "window_density": face["window_density"],
        "budget": budget,
        "budget_stopped": stopped,
        "statistics_face": "span" if stopped else "frame",
        "degenerate_intake": {
            "documents_no_windows": face["documents_no_windows"],
            "documents_supplied": face["documents"]},
        "documents_with_year": face["documents_with_year"],
        "documents_total": face["documents"],
        "pairs": out,
    }


def emit_frontier(writer, result):
    """Emit a round's pairs as FRONTIER records through the writer."""
    for rec in result["pairs"]:
        writer.append("frontier", {
            "kind": "pair", "state": "FRONTIER",
            "pair_id": rec["pair_id"], "anchor": rec["anchor"],
            "form": rec["form"], "width": rec["width"],
            "hits": rec["hits"], "spread": rec["spread"],
            "variants": rec["variants"],
            "statistics_face": result["statistics_face"]})
    return len(result["pairs"])


def folded_anchors(store, round_id):
    """The round's folded anchors and pair count, from its progress."""
    folded, count = {}, 0
    for entry in dbread.stream_entries(store, "dispatch", kind="pair-fold"):
        node = entry["node"]
        if node.get("round") == round_id:
            folded[node["anchor"]] = node["pairs"]
            count += node["pairs"]
    return folded, count


def frontier_pair_ids(store, round_id):
    """Pair ids already in the frontier chain for a round."""
    ids = set()
    for entry in dbread.stream_entries(store, "frontier", kind="pair"):
        node = entry["node"]
        if node.get("round") == round_id:
            ids.add(node["pair_id"])
    return ids


def open_round(store):
    """The store's in-progress pair round, if one stands open."""
    opened, closed = [], set()
    for entry in dbread.stream_entries(store, "dispatch", kind="pair-round"):
        node = entry["node"]
        if node.get("state") == "open":
            opened.append(node["round"])
        elif node.get("state") == "closed":
            closed.add(node["round"])
    for round_id in reversed(opened):
        if round_id not in closed:
            return round_id
    return None


def fold_round(writer, store, rows, budget, round_id):
    """Fold a pair round per exhausted anchor, resuming by progress.
    Service is deficit round-robin; folded anchors never re-serve."""
    shared = scan(store, rows)
    anchors = shared.anchors
    occurrences = shared.occurrences
    folded, _progress_pairs = folded_anchors(store, round_id)
    resumed = len(folded)
    emitted = frontier_pair_ids(store, round_id)
    total = len(emitted)
    cursors = {a: 0 for a in anchors}
    # An anchor's pair records are held only while that anchor is
    # in service: its bucket is created on first serve and dropped
    # at its fold.
    pending = {}
    active = [a for a in anchors if occurrences[a]]
    stopped = total >= budget
    while active and not stopped:
        remaining = []
        for anchor in active:
            di, i = occurrences[anchor][cursors[anchor]]
            _serve(anchor, di, i, shared,
                   pending.setdefault(anchor, {}))
            cursors[anchor] += 1
            if cursors[anchor] < len(occurrences[anchor]):
                remaining.append(anchor)
                continue
            new = []
            for rec in pending[anchor].values():
                rec = dict(rec)
                rec["docs"] = sorted(rec["docs"])
                rec["spread"] = len(rec["docs"])
                rec["variants"] = sorted(rec["variants"])
                new.append(rec)
            new.sort(key=lambda r: r["pair_id"])
            missing = [r for r in new if r["pair_id"] not in emitted]
            if total + len(missing) > budget:
                stopped = True
                break
            del pending[anchor]
            if anchor not in folded:
                writer.append("dispatch", {
                    "kind": "pair-fold", "round": round_id,
                    "anchor": anchor, "pairs": len(new)})
                folded[anchor] = len(new)
            for rec in missing:
                writer.append("frontier", {
                    "kind": "pair", "state": "FRONTIER",
                    "round": round_id, "pair_id": rec["pair_id"],
                    "anchor": anchor, "form": rec["form"],
                    "width": rec["width"], "hits": rec["hits"],
                    "spread": rec["spread"],
                    "variants": rec["variants"]})
                emitted.add(rec["pair_id"])
            total += len(missing)
            yield {"anchor": anchor, "pairs": len(missing),
                   "total": total}
        active = remaining
    return {"round": round_id, "anchors_total": len(anchors),
            "anchors_folded": len(folded), "anchors_resumed": resumed,
            "pairs_folded": total, "budget": budget,
            "budget_stopped": stopped,
            "statistics_face": "span" if stopped else "frame"}


def extract_folded(store, rows, budget, round_id=None):
    """Run a folded pair round to completion (or its budget stop).
    Without a round id, the store's open round resumes by default."""
    with db.Writer(store) as writer:
        if round_id is None:
            round_id = open_round(store)
            if round_id is None:
                opens = sum(1 for e in dbread.stream_entries(
                    store, "dispatch", kind="pair-round")
                    if e["node"].get("state") == "open")
                round_id = f"pair-round-{opens + 1}"
                writer.append("dispatch", {
                    "kind": "pair-round", "round": round_id,
                    "state": "open"})
        elif open_round(store) != round_id:
            writer.append("dispatch", {
                "kind": "pair-round", "round": round_id,
                "state": "open"})
        gen = fold_round(writer, store, rows, budget, round_id)
        face = None
        while True:
            try:
                next(gen)
            except StopIteration as done:
                face = done.value
                break
        if not face["budget_stopped"]:
            writer.append("dispatch", {
                "kind": "pair-round", "round": round_id,
                "state": "closed"})
    return face
