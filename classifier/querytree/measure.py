"""STEP 0: the intake measurement of the generative stage. The
searched space is measured from the supplied slice, never estimated.
One shared scan serves this module and pair extraction."""
from . import dbread
from . import dbstate
from .anchors import anchor_population, kit_forms
from .trie import DocumentIndex, Matcher


def load_vocabularies(store):
    """The governing width vocabulary, from the store's
    build-time vocabulary table."""
    return dbstate.governing_widths(store)


def row_text(row):
    return row.get("text") or row.get("sentence") or row.get("body") or ""


class Scan:
    """The one shared scan over a rows slice. Fields: anchors, forms,
    widths, index, occurrences, form_hits, documents_with_year,
    documents_no_windows, and anchor_maxima."""

    __slots__ = ("anchors", "forms", "widths", "index",
                 "occurrences", "form_hits", "documents_with_year",
                 "documents_no_windows", "anchor_maxima")

    def __init__(self, anchors, forms, widths, index, occurrences,
                 form_hits, documents_with_year,
                 documents_no_windows, anchor_maxima):
        self.anchors = anchors
        self.forms = forms
        self.widths = widths
        self.index = index
        self.occurrences = occurrences
        self.form_hits = form_hits
        self.documents_with_year = documents_with_year
        self.documents_no_windows = documents_no_windows
        self.anchor_maxima = anchor_maxima

    def tokens(self, doc):
        """The document's anchors-stream tokens."""
        return self.index.tokens(doc, "anchors")


def scan(store, rows):
    """Build the shared scan: one document index over the
    rows and one matcher pass per document over the kit
    forms."""
    rows = list(rows)
    nodes = dbread.nodes(store)
    anchors = anchor_population(nodes)
    forms = kit_forms(nodes)
    widths = load_vocabularies(store)
    anchor_set = set(anchors)
    index = DocumentIndex(
        [(di, row_text(row)) for di, row in enumerate(rows)],
        ("anchors",))
    matcher = Matcher("anchors", forms)
    form_order = {form: k for k, form in enumerate(forms)}
    occurrences = {a: [] for a in anchors}
    form_hits = {}
    documents_with_year = 0
    documents_no_windows = 0
    anchor_maxima = {}
    for di, row in enumerate(rows):
        if row.get("year"):
            documents_with_year += 1
        toks = index.tokens(di, "anchors")
        counts = {}
        for i, tok in enumerate(toks):
            if tok in anchor_set:
                occurrences[tok].append((di, i))
                counts[tok] = counts.get(tok, 0) + 1
        if not counts:
            documents_no_windows += 1
        for anchor, count in counts.items():
            if count > anchor_maxima.get(anchor, 0):
                anchor_maxima[anchor] = count
        hits = [(form, start, end - start)
                for form, start, end in matcher.match(toks)]
        hits.sort(key=lambda hit: (form_order[hit[0]], hit[1]))
        form_hits[di] = hits
    return Scan(anchors, forms, widths, index, occurrences,
                form_hits, documents_with_year,
                documents_no_windows, anchor_maxima)


def measure_face(shared):
    """The measure face over a shared scan."""
    widest = max(shared.widths)
    forms_in_windows = {a: set() for a in shared.anchors}
    for anchor in shared.anchors:
        window = forms_in_windows[anchor]
        for di, i in shared.occurrences[anchor]:
            toks = shared.tokens(di)
            lo = max(0, i - widest)
            hi = min(len(toks), i + widest + 1)
            for form, j, n in shared.form_hits[di]:
                if lo <= j and j + n <= hi:
                    window.add(form)
    served = {a: v for a, v in forms_in_windows.items() if v}
    density = (sum(len(v) for v in served.values()) / len(served)
               if served else 0.0)
    return {
        "anchors_total": len(shared.anchors),
        "anchors_with_windows": len(served),
        "documents": len(shared.index.doc_ids),
        "documents_with_year": shared.documents_with_year,
        "documents_no_windows": shared.documents_no_windows,
        "window_density": round(density, 3),
        "pairs_upper_bound": sum(len(v) for v in served.values()),
        "governing_widths": shared.widths,
        "bound_form": "anchors x window density (measured)",
        "anchor_maxima": shared.anchor_maxima,
    }


def measure(store, rows):
    """Measure the cache-conditioned searched space over a slice."""
    return measure_face(scan(store, rows))
