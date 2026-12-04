# Finalized shared systems — results and accounts

Companion to .plans/2026-12-03-finalized-shared-systems.md. Step
accounts land here as the steps complete; programme specifics live in
this file (scratch branch), never in the finalized tree.

## Step 1 — Census account

Method: caller counts by git grep over production code on
origin/master (committed tree; tests and the scratch tree excluded),
run 2026-12-03. A system is shared at >= 2 production consumer files
outside its home; the S8 scratch-family counts are the plan's own
measurement, restated in S8 of the plan.

Disposition of every top-level package on master:

- register/ (4 py) — machinery + data. The machinery (state store,
  stage-store builder, supply watchdog, trigger table,
  authorizations) is S2: admitted by commission; direct code
  consumers are few because lanes consume the register through its
  files and queue, not imports. Data stays; machinery moves.
- mining/ (44 py) — lane passes over shared seams. Consumer of the
  harvest client, the template engine, the body store readers, the
  battery loader, and the claim mechanism. No system of its own
  moves; its passes re-point at the seams as they land.
- pricing/ (80 py) — lane passes, same form as mining/. Its own
  machinery has 6 consumer files in harvest/ and mining/ — under the
  threshold for a pricing package; priced passes stay lane tools.
- harvest/ (8 py) — the harvest client and hit store: 18 production
  consumer files in mining/ and pricing/. SHARED — admitted (S6).
- store/ (0 py) — data (captured bodies and hit stores). The reader
  seam over it has 69 production consumer files across harvest/,
  mining/, pricing/, register/. SHARED — admitted (S6, and the
  body-read family home in Step 7).
- queue/ (0 py) — data (packets and deposits). The claim mechanism
  over it has 14 production consumer files across harvest/, mining/,
  pricing/, register/. SHARED — admitted (the claim family home is
  the register seam, Step 7).
- battery/ (1 py) — the battery and its loader: 48 production
  consumer files across harvest/, mining/, pricing/. SHARED —
  admitted (S6) as a loader seam in the families step.
- lanes/ (0 py) — lane definitions and state: data, no code moves.
- data/ (0 py) — data, no code moves.
- Root documents (SPEC.md, SUPPLY-SPEC.md, BRANCH-MODEL-SPEC.md and
  companions) — the spec: S3, admitted by commission. Root code is
  init_venv.py only (environment bootstrap).

Candidate admissions (S6 list, closed by this census):

- llm/ decision client (S1) — admitted by commission (clean
  baseline). On master the decision machinery lives inside
  register/ as prose and per-pass code; one production file outside
  register/ carries provider-route references today, which is the
  defect the package closes, not a caller count.
- register machinery (S2) — admitted by commission; see register/
  above.
- spec data package (S3) — admitted by commission.
- Harvest client + hit store — SHARED (18 consumers). Follow-on:
  the client lands as a consumer of the store seam; priced in the
  Step 7 account.
- Template / sliding-window engine — SHARED (17 consumer files in
  harvest/ and pricing/ outside mining/). Lands with the families
  step as the span/template seam.
- Body store reader seam — SHARED (69 consumers). Lands in Step 6
  (stores/) and Step 7 (body-read family).
- Battery loader — SHARED (48 consumers). Lands with the families
  step.
- Claim mechanism — SHARED (14 consumers + the S8 claim family).
  Lands on the register seam in Step 7.
- Deposit pattern — SHARED by the S8 measurement (68 scripts, one
  intent). Lands on the store seam in Step 7.
- Span construction — admitted through the body-read family: the
  master-side probe finds the read setup consumed across the tree
  (the 69 body-store consumers), while named sentence-cut
  definitions are not shared under one name today — the private
  copies are the finding; one home lands in Step 7.
- Shared bootstrap — SHARED: 54 files carry a sys.path bootstrap
  (49 production). One home lands in Step 7.
- Venue transport seam — no production consumers found on master
  under that name; lanes ride the scheduler directly. NOT admitted;
  named here as closed, not carried.

Largest blobs on master, measured with the Step 5 account (S7: the
history-rewrite input list, if a rewrite is ever ruled): the top of
the list is store/efts JSONL count stores (73 MB, 53 MB, 52 MB,
48 MB, 37 MB, 30 MB) and store/captures filing texts (52 MB,
50 MB, 45 MB, 41 MB, 39 MB, 37 MB, 31 MB), then scratch hit-store
gzip files (41 MB, 41 MB). No database-suffix blobs (.duckdb,
.sqlite, .db, .parquet) exist in the master tip tree: the register
database and the body-store databases live untracked in the working
sprawl, which is the state S7's rule keeps off the code branches.

## Step accounts

Step 2 — llm/ package. Landed on finalized fddc710c. Provider seam
(FakeProvider + generic HTTP JSON adapter), provider instances and
budgets and the model registry in the SQLite configuration database
seeded from the shipped example YAML (llm/llm-config.example.yaml)
with export back to the same shape; keys held only as references.
Prompt assembly from the rules register with assembly versioning;
routing bar and verification triggers as client policies. Proofs:
10 unittests (seed/export round-trip, same-provider multi-instance,
per-decision ceiling, run cap across two instances with spend
charged to the instance that ran, candidacy refusal, replay from
(model, assembly version, span set) with zero provider calls).
Partial against the plan's done-when: no existing decision-stage
pass has yet been re-pointed at llm/ — the package is proven against
the fake provider and the recorded shapes; re-pointing a live pass
is a lane act on master, owed there.

Step 3 — register/ package. Landed on finalized d2365306. Store
seam (RegisterStore protocol + sqlite implementation): state grid,
knowns, derived counts, draw queue with atomic packet claim,
authorizations, plus stage-store builder (text parts + manifest),
supply watchdog, trigger table, per-class coverage (no pooled
verdict discharges a class). Proofs: 7 unittests, including the
full-read census identical across a store reopen.

Step 4 — spec/ package. Landed on finalized 8bd34c73. states.yaml
(states + the dedesignated flag), eras.yaml (generic era shapes
resolved against programme-supplied boundary parameters), the
versioned rules register (spec/rules/RULES.md), SPEC.md rendered
from the data with an agreement check. Proofs: 4 unittests,
including the llm prompt assembly consuming the rules register from
spec/ and era resolution under a supplied boundary.

Step 5 — Oracle Parquet conversion. Landed on finalized d5bc676b.
tools/convert_oracle.py: zstd Parquet, dictionary encoding on
low-cardinality columns, explicit dtypes (entity ids int32, years
int16, flags bool), semantic-equality proof per file (row counts,
per-column null counts, full value-level diff, before/after sizes),
and the Parquet-only loader (load_table refuses a CSV path).
Proofs: 4 unittests on synthetic CSVs. Scope held: the oracle and
panels of record only; no historical JSONL results migrated, and
no programme CSV has been converted yet — conversions run per
source as lanes adopt the loader.

Step 6 — Fixture document stores, the DAG form. Landed on
finalized 018c94c2. stores/: content-addressed nodes (snapshot id =
sha256 of the canonical manifest fingerprint), node manifests with
parent references and part descriptors (sha256, rows, bytes, key
bounds), the provenance relation, CAS-guarded publish on a text
tip pointer (stale-tip publish refused, pointer unchanged),
fail-closed lineage, the single catalog loader with key-bounds and
row-group pruning, chunked iteration only, and memory budgets
derived from available memory (stores/resources.py). Proofs: 7
unittests — publish/fetch with upsert shadowing, stale-tip refusal,
broken lineage, pruning (a fetch of the last of 6 keys reads
exactly 1 part and 1 row group), bounded chunked iteration, and
the peak-memory test (one 32 KB specimen fetched from a ~1.3 MB
store in a fresh process: peak RSS under a ceiling derived as
25% of available memory, exactly 1 part read). Bakeoff (5a),
48 specimens of ~8 KB: DAG form 6,807 bytes on disk, fetch peak
72,014 bytes (tracemalloc), stream peak 9,244 bytes; zstd-sqlite
baseline 12,288 bytes, fetch peak 16,444; DuckDB baseline
536,576 bytes (file overhead), fetch peak 8,054. The DAG form
stands on the contract; its disk win here is compression of
repetitive specimen text and is not the claim — the claim is the
contract (pruning, chunking, CAS, provenance), proven above.
Existing stores named, not migrated (migration is a later priced
act per store): the store/ tree on master — captured filing bodies
and hit stores in their current forms (the largest are the
store/efts JSONL count stores and store/captures texts listed in
Step 1's account); the register database and the sqlite body
stores in the untracked working sprawl.

Step 7 — Family seams. Landed on finalized 09423178. families/:
claim (ClaimRunner over the register seam), deposit (one deposit
act onto the store seam, chaining on the tip with provenance),
body-read (catalog fetch -> span construction), spans (sentence
cutting, furniture stripping, full entity decode, anchor binding),
templates (sliding-window engine with a named value group),
battery (loader + per-case runner), harvest (injected-transport
client depositing hits through the deposit family), bootstrap
(the sys.path setup's one home). Proofs: 8 unittests over the
seams. Follow-ons named, not carried: re-pointing the master-side
passes (mining/, pricing/) at the seams is per-lane work on
master; the private copies are deleted by the lanes as they
re-point, and the gate's one-home scanner (Step 8) holds the
finalized side at one home meanwhile.

Step 8 — Gate completion. Landed on finalized 4cd36057. Four
scanners registered in tools/scanners/run_all.py, each with
mirrored proofs (6 unittests): csv-loader (CSV load shapes in
production code; the conversion tool is the named sanction),
whole-store-read (full-table read shapes outside the stores seam
and the sanctioned loader), one-home (a registered shared shape
defined outside its home), in-place-binary (a binary committed in
two or more commits; needs git history, silent on an extracted
tree — the finalized tip tree carries no binary files at all, so
its count on the real branch is zero by construction).

Final gate on the finalized tip (4cd36057), run on the tree as it
stands on origin: check.py --scan — all eight scanners, 0 findings
(the denylist reports UNPROVISIONED, as designed; provisioning it
remains an owed act from the structural build). Full unittest
discovery with the project venv python: 46 tests, all passing.
Not run: ruff format/lint and the pytest-form suite — neither ruff
nor pytest is installed in the system or venv python on this
machine; the venue gate run of the finalized suite remains owed
from the structural build and now covers these steps too.
