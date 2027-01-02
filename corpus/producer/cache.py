"""The producer's build form: one local build per population.

Every population builds through build.build_corpus into a local
directory: the output directory is the cache, the build resumes
from any standing manifest in it, the fetched documents land
under its raw/ tree, and nothing uploads. A population that
publishes (the register population) reaches its bucket through
the publish act (publish.publish_dir) over the built directory;
a population that does not publish (the production corpus) ends
at its local manifest. The two populations build through this one
form under separate manifests and never merge into one frame.
"""

from __future__ import annotations

import pathlib

from . import build as build_mod
from . import clean as clean_mod


def build_local(rows, fetcher, out_dir, part_rows=build_mod.PART_ROWS,
                cleaner=clean_mod.clean_to_text, skipped=(),
                retry_failed=False, workers=1, fetcher_kind="local",
                fetcher_src=""):
    """The local build: the output directory is the cache, the build
    resumes from any standing manifest in it, the fetched documents
    land under its raw/ tree, and nothing uploads. Returns the
    manifest. The skipped accessions land in the manifest's skip
    record, and recorded fetch failures count as covered under the
    fetch_failures record alone, re-fetched only under retry_failed
    (see build.build_corpus)."""
    out_dir = pathlib.Path(out_dir)
    raw_sink = build_mod.DirectoryRawSink(out_dir / "raw")
    pool_spec = {
        "fetcher": fetcher_kind, "src": fetcher_src,
        "sink": "directory", "sink_root": str(out_dir / "raw"),
        "bucket": None, "token": None,
    }
    return build_mod.build_corpus(
        rows, fetcher, out_dir, part_rows=part_rows, cleaner=cleaner,
        raw_sink=raw_sink, skipped=skipped, retry_failed=retry_failed,
        workers=workers, pool_spec=pool_spec,
    )
