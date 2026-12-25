# Archive manifest: the EFTS-service set

This archive holds the lifecycle tree's EFTS-service-tied docs and
code, preserved as a unit and out of the live tree: the harvest
payload and its input, the engine's firing cascade and its proofs,
the grammar-chain firing supply, the harvest client seam, and the
plan docs that governed them. The census of record, with the
boundary and each item's ground, stands in the research home
(fourth-state/efts-archive-census.md).

Restoration: reverse the paths below (each archive path returns to
its origin path), and recombine the two split files at their seams.
On restoration every archived import resolves as written, because
archived modules name their live and archived dependencies at the
paths those modules occupy once the reversal lands.

## Moved whole

| Archive path | Origin path |
| --- | --- |
| archive/harvest/harvest_efts.py | harvest/harvest_efts.py |
| archive/harvest/leaves.json | harvest/leaves.json |
| archive/tests/harvest/__init__.py | tests/harvest/__init__.py |
| archive/tests/harvest/test_harvest_efts.py | tests/harvest/test_harvest_efts.py |
| archive/derivative_user/engine/families/stagea.py | derivative_user/engine/families/stagea.py |
| archive/derivative_user/engine/families/stagea_nodes.py | derivative_user/engine/families/stagea_nodes.py |
| archive/derivative_user/engine/families/twostage.py | derivative_user/engine/families/twostage.py |
| archive/derivative_user/engine/families/stageb.py | derivative_user/engine/families/stageb.py |
| archive/derivative_user/engine/families/compiledcache.py | derivative_user/engine/families/compiledcache.py |
| archive/derivative_user/engine/families/partitions.py | derivative_user/engine/families/partitions.py |
| archive/derivative_user/engine/families/proof/__init__.py | derivative_user/engine/families/proof/__init__.py |
| archive/derivative_user/engine/families/proof/proof.py | derivative_user/engine/families/proof/proof.py |
| archive/derivative_user/engine/families/proof/proofchains.py | derivative_user/engine/families/proof/proofchains.py |
| archive/derivative_user/engine/families/proof/proofplan.py | derivative_user/engine/families/proof/proofplan.py |
| archive/derivative_user/engine/families/tests/test_stagea.py | derivative_user/engine/families/tests/test_stagea.py |
| archive/derivative_user/engine/families/tests/test_stageb.py | derivative_user/engine/families/tests/test_stageb.py |
| archive/derivative_user/engine/families/tests/test_stageb_specimens.py | derivative_user/engine/families/tests/test_stageb_specimens.py |
| archive/derivative_user/engine/families/tests/test_twostage.py | derivative_user/engine/families/tests/test_twostage.py |
| archive/derivative_user/engine/families/tests/test_compiledcache.py | derivative_user/engine/families/tests/test_compiledcache.py |
| archive/derivative_user/engine/families/tests/test_partitions.py | derivative_user/engine/families/tests/test_partitions.py |
| archive/derivative_user/engine/families/tests/test_proof_adapter.py | derivative_user/engine/families/tests/test_proof_adapter.py |
| archive/derivative_user/engine/families/tests/test_proof_chains.py | derivative_user/engine/families/tests/test_proof_chains.py |
| archive/derivative_user/engine/families/tests/test_proof_checklist.py | derivative_user/engine/families/tests/test_proof_checklist.py |
| archive/derivative_user/engine/families/tests/stage-a-compiled.json | derivative_user/engine/families/tests/stage-a-compiled.json |
| archive/derivative_user/engine/families/tests/stage-a-population.json | derivative_user/engine/families/tests/stage-a-population.json |
| archive/production/compile_grammar_chains.py | production/compile_grammar_chains.py |
| archive/docs/QUERY-TREE-PLAN.md | docs/QUERY-TREE-PLAN.md |
| archive/docs/PHRASE-LOCK-PLAN.md | docs/PHRASE-LOCK-PLAN.md |
| archive/docs/DISAMBIGUATION-PLAN.md | docs/DISAMBIGUATION-PLAN.md |

## Split at the file's own seam

- archive/derivative_user/engine/families/harvest.py holds the
  client seam of derivative_user/engine/families/harvest.py (the
  module docstring, HITS_SCHEMA, HITS_SPEC, Transport, and
  HarvestClient). The origin file's second half, the hit-cache
  ingest legs under its own banner, stands at the origin path in
  the live tree. Restoration recombines the two halves at that
  banner.
- archive/tests/engine/test_families_harvest.py holds HarvestTest,
  extracted from tests/engine/test_families.py, whose remaining
  classes stand at the origin path in the live tree. Restoration
  returns the class and its harvest import line to that file.
- archive/tests/engine/test_pqfire_proof_disk_limit.py holds
  test_proof_build_batch_caps_its_store_from_the_term, extracted
  from tests/engine/test_pqfire_disk_limit.py, whose remaining
  tests serve the live pqfire machinery. Restoration returns the
  test to that file.
