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

Largest in-place binaries on master (S7: the history-rewrite input
list, if a rewrite is ever ruled) are measured and appended to this
account with the Step 5 account.

## Step accounts

Step accounts (2-8) are appended below as each step lands.
