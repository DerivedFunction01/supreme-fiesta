# Gold Register — Published

The gold register's published home is the Hugging Face bucket
**open-edgar-sec/derivative-gold-register**
(https://huggingface.co/buckets/open-edgar-sec/derivative-gold-register).
It was published first as the Hugging Face dataset of the same name,
dataset commit `9b31dda5809ec422abbafcbb607b52258f294a15` — **FROZEN at this
head** under the owner's ruling of 2026-12-11 (the freeze face stands at
the end of this doc; the catalog restatement head below; the
accession-fix head was
`3535f888799718a17776fad4af8eb1f70fe98aff`, including the owner's drop
ruling below; the original publication commit was
`44072c3c189a8a5ac51f56d1fe69716e62a33c0b`), and moved to the bucket
under the owner's directive of 2026-12-15 (the store-move face below).

The register is a DAG catalog of Parquet relations, the four core snapshot
relations cells, filings, accession_bridge, flags, with `catalog.json`
(relations, grains, keys, row counts, sha256; join paths as edges), a data
dictionary in its `README.md`, and `provenance.json` (source store sha256,
closure counts, per-class state tallies, coalescing report, counts face).
Its format is the finalization spec
(SPEC-gold-register-finalization.md, in the program goal's files).

Closure face at publication: 60,029 register events; 10,288 registered
filings; 10,077 decided; 211 filings in the unresolved head, shipped as their
UNRESOLVED values; accession-less keys 0; dedesignated cells 149.

Accession fix (2026-12-10, owner directive): every accession in the published
bridge stands in the canonical dashed form (10,096 rows normalized from the
undashed 18-digit form); blank accessions are zero — of the 5 empty-string
accessions the original build shipped, 1062438 × 2014 was resolved through
the filing catalog (0001104659-14-086407) and the 4 keys with provably no
annual filing existing (891106 × 2014, 1143921 × 2014, 1357231 × 2014,
1470795 × 2014) stand dropped from the published set entire under the
owner's ruling — cells 51,420 rows, filings 10,284, the bridge 10,284 rows
over 10,110 distinct accessions, every published filing carrying exactly
one canonical accession. The register itself keeps the 4 keys as
UNRESOLVED. The dataset's form is unchanged — four snapshot relations, no
event or delta relation. The fix is recorded in the dataset's
`provenance.json` (`accession_fix`).

Counts restatement (2026-12-11): the counts backfill published its counts
rows to the dataset as a Parquet shard set after the accession-fix head —
97 shards (counts-s03, s04, s06, s09 and counts-x001–x093), 8,463 rows
over 8,463 distinct filing keys, the delivered population entire (8,463
of 8,749 owed keys; 286 residue keys excluded). An independent read at
the data head `7c1d13cc8463c4133f65b207985ce3606efe593e` verified the
core snapshot entire (accessions canonical, blank 0, keys unique, joins
orphan-free, tallies equal to provenance) and the counts set (duplicates
0, no keys outside filings or in the unresolved head). The restatement
commit `9b31dda5` records the counts set in `catalog.json` as the
`counts` node (per-shard rows and sha256, shard-set digest, join edge to
filings), carries the counts face in `provenance.json`, and restates the
README; the four core relations are byte-identical to the accession-fix
head. The catalog wrapper (`register/gold_catalog.py`) serves the counts
node as a shard-set view beside the four core views, verified at the
restated head (counts 8,463; cells 51,420; filings 10,284;
accession_bridge 10,284; flags 28,270).

Bucket-era cure (2026-12-19): the counts shards never made the 2026-12-15
bucket move, so the counts node stood in the bucket's catalog.json pointing
at absent shards, and a cold-cache connect() failed on the shard 404s. Under
the owner's 2026-12-09 ruling (the published set is the four snapshot
relations plus catalog, provenance, and README; counts were never a
conversion input), the counts node is struck from the bucket's catalog.json.
The source-study counts stand in the campbell-counts store; the counts
backfill stands in its completion-batch record. Cold-cache verification at
the cure: connect() succeeds and reads the frozen tallies (cells 51,420;
filings 10,284; accession_bridge 10,284; flags 28,270).

Store move (2026-12-15, owner directive): the bucket carries the register
entire in the register's own shape (.gitattributes, README.md,
accession_bridge.parquet, catalog.json, cells.parquet, filings.parquet,
flags.parquet, provenance.json) at the dataset's last register head
`80a184fa62e7dd3d04c3c01627ea31cd691bfbb2`, read back byte-identical file
by file (8 of 8) at the move. The dataset was retired as store of record
with a `RETIRED.md` marker (commit
`1767d68968db6f13328901e8c504790ebb5cbd0a`) naming the bucket as the
register's home, and the dataset repo was deleted entire on the owner's
order of 2026-12-15, the bucket verified standing entire (8 files) at
the deletion; the catalog wrapper (`register/gold_catalog.py`) reads
the bucket.

The register store's published life stands as above. In this tree,
`register/` carries this doc, the catalog wrapper
(`register/gold_catalog.py`), and the counts store in long form
(`register/counts-long.csv` with `register/counts_store.py`,
catalogued at `register/counts-catalog.json`). The knowns
register does not ride git as a monolith in any form: it rides the dag
catalog method on the Hugging Face bucket
**open-edgar-sec/derivatives-bridge** — a parquet base part plus one
part file per delta/catch-up — under the manifest at
`register/knowns-catalog.json` (per-part sha256 and row counts), and
readers resolve the register through that manifest.
`register/register.duckdb` is not carried in this tree.

## Freeze face (owner ruling, 2026-12-11)

The gold register is **frozen at dataset head
`9b31dda5809ec422abbafcbb607b52258f294a15`**. The dataset at that head
stands as the frozen register of record. The freeze was executed as one
act on 2026-12-11: the hub head was read back at the freeze act and
still reads `9b31dda5` (last modified 2026-12-11T13:44:17Z), and every
face matches the verification record
(`scratch/lane13-succ7/HF-VERIFY-20261211.md`):

- cells — 51,420 rows, sha256
  `d3b4192abb01f6349205bca44002e7b725a651c80708160814d398b75b7778c7`
- filings — 10,284 rows, sha256
  `939d131100f02b31fe38e1204445af091c7a83e7155c6667bf2b0e0f35258239`
- accession_bridge — 10,284 rows, sha256
  `fd4aeba5ded2bf53b088e43548421d50c08f15ac431fb2068b81daf74cb83998`
  (accessions canonical dashed entire; blank 0)
- flags — 28,270 rows, sha256
  `bda1f89fcfec9100875344f2d51186e420cc1af0f0bc2bd12dd94500c6f58654`
- counts node — 97 shards, 8,463 rows over 8,463 distinct filing keys,
  shard-set sha256
  `db3b932ff12bacb4f4210cfbf6269c59e67b5b6e936ab3cd9a7f69c9b7f9e6a5`
  (recomputed from the catalog's per-shard entries at the freeze act
  and equal to the recorded digest)

No content change rode the freeze act. Any later change to the dataset
is a new head and a new freeze question, taken on the owner's word.
