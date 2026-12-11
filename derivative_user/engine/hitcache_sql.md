# The hit-cache SQL engagement

`derivative_user/engine/hitcache_sql.py` evaluates cascade
expressions over the hit-cache store as SQL, where
`derivative_user/engine/families/hitcache.py` evaluates the
same expressions in Python. Both entry faces return the same
`EvalResult` under the same provenance, missing-leaf, and
refusal behavior; only the run half differs.

## The hits relation

Evaluation rides one positional relation over the store's
tables. Its rows join each span to the posting that carries
the same leaf, source, snapshot, and document, so a
positioned row is exactly a stored span. A posting whose
leaf has no span in its document enters with a null
position, which keeps the relation's document projection
equal to the postings document set for every leaf.

## Operators as joins

- AND keeps a left document when the right relation holds
  it too: a semi join on the document key.
- OR merges the two child document sets with a union.
- Binary NOT removes the right child's documents from the
  left child's through an anti join.
- Unary NOT anti-joins the operand against the snapshot's
  universe relation.
- NEAR pairs two positioned rows inside one document and
  compares their span gap, computed as the larger of zero
  and the later start minus the earlier end, against the
  stated width. Positionless operands cannot satisfy the
  predicate, and an EFTS-sourced operand raises the
  contract evaluator's refusal error instead of degrading.

Filters on form, file type, and the inclusive file-date
range restate the store's posting predicate over the
relation's posting columns and push down per leaf. The
NEAR leg reads positioned rows without filters, matching
the contract evaluator's own NEAR behavior.

## Node materialization and reuse

Every cascade node becomes a cached relation exactly once.
A node's key hashes its canonical form: the operator, its
parameters, the resolved leaf sources, and the filter
face, chained over the keys of its children. The
materialized table's name also folds in the shard-set
version, so two different shard sets never share a node
table. Children materialize before their parents, and any
later expression presenting an already-standing key reads
the stored relation instead of recomputing it. The
`evaluate_with_stats` face reports how many nodes a call
materialized and how many it reused.

## The shard-set version

The version digest covers the snapshot's leaves-registry
rows together with its universe cardinality, all read from
the set's own stored face. Any harvest change moves the
digest, which renames every node table: stale reuse is
impossible by construction, and a missing or mismatched
registry entry degrades to recompute rather than to a
wrong answer.

## The fire path's use

The parquet fire engine (`pqfire` and its legs) builds a
store per corpus part whose documents are the part's
segments, evaluates each record's cascade through this
module, and streams only the admitted segments into its
context assembly. Node relations therefore persist across
a part's records, and records sharing a subtree pay for
its materialization once.
