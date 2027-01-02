"""Reading the published corpus: manifest first, parts verified.

A corpus directory (a local mirror of the bucket) carries the
manifest the schema names. Each part's sha256 is verified against
the manifest before the part is read; a mismatch is refused by name.
Records are validated against the schema's declared fields as they
stream.

The bucket field's parse and the corpus identity are the build
module's (corpus/producer/build.py): one home carries each, and
this module reads through them rather than restating them. The
bucket open materializes through the published package's bucket
provider, manifest first, then the parts it names.
"""

from __future__ import annotations

import hashlib
import json
import pathlib

from corpus.paths import SCHEMA_PATH
from corpus.producer import build as build_mod


def schema():
    return json.loads(SCHEMA_PATH.read_text())


def bucket_parts(field=None):
    """Split the schema bucket field into (bucket id, prefix): the
    build module's parse, the field's one home."""
    return build_mod.bucket_parts(field)


class Corpus:
    """A verified, streaming read over one published corpus."""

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

    def records(self):
        """Yield the corpus's document records, in manifest order."""
        for part in self.manifest["parts"]:
            data = (self.dir / part["path"]).read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            if digest != part["sha256"]:
                raise ValueError("corpus part sha256 mismatch: " + part["path"])
            for line in data.decode().splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                missing = [name for name in self._fields if name not in record]
                if missing:
                    raise ValueError(
                        "corpus record missing fields: " + ", ".join(missing)
                    )
                yield record


def open_bucket(bucket=None, local_dir=None, token=None, provider=None):
    """Download the corpus bucket into a local directory and open it.

    Downloads the manifest and the parts it names through the
    published package's bucket provider, then reads through the
    same verified path as a local mirror. A bucket carrying no
    corpus refuses at the manifest fetch, in the provider's form.
    """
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
