"""EXPAND: one-property candidate generation over the store's nodes.

Each candidate differs from its named parent in exactly one property;
every class's vocabulary is list data or the hit store's records
(the store-carried records), and duplicates die at insert by hash.
"""
import pathlib
from collections import OrderedDict

from ..boilerplate import BOILERPLATE_CLASSES
from . import anchors as anchors_mod
from . import dbingest
from . import dbread
from . import screen as screen_mod
from .store import node_hash

CLAIMS = ["ACTIVE_YE", "EXITED_YE", "EXPLICIT_NONE", "UNSPLIT_MENTION"]
GEN4 = ["pre2001", "fas133", "fas161", "offsetting_asu"]
THRESHOLDS = (2, 3, 5, 10)
SCOPES_GENERATED = ("sentence", "local_window")
KIND_RANK = {"phrase": 0, "token": 1, "near_phrase": 2,
             "near_chain": 2, "between": 3}
SCOPE_RANK = {"sentence": 0, "local_window": 1, "section": 2}
TIGHTENING = {"exclude_boilerplate", "min_firings", "context_set",
              "join"}


def leg_anchor(leg):
    """The leg's first surface token, the shared anchor derivation."""
    texts = anchors_mod._leg_texts({"legs": [leg]})
    for text in texts:
        toks = anchors_mod.tokens(text)
        if toks:
            return toks[0]
    return None


def direction_of(parent, cand):
    """A delta's direction: tightening, widening, or neutral.
    Computed from the changed property, never from a label."""
    prop = cand.get("delta")
    if prop in TIGHTENING:
        return "tightening"
    if prop == "or_series":
        return "widening"
    if prop == "surface_form":
        return "neutral"
    if prop == "negation_scope":
        old = {screen_mod.negation_match_form(n)[2]: n.get("scope")
               for n in parent.get("negations") or []}
        for neg in cand.get("negations") or []:
            key = screen_mod.negation_match_form(neg)[2]
            if old.get(key) != neg.get("scope"):
                return ("tightening" if SCOPE_RANK[neg["scope"]]
                        < SCOPE_RANK[old[key]]
                        else "widening")
        return "neutral"
    if prop == "leg_kind":
        for i, leg in enumerate(cand.get("legs") or []):
            old = (parent.get("legs") or [])[i]
            if leg.get("kind") != old.get("kind"):
                return ("tightening" if KIND_RANK[leg["kind"]]
                        < KIND_RANK[old["kind"]] else "widening")
        return "neutral"
    if prop in ("between_width", "near_width"):
        for i, leg in enumerate(cand.get("legs") or []):
            old = (parent.get("legs") or [])[i]
            key = "between_width" if prop == "between_width" \
                else "near_widths"
            new_v = leg.get(key)
            old_v = old.get(key)
            new_w = new_v[0] if isinstance(new_v, list) else new_v
            old_w = old_v[0] if isinstance(old_v, list) else old_v
            if new_w != old_w:
                return "tightening" if new_w < old_w else "widening"
        return "neutral"
    if prop == "era_branches":
        return ("widening" if len(cand.get("era_branches") or [])
                > len(parent.get("era_branches") or [])
                else "tightening")
    return "neutral"


STATIC_CACHE_STORES = 8

_STATIC_CACHE = OrderedDict()


def context(store):
    """The generator's derived context, read from the store.
    The list-derived parts (widths, classes, surfaces,
    alternates, context sets) are static in a store's life and
    cached; the record parts (measure maxima, tested sets,
    frontier pairs, hit-cache alternates) read fresh per call.
    The static cache is bounded: it holds at most
    STATIC_CACHE_STORES stores' static contexts, least
    recently used evicted first, so a long-lived process
    reading many stores holds a bounded duplicate (E-08);
    an evicted store's static context recomputes identically
    on its next read."""
    from . import screen as screen_mod
    store = pathlib.Path(store)
    key = str(store)
    if key in _STATIC_CACHE:
        _STATIC_CACHE.move_to_end(key)
    else:
        _STATIC_CACHE[key] = _static_context(store, screen_mod)
        while len(_STATIC_CACHE) > STATIC_CACHE_STORES:
            _STATIC_CACHE.popitem(last=False)
    ctx = dict(_STATIC_CACHE[key])
    ctx["alternates"] = {k: set(v) for k, v in
                          ctx["alternates"].items()}
    ctx["alternates_sorted"] = {k: sorted(v) for k, v in
                                 ctx["alternates"].items()}
    ctx["maxima"] = {}
    ctx["tested_sets"] = set()
    ctx["pairs"] = []
    _read_records(store, ctx)
    ctx["tested_sorted"] = sorted(ctx["tested_sets"])
    return ctx


def _static_context(store, screen_mod):
    vocab = screen_mod.load_vocabularies(store)
    ctx = {"vocab": vocab,
           "between_widths": sorted(vocab["between"]),
           "near_widths": sorted(vocab["near"]),
           "boilerplate": sorted(BOILERPLATE_CLASSES),
           "maxima": {}, "tested_sets": set(), "pairs": [],
           "alternates": {}, "alternates_sorted": {},
           "tested_sorted": [],
           "surfaces": set(), "context_sets": {}}
    nodes = dbread.nodes(store)
    for node in nodes:
        for item in node.get("or_series") or []:
            if isinstance(item, str):
                ctx["alternates"].setdefault(
                    node.get("risk_class"), set()).add(item)
        for text in anchors_mod._leg_texts(node):
            ctx["surfaces"].add(" ".join(anchors_mod.tokens(text)))
        for item in node.get("or_series") or []:
            if isinstance(item, str):
                ctx["surfaces"].add(item)
    for cand in dbingest.hit_cache_candidates(store):
        cls = cand.get("source_risk_class")
        body = cand.get("body")
        if cls and body:
            ctx["alternates"].setdefault(cls, set()).add(body)
    # Context sets are list data: the compiled set carries its
    # context terms as entries, and no named context set stands
    # in the set, so the context's context_sets stay empty here
    # and a context_set variant forms only over a context a
    # caller supplies with named sets in it.
    from . import patterns as patterns_mod
    ctx["patterns"] = {}
    verbs = set(patterns_mod.SLOT_VERBS)
    modalities = set(patterns_mod.SLOT_MODALITIES)
    for form in patterns_mod.pattern_candidates(store):
        ctx["patterns"].setdefault(form["parent"], []).append(form)
        for slot in form["pattern"]["slots"]:
            if slot["slot"] == "verb":
                verbs.add(slot["text"])
            elif slot["slot"] == "modality":
                modalities.add(slot["text"])
    ctx["pattern_slots"] = {"verbs": sorted(verbs),
                            "modalities": sorted(modalities)}
    ctx["alternates_sorted"] = {k: sorted(v) for k, v in
                                 ctx["alternates"].items()}
    return ctx


def _read_records(store, ctx):
    """The record parts of the context, read fresh per call."""
    for rec in dbread.stream_entries(store, "dispatch"):
        node = rec["node"]
        if node.get("kind") == "measure-maxima":
            ctx["maxima"] = node.get("maxima") or {}
        if node.get("kind") == "context-test" \
                and node.get("state") == "TESTED":
            ctx["tested_sets"].add(node.get("set"))
    for e in dbread.stream_entries(store, "frontier", kind="pair"):
        ctx["pairs"].append(e["node"])


def _base(node):
    return {k: v for k, v in node.items() if k != "form_id"}


def _derived_sorts(ctx):
    """The context's invariant sortings, computed once per
    context (B-14): the width vocabularies, the per-class
    alternate lists, and the tested-set list are properties
    of the context, not of any parent, so generation reads
    them from the context instead of sorting them again for
    every parent. Contexts built by context() carry them
    from construction; a context built elsewhere gains them
    on first use and keeps them for its life."""
    if "between_widths" not in ctx:
        ctx["between_widths"] = sorted(ctx["vocab"]["between"])
        ctx["near_widths"] = sorted(ctx["vocab"]["near"])
        ctx["alternates_sorted"] = {
            k: sorted(v) for k, v in ctx["alternates"].items()}
        ctx["tested_sorted"] = sorted(ctx["tested_sets"])
    return ctx


def variants(node, ctx):
    """Yield (property, candidate) pairs, one property changed each.
    ctx is the generator context; a bare width-vocab dict stands
    as the minimal context (the standing classes only)."""
    if "between" in ctx and "vocab" not in ctx:
        ctx = {"vocab": ctx, "boilerplate": [], "maxima": {},
               "tested_sets": set(), "pairs": [], "alternates": {},
               "alternates_sorted": {}, "tested_sorted": [],
               "surfaces": set(), "context_sets": {},
               "patterns": {}, "pattern_slots": {"verbs": [],
                                                 "modalities": []}}
    ctx = _derived_sorts(ctx)
    vocab = ctx["vocab"]
    base = _base(node)
    for claim in CLAIMS:
        if claim != node.get("state_claim"):
            yield "state_claim", dict(base, state_claim=claim)
    eras = set(node.get("era_branches") or [])
    for era in GEN4:
        cand = dict(base, era_branches=sorted(eras ^ {era}))
        yield "era_branches", cand
    legs = node.get("legs") or []
    for i, leg in enumerate(legs):
        if leg["kind"] == "between":
            for w in ctx["between_widths"]:
                if w != leg.get("between_width"):
                    new = list(legs)
                    new[i] = dict(leg, between_width=w)
                    yield "between_width", dict(base, legs=new)
        if leg["kind"] == "near_chain":
            for w in ctx["near_widths"]:
                if [w] != leg.get("near_widths"):
                    new = list(legs)
                    new[i] = dict(leg, near_widths=[w])
                    yield "near_width", dict(base, legs=new)
    fy = node.get("fy_window", {}).get("value")
    for v in (2, 3):
        if v != fy:
            yield "fy_window", dict(
                base, fy_window={"value": v, "provenance": "list-set"})
    yield from _extension_variants(node, base, ctx)
    for form in ctx["patterns"].get(node.get("form_id"), []):
        yield "pattern", form
    if node.get("pattern"):
        yield from _slot_variants(node, base, ctx)


def _slot_variants(node, base, ctx):
    """Slot alternation over a pattern form: the verb and
    modality slots vary over the attested slot inventory."""
    slots = node["pattern"]["slots"]
    legs = node.get("legs") or []
    if len(legs) != len(slots):
        return
    for idx, slot in enumerate(slots):
        if slot["slot"] == "core":
            continue
        pool = ctx["pattern_slots"].get(
            "verbs" if slot["slot"] == "verb" else "modalities", [])
        for alt in pool:
            if alt == slot["text"]:
                continue
            new = list(legs)
            if " " in alt:
                new[idx] = {"kind": "phrase", "phrase": alt}
            else:
                new[idx] = {"kind": "token", "token": alt}
            new_slots = [dict(s) for s in slots]
            new_slots[idx] = dict(slot, text=alt)
            yield "or_series", dict(
                base, legs=new, pattern={"slots": new_slots})


def _extension_variants(node, base, ctx):
    """The extension classes, each closed on its attestation."""
    legs = node.get("legs") or []
    have = set(node.get("exclude_boilerplate") or [])
    for name in ctx["boilerplate"]:
        if name not in have:
            yield "exclude_boilerplate", dict(
                base, exclude_boilerplate=sorted(have | {name}))
    own = set(node.get("or_series") or [])
    for item in ctx["alternates_sorted"].get(
            node.get("risk_class"), ()):
        if item not in own:
            yield "or_series", dict(
                base, or_series=list(node.get("or_series") or [])
                + [item])
    for i, neg in enumerate(node.get("negations") or []):
        for scope in SCOPES_GENERATED:
            if scope != neg.get("scope"):
                negs = [dict(n) for n in node["negations"]]
                negs[i]["scope"] = scope
                if scope == "local_window":
                    negs[i]["width"] = min(ctx["vocab"]["near"])
                else:
                    negs[i].pop("width", None)
                yield "negation_scope", dict(base, negations=negs)
    for i, leg in enumerate(legs):
        yield from _kind_variants(base, legs, i, leg, ctx)
        yield from _threshold_variants(base, legs, i, leg, ctx)
        yield from _surface_variants(base, legs, i, leg, ctx)
    for name in ctx["tested_sorted"]:
        spec = ctx["context_sets"].get(name)
        if spec and spec.get("risk_class") == node.get("risk_class") \
                and node.get("context_set") != name:
            yield "context_set", dict(base, context_set=name)
    anchors_here = {leg_anchor(leg) for leg in legs}
    for pair in ctx["pairs"]:
        form = pair.get("form") or []
        if pair.get("anchor") in anchors_here and form \
                and form[0] in anchors_here \
                and form[0] != pair.get("anchor") \
                and node.get("join") != {
                        "anchor": pair["anchor"], "other": form[0],
                        "width": pair.get("width")}:
            yield "join", dict(base, join={
                "anchor": pair["anchor"], "other": form[0],
                "width": pair.get("width")})


def _kind_variants(base, legs, i, leg, ctx):
    kind = leg["kind"]
    if kind == "phrase":
        toks = anchors_mod.tokens(leg["phrase"])
        if toks:
            new = list(legs)
            new[i] = {"kind": "token", "token": toks[-1]}
            yield "leg_kind", dict(base, legs=new)
        if len(toks) >= 2:
            new = list(legs)
            new[i] = {"kind": "near_chain",
                      "near_chain": [leg["phrase"]],
                      "near_widths": [min(ctx["vocab"]["near"])]}
            yield "leg_kind", dict(base, legs=new)
    elif kind == "token":
        new = list(legs)
        new[i] = {"kind": "phrase", "phrase": leg["token"]}
        yield "leg_kind", dict(base, legs=new)
    elif kind == "near_chain":
        texts = leg.get("near_chain") or []
        if texts:
            new = list(legs)
            new[i] = {"kind": "phrase", "phrase": texts[0]}
            yield "leg_kind", dict(base, legs=new)


def _threshold_variants(base, legs, i, leg, ctx):
    anchor = leg_anchor(leg)
    maximum = ctx["maxima"].get(anchor or "", 0)
    current = leg.get("min_firings", 1)
    for t in THRESHOLDS:
        if current < t <= maximum:
            new = list(legs)
            new[i] = dict(leg, min_firings=t)
            yield "min_firings", dict(base, legs=new)


def _surface_variants(base, legs, i, leg, ctx):
    if leg["kind"] != "phrase" or not ctx["surfaces"]:
        return
    toks = anchors_mod.tokens(leg["phrase"])
    for pos, tok in enumerate(toks):
        toggled = tok[:-1] if tok.endswith("s") and len(tok) > 2 \
            else tok + "s"
        cand_toks = toks[:pos] + [toggled] + toks[pos + 1:]
        if " ".join(cand_toks) in ctx["surfaces"]:
            new = list(legs)
            new[i] = dict(leg, phrase=" ".join(cand_toks))
            yield "surface_form", dict(base, legs=new)


def variant_rows(node, ctx):
    """Yield (property, candidate, hash, generated_hash) per
    variant, streamed one variant at a time. The candidate
    carries its parent and delta; both hashes are computed
    here, once, at enumeration: the plain hash over the
    candidate as yielded, and the generated hash over the
    same candidate in its GENERATED state, which is the form
    the insert path writes. Consumers pass both hashes
    through; no consumer recomputes a hash this enumeration
    produced (B-08)."""
    for prop, cand in variants(node, ctx):
        cand = dict(cand, parent=node["form_id"], delta=prop)
        yield prop, cand, node_hash(cand), node_hash(
            dict(cand, state="GENERATED"))


def expand(writer, nodes, budget, seen, ctx):
    """Fold up to budget new candidates; returns the round's counts."""
    counts = {"expanded": 0, "duplicates": 0, "considered": 0}
    for node in nodes:
        for prop, cand, _hash, generated_hash in \
                variant_rows(node, ctx):
            if counts["expanded"] >= budget:
                return counts
            counts["considered"] += 1
            cand = dict(cand, state="GENERATED")
            h = generated_hash
            if h in seen:
                counts["duplicates"] += 1
                continue
            seen.add(h)
            writer.append("candidates", cand)
            counts["expanded"] += 1
    return counts
