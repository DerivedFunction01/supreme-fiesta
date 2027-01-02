"""The consumer's build act: cached corpus files to the hit store.

Reads the corpus manifest first (the corpus identity), verifies
each part's sha256 against the manifest before reading it (the
read in corpus/consumer/read.py), runs the compiled word lists
over the corpus token stream (corpus/consumer/match.py), and
publishes the hit rows as one DAG node under the pair identity
(corpus identity, list-set identity) under the publication
discipline whose home is corpus/producer/publication.py, staged
by corpus/consumer/store.py. A bucket mirror and a local build
present the same manifest and parts, and this act reads only
those.

A corpus extension under an unchanged list set publishes as a
delta: publish_extension takes the standing node's manifest
record and the tip it must extend, and its rows are the extension
documents' rows only; resolution over the lineage merges them
under the hit relation's upsert form. Every act returns its run record: the
corpus identity, the list-set identity, the snapshot id with its
manifest_sha256, and the row and document counts.
"""

from __future__ import annotations

import pathlib

from corpus.producer import publication as publication_mod

from . import lists as lists_mod
from . import match as match_mod
from . import read as read_mod
from . import store as store_mod


def build_hit_store(corpus_dir, hit_root, lists_dir=None,
                    expected_parent_id=None, created_at=""):
    """A full rebuild: match the whole corpus and publish the hit
    store as a checkpoint node under its pair identity."""
    corpus = read_mod.Corpus(corpus_dir)
    corpus_identity = corpus.identity()
    list_set = lists_mod.load_list_set(lists_dir)
    records = list(corpus.records())
    rows = match_mod.match_records(records, list_set)
    record = store_mod.publish_hit_store(
        hit_root, rows, corpus_identity, list_set.identity,
        expected_parent_id, created_at=created_at,
    )
    record.update({
        "documents": len(records),
        "list_counts": list_set.counts(),
        "pair": publication_mod.canonical_pair(
            corpus_identity, list_set.identity
        ),
    })
    return record


def publish_extension(corpus_dir, hit_root, lists_dir, corpus_identity,
                      parent_snapshot_id, expected_parent_id,
                      created_at=""):
    """A corpus extension under an unchanged list set, as a delta:
    the corpus directory carries the extension's documents only,
    corpus_identity names the extended corpus (the identity of its
    full manifest, held by the caller who built the extension),
    and the delta carries the extension documents' hit rows on the
    standing node's lineage, recording the extended pair. A run
    pinned to the parent snapshot does not read the delta: the
    extension is a new corpus identity to that run. The parent's
    list-set identity must equal the extension's; a list change is
    a new pair and publishes as a checkpoint, never a delta."""
    corpus = read_mod.Corpus(corpus_dir)
    list_set = lists_mod.load_list_set(lists_dir)
    parent = publication_mod.manifest_record(hit_root, parent_snapshot_id)
    if parent["metadata"].get("list_set_identity") != list_set.identity:
        raise ValueError(
            "extension list set does not match the parent node's pair"
        )
    records = list(corpus.records())
    rows = match_mod.match_records(records, list_set)
    record = store_mod.publish_hit_store(
        hit_root, rows, corpus_identity, list_set.identity,
        expected_parent_id, parent=parent, created_at=created_at,
    )
    record.update({
        "documents": len(records),
        "list_counts": list_set.counts(),
        "pair": publication_mod.canonical_pair(
            corpus_identity, list_set.identity
        ),
    })
    return record


def open_corpus(source, local_dir=None, token=None):
    """Open a corpus from a local mirror directory, or from the
    bucket into a local mirror: the two sources present the same
    manifest and parts to the build act."""
    if local_dir is None:
        return read_mod.Corpus(source)
    return read_mod.open_bucket(
        bucket=source, local_dir=local_dir, token=token
    )
