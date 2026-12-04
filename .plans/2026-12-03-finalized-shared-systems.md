# Finalized shared systems — plan

Executor: derivative-user structural-branches lane
Commission: owner via main, 2026-12-03 — a plan for the finalized branch
as the home of the programme's shared systems, in generic form: an llm/
system for any provider, model, or budget; the machinery behind the
gold register; the spec; and every other shared system the tree is
found to contain. Amendments of record, same date: the oracle CSV
becomes Parquet for space; and the plan must find how document stores
committed as fixtures stay memory-efficient, and bind the finding.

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
- Step 5a is a bakeoff on real specimens, priced before adoption:
  candidate forms — Parquet with a compressed text column and a key
  index; the existing zstd-sqlite body store; a DuckDB store — each
  measured on size on disk, peak resident memory to fetch one specimen
  by key, peak memory to stream the whole store in bounded chunks,
  and single-specimen latency. The specimen set spans the store's real
  size range, and the numbers land in the step's account.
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

## Steps

Step 1 — Census. Every module in the tree classified: shared system
(>= 2 production consumers), lane tool (1), or data. The census, with
caller counts, is the plan's admission record; systems enter the
steps below only from it. files: the census account in this plan's
results file. verify: caller counts by grep over production code,
tests excluded. done when: every top-level package has a disposition
and S6's candidate list is closed. est: 30m.

Step 2 — llm/ package (S1): provider seam + one adapter, model
registry as data, budget profiles and spend ledger, prompt assembly
from the rules register, routing/verification policies, tests with a
fake provider (offline, deterministic). files: llm/ on a promotion
branch off finalized, its tests, models.yaml. verify: finalized
check.py green; a replay test — recorded decisions reproduced from
(model, assembly version, span set) with zero provider calls. done
when: one existing decision-stage pass runs on llm/ unchanged in its
decisions, its spend ledger matching the pass's own account. est: 3h.

Step 3 — register/ package (S2): store seam, state operations,
stage-store builder, watchdog, trigger table, authorizations; the
programme register instance re-pointed at the seam. verify: register
state byte-identical before/after on a full read census; check.py
green. done when: the register's own operations run through the
package and no lane imports a private copy. est: 3h.

Step 4 — spec/ data package (S3): states/eras/rules as data, prose
rendered from it, gate check that prose and data agree. verify:
check.py green including the agreement check. done when: one consumer
(the llm prompt assembly) reads the rules register from spec/ and the
era definitions have a code consumer. est: 1.5h.

Step 5 — Oracle Parquet conversion (S4): conversion tool, proof
account per file (sizes, semantic diff), loaders re-pointed, CSVs
retired to scratch. verify: the proof account itself; a loader test
that fails if a CSV path is opened. done when: every CSV of record
has a Parquet source of record on fixtures and no production loader
reads CSV. est: 2h.

Step 6 — Fixture document stores (S5): the bakeoff (5a), the adopted
store form and its seam, the peak-memory gate test, the whole-store-
read scanner, migration or named residue for existing stores.
verify: bakeoff account with the three measures per form; gate green
including the memory test and scanner. done when: every document
store committed as a fixture is in the adopted form or named residue,
and a one-specimen fetch measurably reads only its group. est: 3h.

Step 7 — Remaining shared systems (S6), one promotion per system off
the census: harvest client, span construction, template engine, body-
store seam, battery loader, transport seam — each with its private
copies deleted in the same promotion. verify: per-system, check.py
green and a caller census showing one home. done when: the census's
shared list is exhausted. est: 4h, parallelizable per system.

Step 8 — Gate completion: the finalized gate gains the CSV-loader
scanner (Step 5), the whole-store-read scanner (Step 6), and the
one-home shape scanner (Step 7), each with mirrored tests. verify:
check.py --scan on finalized clean, scanners proven on constructed
specimens. done when: all three scanners are registered and the
finalized tree still passes its own gate. est: 1h.

Total est: ~17.5h wall-clock, Steps 2/3/5/6 parallelizable after
Step 1. Estimates per the spec supervision-rules Estimates passage
(cited, not restated). Promotion into finalized follows the standing
form on that branch: generic, scanner-clean, gated, no scratch
residue — this plan's steps are promotions, not direct commits.
