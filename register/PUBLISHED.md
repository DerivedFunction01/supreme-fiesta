# Gold Register — Published

The gold register's published home is the Hugging Face dataset
**open-edgar-sec/derivative-gold-register**
(https://huggingface.co/datasets/open-edgar-sec/derivative-gold-register),
dataset commit `44072c3c189a8a5ac51f56d1fe69716e62a33c0b`.

The dataset is a DAG catalog of four Parquet relations — cells, filings,
accession_bridge, flags — with `catalog.json` (relations, grains, keys, row
counts, sha256; join paths as edges), a data dictionary in its `README.md`,
and `provenance.json` (source store sha256, closure counts, per-class state
tallies, coalescing report). Its format is the finalization spec
(SPEC-gold-register-finalization.md, in the program goal's files).

Closure face at publication: 60,029 register events; 10,288 registered
filings; 10,077 decided; 211 filings in the unresolved head, shipped as their
UNRESOLVED values; accession-less keys 0; dedesignated cells 149.

The register store's working life is closed: `register/register.duckdb` and
the register data faces (the knowns.csv export and the working data files
named by the finalization plan's register-tree census) are removed from this
repo, and this doc stands in their place. The register protocol
(`register/CORE.md`), the feature registry (`register/FEATURES.md`), and the
register CLI (`register/reg.py`) remain.
