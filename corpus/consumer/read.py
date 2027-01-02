"""Reading the published corpus: manifest first, parts verified.
Each parquet part's sha256 is verified against the manifest before
the part is read; a mismatch is refused by name. Records are
validated against the schema's declared fields as they stream
batch-wise from parquet."""

from __future__ import annotations

import json
import pathlib

from corpus.paths import SCHEMA_PATH
from corpus.producer import build as build_mod

READ_BATCH_ROWS = 64


def schema():
    return json.loads(SCHEMA_PATH.read_text())


def bucket_parts(field=None):
    """Split the schema bucket field into (bucket id, prefix): the
    build module's parse, the field's one home."""
    return build_mod.bucket_parts(field)


class Corpus:
    """A verified, streaming read over one published parquet corpus."""

    def __init__(self, source_dir):
        self.dir = pathlib.Path(source_dir)
        spec = schema()
        manifest_path = self.dir / spec["manifest_path"]
        self.manifest = json.loads(manifest_path.read_text())
        if self.manifest.get("schema") != spec["schema"]:
            raise ValueError(
                "corpus manifest schema mismatch: "
                + str(self.manifest.get("schema"))
            )
        self._fields = spec["document_record_fields"]

    def identity(self):
        """The corpus identity of this corpus's manifest: the build
        module's identity over the manifest, the form's one home."""
        return build_mod.corpus_identity(self.manifest)

    def verify_part(self, part):
        """Verify one manifest part's sha256 in streaming chunks and
        return its local path."""
        path = self.dir / part["path"]
        digest = build_mod._sha256_file(path)
        if digest != part["sha256"]:
            raise ValueError("corpus part sha256 mismatch: " + part["path"])
        return path

    def iter_parts(self):
        """Yield (part_meta, verified_path) pairs in manifest order."""
        for part in self.manifest["parts"]:
            yield part, self.verify_part(part)

    def iter_batches(self, batch_size=READ_BATCH_ROWS, columns=None):
        """Yield (part_meta, Arrow RecordBatch) pairs across all
        verified parquet parts in manifest order."""
        import pyarrow.parquet as pq

        for part, path in self.iter_parts():
            pq_file = pq.ParquetFile(path)
            present = set(pq_file.schema_arrow.names)
            missing = [name for name in self._fields if name not in present]
            if missing:
                raise ValueError(
                    "corpus record missing fields: " + ", ".join(missing)
                )
            for batch in pq_file.iter_batches(
                batch_size=batch_size, columns=columns
            ):
                yield part, batch

    def records(self, batch_size=READ_BATCH_ROWS):
        """Yield the corpus's document records, in manifest order,
        streaming one Arrow batch at a time."""
        for _part, batch in self.iter_batches(batch_size=batch_size):
            for record in batch.to_pylist():
                yield record


def open_bucket(bucket=None, local_dir=None, token=None, provider=None):
    """Download the corpus bucket into a local directory and open it,
    through the package's bucket provider, then read through the same
    verified path as a local mirror."""
    from edgar_sec.infra.storage.remote.factory import build_provider

    spec = schema()
    bucket, prefix = build_mod.bucket_parts(bucket)
    local_dir = pathlib.Path(local_dir)
    local_dir.mkdir(parents=True, exist_ok=True)
    provider = provider or build_provider(
        "huggingface-bucket", bucket, token=token
    )
    manifest_src = (
        prefix + "/" + spec["manifest_path"] if prefix
        else spec["manifest_path"]
    )
    provider.fetch(manifest_src, local_dir / spec["manifest_path"])
    manifest = json.loads((local_dir / spec["manifest_path"]).read_text())
    for part in manifest["parts"]:
        dest = local_dir / part["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        src = prefix + "/" + part["path"] if prefix else part["path"]
        provider.fetch(src, dest)
    return Corpus(local_dir)
