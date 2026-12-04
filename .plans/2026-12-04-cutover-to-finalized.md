# Cutover plan — master consumers onto the finalized shared systems

Executor: derivative-user programme coordinator (successor II) — this
plan is commissioned to that seat; its lanes execute, this plan is
the claim.
Basis: .plans/2026-12-03-finalized-shared-systems.md (implemented on
finalized at 2dc623eb) and its results file. Owner direction
2026-12-04: cut over as soon as it can be done — technical debt
increases for as long as master lanes keep writing against private
copies.

## The debt rule, effective immediately

No new master or scratch code is written against a private copy of
anything finalized now homes (llm calls, claim, deposit, body-read,
spans, templates, battery, harvest, bootstrap). New passes import
the finalized packages. This stops the debt growing today, before
any migration lands.

## Measured cutover inventory (origin/master e3aa1689, 2026-12-04)

- Provider call sites: 1 tracked file calls the provider directly
  (scratch/stream/batch2_pass.py). The decision-stage form is that
  pass's pattern; re-pointing it onto llm/ is the proof, and every
  later pass starts on llm/ under the debt rule.
- CSVs of record: 29 on master — data/oracle/derivatives_data.csv
  (the oracle), 11 under harvest/, the rest under pricing/,
  mining/, register/, lanes/.
- Family consumers (Step 1 census, production files): body-store
  readers 69, battery loader 48, bootstrap 49, harvest client 18,
  template engine 17, claim mechanism 14.
- Stores for DAG migration, largest first: store/efts JSONL count
  stores (73 / 53 / 52 MB), store/captures texts (~50 MB class).

## Phases — A and B run in parallel; C follows per store

Phase A — proof cutovers (est: 2h, parallel lanes):
A1. Oracle to Parquet: convert data/oracle/derivatives_data.csv
    with finalized's tools/convert_oracle.py, proof account per the
    plan (semantic equality, sizes), loader re-pointed, CSV retired
    to scratch. Then the remaining 28 CSVs by directory (harvest,
    pricing, mining, register, lanes), one lane per directory.
A2. Decision-pass form onto llm/: batch2_pass.py's provider calls
    re-pointed at llm/ (instance + budget from the config database,
    keys by reference), decisions unchanged on a replayed packet.

Phase B — family consumers (est: 4h wall, one lane per family, all
parallel): body-read (69 files), battery (48), bootstrap (49),
harvest (18), templates (17), claim (14). Each lane re-points its
family's consumers at families/ (vendored from finalized at a named
commit, or imported where the tree layout allows), deletes the
private copies in the same landing, and gates scoped to its files.
Done when: a caller census shows one home per family on master.

Phase C — store migrations to the DAG form (priced per store,
largest first): each store migrates under semantic-equality proof
or stands as named residue with its reason; the EFTS count stores
go first (they are also origin's largest blobs).

## Landing form

Each phase item lands on master through the coordinator's ordinary
landing form (branch on origin, gated union per phase, ancestry
verified). No item waits on another phase except C's per-store
proofs. The venue gate confirmation of finalized, trim
registration, and denylist provisioning proceed in parallel and do
not block the cutover.

## Amendment, 2026-12-04 — maximal migration; EFTS case

Owner direction, same date: migrate as much as possible to a shared
and unified system. The admission threshold that kept systems out
(the pricing machinery stayed a lane tool at 6 consumers; the S6
list admitted only cheap extractions) is replaced by the maximize
rule: every remaining lane-local system is re-censused and migrates
into a finalized home, or stands named with the concrete reason it
cannot unify — a consumer count is no longer a reason. This covers
at least: the pricing machinery, the register's remaining prose
machinery and per-pass decision code, the scratch one-off families
not in S8's four, and any per-lane store readers the family lanes
found. Phase B extends until the re-census list is exhausted or
every remainder is named with its reason.

EFTS is case insensitive (owner fact, 2026-12-04). Consequences,
scoped: case variants of a leaf are one leaf for EFTS retrieval and
hit counting — that is a property of EFTS query forms, and it
licenses nothing else. Text bound for an LLM is never uncased
(owner ruling, 2026-12-04, and the MODELS.md input contract: the
decision stage's input is raw linearized text, tag strip and entity
decode only — case carries signal, and every stage price was earned
on unnormalized spans); llm/ assembly and span construction carry
no case normalization in any form. For the battery seam:
battery_phrases' lowercasing is the counting materialization, was
the original's behaviour, and never fed an LLM prompt; the dead
OR / NEAR split — when its cure is priced as the separate behaviour
change already named — is specified case-insensitively (split
before normalization, or with a case-insensitive pattern), the form
EFTS itself would honour.

## Done when

Master's production code imports every shared system from its
finalized home, the private copies are deleted, the oracle and the
CSVs of record are Parquet, the largest stores are DAG nodes or
named residue, and the census re-run shows one home per system.
