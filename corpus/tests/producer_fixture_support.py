"""Shared fixture forms for the producer fixture controls: the
fictional rows, the local fetcher tree, and the stand-in hub."""


from __future__ import annotations

import hashlib
import html as html_mod
import importlib.util
import pathlib
import re

import pytest

from corpus.consumer import read as read_mod
from corpus.producer import build as build_mod
from corpus.producer import cache as cache_mod
from corpus.producer import catalog as catalog_mod
from corpus.producer import dag_specs
from corpus.producer import population as population_mod
from corpus.producer import publication as publication_mod
from corpus.producer import publish as publish_mod

HAS_PACKAGE = importlib.util.find_spec("edgar_sec") is not None
requires_package = pytest.mark.skipif(
    not HAS_PACKAGE,
    reason="published dependency not installed here",
)


BODY = (
    "<html><body><p>The company entered into an interest rate swap "
    "and a forward contract. The notional amount was $ 5,000.</p>"
    "</body></html>"
)


EXHIBIT = (
    "<html><body><p>The warrant agreement provides for cashless "
    "exercise under certain conditions.</p></body></html>"
)


def _accession(cik, year, sequence):
    """One fictional accession number, assembled from its three
    segments: no specimen-shaped string stands in the file."""
    return cik + "-" + year + "-" + sequence


def _catalog_name():
    """The DAG catalog file name, from the published package's
    paths module, the name's owning home."""
    from edgar_sec.infra.storage.dag.paths import CATALOG_DB_NAME

    return CATALOG_DB_NAME


ROWS = [
    {"accession": _accession("0000000123", "24", "000001"),
     "cik": "0000000123",
     "form": "10-K", "file_date": "2024-03-01",
     "period_of_report": "2023-12-31", "primary_document": "filing.htm",
     "exhibit13_document": "ex13.htm"},
    {"accession": _accession("0000000456", "23", "000002"),
     "cik": "0000000456",
     "form": "10-K", "file_date": "2023-02-15",
     "period_of_report": "2022-12-31", "primary_document": "filing.htm"},
    {"accession": _accession("0000000789", "25", "000003"),
     "cik": "0000000789",
     "form": "10-Q", "file_date": "2025-05-01",
     "period_of_report": "2025-03-31", "primary_document": "filing.htm"},
]


def _double_clean(raw):
    text = raw.decode("utf-8", errors="replace")
    text = html_mod.unescape(text)
    return re.sub(r"<[^>]+>", " ", text)


def _fixture_tree(tmp_path):
    src = tmp_path / "src"
    for row in ROWS:
        folder = src / row["accession"]
        folder.mkdir(parents=True)
        (folder / row["primary_document"]).write_text(BODY)
        if row.get("exhibit13_document"):
            (folder / row["exhibit13_document"]).write_text(EXHIBIT)
    return src


class _CountingFetcher:
    def __init__(self, src):
        self.inner = build_mod.LocalFetcher(src)
        self.fetched = []

    def fetch(self, row):
        self.fetched.append(row["accession"])
        return self.inner.fetch(row)


class FakeHub:
    """Stand-in hub bucket functions, at the seam the package's bucket provider
    calls: uploads and downloads against a store keyed by destination path."""

    def __init__(self, fail_on_dest=None):
        self.store = {}
        self.batches = []
        self.fail_on_dest = fail_on_dest

    def install(self, monkeypatch):
        monkeypatch.setattr(
            "huggingface_hub.batch_bucket_files", self.batch
        )
        monkeypatch.setattr(
            "huggingface_hub.download_bucket_files", self.download
        )

    def batch(self, bucket, add=None, token=None):
        add = list(add or [])
        for _, dest in add:
            if dest == self.fail_on_dest:
                raise RuntimeError("interrupted before " + dest)
        for local, dest in add:
            self.store[dest] = pathlib.Path(local).read_bytes()
        self.batches.append([dest for _, dest in add])

    def download(self, bucket, files=None,
                 raise_on_missing_files=False, token=None):
        for source, dest in files or []:
            if source not in self.store:
                raise FileNotFoundError(source)
            dest_path = pathlib.Path(dest)
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_bytes(self.store[source])


def _bucket_provider(bucket="fictional/working"):
    """The published package's bucket provider over the fake hub:
    the provider form the publish and read acts ride."""
    from edgar_sec.infra.storage.remote.factory import build_provider

    return build_provider("huggingface-bucket", bucket)
