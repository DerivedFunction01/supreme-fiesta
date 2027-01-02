"""The slot-pattern mining form for the held sentence family.

A sentence-length positive-use or modal statement decomposes
into slots (modality, verb, risk prefix + strict core +
suffix); the pattern is the candidate, never the sentence.
"""
import hashlib
import json
import pathlib
import re

from . import anchors as anchors_mod
from . import dbingest
from . import dbread
from . import derive as derive_mod
from . import screen as screen_mod
from . import trie as trie_mod

def _inventories():
    """The slot inventories, from the compiled list set: the
    plain entries of the verbs-of-use and modalities lists.
    Suffixes carry no list-set home and stand empty."""
    lists = pathlib.Path(__file__).parent / "lists"
    def plain(name):
        data = json.loads((lists / name).read_text())
        return tuple(e["entry"] for e in data.get("entries", ())
                     if e.get("form") == "plain")
    return (plain("verbs_of_use.json"), plain("modalities.json"),
            set())


SLOT_VERBS, SLOT_MODALITIES, SUFFIXES = _inventories()

# The inventories are invariant, so their length orderings
# and phrase tokenizations are build-time forms, computed
# once here, never sorted or tokenized again per call.
SLOT_VERBS_BY_LENGTH = tuple(
    sorted(SLOT_VERBS, key=len, reverse=True))
SLOT_MODALITIES_BY_LENGTH = tuple(
    sorted(SLOT_MODALITIES, key=len, reverse=True))
_VERB_TOKENS = tuple(tuple(anchors_mod.tokens(phrase))
                     for phrase in SLOT_VERBS_BY_LENGTH)
_MODALITY_TOKENS = tuple(tuple(anchors_mod.tokens(phrase))
                         for phrase in SLOT_MODALITIES_BY_LENGTH)


def _rightmost(hits, lo, hi):
    """The rightmost hit start with the hit fully inside
    [lo, hi), from one matcher pass's hits for one phrase,
    or None where the phrase does not occur there."""
    starts = [start for start, end in hits
              if lo <= start and end <= hi]
    return max(starts) if starts else None


def _snap(gap, sorted_widths):
    """The smallest width in sorted_widths at or above the gap, or
    None. The caller supplies the widths in sorted order, from its
    run's DecomposeContext."""
    for w in sorted_widths:
        if w >= gap:
            return w
    return None


class DecomposeContext:
    """One run's decomposition context: the governing widths in
    sorted order, computed once and shared by every decomposition
    the run makes, so no call sorts the width vocabulary again."""

    def __init__(self, widths):
        self.sorted_widths = tuple(sorted(widths))


def _marker_pairs():
    path = pathlib.Path(__file__).parent / "lists" / \
        "section_markers.json"
    return [tuple(p) for p in json.loads(path.read_text())["pairs"]]


MARKER_PAIRS = _marker_pairs()


def decompose(sentence, node, prefixes, widths, grain="sentence",
              window_ends=None, context=None):
    """Decompose one sentence against a bound node's anchor.
    Returns the pattern form, or None where no verb slot or no
    governing width carries the specimen."""
    if context is None:
        context = DecomposeContext(widths)
    toks = anchors_mod.tokens(sentence)
    texts = anchors_mod._leg_texts(node)
    if not texts:
        return None
    atoks = tuple(anchors_mod.tokens(texts[0]))
    verb_phrases = SLOT_VERBS_BY_LENGTH
    modality_phrases = SLOT_MODALITIES_BY_LENGTH
    matcher_patterns = {}
    if atoks:
        matcher_patterns["core"] = atoks
    for i, phrase in enumerate(verb_phrases):
        matcher_patterns[("verb", i)] = _VERB_TOKENS[i]
    for i, phrase in enumerate(modality_phrases):
        matcher_patterns[("modality", i)] = _MODALITY_TOKENS[i]
    hits = {}
    if matcher_patterns:
        matcher = trie_mod.Matcher("anchors", matcher_patterns)
        for pattern_id, start, end in matcher.match(toks):
            hits.setdefault(pattern_id, []).append((start, end))
    if not atoks:
        # The standing scan matches an empty anchor at the
        # sentence head; the matcher refuses empty patterns,
        # so that edge is stated here in its standing form.
        core = (0, 0)
    elif "core" in hits:
        core = hits["core"][0]
    else:
        return None
    lo = core[0]
    while lo > 0 and toks[lo - 1] in prefixes:
        lo -= 1
    hi = core[1]
    if hi < len(toks) and toks[hi] in SUFFIXES:
        hi += 1
    verb = None
    for i, phrase in enumerate(verb_phrases):
        start = _rightmost(hits.get(("verb", i), []),
                           max(0, lo - 8), lo)
        if start is not None:
            verb = (start, start + len(matcher_patterns[("verb", i)]),
                    phrase)
            break
    if verb is None:
        return None
    modality = None
    for i, phrase in enumerate(modality_phrases):
        start = _rightmost(hits.get(("modality", i), []),
                           0, verb[0])
        if start is not None:
            modality = (start,
                        start + len(matcher_patterns[("modality", i)]),
                        phrase)
            break
    spans = []
    if modality:
        spans.append(("modality", modality[0], modality[1],
                      modality[2]))
    spans.append(("verb", verb[0], verb[1], verb[2]))
    spans.append(("core", lo, hi, " ".join(toks[lo:hi])))
    legs, ws, measured = [], [], []
    for i, (slot, start, end, text) in enumerate(spans):
        if slot == "modality" and " " not in text:
            legs.append({"kind": "token", "token": text})
        else:
            legs.append({"kind": "phrase", "phrase": text})
        if i:
            gap = start - spans[i - 1][2]
            w = _snap(max(gap, 0), context.sorted_widths)
            if w is None:
                return None
            ws.append(w)
            measured.append(max(gap, 0))
    key = hashlib.md5(json.dumps(
        {"legs": legs, "widths": ws, "measured": measured,
         "grain": grain, "ends": window_ends},
        sort_keys=True).encode()).hexdigest()[:10]
    form = {
        "form_id": node["form_id"] + ":pattern:" + key,
        "class": node.get("risk_class", node.get("class")),
        "parent": node["form_id"],
        "delta": "pattern", "bound": False, "legs": legs,
        "pattern_widths": ws, "measured_widths": measured,
        "negations": [], "granularity": grain,
        "pattern": {"slots": [
            {"slot": s, "text": t} for s, _, _, t in spans]},
    }
    if window_ends:
        form["window_ends"] = list(window_ends)
    return form


def _sentence_spans(body):
    """The segmentation core: the (start, end) span of each of the
    body's sentences, in order. _sentences and sentence_spans are
    two readings of this one segmentation."""
    spans = []
    start = 0
    for m in re.finditer(r"(?<=[.!?])\s+", body):
        if body[start:m.start()].strip():
            spans.append((start, m.start()))
        start = m.end()
    if body[start:].strip():
        spans.append((start, len(body)))
    return spans


def sentence_spans(body):
    """(start, end) spans of the body's sentences, in order."""
    return _sentence_spans(body)


def _sentences(body):
    return [body[a:b] for a, b in _sentence_spans(body)]


def pattern_candidates(store):
    """Pattern forms over the store's mined specimen windows.
    One form per distinct decomposition, specimens counted;
    a store with no mined windows yields none."""
    store = pathlib.Path(store)
    windows = dbingest.hit_cache_candidates(store)
    if not windows:
        return []
    nodes = dbread.nodes(store)
    bound = [n for n in nodes if n.get("bound")]
    if not bound:
        return []
    name_sets = derive_mod.derive_name_sets(nodes)
    vocab = screen_mod.load_vocabularies(store)
    widths = vocab["between"]
    context = DecomposeContext(widths)
    forms = {}

    def _keep(form):
        if form:
            row = forms.setdefault(
                form["form_id"], dict(form, specimens=0))
            row["specimens"] += 1

    for cand in windows:
        body = cand.get("body") or ""
        span = cand.get("span")
        for node in bound:
            prefixes = name_sets.get(node.get("risk_class"), set())
            for sentence in _sentences(body):
                _keep(decompose(sentence, node, prefixes, widths,
                                context=context))
                _keep(decompose(sentence, node, prefixes, widths,
                                grain="doc", context=context))
            if cand.get("boundary_form") == "window" and span:
                text = body[span[0]:span[1]]
                ends = _bracketing_ends(body, span)
                if ends:
                    for sentence in _sentences(text):
                        _keep(decompose(
                            sentence, node, prefixes, widths,
                            grain="paragraph", window_ends=ends,
                            context=context))
    return sorted(forms.values(), key=lambda f: f["form_id"])


def _bracketing_ends(body, span):
    """The marker pair bracketing a mined window in its body: the
    start marker's last occurrence ending at or before the span,
    the end marker's first occurrence at or after the span's end."""
    toks, offsets = trie_mod.tokenize("anchors", body)
    for start_m, end_m in MARKER_PAIRS:
        matcher = trie_mod.Matcher.from_texts(
            "anchors", {"start": start_m, "end": end_m})
        starts = []
        ends = []
        for pattern_id, start, _end in matcher.match(toks):
            if pattern_id == "start":
                starts.append(offsets[start][0])
            else:
                ends.append(offsets[start][0])
        if not any(s <= span[0] for s in starts):
            continue
        if any(e >= span[1] for e in ends):
            return (start_m, end_m)
    return None


def slot_inventory(store):
    """Attested slot values: the module's inventories plus
    every slot text the store's own patterns carry."""
    verbs, modalities = set(SLOT_VERBS), set(SLOT_MODALITIES)
    for form in pattern_candidates(store):
        for slot in form["pattern"]["slots"]:
            if slot["slot"] == "verb":
                verbs.add(slot["text"])
            elif slot["slot"] == "modality":
                modalities.add(slot["text"])
    return {"verbs": sorted(verbs), "modalities": sorted(modalities)}
