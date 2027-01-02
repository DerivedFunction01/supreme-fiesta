"""CENSUS: the exhaustive enumeration, produced by reading. Every
dimension the generator varies, counted by running the generator
itself; the record is regenerable and byte-identical on a re-run
over the same store."""
import json
import pathlib

from . import dbread
from . import expand as expand_mod
from . import patterns as patterns_mod


class CensusSnapshot:
    """One per-run census snapshot: the mined pattern forms and the
    census record are each computed once and reused by every census
    consumer in the run. Served-state reads stay live."""

    def __init__(self, store):
        self.store = pathlib.Path(store)
        self._forms = None
        self._record = None

    @property
    def pattern_forms(self):
        """The run's pattern index: pattern mining over the
        store's mined windows, run once for the snapshot."""
        if self._forms is None:
            self._forms = patterns_mod.pattern_candidates(self.store)
        return self._forms

    def record(self):
        """The census record, computed once for the snapshot."""
        if self._record is None:
            self._record = _census_record(self.store, self)
        return self._record

    def unserved(self):
        """The snapshot record's unserved face, read live."""
        return unserved(self.store, self.record())


def _census_record(store, snapshot):
    """The census record over a store, in sorted canonical
    form, over one snapshot's pattern forms."""
    nodes = dbread.nodes(store)
    bound = [n for n in nodes if n.get("bound")]
    ctx = expand_mod.context(store)
    dimensions, touched = {}, {}
    for node in bound:
        seen = set()
        for prop, _cand in expand_mod.variants(node, ctx):
            dimensions[prop] = dimensions.get(prop, 0) + 1
            seen.add(prop)
        for prop in seen:
            touched[prop] = touched.get(prop, 0) + 1
    forms = snapshot.pattern_forms
    families = {}
    for form in forms:
        fam = families.setdefault(form["parent"], {
            "anchor_class": form.get("class"), "patterns": 0,
            "specimens": 0})
        fam["patterns"] += 1
        fam["specimens"] += form.get("specimens", 0)
    vocab = ctx["vocab"]
    return {
        "kind": "dimension-census",
        "bound_nodes": len(bound),
        "dimensions": {k: {"variants": dimensions[k],
                           "nodes": touched[k]}
                       for k in sorted(dimensions)},
        "dimension_total": sum(dimensions.values()),
        "pattern_families": {k: families[k] for k in sorted(families)},
        "pattern_total": len(forms),
        "closed_states": closed_states(store),
        "vocabularies": {
            "between": sorted(vocab["between"]),
            "near": sorted(vocab["near"]),
            "governing": sorted(vocab["governing"]),
            "scopes_generated": list(expand_mod.SCOPES_GENERATED),
            "thresholds": list(expand_mod.THRESHOLDS),
            "context_sets": {k: len(v) for k, v in
                             sorted(ctx["context_sets"].items())},
        },
    }


def dimension_census(store, snapshot=None):
    """The census record over a store, in sorted canonical
    form. With a snapshot supplied, the snapshot's record
    serves; without one, a snapshot is built for this call."""
    if snapshot is None:
        snapshot = CensusSnapshot(store)
    return snapshot.record()


def closed_states(store):
    """The closed-state enumeration, reproducible from the store
    alone: the cells chain's AT_CEILING cells and the dispatch
    chain's alpha-pruned candidates."""
    from . import cells as cells_mod
    latest = cells_mod.latest_cells(store)
    at_ceiling = sorted(c for c, r in latest.items()
                        if r.get("state") == "AT_CEILING")
    return {"at_ceiling": at_ceiling,
            "alpha_pruned": dbread.closed_alpha_pruned(store)}


def unserved(store, census):
    """Census entries the store's record has never served. Served
    reads the candidates chain; the closed sets read the dispatch
    chain's second-look servings."""
    deltas, pattern_parents = set(), set()
    for e in dbread.stream_entries(store, "candidates"):
        cand = e["node"]
        if cand.get("delta"):
            deltas.add(cand["delta"])
        if cand.get("delta") == "pattern":
            pattern_parents.add(cand.get("parent"))
    looked_cells, looked_cands = set(), set()
    for r in (e["node"] for e in
              dbread.stream_entries(store, "dispatch", kind="second-look")):
        if r.get("cell"):
            looked_cells.add(r["cell"])
        if r.get("candidate"):
            looked_cands.add(r["candidate"])
    closed = census.get("closed_states") or {"at_ceiling": [],
                                             "alpha_pruned": []}
    return {
        "dimensions": sorted(
            d for d in census["dimensions"] if d not in deltas),
        "pattern_families": sorted(
            f for f in census["pattern_families"]
            if f not in pattern_parents),
        "closed": {
            "at_ceiling": [c for c in closed["at_ceiling"]
                           if c not in looked_cells],
            "alpha_pruned": [c for c in closed["alpha_pruned"]
                             if c not in looked_cands]},
    }


def census_json(store):
    """The census as canonical JSON (the byte-identity surface)."""
    return json.dumps(dimension_census(store), indent=1,
                      sort_keys=True) + "\n"
