# Finalized shared systems — plan

Executor: derivative-user structural-branches lane
Commission: owner via main, 2026-12-03 — a plan for the finalized branch
as the home of the programme's shared systems, in generic form: an llm/
system for any provider, model, or budget; the machinery behind the
gold register; the spec; and every other shared system the tree is
found to contain. Amendments of record, same date: the oracle CSV
becomes Parquet for space; and the plan must find how document stores
committed as fixtures stay memory-efficient, and bind the finding.
Amendments of record, same date (second round): provider configuration
allows the same provider under multiple instances — different keys,
different budgets — with the configuration and the spend stored in a
database; an example YAML ships with this plan. The whole plan is
priced under 12 hours and in fact well under it: several systems start
from a clean baseline, and the historical JSONL results are not
migrated. A canonical structure is decided in S7, together with the
write-in-place rule that keeps binary churn out of the code branches
and reduces origin's size.

Findings first:
- The programme already runs on shared systems; they are simply homed
  inside lanes and passes, in programme-specific form. The decision
  stage alone (register/MODELS.md) carries a provider route, a model
  shelf with candidacy rules, per-decision prices, a budget doctrine,
  prompt assembly from a rules register, a routing bar, and a
  verification regime — every one of them written as prose and
  re-implemented per pass. The gold register likewise is machinery
  (register/reg.py, assemble_prompt.py, build_stage_store.py,
  supply_watchdog.py, the trigger table, completion authorizations)
  wearing a document's clothes.
- Anything two lanes consume is a shared system and earns one home on
  finalized, generic and gated. Anything one lane consumes stays a lane
  tool on scratch until a second consumer appears — the census in
  Step 1 is what tells the two apart, by production callers only.

## The systems

### S1 — llm/ : one client for any provider, model, or budget
Package `llm/` on finalized, provider-agnostic by construction:
- Provider seam: one protocol (typed request in, typed decision out);
  an adapter per provider (the current route is one adapter, not the
  design). No provider name, endpoint, or key appears outside its
  adapter; credentials arrive via untracked config only.
- Model registry as data: models.yaml carries each model's id, tier,
  per-decision price, and candidacy facts (typed-schema support,
  per-type probability output, probability degeneracy check). The
  register's prose shelf (MODELS.md) becomes this file's rendering,
  not its source. A model is a configuration entry, never a code path.
- Provider instances, not providers: configuration names instances.
  The same provider may appear any number of times — different key,
  different budget, different model allowlist — and a caller names an
  instance or a budget profile, never a raw provider. A key is held
  only as a reference (an environment name or a vault reference);
  no key value is ever written to a tracked file or to the database.
- Configuration lives in a database: provider instances, budget
  profiles, the model registry, and the spend ledger are rows in one
  small database (SQLite; schema in the llm/ package, the database
  file itself untracked under var/, per the write-in-place rule in
  S7). The database is the runtime source of record; the example YAML
  shipped with this plan (llm-config.example.yaml, beside this plan)
  is the human-readable seed and interchange form — it loads into the
  database, and an export renders the database back to the same YAML
  shape, so the two never drift silently.
- Budget as policy: a budget profile (per-run cap, per-decision
  ceiling, tier allowlist) is data the caller names; the cheap-only
  doctrine for the decision stage is one named profile, not a constant
  in the client. The client keeps the spend ledger (per call: model,
  cost, latency, error class) and refuses past the profile's cap.
  Generative escalation is not a client feature at any profile.
- Prompt assembly: prompts are assembled from the versioned rules
  register (S3) with the named year-end anchor injected and spans at
  natural length; the assembly's version is recorded on every call, so
  a decision is reproducible to (model, assembly version, span set).
- Routing and verification hooks: the routing bar (accept at the named
  probability threshold, route the rest to readers) and the two
  verification triggers (band sampling, full verification on
  disagreement with an independent detector) are client-level
  policies with their accounting emitted per run — priced per
  programme in its own register, mechanized once here.

### S2 — register/ : the gold register's machinery
The machinery behind the gold register, extracted as a package:
reg.py's state store (CIK x year x class states, knowns, counts,
draw queue), the stage-store builder, the supply watchdog, the
trigger table, and completion authorizations — behind one store seam
(the DuckDB register today; the seam is the contract, not the file).
Carries: read.coverage attestation semantics, per-class detector
accounting (no pooled verdict discharges a class), semantic
provenance only, and the catchup/entry workflow as operations on the
store, not as file conventions. Register data itself does not move to
finalized; the machinery does, generic, and the programme's register
instance consumes it via the seam.

### S3 — spec/ : the spec as machine-readable data
SPEC.md and companions become a spec package: states, eras, and the
DEDESIGNATED flag as data files (states.yaml, eras.yaml) that code
consumes, the rules register (RULES.md, versioned — the llm prompt
assembly's source), the precision-pricing rule, and the standing texts.
Prose spec remains the human rendering; where prose and data disagree,
the data is the defect surface the gate checks. No live programme
specifics in the generic files: era boundaries and state definitions
are generic; the programme's priced instances live in its register.

### S4 — the oracle: CSV becomes Parquet
The oracle panel and every programme CSV of record (oracle subsets,
forma and benchmark panels, generator pools in CSV form) convert to
Parquet, for space and for typed, prunable reads:
- One conversion tool, run once per source, emitting Parquet with
  zstd compression, dictionary encoding on low-cardinality columns
  (class, state, form, era), explicit dtypes (cik int32, fiscal year
  int16, flags bool — never object strings for typed facts), and row
  groups sized for the panel's read pattern.
- Proof burden is semantic equality, not byte identity: row counts,
  per-column null counts, and a full value-level diff of the Parquet
  against its CSV source, reported per file with before/after sizes.
- After proof, the Parquet is the source of record: it lives on the
  fixtures branch (it is adjudicated data, not code), loaders on
  finalized read Parquet only, and the CSVs retire to scratch as the
  conversion's provenance. A loader that still reads the CSV is a
  defect the gate names (Step 6's scanner).

### S5 — document stores as fixtures: memory efficiency, found and bound
The question, stated as the step's job: document stores committed to
main as fixtures (filing-body stores, specimen stores) must be
readable without loading the store — a consumer that holds a whole
store, or a whole body collection, in memory to read one specimen is
the defect class this step closes.
- The adopted form is the edgar DAG store, taken over as the pattern
  (owner direction, 2026-12-03): stored fixtures live as
  content-addressed DAG nodes — each publish is one immutable node
  whose snapshot id derives from its verified inputs, carrying a
  node manifest (parent references for derived-from lineage, part
  descriptors per relation), a provenance relation, and Parquet
  parts with declared schemas and key columns. Publication is
  CAS-guarded on a branch tip pointer: a publish lands only on the
  tip it read, nodes are never rewritten in place, and the pointer
  itself is small text — the DAG form is what satisfies S7's
  write-in-place rule for stores. One generic DAG-catalog loader is
  the single reader; random access reads Parquet key bounds, so a
  by-key fetch touches only the part and row range that holds the
  key. The edgar original is
  edgar-sec's infra/storage/dag machinery and its table-
  classification store; this plan ports the form, not the code.
- Step 5a is a validation bakeoff, not a form search: the DAG form
  is measured on real specimens against the contract below (size on
  disk, peak resident memory to fetch one specimen by key, peak
  memory to stream in bounded chunks, single-specimen latency);
  the zstd-sqlite body store and a DuckDB store are measured as the
  comparison baseline, and the DAG form stands unless it fails the
  contract, in which case the failure and the fallback are named in
  the step's account.
- The adopted form must satisfy the store contract, whichever wins:
  (1) random access by key reads only the row group / page range that
  holds the specimen (index sidecar: key -> group and offset);
  (2) full reads are chunked iterators with a named chunk bound —
  there is no whole-store read API; (3) text is stored compressed
  (zstd) and decompressed per specimen or per chunk, never per store;
  (4) memory budgets are derived from available memory by the shared
  resource helper, never hardcoded; (5) the gate carries a peak-memory
  test: fetching the largest specimen and streaming a store slice
  stay under a stated ceiling, measured, in the test.
- A scanner joins the finalized gate: whole-store reads in consumer
  code (a read of a store file outside the store seam, a load-all
  call shape) are findings, the same class as the whole-file-read
  ban in the edgar pattern.
- Stores already committed in another form migrate under S4's proof
  burden (semantic equality, sizes reported), or are named in the
  step's account as residue with their reason.

### S6 — everything else the census finds
Candidates already visible in the tree, each admitted only on the
census's caller count: the EFTS harvest client and hit store
(harvest/); candidate/span construction — sentence-boundary cutting,
furniture stripping, full entity decode, anchor binding (the stage's
input contract); the [INSTRUMENT] template and sliding-window engine
(mining/); the body-store reader seam (store/); the test battery and
its loader (battery/); the venue transport seam lanes already ride.
One home per recognizer or helper, per the standing rule: a shared
shape found in two places is extracted once, its private copies
deleted, and the gate's shape scanner keeps the count at one.

### S7 — canonical structure, the write-in-place rule, origin size
Decided here, not left to the steps:
- Canonical tabular structure is Parquet. Oracle, panels, counts and
  priced results of record are Parquet datasets (S4's form), read
  through the store seam; a result a script produces can be read back
  by the same script's reader from the Parquet form. JSONL remains
  the append-only run-local form on scratch — and the historical
  JSONL results are not migrated under this plan; they stay where
  they are, readable, and only results of record going forward land
  as Parquet.
- Canonical text structure is append-only text (Markdown, JSONL,
  YAML): a file another process appends to or rewrites in place is
  text, never binary.
- The write-in-place rule: anything that writes in place of another
  file — registers, manifests, ledgers, databases, stores under
  update — is either (a) append-only text in its tracked form, or
  (b) a binary that lives untracked (var/) or on a separate branch
  (fixtures for data of record, scratch for working stores), never a
  binary committed in place on master or finalized. A rewritten
  binary costs origin its full size on every commit, forever; that
  churn — the register database, workbench registry, body stores —
  is a named driver of origin's current size.
- Origin size, going forward: no new binary churn on the code
  branches (the gate gains a scanner: a binary file that changed in
  place across two commits on master/finalized is a finding, with
  data-of-record binaries exempted only by landing on fixtures);
  large static data lands on fixtures, working stores on scratch,
  mutable local state in var/. Shrinking the existing history is a
  separate owner ruling (a history rewrite is not in this plan's
  scope); this plan stops the growth and names the current largest
  in-place binaries in the Step 1 census as the rewrite's input,
  if it is ever ruled.

### S8 — migration of the old scratch code, by family, in parallel
Measured 2026-12-03 over the scratch tree (top level: 70 Python
files, 166 shell files; 2,157 Python files recursively). The code
is not thousands of independent scripts; it is a few families
sharing one setup and one intent each, and it migrates by family —
one lane per family, all lanes in parallel, each independent of the
others:
- Claim family — 260 claim scripts recursively, 165 of the 166
  top-level shell files. One intent (claim a packet of keys, run,
  deposit), one template. The scripts themselves are generated run
  artifacts and do not migrate; the claim mechanism migrates once,
  onto the register/queue seam (S2).
- Deposit family — 68 deposit scripts recursively, 43 at top level;
  61 of the 70 top-level Python files share the deposit/write-result
  setup. One intent: write a result set into its store. Migrates
  once onto the store seam; per-specimen deposit scripts stay as
  scratch artifacts of their runs.
- Body-read family — 43 of 70 top-level files share the filing-body
  read setup (body store access, decode, span cutting). Migrates
  onto the body-store seam and span construction (S6).
- Shared bootstrap — 47 of 70 files carry the same sys.path/setup
  bootstrap, and 56 of 70 share three or more setup markers: the
  setup itself is a shared system (one home in the package layout),
  and each family's migration deletes its private copies.
- The remainder — probes (6), build scripts (5), query/read/extract
  one-offs — migrate individually only where the census shows a
  living consumer; the rest stay on scratch as run artifacts.
Fan-out form: the family lanes are independent (different seams,
different files), spawn together, and each lands as its own
promotion; no family waits on another.

## Steps

Step 1 — Census. Every module in the tree classified: shared system
(>= 2 production consumers), lane tool (1), or data. The census, with
caller counts, is the plan's admission record; systems enter the
steps below only from it. files: the census account in this plan's
results file. verify: caller counts by grep over production code,
tests excluded. done when: every top-level package has a disposition
and S6's candidate list is closed. est: 30m.

Step 2 — llm/ package (S1): clean baseline, no legacy migration —
provider seam + one adapter, provider instances and budgets in the
configuration database (schema + YAML seed loader/exporter, seeded
from the example YAML shipped with this plan), model registry as
data, prompt assembly from the rules register, routing/verification
policies, tests with a fake provider (offline, deterministic).
files: llm/ on a promotion branch off finalized, its tests, the
database schema, the example YAML. verify: finalized check.py green;
a replay test — recorded decisions reproduced from (model, assembly
version, span set) with zero provider calls; a multi-instance test —
one provider, two instances, two key references, two budgets, spend
charged to the instance that ran. done when: one existing
decision-stage pass runs on llm/ unchanged in its decisions, its
spend ledger matching the pass's own account. est: 2h.

Step 3 — register/ package (S2): store seam, state operations,
stage-store builder, watchdog, trigger table, authorizations; the
programme register instance re-pointed at the seam. The register's
database is a binary under update, so under S7 it lives untracked
or on its data branch — the seam is what this step lands, not a
committed database. verify: register state identical before/after
on a full read census; check.py green. done when: the register's
own operations run through the package and no lane imports a
private copy. est: 1.5h.

Step 4 — spec/ data package (S3): states/eras/rules as data, prose
rendered from it, gate check that prose and data agree. verify:
check.py green including the agreement check. done when: one consumer
(the llm prompt assembly) reads the rules register from spec/ and the
era definitions have a code consumer. est: 1h.

Step 5 — Oracle Parquet conversion (S4): conversion tool, proof
account per file (sizes, semantic diff), loaders re-pointed, CSVs
retired to scratch. Scope is the oracle and panels of record only;
the historical JSONL results are explicitly not migrated. verify:
the proof account itself; a loader test that fails if a CSV path is
opened. done when: every CSV of record has a Parquet source of
record on fixtures and no production loader
reads CSV. est: 1h.

Step 6 — Fixture document stores (S5): port the edgar DAG form —
catalog, node manifest, CAS-guarded publish, tip pointer, the
catalog loader, key-bounds reads — plus the validation bakeoff
(5a), the peak-memory gate test, and the whole-store-read scanner.
The fixtures consumption pin becomes a DAG snapshot id (a content
address), stronger than a commit SHA: a test run names the exact
node it read. Existing stores are not migrated in this step; they
are named in the account with their form, and migration is a later
priced act per store. verify: bakeoff account with the measures
per form; a publish test proving a stale-tip publish is refused;
gate green including the memory test and scanner. done when: the
DAG form and contract are landed and proven on specimens, and
every existing store is named. est: 1h.

Step 7 — Remaining shared systems (S6) and scratch-code migration
(S8): the family lanes run in parallel — claim mechanism onto the
register/queue seam (est: 30m), deposit pattern onto the store seam
(est: 1h), body-read onto the body-store seam and span construction
(est: 1h), bootstrap consolidation (est: 30m), and the S6 systems
the census prices as cheap extractions; anything not cheap is named
in the census account as a follow-on with its price, not silently
carried. One promotion per family/system, private copies deleted in
the same promotion. verify: per-lane, check.py green and a caller
census showing one home. done when: every family and every census
system is either landed or named as a follow-on. est: 1h
wall-clock (the lanes run in parallel; ~3h of work across them).

Step 8 — Gate completion: the finalized gate gains the CSV-loader
scanner (Step 5), the whole-store-read scanner (Step 6), the
one-home shape scanner (Step 7), and the in-place-binary scanner
(S7), each with mirrored tests. verify: check.py --scan on
finalized clean, scanners proven on constructed specimens. done
when: all four scanners are registered and the finalized tree
still passes its own gate. est: 30m.

Total est: ~9h wall-clock — under the 12-hour bound with room
(adopting the proven edgar DAG form for fixture stores prices
Step 6 down: a port and a validation, not a form search).
The expensive readings of this plan were data migrations, and those
stay out: clean baselines for llm/ and spec/, a seam (not a
database move) for the register, the oracle only for Parquet, a
decision (not a migration) for fixture stores, and no JSONL result
migration at all. Code migration is the opposite case — the scratch
code is a few shared families (S8), so it migrates, by family, in
one parallel fan-out. Steps 2/3/5/6 parallelizable after Step 1;
Step 7's family lanes all run concurrently.
Estimates per the spec supervision-rules Estimates passage
(cited, not restated). Promotion into finalized follows the standing
form on that branch: generic, scanner-clean, gated, no scratch
residue — this plan's steps are promotions, not direct commits.
