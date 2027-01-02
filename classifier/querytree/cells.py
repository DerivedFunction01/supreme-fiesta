"""CELLS: the per-cell face over the refinement grid.
A cell is (risk class, era); era membership is a set on the
node side, a single year-derived era on the document side."""
import json
import pathlib

from . import build as build_mod
from . import db
from . import dbingest
from . import dbread
from . import dbstate
from . import patterns as patterns_mod
from . import pool as pool_mod
from . import price as price_mod
from . import screen as screen_mod

POSITIVE = ("ACTIVE_YE", "EXITED_YE")
TARGET = 0.90


def year_of_doc(doc):
    """The filing year from the document key, or None."""
    try:
        return int(str(doc).rsplit("_", 1)[1])
    except (IndexError, ValueError):
        return None


def era_of_doc(doc, bands=None):
    year = year_of_doc(doc)
    return build_mod.era_of_year(year, bands) if year else None


def _ordered_in(node, text):
    outcomes = screen_mod.fire_legs(node, text)
    return any(o["outcome"] == "in-sentence" for o in outcomes) \
        and _pattern_ordered(node, outcomes, node["pattern_widths"])


def _pattern_claims(node, body):
    """A pattern claims at its stated grain: sentence (within
    one sentence), paragraph (within one between window over
    the form's marker ends), or doc (over the whole body)."""
    grain = node.get("granularity", "sentence")
    if grain == "doc":
        return _ordered_in(node, body)
    if grain == "paragraph":
        ends = node.get("window_ends") or []
        if len(ends) != 2:
            return False
        from . import anchors as anchors_mod
        from . import trie as trie_mod
        toks = anchors_mod.tokens(body)
        matcher = trie_mod.Matcher("anchors", {
            "start": tuple(anchors_mod.tokens(ends[0])),
            "end": tuple(anchors_mod.tokens(ends[1])),
        })
        starts = []
        ends_at = []
        for pattern_id, start, end in matcher.match(toks):
            if pattern_id == "start":
                starts.append((start, end))
            else:
                ends_at.append((start, end))
        cursor = 0
        while True:
            start_hit = next(
                (hit for hit in starts if hit[0] >= cursor), None)
            if start_hit is None:
                return False
            lo = start_hit[1]
            end_hit = next(
                (hit for hit in ends_at if hit[0] >= lo), None)
            if end_hit is None:
                return False
            if _ordered_in(node, " ".join(toks[lo:end_hit[0]])):
                return True
            cursor = end_hit[1]
    for span in patterns_mod.sentence_spans(body):
        if _ordered_in(node, body[span[0]:span[1]]):
            return True
    return False


def _pattern_ordered(node, outcomes, widths):
    """A pattern claims only where its slot legs fire in
    order, each gap within the pattern's own width."""
    from . import anchors as anchors_mod
    spans = []
    for leg, outcome in zip(node.get("legs") or [], outcomes):
        if outcome.get("span") is None:
            return False
        texts = anchors_mod._leg_texts({"legs": [leg]})
        spans.append((outcome["span"],
                      outcome["span"] + len(
                          anchors_mod.tokens(texts[0]))))
    for i, w in enumerate(widths):
        gap = spans[i + 1][0] - spans[i][1]
        if gap < 0 or gap > w:
            return False
    return True


def partition_of(doc):
    """The standing DEV/OOS split over the document key."""
    import hashlib
    return "dev" if int(hashlib.md5(
        f"lane14-sep-split:{doc}".encode()).hexdigest(), 16) % 2 == 0 \
        else "oos"


def compute_cells(store, hits_path, include_candidates=False):
    """Per-cell faces from a hits slice, or the hold's refusal.
    Claims dedupe by document within a cell; an unknown form's gold
    row still counts, by attribution."""
    hold = price_mod.hold_state(store)
    if hold.get("price_mine_hold"):
        return {"state": "refused-held", "basis": hold.get("basis")}
    store = pathlib.Path(store)
    bands = dbstate.era_bands(store)
    nodes = {}
    for n in dbread.nodes(store):
        nodes[n["form_id"]] = n
    dbingest.ingest_hits(store, hits_path)
    rows = list(dbingest.stream_hits(store))
    doc_classes = {}
    for r in rows:
        node = nodes.get(r.get("form_id"))
        if node is not None:
            doc_classes.setdefault(r["doc"], set()).add(
                node["risk_class"])
    claimed, gold_pos, era_less, unattributed = {}, {}, 0, 0
    for r in rows:
        era = era_of_doc(r["doc"], bands)
        if era is None:
            era_less += 1
            continue
        node = nodes.get(r.get("form_id"))
        if node is None:
            if r.get("gold") in POSITIVE:
                classes = doc_classes.get(r["doc"], set())
                if not classes:
                    unattributed += 1
                for cls in classes:
                    gold_pos.setdefault((cls, era), set()).add(r["doc"])
            continue
        if era not in (node.get("era_branches") or []):
            continue
        cell = (node["risk_class"], era)
        claimed.setdefault(cell, set()).add(r["doc"])
        if r.get("gold") in POSITIVE:
            gold_pos.setdefault(cell, set()).add(r["doc"])
    gold_label = {}
    bodies = {}
    for r in rows:
        if r.get("gold"):
            gold_label[r["doc"]] = r["gold"]
        if r.get("body"):
            bodies[r["doc"]] = r["body"]
    if include_candidates:
        from . import screen as screen_mod
        # Each document's era is derived once, here, and the bodies
        # are grouped by it; the candidate pass below reads the era
        # as a lookup over this grouping, never re-deriving it.
        bodies_by_era = {}
        for doc, body in bodies.items():
            bodies_by_era.setdefault(
                era_of_doc(doc, bands), []).append((doc, body))
        for e in dbread.stream_entries(store, "candidates"):
            cand = e["node"]
            parent = nodes.get(cand.get("parent"))
            if parent is None:
                continue
            for era in cand.get("era_branches") or []:
                cell = (parent["risk_class"], era)
                for doc, body in bodies_by_era.get(era, []):
                    if cand.get("pattern_widths"):
                        fired = _pattern_claims(cand, body)
                    else:
                        outcomes = screen_mod.fire_legs(cand, body)
                        fired = any(o["outcome"] == "in-sentence"
                                    and o.get("threshold_met", True)
                                    for o in outcomes)
                    if fired:
                        claimed.setdefault(cell, set()).add(doc)
    faces = {}
    for cell in set(claimed) | set(gold_pos):
        docs = claimed.get(cell, set())
        gold = gold_pos.get(cell, set())
        tp = len(docs & gold)
        fp_split = {}
        for doc in docs - gold:
            label = gold_label.get(doc, "absent")
            fp_split[label] = fp_split.get(label, 0) + 1
        parts = {}
        for part in ("dev", "oos"):
            p_docs = {d for d in docs if partition_of(d) == part}
            p_gold = {d for d in gold if partition_of(d) == part}
            p_tp = len(p_docs & p_gold)
            parts[part] = {
                "claimed": len(p_docs), "gold_positive": len(p_gold),
                "tp": p_tp,
                "precision": p_tp / len(p_docs) if p_docs else 0.0,
                "recall": p_tp / len(p_gold) if p_gold else 0.0}
        face = {
            "claimed": len(docs), "gold_positive": len(gold), "tp": tp,
            "precision": tp / len(docs) if docs else 0.0,
            "recall": tp / len(gold) if gold else 0.0,
            "fp_by_label": fp_split, "partitions": parts}
        if not docs and gold and all(
                dbread.is_doc_fully_read(store, d) for d in gold):
            face["basis"] = "index-certified"
        faces[f"{cell[0]}|{cell[1]}"] = face
    config = dbstate.get_config(store)
    fingerprint = dbingest.hits_fingerprint(store)
    return {"state": "priced", "faces": faces,
            "era_less_rows": era_less,
            "unattributed_gold": unattributed,
            "frame_fingerprint": fingerprint,
            "bar_slice_match": (fingerprint == config["bar_slice"])
            if config.get("bar_slice") else None}


class RunContext:
    """One run's shared slice context: the nodes, the era bands, and
    the hits rows read once, with each cell's view derived from them
    on demand. The structural claim cache also lives here."""

    def __init__(self, store, hits_path):
        self.store = pathlib.Path(store)
        self.bands = dbstate.era_bands(self.store)
        self.nodes = {n["form_id"]: n
                      for n in dbread.nodes(self.store)}
        dbingest.ingest_hits(self.store, hits_path)
        self.rows = list(dbingest.stream_hits(self.store))
        self._views = {}
        self.claim_cache = {}
        self.evaluations = 0

    def cell_view(self, cell):
        """A cell's bodies and gold positives, derived once
        from the shared rows and then held."""
        if cell in self._views:
            return self._views[cell]
        cls, era = cell.split("|")
        bodies, gold = {}, {}
        for r in self.rows:
            doc = r["doc"]
            if era_of_doc(doc, self.bands) != era:
                continue
            bodies.setdefault(doc, r.get("body") or "")
            if r.get("gold"):
                gold[doc] = r["gold"]
        view = {"bodies": bodies,
                "gold_docs": {d for d, g in gold.items()
                              if g in POSITIVE}}
        self._views[cell] = view
        return view


_RUN_CONTEXT = None


def run_context(store, hits_path):
    """The run's shared context, built once per distinct
    (store, hits source) pair. Only the latest context is
    held: a new source replaces it, never accumulates."""
    global _RUN_CONTEXT
    fingerprint = dbingest.ingest_hits(store, hits_path)
    key = (str(store), str(hits_path), fingerprint)
    if _RUN_CONTEXT is not None and _RUN_CONTEXT[0] == key:
        return _RUN_CONTEXT[1]
    context = RunContext(store, hits_path)
    _RUN_CONTEXT = (key, context)
    return context


def _canonical(value):
    return json.dumps(value, sort_keys=True, default=str)


class ClaimService:
    """The one claim service over a shared per-run context. Claim
    semantics are structural only: a claim is keyed by its structural
    tuple, with slot identity in the key and never a slot's filler."""

    def __init__(self, context, cell):
        self.context = context
        self.cell = cell
        view = context.cell_view(cell)
        self.bodies = view["bodies"]
        self.gold_docs = view["gold_docs"]

    @staticmethod
    def _canonical_leg(leg):
        """One leg's key form: a slotted leg carries its slot identity
        and kind, and none of its filler-bearing fields; an unslotted
        leg carries itself entire."""
        if not isinstance(leg, dict):
            return leg
        slot = None
        for field in ("slot", "slot_name", "slot_type"):
            if leg.get(field):
                slot = (field, leg[field])
                break
        if slot is None:
            return leg
        return {"kind": leg.get("kind"), slot[0]: slot[1]}

    @staticmethod
    def claim_key(node):
        """The structural claim key: the tuple the Rulings
        name, in canonical form, with slot identity carried
        in the legs and never a filler."""
        legs = [ClaimService._canonical_leg(leg)
                for leg in node.get("legs") or []]
        return (_canonical(legs),
                _canonical(node.get("join")),
                tuple(node.get("pattern_widths") or ()),
                node.get("granularity", "sentence"),
                tuple(node.get("window_ends") or ()))

    @property
    def evaluations(self):
        """Structural evaluations performed in this run."""
        return self.context.evaluations

    def claim(self, node, doc):
        """Whether one node claims one document."""
        key = (self.claim_key(node), doc)
        if key not in self.context.claim_cache:
            self.context.evaluations += 1
            self.context.claim_cache[key] = \
                self._evaluate(node, doc)
        return self.context.claim_cache[key]

    def _evaluate(self, node, doc):
        body = self.bodies.get(doc)
        if not body:
            return False
        if node.get("pattern_widths"):
            fired = _pattern_claims(node, body)
        else:
            outcomes = screen_mod.fire_legs(node, body)
            fired = any(o["outcome"] == "in-sentence"
                        and o.get("threshold_met", True)
                        for o in outcomes)
            if not fired:
                fired = screen_mod.fire_or_series(node, body)
        join = node.get("join")
        if fired and join:
            toks = set(screen_mod._tokens(body))
            fired = join["anchor"] in toks \
                and join["other"] in toks
        if fired and self.zero_claim(node, doc):
            fired = False
        return fired

    def zero_claim(self, node, doc):
        """Whether the node's claim in the document rests on
        explicit-zero statements, the EXPLICIT_ZERO face. A zero
        statement is not a use; non-ACTIVE_YE nodes carry no zero face."""
        if node.get("state_claim") != "ACTIVE_YE":
            return False
        cache = getattr(self.context, "zero_cache", None)
        if cache is None:
            cache = self.context.zero_cache = {}
        key = (self.claim_key(node), doc)
        if key in cache:
            return cache[key]
        body = self.bodies.get(doc)
        result = False
        if body:
            statements = screen_mod.split_statements(body)
            firing = []
            for stmt in statements:
                if node.get("pattern_widths"):
                    hit = _pattern_claims(node, stmt)
                else:
                    outcomes = screen_mod.fire_legs(node, stmt)
                    hit = any(o["outcome"] == "in-sentence"
                              and o.get("threshold_met", True)
                              for o in outcomes)
                    if not hit:
                        hit = screen_mod.fire_or_series(
                            node, stmt)
                if hit:
                    firing.append(stmt)
            # Only amount-carrying statements speak to a position's
            # size. The zero reading stands when at least one fires
            # and every amount-carrying firing statement is zero.
            amount_firing = [
                s for s in firing
                if screen_mod.amount_carrying(s)]
            if amount_firing:
                result = all(screen_mod.zero_statement(s)
                             for s in amount_firing)
            else:
                # A body-grain fire may rest on no single statement;
                # it reads zero when the document's amount-carrying
                # statements are all zero.
                amount_all = [
                    s for s in statements
                    if screen_mod.amount_carrying(s)]
                if amount_all and all(
                        screen_mod.zero_statement(s)
                        for s in amount_all):
                    outcomes = screen_mod.fire_legs(node, body)
                    fired = any(
                        o["outcome"] == "in-sentence"
                        and o.get("threshold_met", True)
                        for o in outcomes)
                    if not fired:
                        fired = screen_mod.fire_or_series(
                            node, body)
                    if not fired and node.get("pattern_widths"):
                        fired = _pattern_claims(node, body)
                    join = node.get("join")
                    if fired and join:
                        toks = set(screen_mod._tokens(body))
                        fired = join["anchor"] in toks \
                            and join["other"] in toks
                    result = bool(fired)
        cache[key] = result
        return result

    def resolve_document(self, nodes, doc, sentences,
                         labels_of=None, sections=None):
        """The ordering cascade over one document: per risk class, the
        statement sequence in reading order, resolved by
        screen.resolve_sequence. Returns {risk_class: end_state}."""
        if labels_of is None:
            labels_of = lambda _i: ()
        per_class = {}
        for node in nodes:
            cls = node.get("risk_class")
            if not cls:
                continue
            for idx, stmt in enumerate(sentences):
                if node.get("pattern_widths"):
                    hit = _pattern_claims(node, stmt)
                else:
                    outcomes = screen_mod.fire_legs(node, stmt)
                    hit = any(o["outcome"] == "in-sentence"
                              and o.get("threshold_met", True)
                              for o in outcomes)
                    if not hit:
                        hit = screen_mod.fire_or_series(
                            node, stmt)
                    if hit:
                        sec = None
                        if sections is not None:
                            sec = screen_mod.section_sentences(
                                sentences, sections, idx)
                        negs = screen_mod.negation_outcomes(
                            node, stmt, outcomes, section=sec)
                        if any(o["veto"] for o in negs):
                            hit = False
                if hit:
                    per_class.setdefault(cls, []).append(
                        (idx, screen_mod.statement_force(
                            stmt, labels_of(idx))))
        out = {}
        for cls, seq in per_class.items():
            seq.sort()
            state = screen_mod.resolve_sequence(
                [force for _idx, force in seq])
            if state is not None:
                out[cls] = state
        return out

    def evaluate_partitioned(self, node, doc, pool=None,
                             excluded_families=None,
                             bp_labels_of=None, reason_tags_of=None,
                             section_pairs=None):
        """Evaluate one node over a tag-partitioned pool and Option C
        view; reads only the node's own partition and applies its
        exclude_boilerplate list in-tree. Returns (fired, hits)."""
        if pool is None:
            body = self.bodies.get(doc)
            if not body:
                return False, {p: [] for p in pool_mod.admitted_partitions(
                    node.get("state_claim"))}
            pool = pool_mod.build_pool(
                body,
                bp_labels_of=bp_labels_of,
                reason_tags_of=reason_tags_of,
                section_pairs=section_pairs,
                excluded_families=excluded_families or (),
            )
        admitted = pool_mod.admitted_partitions(node.get("state_claim"))
        view = pool_mod.view_pool(pool, excluded_families=excluded_families)
        statements = [e["text"] for e in pool]
        sections = [e.get("section") for e in pool]
        has_sections = any(s is not None for s in sections)
        partition_hits = {p: [] for p in admitted}
        for entry in view:
            if entry["partition"] not in admitted:
                continue
            if pool_mod.sentence_excluded_for_node(entry, node):
                continue
            stmt = entry["text"]
            if node.get("pattern_widths"):
                hit = _pattern_claims(node, stmt)
            else:
                outcomes = screen_mod.fire_legs(node, stmt)
                hit = any(o["outcome"] == "in-sentence"
                          and o.get("threshold_met", True)
                          for o in outcomes)
                if not hit:
                    hit = screen_mod.fire_or_series(node, stmt)
                if hit:
                    sec = (screen_mod.section_sentences(
                        statements, sections, entry["index"])
                           if has_sections else None)
                    negs = screen_mod.negation_outcomes(
                        node, stmt, outcomes, section=sec)
                    if any(o["veto"] for o in negs):
                        hit = False
            if hit:
                partition_hits[entry["partition"]].append(entry["index"])
        fired = any(partition_hits[p] for p in admitted)
        return fired, partition_hits

    def partition_face_of(self, node_set, pools_by_doc=None,
                          excluded_families=None):
        """Standard face over a node set evaluated through tag
        partition and Option C view, plus per-partition accounting."""
        claimed = set()
        by_partition = {p: set() for p in pool_mod.PARTITIONS}
        for node in node_set:
            for doc in self.bodies:
                pool = (pools_by_doc.get(doc)
                        if pools_by_doc is not None else None)
                fired, hits = self.evaluate_partitioned(
                    node, doc, pool=pool,
                    excluded_families=excluded_families)
                if fired:
                    claimed.add(doc)
                    for part, idxs in hits.items():
                        if idxs:
                            by_partition[part].add(doc)
        tp = len(claimed & self.gold_docs)
        return {
            "precision": tp / len(claimed) if claimed else 0.0,
            "recall": tp / len(self.gold_docs) if self.gold_docs else 0.0,
            "tp": tp,
            "claimed": len(claimed),
            "gold_positive": len(self.gold_docs),
            "by_partition": {p: len(docs) for p, docs in by_partition.items()},
        }

    def claims_of(self, node_set):
        """The union of documents a node set claims, for the
        ceiling's inclusion pruning (its bound source)."""
        claimed = set()
        for node in node_set:
            for doc in self.bodies:
                if self.claim(node, doc):
                    claimed.add(doc)
        return claimed

    def face_of(self, node_set):
        claimed = self.claims_of(node_set)
        tp = len(claimed & self.gold_docs)
        return {"precision": tp / len(claimed) if claimed else 0.0,
                "recall": tp / len(self.gold_docs)
                if self.gold_docs else 0.0,
                "tp": tp, "claimed": len(claimed),
                "gold_positive": len(self.gold_docs)}

    __call__ = face_of


def slice_face_of(store, hits_path, cell):
    """The claim service over a hits slice, for a cell, built on the
    run's shared context. Every claim is structural; the service is
    callable as the ceiling's face function."""
    return ClaimService(run_context(store, hits_path), cell)


def append_ceiling_record(store, cell, tick, result):
    """Fold a ceiling computation's outcome into the cells chain:
    at-ceiling folds as the cell's state, the other outcomes as an
    OPEN record. A state moves only on a new face."""
    prev = latest_cells(store).get(cell)
    face = result.get("best_face") or (prev or {}).get("face") or {
        "precision": 0.0, "recall": 0.0, "tp": 0, "claimed": 0,
        "gold_positive": 0}
    closed = (prev or {}).get("state") == "AT_CEILING"
    record = {
        "cell": cell, "tick": tick, "face": face,
        "state": "AT_CEILING" if result["state"] == "at-ceiling"
                 or (closed and result["state"] == "deferred")
                 else "OPEN",
        "new_deltas": 0, "stall": False,
        "stall_servings": (prev or {}).get("stall_servings", 0),
        "ceiling": {k: result[k] for k in
                    ("state", "combinations_tried",
                     "unpriced_remaining", "path") if k in result},
    }
    with db.Writer(store) as writer:
        writer.append("cells", record)
    return record


def cell_state(face):
    """A cell's state from its face alone (ceiling stands apart)."""
    if face is None:
        return "UNPRICED"
    if face["precision"] >= TARGET and face["recall"] >= TARGET:
        return "AT_TARGET"
    return "OPEN"


def latest_cells(store):
    """The latest record per cell, from the latest-state
    relation the database maintains at write time."""
    return dbread.latest_cells(store)


def append_cell_records(store, faces, tick, new_deltas, doc=None):
    """Fold one priced round's cell faces into the cells chain.
    A stall serving folds no new generated delta for its cell;
    AT_CEILING stands across folds until a face reaches target.
    A silent cell over a coverage-certified document carries the
    index-certified basis."""
    latest = latest_cells(store)
    written = []
    with db.Writer(store) as writer:
        for cell, face in sorted(faces.items()):
            prev = latest.get(cell)
            deltas = new_deltas.get(cell, 0)
            state = cell_state(face)
            stall = bool(prev) and deltas == 0
            servings = (
                (prev.get("stall_servings", 0) + 1)
                if prev and deltas == 0 and prev.get("tick") != tick
                else 0)
            record = {
                "cell": cell, "tick": tick, "face": face,
                "state": state, "new_deltas": deltas,
                "stall": stall, "stall_servings": servings,
            }
            if face.get("claimed", 0) == 0:
                if face.get("basis") == "index-certified" or (
                        doc is not None
                        and dbread.is_doc_fully_read(store, doc)):
                    record["basis"] = "index-certified"
            if prev and prev.get("state") == "AT_CEILING" \
                    and state != "AT_TARGET":
                record["state"] = "AT_CEILING"
                record["stall"] = False
                record["stall_servings"] = prev.get(
                    "stall_servings", 0)
                if prev.get("ceiling"):
                    record["ceiling"] = prev["ceiling"]
            writer.append("cells", record)
            written.append(record)
    return written
