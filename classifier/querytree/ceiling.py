"""CEILING: a cell's upper bound, priced over that cell.
The greedy path prices single additions in improving order,
with a bounded pair probe at a stall; the budget binds inside."""
from collections import OrderedDict

from . import dbread
from . import expand as expand_mod
from . import screen as screen_mod

PROBE_SINGLES = 8
VARIANT_CACHE_PARENTS = 8


def serving_nodes(store, cell):
    """Bound nodes serving a cell (class, era) pair."""
    return dbread.serving_nodes(store, cell)


_VARIANT_ROW_CACHE = OrderedDict()


def _context_key(ctx):
    return (tuple(sorted(ctx["maxima"].items())),
            tuple(sorted(ctx["tested_sets"])),
            len(ctx["pairs"]), len(ctx["surfaces"]),
            tuple(sorted((k, len(v))
                         for k, v in ctx["alternates"].items())))


def _parent_rows(store, ctx, node):
    """One parent's enumerated variant rows, from the bounded
    per-context cache or enumerated on a miss; the enumeration
    streams, so no pass materializes the whole variant graph."""
    key = (str(store), _context_key(ctx), node["form_id"])
    rows = _VARIANT_ROW_CACHE.get(key)
    if rows is not None:
        _VARIANT_ROW_CACHE.move_to_end(key)
        return rows
    rows = [(h, hg, cand) for _prop, cand, h, hg
            in expand_mod.variant_rows(node, ctx)]
    _VARIANT_ROW_CACHE[key] = rows
    while len(_VARIANT_ROW_CACHE) > VARIANT_CACHE_PARENTS:
        _VARIANT_ROW_CACHE.popitem(last=False)
    return rows


def stream_neighbours(store, cell):
    """Stream the cell's neighbour rows (hash, generated hash,
    candidate), hash-distinct, in serving-parent then enumeration
    order. The full graph is never materialized."""
    ctx = expand_mod.context(store)
    seen = set()
    for node in serving_nodes(store, cell):
        for h, hg, cand in _parent_rows(store, ctx, node):
            if h not in seen:
                seen.add(h)
                yield h, hg, cand


def neighbours(store, cell):
    """The cell's one-step neighbour candidates, hash-distinct."""
    return [cand for _h, _hg, cand in stream_neighbours(store, cell)]


def neighbour_generated_hashes(store, cell):
    """The cell's neighbours' GENERATED-state hashes, from the
    shared enumeration: remaining-space counting hashes nothing."""
    seen, out = set(), []
    for _h, hg, _cand in stream_neighbours(store, cell):
        if hg not in seen:
            seen.add(hg)
            out.append(hg)
    return out


class _Deferred(Exception):
    """The priced-combination budget is spent; defer on record."""


def greedy_ceiling(store, cell, face_of, budget, beam=1,
                   claims_of=None, alpha=0.0, depth_cap=None,
                   recorded_pruned=frozenset()):
    """Price a cell's combinations greedily to its ceiling. The
    budget binds inside the loop; a stall runs one pair probe.
    Beam width keeps that many path states per step."""
    neighbour_rows = list(stream_neighbours(store, cell))
    cands = [cand for _h, _hg, cand in neighbour_rows]
    hash_of = {id(cand): h for h, _hg, cand in neighbour_rows}
    base = serving_nodes(store, cell)
    by_id = {n["form_id"]: n for n in base}
    tried = 0

    def price(nodes):
        nonlocal tried
        if tried >= budget:
            raise _Deferred
        tried += 1
        return face_of(nodes)

    def score(face):
        return (min(face["precision"], face["recall"]),
                face["precision"] + face["recall"])

    def direction(cand):
        parent = by_id.get(cand.get("parent"))
        return expand_mod.direction_of(parent, cand) if parent \
            else "neutral"

    if claims_of is not None \
            and hasattr(claims_of, "claims_of"):
        claims_of = claims_of.claims_of
    if claims_of is None:
        claims_of = getattr(face_of, "claims_of", None)
    chosen, path, probed = [], [], False
    remaining = list(cands)
    pruned_ids, anti_forced = set(), 0
    trailing_narrow = 0
    price_records, alpha_stall = [], False
    by_record = 0
    if recorded_pruned:
        kept = []
        for cand in remaining:
            if hash_of[id(cand)] in recorded_pruned:
                by_record += 1
            else:
                kept.append(cand)
        remaining = kept
    try:
        best = price(list(base))
        states = [([], [], best)]
        while remaining:
            next_states = []
            first_solos = None
            for st_chosen, st_path, st_face in states:
                if depth_cap is not None \
                        and len(st_chosen) >= depth_cap:
                    continue
                st_ids = {id(c) for c in st_chosen}
                pool = [c for c in remaining
                        if id(c) not in st_ids
                        and id(c) not in pruned_ids]
                if claims_of is not None:
                    union = claims_of(list(base) + st_chosen)
                    kept = []
                    for cand in pool:
                        if claims_of([cand]) <= union:
                            pruned_ids.add(id(cand))
                        else:
                            kept.append(cand)
                    pool = kept
                winner, winner_face, solos = None, None, []
                for cand in pool:
                    face = price(list(base) + st_chosen + [cand])
                    solos.append((score(face), cand, face))
                    if winner is None or score(face) > score(winner_face):
                        winner, winner_face = cand, face
                if first_solos is None:
                    first_solos = solos
                if winner is None or score(winner_face) <= score(st_face):
                    continue
                if alpha > 0:
                    gain = score(winner_face)[0] - score(st_face)[0]
                    if gain < alpha * len(solos):
                        price_records.append({
                            "candidate": hash_of[id(winner)],
                            "gain": gain, "price": len(solos),
                            "face": {"precision":
                                     winner_face["precision"],
                                     "recall": winner_face["recall"]},
                            "alpha_pruned": True})
                        alpha_stall = True
                        continue
                if st_chosen == chosen:
                    if trailing_narrow >= 2 \
                            and direction(winner) == "tightening":
                        alts = [(s, c, f) for s, c, f in solos
                                if direction(c) != "tightening"
                                and s > score(st_face)]
                        if alts:
                            alts.sort(key=lambda t: t[0], reverse=True)
                            winner, winner_face = alts[0][1], alts[0][2]
                            anti_forced += 1
                next_states.append((st_chosen + [winner],
                                    st_path + [winner.get("parent") + ":"
                                               + winner.get("delta", "")],
                                    winner_face))
            if next_states:
                next_states.sort(key=lambda s: score(s[2]), reverse=True)
                states = next_states[:max(1, beam)]
                new_chosen, new_path, new_face = states[0]
                adopted_ids = {id(c) for c in new_chosen}
                for cand in new_chosen:
                    if cand not in chosen:
                        trailing_narrow = trailing_narrow + 1 \
                            if direction(cand) == "tightening" else 0
                remaining = [c for c in remaining
                             if id(c) not in adopted_ids]
                chosen, path, best = new_chosen, new_path, new_face
                continue
            if alpha_stall:
                break
            if depth_cap is not None \
                    and len(chosen) + 2 > depth_cap:
                break
            if probed:
                break
            probed = True
            solos = first_solos or []
            top = [c for _, c, _ in sorted(
                solos, key=lambda s: s[0], reverse=True)[:PROBE_SINGLES]]
            pair, pair_face = None, None
            for i in range(len(top)):
                for j in range(i + 1, len(top)):
                    face = price(list(base) + chosen + [top[i], top[j]])
                    if pair is None or score(face) > score(pair_face):
                        pair, pair_face = (top[i], top[j]), face
            if pair is not None and score(pair_face) > score(best):
                chosen.extend(pair)
                for cand in pair:
                    if cand in remaining:
                        remaining.remove(cand)
                    path.append("pair:" + cand.get("parent") + ":"
                                + cand.get("delta", ""))
                    trailing_narrow = trailing_narrow + 1 \
                        if direction(cand) == "tightening" else 0
                best = pair_face
                states = [(chosen, path, best)]
                continue
            break
    except _Deferred:
        return {"cell": cell, "state": "deferred",
                "enumerated": len(cands), "budget": budget,
                "combinations_tried": tried,
                "unpriced_remaining": len(cands) - len(chosen),
                "path": path, "beam": beam,
                "pruned_by_bound": len(pruned_ids),
                "anti_narrowing_forced": anti_forced,
                "price_records": price_records,
                "priced_by_record": by_record,
                "depth_cap": depth_cap}
    reached = best["precision"] >= 0.90 and best["recall"] >= 0.90
    return {"cell": cell,
            "state": "unadopted" if reached else "at-ceiling",
            "basis": "greedy path with bounded pair probe",
            "enumerated": len(cands), "budget": budget,
            "combinations_tried": tried,
            "unpriced_remaining": len(remaining) if reached else 0,
            "best_face": best, "path": path, "beam": beam,
            "pruned_by_bound": len(pruned_ids),
            "anti_narrowing_forced": anti_forced,
            "price_records": price_records,
            "priced_by_record": by_record,
            "depth_cap": depth_cap}
