"""POOL: tag partition and the reversible Option C view over pooled
document sentences. Nothing is deleted from the base pool; each
sentence carries its boilerplate labels, reason tags, section, and
partition, and each claim reads only its own partition."""

from ..boilerplate import BOILERPLATE_CLASSES
from . import screen as screen_mod

PARTITIONS = ("use", "non_use", "zero", "noise")
NON_USE_FAMILY = "non_use_statement"
NON_USE_REASONS = frozenset({"NEG", "NO_HEDGE"})
ZERO_REASONS = frozenset({"ZERO"})


def _has_phrase(tokens, phrase_tokens):
    n = len(phrase_tokens)
    if n == 0 or n > len(tokens):
        return False
    return any(tuple(tokens[i:i + n]) == phrase_tokens
               for i in range(len(tokens) - n + 1))


def tag_sentence_boilerplate(sentence, classes=None):
    """Sorted boilerplate family labels whose cue phrases appear
    as contiguous token runs inside one sentence."""
    spec = BOILERPLATE_CLASSES if classes is None else classes
    toks = tuple(screen_mod._tokens(sentence))
    if not toks:
        return []
    labels = []
    for name, phrases in spec.items():
        if any(_has_phrase(toks, p) for p in phrases):
            labels.append(name)
    return sorted(labels)


def assign_partition(sentence, bp_labels=(), reason_tags=()):
    """Assign one sentence to its evidence partition: non_use, zero,
    noise, or use. Precedence keeps assertion sentences (non_use and
    zero) out of the use and noise pools."""
    bp = set(bp_labels or ())
    reasons = set(reason_tags or ())
    if NON_USE_FAMILY in bp or (reasons & NON_USE_REASONS):
        return "non_use"
    if (reasons & ZERO_REASONS) or screen_mod.zero_statement(sentence):
        return "zero"
    if any(label != NON_USE_FAMILY for label in bp) or reasons:
        return "noise"
    return "use"


def admitted_partitions(state_claim):
    """Partitions readable by a node of the given state claim."""
    if state_claim == "EXPLICIT_NONE":
        return ("non_use",)
    if state_claim == "EXPLICIT_ZERO":
        return ("zero",)
    return ("use",)


def build_pool(body_or_statements, bp_labels_of=None,
               reason_tags_of=None, section_pairs=None,
               excluded_families=(), classes=None):
    """Build the intact base pool record for one document. Every
    sentence keeps its text, tags, section, partition, and the
    Option C exclusion marks (never excluding NON_USE_FAMILY)."""
    if isinstance(body_or_statements, str):
        statements = screen_mod.split_statements(body_or_statements)
    else:
        statements = list(body_or_statements)
    sections = (screen_mod.statement_sections(statements, section_pairs)
                if section_pairs is not None else [None] * len(statements))
    excluded = {f for f in (excluded_families or ()) if f != NON_USE_FAMILY}
    entries = []
    for idx, stmt in enumerate(statements):
        if bp_labels_of is not None:
            bp = sorted(set(bp_labels_of(idx) or ()))
        else:
            bp = tag_sentence_boilerplate(stmt, classes=classes)
        reasons = (sorted(set(reason_tags_of(idx) or ()))
                   if reason_tags_of is not None else [])
        part = assign_partition(stmt, bp_labels=bp, reason_tags=reasons)
        excluded_by = sorted(f for f in bp if f in excluded)
        entries.append({
            "index": idx,
            "text": stmt,
            "section": sections[idx],
            "boilerplate": bp,
            "reasons": reasons,
            "partition": part,
            "excluded_by": excluded_by,
        })
    return entries


def view_pool(pool, excluded_families=None):
    """Reversible Option C view over the base pool. Pass
    excluded_families=() to read the intact base; pass None to apply
    the exclusion marks already recorded on each entry."""
    if excluded_families is None:
        return [e for e in pool if not e.get("excluded_by")]
    excluded = {f for f in excluded_families if f != NON_USE_FAMILY}
    if not excluded:
        return list(pool)
    return [e for e in pool
            if not any(f in excluded for f in e.get("boilerplate") or ())]


def partition_entries(pool, partition, excluded_families=None):
    """View entries belonging to one named partition."""
    return [e for e in view_pool(pool, excluded_families=excluded_families)
            if e["partition"] == partition]


def partition_accounting(pool, excluded_families=None):
    """Per-partition counts over the base pool and the active view,
    plus excluded counts by family."""
    base_counts = {p: 0 for p in PARTITIONS}
    view_counts = {p: 0 for p in PARTITIONS}
    excluded_by_family = {}
    for entry in pool:
        base_counts[entry["partition"]] = (
            base_counts.get(entry["partition"], 0) + 1)
    view = view_pool(pool, excluded_families=excluded_families)
    view_indices = {e["index"] for e in view}
    for entry in view:
        view_counts[entry["partition"]] = (
            view_counts.get(entry["partition"], 0) + 1)
    if excluded_families is None:
        for entry in pool:
            if entry["index"] not in view_indices:
                for fam in entry.get("excluded_by") or ():
                    excluded_by_family[fam] = (
                        excluded_by_family.get(fam, 0) + 1)
    else:
        excluded = {f for f in excluded_families if f != NON_USE_FAMILY}
        for entry in pool:
            if entry["index"] not in view_indices:
                for fam in entry.get("boilerplate") or ():
                    if fam in excluded:
                        excluded_by_family[fam] = (
                            excluded_by_family.get(fam, 0) + 1)
    return {
        "total": len(pool),
        "base_by_partition": base_counts,
        "view_by_partition": view_counts,
        "excluded": len(pool) - len(view),
        "excluded_by_family": excluded_by_family,
    }


def sentence_excluded_for_node(entry, node):
    """Whether a node's own exclude_boilerplate list excludes this
    pool entry at decision time."""
    node_excl = set(node.get("exclude_boilerplate") or ())
    if not node_excl:
        return False
    return any(label in node_excl for label in entry.get("boilerplate") or ())
