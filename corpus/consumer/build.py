"""The consumer's build act: cached corpus files to the hit store.
Reads the manifest first, verifies each part's sha256 against it,
runs the compiled word lists over the corpus token stream, and
publishes the hit rows as one DAG node under the pair identity."""

from __future__ import annotations

import pathlib
import tempfile

from corpus.producer import publication as publication_mod

from . import lists as lists_mod
from . import match as match_mod
from . import read as read_mod
from . import store as store_mod


def build_hit_store(corpus_dir, hit_root, lists_dir=None,
                    expected_parent_id=None, created_at=""):
    """A full rebuild: match the corpus in batches, stage each batch
    to parquet, and publish the hit store as a checkpoint node under
    its pair identity."""
    corpus = read_mod.Corpus(corpus_dir)
    corpus_identity = corpus.identity()
    list_set = lists_mod.load_list_set(lists_dir)
    with tempfile.TemporaryDirectory(prefix="hit-stage-") as staging_dir:
        staged = match_mod.stage_match_to_parquet(
            corpus, list_set, staging_dir
        )
        record = store_mod.publish_hit_store_from_staged(
            hit_root, staged, corpus_identity, list_set.identity,
            expected_parent_id, created_at=created_at,
        )
    record.update({
        "documents": staged["documents"],
        "list_counts": list_set.counts(),
        "pair": publication_mod.canonical_pair(
            corpus_identity, list_set.identity
        ),
    })
    return record


def publish_extension(corpus_dir, hit_root, lists_dir, corpus_identity,
                      parent_snapshot_id, expected_parent_id,
                      created_at=""):
    """A corpus extension under an unchanged list set, as a delta on
    the standing node's lineage, recording the extended pair. A list
    change is a new pair and publishes as a checkpoint, never a delta."""
    corpus = read_mod.Corpus(corpus_dir)
    list_set = lists_mod.load_list_set(lists_dir)
    parent = publication_mod.manifest_record(hit_root, parent_snapshot_id)
    if parent["metadata"].get("list_set_identity") != list_set.identity:
        raise ValueError(
            "extension list set does not match the parent node's pair"
        )
    with tempfile.TemporaryDirectory(prefix="hit-stage-") as staging_dir:
        staged = match_mod.stage_match_to_parquet(
            corpus, list_set, staging_dir
        )
        record = store_mod.publish_hit_store_from_staged(
            hit_root, staged, corpus_identity, list_set.identity,
            expected_parent_id, parent=parent, created_at=created_at,
        )
    record.update({
        "documents": staged["documents"],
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
