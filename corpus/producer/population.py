"""Population paths, stated in code, for every bucket and prefix the
design names. Two populations stand and never merge into one frame:
the production population is never a bucket act; the training
population publishes to the corpus bucket named here."""

from __future__ import annotations

REGISTER_BUCKET = "derivatives-user/derivative-gold-register"
CORPUS_BUCKET = "derivatives-user/derivative-corpus"

POPULATION_PATHS = (
    {
        "bucket": CORPUS_BUCKET,
        "prefix": "raw/",
        "population": "the training build's fetch act: each fetched "
                      "filing document lands under its accession "
                      "before any cleaning, by the local build's "
                      "directory raw sink, and publishes with the "
                      "built corpus directory",
        "module": "corpus.producer.build",
        "producer_writes": True,
    },
    {
        "bucket": CORPUS_BUCKET,
        "prefix": "corpus/",
        "population": "the training population's build and publish "
                      "acts: the local build under its own manifest, "
                      "published parts first and the manifest last "
                      "through the publish act",
        "module": "corpus.producer.publish",
        "producer_writes": True,
    },
    {
        "bucket": CORPUS_BUCKET,
        "prefix": "hitcache/",
        "population": "the consumer's publish act over the training "
                      "corpus: hit nodes under the pair identity, "
                      "parts first and catalog last, under the "
                      "publication discipline",
        "module": "corpus.producer.publication",
        "producer_writes": False,
        "note": "the declarations and the publication discipline "
                "stand in this package; the consumer's publish act "
                "itself is its own step's code",
    },
    {
        "bucket": REGISTER_BUCKET,
        "prefix": "",
        "root": "seen tranche snapshots root",
        "population": "the one-time register migration: one DAG "
                      "snapshots root carrying all six register "
                      "relations restricted to the seen tranche's "
                      "filings, under the register declarations",
        "module": "corpus.producer.bucket_migration",
        "producer_writes": False,
        "note": "the migration act stands in bucket_migration, "
                "executing the declarations in "
                "corpus.producer.dag_specs; snapshot ids name the "
                "tranche and the source manifest "
                "(corpus.producer.publication)",
    },
    {
        "bucket": REGISTER_BUCKET,
        "prefix": "",
        "root": "unseen tranche snapshots root",
        "population": "the one-time register migration: one DAG "
                      "snapshots root carrying all six register "
                      "relations restricted to the unseen tranche's "
                      "filings, under the register declarations",
        "module": "corpus.producer.bucket_migration",
        "producer_writes": False,
        "note": "the migration act stands in bucket_migration, "
                "executing the declarations in "
                "corpus.producer.dag_specs; snapshot ids name the "
                "tranche and the source manifest "
                "(corpus.producer.publication)",
    },
)


def paths_for(bucket):
    """The population paths stated for one bucket, in order."""
    return tuple(p for p in POPULATION_PATHS if p["bucket"] == bucket)


def producer_writes():
    """The prefixes the producer itself writes, in order."""
    return tuple(p for p in POPULATION_PATHS if p["producer_writes"])
