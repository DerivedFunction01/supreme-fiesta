"""SCREEN: compile under closed vocabularies, then fixture firings.

Artifacts key by the fixture set's fingerprint; width vocabularies
are list data (the attested sets), and every leg reports an outcome.
"""
import json
import pathlib
import re

from ..boilerplate import BOILERPLATE_CLASSES
from .store import sha

LEG_KINDS = {"phrase", "token", "between", "near_phrase", "near_chain"}
SCOPES = {"sentence", "section", "local_window"}
EVALUATED = {"phrase", "token"}


def load_vocabularies(store):
    """The store's width vocabularies: attested sets, served
    from the database's build-time vocabulary table."""
    from . import dbstate
    return dbstate.width_vocabularies(store)


def compile_check(node, vocab):
    """Closed-vocabulary compile; returns a list of defect strings."""
    defects = []
    for leg in node.get("legs") or []:
        if leg["kind"] not in LEG_KINDS:
            defects.append(f"leg kind {leg['kind']}")
        if leg["kind"] == "between" and (
                leg.get("between_width") not in vocab["between"]):
            defects.append("between_width outside attestation")
        if leg["kind"] == "near_chain" and not (
                set(leg.get("near_widths") or []) <= vocab["near"]):
            defects.append("near width outside attestation")
    for neg in node.get("negations") or []:
        if neg.get("scope") not in SCOPES:
            defects.append(f"negation scope {neg.get('scope')}")
    for name in node.get("exclude_boilerplate") or []:
        if name not in BOILERPLATE_CLASSES:
            defects.append(f"boilerplate class {name}")
    for leg in node.get("legs") or []:
        if leg.get("min_firings", 1) not in (1, 2, 3, 5, 10):
            defects.append("min_firings outside the authored set")
    if node.get("context_set"):
        sets = _context_sets()
        if node["context_set"] not in sets:
            defects.append(f"context set {node['context_set']}")
    join = node.get("join")
    if join and join.get("width") not in vocab.get("governing", set()):
        defects.append("join width outside the governing set")
    return defects


def _context_sets():
    """The context sets, by name. Context sets are list data: the
    compiled list set names no context set, so this package-level
    form carries none."""
    return {}


# The ordering document carries no neighbour rule: the
# neighbour path stands retired (reform spec, D-16), and a
# zero-hit node is decided by nothing.
def load_ordering(store):
    """The strictness ordering, as list data: the store's
    strictness_ordering document, loaded at init from the
    compiled list set's strictness file."""
    from . import dbstate
    return dbstate.get_document(store, "strictness_ordering") or {}


def strictness_of(node, ordering):
    """One node's strictness rank: the strictest of its leg kinds
    under the ordering's kinds_ranked_strictest_first list data; an
    unranked kind or a legless node stands loosest."""
    ranks = ordering.get("kinds_ranked_strictest_first") or []
    kinds = [leg.get("kind") for leg in node.get("legs") or []]
    if not kinds:
        return len(ranks)
    return min(ranks.index(k) if k in ranks else len(ranks)
               for k in kinds)


def load_section_markers(store):
    """The section markers, as list data: the store's
    section_markers document, loaded at init from the
    compiled list set's section markers file."""
    from . import dbstate
    return dbstate.get_document(store, "section_markers") or {}


def _marker_starts(statements, marker):
    """Statement indices whose tokens carry the marker phrase
    as one contiguous token run."""
    words = tuple(_tokens(marker))
    if not words:
        return []
    out = []
    for i, stmt in enumerate(statements):
        toks = _tokens(stmt)
        n = len(words)
        if any(tuple(toks[j:j + n]) == words
               for j in range(len(toks) - n + 1)):
            out.append(i)
    return out


def statement_sections(statements, pairs):
    """The pool's section field: one section name per statement,
    from the section-markers list data's (start, end) pairs;
    outside every pair a statement stands None."""
    spans = []
    for start, end in pairs or []:
        ends = _marker_starts(statements, end)
        for s in _marker_starts(statements, start):
            stop = next((e for e in ends if e > s),
                        len(statements))
            spans.append((s, stop, start))
    sections = []
    for i in range(len(statements)):
        name, best = None, -1
        for s, stop, start in spans:
            if s <= i < stop and s > best:
                best, name = s, start
        sections.append(name)
    return sections


def section_sentences(statements, sections, idx):
    """The statements standing in one statement's section, or
    None when it stands outside every section."""
    name = sections[idx] if idx < len(sections) else None
    if name is None:
        return None
    return [s for s, n in zip(statements, sections) if n == name]


TOK = re.compile(r"[a-z0-9]+")


def _tokens(text):
    return TOK.findall(text.lower())


_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"\u201c])")
_DATE_TOKEN = re.compile(r"^(?:19[8-9]\d|20[0-2]\d)$")
_AMOUNT_CONTEXT = frozenset({
    "notional", "amount", "amounts", "value", "values", "fair",
    "aggregate", "principal", "balance", "balances"})


def split_statements(body):
    """The body's statements, in order, split on the corpus's own
    sentence form (the producer tokenizer's split, mirrored here)."""
    flat = re.sub(r"\s+", " ", body).strip()
    if not flat:
        return []
    return [part.strip() for part in _SENTENCE_RE.split(flat)
            if part.strip()]


def amount_carrying(sentence):
    """Whether a statement carries an amount: a numeric token that
    is not a date token, in amount context (a notional, amount,
    value, fair value, aggregate, principal or balance term)."""
    toks = _tokens(sentence)
    if not any(t in _AMOUNT_CONTEXT for t in toks):
        return False
    return any(t.isdigit() and not _DATE_TOKEN.match(t)
               for t in toks)


def zero_statement(sentence):
    """Whether a statement is an explicit-zero statement: every
    numeric token is all zeros, in amount context; a year token in
    the era range is a date and does not count either way."""
    toks = _tokens(sentence)
    numerics = [t for t in toks
                if t.isdigit() and not _DATE_TOKEN.match(t)]
    if not numerics:
        return False
    if any(set(t) != {"0"} for t in numerics):
        return False
    return any(t in _AMOUNT_CONTEXT for t in toks)


_TERMINATED_RES = [re.compile(p) for p in (
    r"\bterminat\w*\b", r"\bno longer outstanding\b",
    r"\bwere settled and closed\b", r"\bhas been terminated\b")]
_NONE_RES = [re.compile(p) for p in (
    r"\bdid not\b", r"\bdoes not\b", r"\bdo not\b",
    r"\bhas not\b", r"\bhave not\b", r"\bnever (used|entered|held)\b",
    r"\bnot (use|hold|enter into|entered into)\b",
    r"\bno\b[^.]{0,60}\boutstanding\b", r"\bnot outstanding\b",
    r"\bnone (were|was|are|is) outstanding\b")]
_POTENTIAL_RES = [re.compile(p) for p in (
    r"\bmay (enter into|use|hold|engage in)\b",
    r"\bmay from time to time\b", r"\bfrom time to time\b",
    r"\bmight enter into\b")]


def statement_force(sentence, bp_labels=()):
    """One statement's force in a document's sequence, from
    recognizers over its text and the boilerplate tagger's labels.
    Precedence: terminated, then none, then potential, else present."""
    low = sentence.lower()
    if any(r.search(low) for r in _TERMINATED_RES):
        return "terminated"
    if ("non_use_statement" in bp_labels
            or any(r.search(low) for r in _NONE_RES)):
        return "none"
    if ("policy_may_use" in bp_labels
            or any(r.search(low) for r in _POTENTIAL_RES)):
        return "potential"
    return "present"


def resolve_sequence(forces):
    """The end state of a statement sequence: the last explicit
    statement governs (present ACTIVE, none NONE, terminated
    EXITED); potentials only reads POTENTIAL_ONLY; empty reads None."""
    state = None
    seen = False
    for force in forces:
        seen = True
        if force == "present":
            state = "ACTIVE"
        elif force == "none":
            state = "NONE"
        elif force == "terminated":
            state = "EXITED"
    if not seen:
        return None
    return state or "POTENTIAL_ONLY"


def negation_match_form(neg):
    """One negation entry's match form, flattened from its authored
    shape (legs plus an or_series of subjects); the one place that
    shape is flattened, read by every negation consumer."""
    patterns = []
    subjects = []
    texts = []
    for leg in neg.get("legs") or []:
        kind = leg.get("kind")
        if kind == "phrase":
            if leg.get("phrase"):
                texts.append(leg["phrase"])
            words = tuple(_tokens(leg.get("phrase") or ""))
            if words:
                patterns.append(words)
        elif kind == "token":
            if leg.get("token"):
                texts.append(leg["token"])
            token = (leg.get("token") or "").lower()
            if token:
                patterns.append((token,))
    for term in neg.get("or_series") or []:
        if isinstance(term, str):
            words = tuple(_tokens(term))
            if words:
                subjects.append(words)
    return patterns, subjects, " ".join(texts) or None


def _node_matcher(node, legs=True, negations=True):
    """One Matcher over the node's leg and negation patterns, or
    None when the node carries no non-empty pattern. Imported here,
    not at module level: trie imports this module."""
    from . import trie as trie_mod
    patterns = {}
    if legs:
        for i, leg in enumerate(node.get("legs") or []):
            kind = leg["kind"]
            if kind == "phrase":
                words = tuple(_tokens(leg["phrase"]))
                if words:
                    patterns[f"leg{i}"] = words
            elif kind == "token":
                patterns[f"leg{i}"] = (leg["token"].lower(),)
    if negations:
        for j, neg in enumerate(node.get("negations") or []):
            phrases, subjects, _text = negation_match_form(neg)
            for k, words in enumerate(phrases):
                patterns[f"neg{j}p{k}"] = words
            for k, words in enumerate(subjects):
                patterns[f"neg{j}s{k}"] = words
    if not patterns:
        return None
    return trie_mod.Matcher("screen", patterns)


def _starts_by_id(matcher, toks):
    """Matcher hits grouped by pattern id, starts in hit order.
    For one pattern every hit has the same length, so hit order
    is start order."""
    starts = {}
    if matcher is not None:
        for pattern_id, start, _end in matcher.match(toks):
            starts.setdefault(pattern_id, []).append(start)
    return starts


def _fire_legs(node, sentence, matcher):
    from . import trie as trie_mod
    toks, _offsets = trie_mod.tokenize("screen", sentence)
    hits = _starts_by_id(matcher, toks)
    outcomes = []
    for i, leg in enumerate(node.get("legs") or []):
        kind = leg["kind"]
        if kind == "phrase":
            if not _tokens(leg["phrase"]):
                # The empty-phrase edge: the empty slice matches at
                # every position, so the leg fires len(toks) + 1
                # times with first span 0.
                firings = len(toks) + 1
                span = 0
            else:
                starts = hits.get(f"leg{i}", [])
                firings = len(starts)
                span = starts[0] if starts else None
            outcomes.append({
                "kind": kind,
                "outcome": "in-sentence" if firings else "no-fire",
                "firings": firings,
                "span": span,
                "threshold_met": firings >= leg.get(
                    "min_firings", 1)})
        elif kind == "token":
            starts = hits.get(f"leg{i}", [])
            firings = len(starts)
            outcomes.append({
                "kind": kind,
                "outcome": "in-sentence" if firings else "no-fire",
                "firings": firings,
                "span": starts[0] if starts else None,
                "threshold_met": firings >= leg.get("min_firings", 1)})
        else:
            outcomes.append({"kind": kind, "outcome": "not-evaluated"})
    return outcomes


def fire_legs(node, sentence):
    """Per-leg outcomes for one sentence; unevaluated kinds say so.
    A phrase outcome carries its firing count and first span; the
    sentence is tokenized once and matched in one Matcher pass."""
    return _fire_legs(node, sentence,
                      _node_matcher(node, negations=False))


def fire_or_series(node, sentence):
    """Whether any of the node's or_series terms matches the
    sentence as a phrase, in the screen stream; the asserting forms
    carry it with no legs, so a legs-only read never fires them."""
    patterns = {}
    for i, term in enumerate(node.get("or_series") or []):
        if isinstance(term, str):
            words = tuple(_tokens(term))
            if words:
                patterns[f"ors{i}"] = words
    if not patterns:
        return False
    from . import trie as trie_mod
    matcher = trie_mod.Matcher("screen", patterns)
    toks, _offsets = trie_mod.tokenize("screen", sentence)
    return any(True for _ in matcher.match(toks))


def _negation_outcomes(node, sentence, leg_outcomes, matcher,
                       section=None):
    from . import trie as trie_mod
    toks, _offsets = trie_mod.tokenize("screen", sentence)
    hits = _starts_by_id(matcher, toks)
    spans = [o["span"] for o in leg_outcomes if o.get("span") is not None]
    out = []
    for j, neg in enumerate(node.get("negations") or []):
        # A negation whose legs tokenize empty vetoes nothing. One
        # carrying subject terms matches only where a subject also
        # stands in the sentence; one without, on its phrase alone.
        phrases, subjects, phrase_text = negation_match_form(neg)
        starts = []
        for k in range(len(phrases)):
            starts.extend(hits.get(f"neg{j}p{k}", []))
        subject_present = not subjects or any(
            hits.get(f"neg{j}s{k}") for k in range(len(subjects)))
        scope = neg.get("scope")
        if scope == "sentence":
            veto = bool(starts) and subject_present
            basis = "presence in sentence"
        elif scope == "local_window":
            width = neg.get("width") or 12
            veto = subject_present and any(
                abs(s - sp) <= width for s in starts for sp in spans)
            basis = "presence within width of a fired span"
        elif scope == "section" and section is not None:
            sec_starts = []
            sec_subject = not subjects
            for sec_stmt in section:
                sec_toks, _off = trie_mod.tokenize(
                    "screen", sec_stmt)
                sec_hits = _starts_by_id(matcher, sec_toks)
                for k in range(len(phrases)):
                    sec_starts.extend(
                        sec_hits.get(f"neg{j}p{k}", []))
                if subjects and any(
                        sec_hits.get(f"neg{j}s{k}")
                        for k in range(len(subjects))):
                    sec_subject = True
            veto = bool(sec_starts) and sec_subject
            basis = "presence in section"
        else:
            veto = False
            basis = "not-evaluated: no section structure"
        out.append({"phrase": phrase_text, "scope": scope,
                    "veto": veto, "basis": basis})
    name = node.get("context_set")
    if name:
        words = set(_context_sets().get(name, {}).get("words") or [])
        hit = sorted(words & set(toks))
        out.append({"context_set": name, "veto": bool(hit),
                    "basis": "member word present" if hit
                    else "no member word present"})
    return out


def negation_outcomes(node, sentence, leg_outcomes, section=None):
    """Per-negation scope evaluation over one sentence: sentence
    scope on presence, local_window within a fired span's width,
    section scope on presence in the sentence's section."""
    return _negation_outcomes(node, sentence, leg_outcomes,
                              _node_matcher(node, legs=False),
                              section=section)


_FINGERPRINT_CACHE = []


def fixtures_fingerprint(fixtures):
    """The fingerprint of one fixtures list, computed once per
    fixtures load; the cache keys on the list's identity and keeps
    only the last few loads."""
    for held, fingerprint in _FINGERPRINT_CACHE:
        if held is fixtures:
            return fingerprint
    fingerprint = sha(json.dumps(fixtures, sort_keys=True))
    _FINGERPRINT_CACHE.append((fixtures, fingerprint))
    del _FINGERPRINT_CACHE[:-4]
    return fingerprint


def _artifact(node, fixtures, vocab, fingerprint):
    defects = compile_check(node, vocab)
    matcher = _node_matcher(node)
    leg_outcomes = []
    neg_outcomes = []
    for sentence in fixtures:
        outcomes = _fire_legs(node, sentence, matcher)
        leg_outcomes.append(outcomes)
        neg_outcomes.append(
            _negation_outcomes(node, sentence, outcomes, matcher))
    return {
        "node": node.get("form_id") or node.get("parent"),
        "compile": "INVALID" if defects else "ok",
        "defects": defects,
        "fixture_fingerprint": fingerprint,
        "leg_outcomes": leg_outcomes,
        "negation_outcomes": neg_outcomes,
        "vetoed": [any(o["veto"] for o in nos)
                   for nos in neg_outcomes],
        "grounding": {"origin": "generated",
                      "form": "construction provenance"},
    }


def screen_iter(nodes, fixtures, vocab):
    """Screen candidate nodes, yielding one artifact at a time:
    the streamed form of screen, whose standing memory is one
    artifact, not the product of nodes times fixtures."""
    fingerprint = fixtures_fingerprint(fixtures)
    for node in nodes:
        yield _artifact(node, fixtures, vocab, fingerprint)


def screen(nodes, fixtures, vocab):
    """Screen candidate nodes; returns artifacts keyed by fingerprint."""
    return list(screen_iter(nodes, fixtures, vocab))


def screen_summary(nodes, fixtures, vocab):
    """Screen candidate nodes, yielding one summary at a time: the
    compile verdict, the fingerprint, and the per-fixture veto and
    firing flags, computed fixture by fixture and discarded."""
    fingerprint = fixtures_fingerprint(fixtures)
    for node in nodes:
        defects = compile_check(node, vocab)
        matcher = _node_matcher(node)
        vetoed = []
        firings = []
        negation_vetoes = []
        for sentence in fixtures:
            outcomes = _fire_legs(node, sentence, matcher)
            negations = _negation_outcomes(
                node, sentence, outcomes, matcher)
            firings.append([o.get("firings") for o in outcomes])
            negation_vetoes.append(
                [bool(o["veto"]) for o in negations])
            vetoed.append(any(o["veto"] for o in negations))
        yield {
            "node": node.get("form_id") or node.get("parent"),
            "compile": "INVALID" if defects else "ok",
            "defects": defects,
            "fixture_fingerprint": fingerprint,
            "vetoed": vetoed,
            "firings": firings,
            "negation_vetoes": negation_vetoes,
        }


def load_fixtures(store):
    """The store's fixture set, derived at intake and held as
    a database document (see the spec, section 10)."""
    from . import dbstate
    return dbstate.get_fixtures(store)
