"""Population paths, stated in code, for every bucket and prefix
the design names.

Each entry names the bucket, the prefix, the act that adds to it,
and the module that carries the act. A bucket or prefix whose
population path is not stated here is not a designed bucket.

Two populations stand, and they never merge into one frame. The
production population is the screened derivatives-candidate corpus
over the current catalog: it enters as a target plan over the
catalog (the filing catalog pipeline's planning surface), builds
by the pooled producer to a local corpus under its own manifest,
and stands in no entry here, because it is never a bucket act.
The training population is the gold register's population: it
enters as the seed-form target plan over the register accession
set, builds by the same producer, and publishes to the corpus
bucket below, the only bucket this set carries besides the
register's own. The corpus bucket holds the training population's
material only: the raw documents and the built corpus the
producer's publish act writes, and the hit cache the consumer
publishes over the training corpus. The register bucket's two
snapshots roots are populated by the one-time register migration
executing dag_specs' declarations.
"""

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
