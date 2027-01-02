"""Consumer pool formation: builds the intact sentence pool with
tags and partitions, and exposes the reversible Option C view over
the named discard-entire families. Base text is never removed."""

from __future__ import annotations

from classifier.querytree import pool as pool_mod


def form_document_pool(sentences, excluded_families=(),
                       section_pairs=None, bp_labels_of=None,
                       reason_tags_of=None, classes=None):
    """Form one document's pool record from raw statements or token
    lists. Each sentence enters with tags, section, partition, and
    reversible Option C exclusion marks."""
    texts = [s if isinstance(s, str) else " ".join(s) for s in sentences]
    return pool_mod.build_pool(
        texts,
        bp_labels_of=bp_labels_of,
        reason_tags_of=reason_tags_of,
        section_pairs=section_pairs,
        excluded_families=excluded_families,
        classes=classes,
    )


def view_document_pool(pool, excluded_families=None):
    """Reversible Option C view over a formed document pool."""
    return pool_mod.view_pool(pool, excluded_families=excluded_families)


def document_pool_accounting(pool, excluded_families=None):
    """Per-partition counts for a formed document pool."""
    return pool_mod.partition_accounting(
        pool, excluded_families=excluded_families)
