# Per-filing classifier — schema

This doc is the apparatus's contract: the record forms every later
step consumes. The rules that govern the records stand in
`classifier/RULES.md`. The state semantics the records carry are
`docs/STRATEGY-SPEC.md` §1 (the states, the INACTIVE split, the
boundary table, the prefix-less carriage table, the basis taxonomy),
its era branches §3, and its document-set scope §5; this schema
names those records' forms and points at the semantics, never
restates them.

One canonical home carries identity, result form, and destination:
this doc. No second face of the apparatus exists to drift from it.

No count, size, roster, or tally stands as a literal in the
apparatus. Every such value is read at fire time from its source of
record, named at its read in §10.

## 1. Filing identity and document set

A filing is identified by:

- `key` — the register key, `{cik}_{fiscal_year}`.
- `accession` — the filing's accession in the register bridge's
  stored form, read for the key from the register's published face
  through `register/gold_catalog.py` (its standing is described in
  `register/PUBLISHED.md`).

The document set is the candidate unit of `docs/STRATEGY-SPEC.md`
§5: the primary filing plus its EX-13 exhibit where the submission
carries one, evidence unioned over the set, each decision's
evidence naming its document. Amendments are out of scope.

## 2. The per-filing index record

One index per filing, built over that filing's document set alone.
An index record carries:

- `key`, `accession` — the filing identity of §1.
- `documents` — the document set as built: each document's role
  (primary, ex13), its stored name, and its token count as built.
- `builder_version` — the version of the restored builder that
  produced the record; an index built by another version is a
  different record and is rebuilt, never read across versions.
- `postings` — per token, its positions in the filing's token
  stream, positions being token ordinals over the whole document
  set in document order.
- `sentence_ends` — the token positions at which sentences end,
  over the same stream; the last entry is the stream's token
  count.
- `section_spans` — the section partition of the stream: each
  span carries its `section_key`, its start and end token
  positions, and the document it stands in. The section key is
  the span's identity in every evidence record that cites it.

Indexes are stored content-addressed under the run's home (§7):
the address is the hash of the index record's canonical form, so
an index is retrieved by the filing and builder version that
produced it, and two runs over the same filing and builder share
the record.

## 3. The form record

Forms stand as records under `classifier/forms/`, one record per
form, and compile to one form-set artifact whose header carries
the form-set version every decision cites. A form record carries:

- `id` — the form's stable name.
- `class` — one of the five register classes, or `gen` for a form
  whose claim stands on the gen record.
- `era_branches` — the era branches the form is admitted in, from
  the register's five (pre133, fas133, fas161, offsetting,
  asu2017, per `docs/STRATEGY-SPEC.md` §3); a form admitted in no
  branch is not a form.
- `state_claim` — the state the form's decision supports, from the
  register's states: `ACTIVE_YE`, `EXITED_YE`, `INACTIVE`, and the
  split states `NON_MENTION`, `EXPLICIT_NONE`, `UNSPLIT_MENTION`.
  A form claiming `NON_MENTION` is not a form: that state
  certifies index-side only, and no form record carries it.
- `pattern` — the pattern form over the leaf classes: token and
  phrase operands, NEAR composition with its width, sentence
  scope over the index's sentence ends, section scope over its
  section spans, span-scoped negation bounded by sentence or
  section scope. Flat whole-document negation is not a pattern
  form.
- `tags` — the tag set the form's matches emit (§5). A match
  surfaces as (span, form id, tags); a form with no tag set emits
  nothing and decides nothing.
- `dictionary` — where the form carries instrument names as a
  dictionary trie: the dictionary's source (the standing
  instrument lexicon, or the filing's own defined terms harvested
  from that filing at index time). A defined term is that filing's
  instrument name for its class, under the strict carriage rule
  of `classifier/RULES.md`.
- `slots` — where the form carries typed slots inside its pattern
  path: each slot's type (year, number, defined-term) and its
  binding rule. The year slot resolves per filing from the
  filing's own fiscal year under the one-owner year rule (§6 of
  `classifier/RULES.md`). The number slot carries the
  normalization grammar of §4.
- `specimens` — fixture specimens by register id: the register
  keys whose decided cells ground the form, each with the state
  its cell carries.
- `source` — where the form came from: the battery extraction,
  a generator2 family cited by family id, the `defs/` residue, or
  the register's read evidence, named on the record.
- `price` — the form's price record: per era branch, its DEV and
  OOS precision and recall on the drawn face at its last pricing,
  the pricing run's id, and its fold-in disposition. An unpriced
  form's price record stands empty.
- `status` — `loose` on entry, `adopted` only on its adoption
  price under the gate in `classifier/RULES.md`.
- `caveats` — optional: the source's caveats carried in
  substance (an inventory caveat, a partial family's unbuilt
  pieces, a direction note), so a record never reads cleaner
  than its source stands.
- `class_flag` — optional: a source-taxonomy flag on the
  record (for example `cp.crypto`), naming the source's own
  subdivision; it is never a register class and carries no
  carriage.

## 4. The number slot's normalization grammar

A number slot binds a bounded token run at its pattern position,
and normalization types the bound run under a small closed
grammar — never a regular expression over the filing's text, and
decisions read the typed value, never the raw string. The grammar
admits:

- digit forms, with separator characters inside the digit run;
- scale words — thousand, million, billion — multiplying the
  digit form they follow;
- currency markers standing against the digit form;
- accounting parentheses around the digit form, typing the value
  negative;
- percents, typed as percents rather than amounts;
- spelled-out number words, as a dictionary leg, for the early
  eras whose prose spells its numbers.

A bound run the grammar cannot type does not match the slot.

Normalization enforces the stated-zero distinction: a stated 0,
or a dash standing in a value position (the table form of stated
nil), normalizes to a stated-zero value — a typed value distinct
from no number present. The number slot's role (notional, fair
value, contract count) rides the form's semantic tag for the
slot, never the digits: the same digits under different role tags
are different decisions.

## 5. The tag vocabulary

The tag vocabulary is closed and owned by this schema. A tag is a
(kind, value) pair from exactly five kinds:

- `carriage` — the classes a match credits or defeats, per the
  prefix-less carriage table of `docs/STRATEGY-SPEC.md` §1: a
  single class, an apportioned set, or withheld.
- `state` — the state claim the match supports, from the form
  record's `state_claim` domain.
- `instrument` — the instrument the match names, from the form's
  dictionary or the filing's defined terms.
- `negation` — the negation scope a match carries or stands
  under: sentence scope, section scope, or none.
- `era` — the era branch the match was priced in.

Tags are authored on the form record and priced with it; no tag
is computed freely at match time. Composition aggregates tags per
(filing, class) cell, and the decision layer reads the aggregated
tag set, not raw firings.

## 6. The decision record

One decision record per (filing, class) cell, plus the gen record
where one applies — the gen record stands beside the five class
cells and is never a sixth cell. A decision record carries:

- `key`, `accession` — the filing identity of §1.
- `class` — the cell's class, or `gen` on the gen record.
- `state` — the decided state, from the register's states, with
  the `DEDESIGNATED` flag carried orthogonally where the evidence
  carries it.
- `basis` — the basis under the taxonomy of
  `docs/STRATEGY-SPEC.md` §1: `index-certified`, `pattern-priced`,
  or `read-decided`. A decision whose basis cannot be named is
  not written.
- `evidence` — the deciding spans: for each, its section key, its
  sentence text, and the form id that took it. An index-certified
  absence carries instead the lexicon identity it certified over:
  the class's full mention lexicon as compiled in the form-set
  artifact, cited by the artifact's version. Every decision that
  is not an index-certified absence carries at least one span.
- `resolver` — the run id and the form-set version that decided
  the cell.

A decision without its evidence does not fold, in the
classifier's own output exactly as in an external leg's.

## 7. Result-file form and destination

A run's result is one file per shard, named `result-<shard>.json`
under the run's home, each file holding a single JSON array of
decision records and no wrapper — no other top-level content. The
run's home is `classifier/runs/<run-id>/` in this repo, carrying:

- `frame.json` — the run's frame declaration (§8);
- `indexes/` — the run's per-filing index records (§2);
- the shard result files;
- the run's own accounting, reconciling its result files against
  its frame.

The register is written only through the adoption act (the
plan's Step 8). No run writes the register, the published face,
or any doc outside its own home.

## 8. The frame declaration

Every run and every round writes its frame declaration at its
start, before any filing is fetched. It carries:

- `run_id` — the run's stable name;
- `source` — the source of record the frame is drawn from;
- `selection` — the selection rule over that source, stated so
  the frame can be re-drawn from it;
- `counts` — the frame's counts as read at fire time from the
  source, each count named with the read that produced it;
- `form_set` — the form-set artifact's version the run prices or
  applies.

A frame whose counts cannot be re-read from its source does not
run.

## 9. The control set and its floors

The control set is a set of already-decided filings drawn from
the published split's read-decided cells; its membership is read
at fire time from the published relations, never carried in the
apparatus. The control set runs blind in the same pass as the
frame it controls — the core does not know which filings are
controls — and its agreement is priced with the round's own
numbers.

- Control agreement floor: per class, agreement at or above the
  bar's precision leg, and zero disagreements in the certifying
  direction — a control cell the run certifies `NON_MENTION` or
  `EXPLICIT_NONE` against its decided state fails the round at
  any agreement rate. A round below the floor folds nothing.
- Adoption floor: the blind verification sample of the adoption
  act prices agreement under the same form — per class at or
  above the bar's precision leg, zero certifying-direction
  disagreements — before any staged write fires.

## 10. Fire-time reads

Every count the apparatus consumes is read at fire time from one
of these sources of record, and each read is named where it is
consumed:

- The register's published face, through
  `register/gold_catalog.py` — frames, drawn-face membership,
  decided cells, control membership, per-class state tallies.
- The compiled form-set artifact's own header — the form roster,
  the form-set version, each form's price record as compiled.
- The frame declaration the run itself writes at its start —
  the run's own counts, as read under the two reads above.

A number found standing as a literal in the apparatus, where one
of these reads owns it, is a defect of the apparatus.

## 11. The rounds ledger

The ledger stands at `classifier/rounds/ledger.jsonl`, one entry
per round, appended by the round itself. A round's entry carries:

- `round_id`, and the round's `frame` declaration (§8);
- `prices` — per class × era branch: precision stated before
  recall, on the drawn face, under campaign counting, with the
  DEV/OOS split in its standing md5 form (the campaign split key
  over the doc id, DEV on the even half);
- `controls` — the control set's agreement per class, read
  against §9's floor;
- `errors` — the round's error census, per class × era branch,
  in the named buckets: false positives by boundary family
  (boilerplate and context prose; false-friend prose; residue
  shapes; carriage error; scope error) and false negatives by
  miss family (vocabulary gap; scope miss; section miss;
  table-form miss; unpromoted seed). A miss the round cannot
  classify stands in the census's unclassified bucket, never
  dropped. Each family's bucket counts reconcile with the
  round's prices at the grain the census carries — per class
  and era branch where it carries them, and in total — and an
  entry whose buckets do not reconcile does not stand;
- `fold_ins` — each change folded on the round, with its adoption
  price; each change recorded reverted or priced-not-adopted,
  with its price;
- `dispositions` — the round's priced dispositions over any probe
  space it closed.
- `job` — optional: the job provenance block, the run that
  produced the round's numbers: its `job_id` and the backend's
  run identity (`run_id`), the `parent_commit` and
  `form_set_version` it ran against, and its `submitted_at` /
  `completed_at` stamps. Written by the probe runner's collect
  (§12), never by hand; validated for shape and vocabulary when
  present, and entries without the block stand as they are — the
  block is additive, never required retroactively.

The ledger reconciles: a round's decisions equal its frame's
filings × classes, its gen records counted beside, never inside.

## 12. The async job contract

A probe — an index build over a frame (§7, §8) plus pricing over
a form set — runs as a job against an execution backend. The
contract binds the probe's identity, its outputs, and its fold;
the backend's machinery is the binding's own.

- Identity. A job is identified by what it runs, never by an
  author-chosen name: its snapshot block — the parent commit,
  the compiled form set's version (§3), the index builder's
  version (§2) — digested in canonical form, composed with the
  hash of its frame declaration (§8, its content; the
  declaration's run_id is a name and binds nothing) and the job
  kind into a deterministic job id. The same inputs resolve to
  the same job: a submission whose snapshot and frame already
  stand in a run home returns the standing job instead of firing
  a duplicate. Different inputs never collide into one run home.
- The backend interface. A backend satisfies three obligations.
  Submit fires the job the manifest declares, non-blocking, and
  returns the backend's run identity at once; the run executes
  against the job's snapshot, keeps a run record carrying
  evidence stamps — a heartbeat and a monotonic progress face —
  and writes a terminal record on every exit path. Poll is one
  bounded read of that record, returned in the contract's record
  form (state, last evidence stamp, progress) — no sleeping loop.
  Collect lands the run's declared outputs in its run home,
  verified by the backend's own integrity form where it has one.
  A run with neither fresh evidence nor a terminal record reads
  UNKNOWN, never as in flight; its disposition is the backend's
  liveness machinery's, on its window. Every bound the interface
  carries — timeout, cadence, shard count — is a declaration in
  the job manifest at fire time, never an apparatus literal.
- The job record. A job's own record stands in its run home
  (§7) beside its frame: the job id, the kind, the snapshot
  block, the frame hash, the backend's run identity, its state
  as read from the run record, and its submitted/completed
  stamps.
- The output manifest. A run's semantic outputs — its shard
  result files (§7) and its build ledger — are bound by an
  output manifest standing in the run home: per output, its
  name, bytes, and SHA-256; over the file, the job's snapshot
  block and frame hash. The manifest is written at collect and
  re-validatable at any later read; a result file standing in
  the home unlisted by the manifest, or listed at a digest it no
  longer carries, does not verify. Index records carry no entry:
  they are already content-addressed (§2).
- Scale and slice tags. A frame declaration and its job record
  may carry optional `slice_tags` (e.g., locked regression
  slices, fresh held-out slices, and the fixed blind-control
  pool) and `control_denominators` so wide sweeps up to target
  scale report prior slices and locked control denominators
  separately for apples-to-apples regression visibility.
- Batch trie mode. A job manifest may declare batch leaf
  execution (`trie_batch_mode` and `candidate_batch_id`),
  compiling baseline forms plus staged candidate leaves into a
  single-pass token trie and writing per-leaf marginal
  attribution (`trie-batch-attribution.json`) beside the shard
  outputs.
- Provenance. The round a job's results fold into carries the
  job's provenance block (§11), written by collect from the job
  record.
- The stale rule. Before a result folds, its manifest's
  snapshot is compared against the standing compiled form-set
  version, the active tip, and the frame the round declares. A
  mismatch refuses the fold by name — each mismatched field
  named with the value the job ran against and the value
  standing — and the refusal is recorded in the round's
  dispositions (§11): the result stands as evidence and does
  not fold, and never overwrites the newer set's numbers.
- Batch pricing. A batch of pre-authored candidate forms
  prices against a standing baseline as one job of kind
  `batch-price`: the snapshot binds the baseline form set's
  version, and the frame declaration carries the batch
  manifest — each candidate form id with its record digest —
  and the `candidate_batch_id`, the digest over the manifest's
  canonical form; a candidate record edited after the freeze
  composes a different batch, and the stale rule applies to
  batch results unchanged. The batch evaluates baseline and
  candidates in one combined pass per filing, preserving every
  form's firings, and prices each leaf's marginal by re-running
  the decision layer over the firing record — baseline alone
  against baseline plus the leaf — with both sides priced by
  the ledger's pricing (§11). Its result, standing in the run
  home as the job's price accounting (§7), reports per-leaf
  marginal TP/FP/FN by class × era branch × DEV/OOS as
  screening prices, each leaf's flipped-cell set, and the
  batch's conflict set — the leaf pairs whose flipped-cell
  sets intersect. Marginals over conflicted cells do not sum
  to the promoted set's joint price; adoption prices the
  combination. A batch reports no control price and no
  NON_MENTION certification: the combined run's mention
  lexicons compile from baseline and candidates together, so
  its mention path certifies nothing — controls and
  certifications are read at the composed price of the adopted
  set. A round folding batch-screened winners names the batch
  id in its job block (§11) and carries the winners'
  combination price as its own price; marginals never enter
  the ledger as prices.

Binding note (this side's binding, not the contract): this side
binds the interface to its venue job machinery — submit is that
machinery's daemonized fire, which returns its run id at once
(the job record's run identity on this side), poll is its
bounded run-record read, and collect is its hash-verified pull.
A second binding stands in the apparatus as the conformance
example: a local subprocess binding satisfying the interface
with no job machinery at all (`classifier/jobs/runner.py`). The
pricing of record for the delta this section states stands at
the loop's own run record.

## 13. Hybrid live state store (SQLite) and canonical ledger (JSONL)

The apparatus separates live transactional orchestration state from
git-tracked canonical records:

- Canonical git record (`classifier/rounds/ledger.jsonl`). Remains
  the tracked, append-only, line-diffable source of truth for
  promoted rounds, validated by `classifier/rounds_ledger.py`.
  Binary database files are never committed to the repository.
- Live runtime store (untracked `var/state/state.db`, SQLite in
  WAL mode). High-concurrency async loop state — `jobs`,
  `heartbeats`, `explore_findings`, `proposals`,
  `trie_batch_leaves`, `slice_metrics`, and a rebuildable
  `rounds_index` — lives in an untracked SQLite database opened
  with `PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=5000`,
  foreign keys enabled, and indexed keys on `(job_id)`,
  `(proposal_id, status)`, `(round_id)`, and
  `(slice_tag, class_id, era_branch)`.
- Single wrapper interface. All reads and writes to the live store
  go through one CLI/library wrapper (never ad-hoc concurrent JSONL
  appends across parallel workers). The wrapper supports ACID
  transactions, deterministic `--export-ledger` rendering back to
  sorted canonical JSONL at promotion time, and `--rebuild-index`
  from `classifier/rounds/ledger.jsonl` so runtime state is
  disposable and regenerable.

## 14. Non-EFTS leaf primitives, recovered roadmap, and gap audit

With legacy EFTS query-engine constraints lifted, the local trie evaluator
supports structural primitives that cannot be expressed in flat remote
search queries.

### 14.1 Anchored proximity chain (`near_chain` / `ENearChain`)

A chained proximity leg links `n >= 3` operands `O_0, O_1, ..., O_{n-1}`
through shared intermediate occurrences — the exact same token/span
occurrence of `O_i` links `O_{i-1}` and `O_{i+1}`. Unlike flat pairwise
queries where a middle term can match independently in separate
paragraphs, `ENearChain` executes a forward-and-backward two-pointer
sweep over postings and returns the surviving hub anchor positions.

Form-record JSON encoding inside `pattern.leaf.legs`:

```json
{
  "near_chain": ["no", "interest rate swap", "outstanding"],
  "widths": [10, 10],
  "ordered": false
}
```

- `near_chain`: ordered sequence of operand phrases or tokens (at least 3).
- `widths`: list of `len(near_chain) - 1` maximum token gaps between
  adjacent operands (or a single `width` integer broadcast to all links).
- `ordered`: boolean (default `false`); when `true`, each operand must
  appear strictly after the preceding operand.
- `leg_anchor_positions()` returns the surviving hub positions of the
  first interior operand so sentence-scope, `{fy}` window, and section
  filters anchor to the matched chain rather than an unrelated occurrence.

### 14.2 Beacon-bounded span (`between` / `EBetween`)

A beacon-bounded leg requires a `target` operand to occur strictly
between an opening beacon `start` and a closing beacon `end` (such as a
table start/end heading, opening/closing clause, or row bound).

Form-record JSON encoding inside `pattern.leaf.legs`:

```json
{
  "between": ["begin", "terminated", "end"],
  "max_width": 40
}
```

- `between`: 3-element list `[start, target, end]`.
- `max_width`: optional integer maximum token distance from `start` to
  `end`; omitted means unbounded within the filing/section stream.
- `leg_anchor_positions()` returns the matched `target` positions that
  lie strictly inside a qualifying `(start, end)` pair.

### 14.3 Non-EFTS capability gap audit

Across `classifier/SCHEMA.md`, `classifier/core.py`,
`classifier/sections.py`, and `classifier/RULES.md`:

| Domain | Implemented today | Remaining gap / next priority |
| --- | --- | --- |
| Positional & span ops | `ENear`, `ENearChain` (shared-anchor `X-Y-Z`), `EBetween` (`[start, target, end]`), sentence/section scopes, `negation.scope="section"` | Span subtraction (`A minus B`), explicit paragraph-window boundaries, general ordered `before`/`after` operator outside chains |
| Sections & structure | `sections.py` span partition preserving `kind` (`table` vs `prose`) | `is_exhibit` document-role tag on spans, heading-to-heading span extraction, table row/column cell alignment |
| Years & dates | `{fy}` window legs (`fy_window`), one-owner fiscal year slot | Systematic `{fy-1}` / `{fy+1}` comparative legs, maturity-date extraction, ordered year-range comparisons |
| Numbers & magnitudes | Normalization grammar in §4 (digits, scale words, currency, parens, percents, stated zero) | Runtime typed-number evaluator wired into `LeafEvaluator`, dollar/notional/bps magnitude thresholds, stated-zero (`$0`, `nil`, `none`, dash) checks in table cells |
| Primary-leg accounting | `count_primary_leg` covers `ENear`, `ENearChain`, `EBetween`, phrases | Ensure `EToken` and `or_series` legs contribute uniformly to primary-leg counts |

### 14.4 Recovered EFTS-discarded candidates (from `archive/`)

Patterns previously attempted or documented and discarded solely due to
legacy EFTS limitations:

1. **Shared-anchor NEAR chains** — `archive/production/query_compiler.py`
   (`eval_near_chain(tokens, wins)`) and
   `archive/derivative_user/engine/families/tests/test_stageb.py`
   (`test_near_chain_over_cache_spans`). **Status: implemented as
   `ENearChain` (§14.1).**
2. **Beacon-bounded spans (`between(A, B)`)** —
   `archive/derivative_user/engine/families/classifier_bundle/spec.json`
   (`hits-beacon-b.jsonl.gz`) and Stage B `Within`/`LocalSpanIR`
   (`eval_within_span()`). **Status: implemented as `EBetween` (§14.2).**
3. **Table structure & cell alignment** —
   `archive/derivative_user/engine/families/tests/test_twostage.py`
   (noting legacy search could not see table structure or cell tokens).
   **Status: partially unblocked via `sections.py` `kind="table"` vs
   `"prose"`; row/column alignment queued.**
4. **Heading-to-heading partitioning** —
   `archive/docs/DISAMBIGUATION-PLAN.md` (partitioning flagged as the
   core step flat remote queries could not perform). **Status: queued in
   §14.3.**
5. **Removal of query-length cap-splitting** —
   `archive/derivative_user/engine/families/compiledcache.py` (cap-split
   parts) and `archive/docs/QUERY-TREE-PLAN.md` (flat-only queries, no
   nested boolean trees). **Status: unblocked by local trie evaluation.**
6. **Local span-scoped negation & relaxed width caps** — flat
   whole-document negation and strict phrase/width caps (`ENear <= 8`,
   3-word phrase cap) were legacy engine workarounds. Local evaluation
   supports `negation.scope="section"` and wider paragraph-level chains.
7. **Three-way lifecycle & `{fy}` skew separation** — keeping
   `ACTIVE_YE`, `EXITED_YE`, and `INACTIVE` distinct (with orthogonal
   `DEDESIGNATED` tagging) and balancing `{fy}`, `{fy-1}`, and `{fy+1}`
   window legs rather than relying on `{fy}` alone.

### 14.5 Cross-project spec patterns (candidate upstream promotions)

The following primitives are domain-independent and suitable for
promotion into the shared specification starter rather than living only
in this repository:

- Shared-anchor proximity chaining (`near_chain`) as a general contract
  primitive preventing independent middle-term false matches.
- Beacon-bounded region matching (`between(A, B)` with optional
  `max_width`).
- Automated `form-feature-usage` checks verifying that declared schema
  capabilities (scopes, windows, section filters, negation scopes) are
  exercised by active records rather than left inert.

## 15. Reusable boilerplate classes and duration-vs-time taxonomy

To replace duplicated literal negation lists across individual form records
and prevent contract-term expressions from colliding with reporting-period
`{fy}` anchors, two postings-driven helpers extend §14:

### 15.1 Reusable boilerplate sentence marking (`classifier/boilerplate.py`)

`tag_boilerplate_sentences(index_record)` tags each sentence span once
with reusable semantic labels over the filing's existing token postings
and `sentence_ends` (zero runtime regex scans):

- `hedge_documentation` — formal inception documentation and
  effectiveness-assessment policy statements.
- `aoci_reclassification_policy` — generic AOCI reclassification policy
  prose.
- `designation_definition` — generic definitional statements explaining
  cash flow / fair value hedge accounting types.
- `policy_may_use` — hypothetical or permissible `"may use"` / `"may
  enter into"` statements.
- `equity_comp_plan` — equity / incentive / stock-option compensation
  plans.

`boilerplate_sentence_indices(index_record, labels=...)` returns the
matching 0-based sentence ordinals so forms and downstream pricing passes
can exclude boilerplate classes consistently across any scenario.

### 15.2 Duration vs. time taxonomy (`classifier/temporal.py`)

`classify_temporal_span(tokens, fiscal_year=...)` separates three
temporal roles and tags fiscal-year-relative slots:

- `duration` — contract tenors, remaining-term buckets, and payment
  frequencies (e.g., `"one month"`, `"five years"`, `"less than one
  year"`, `"one to three years"`, `"three to five years"`, `"more than
  five years"`, `"remaining term"`, `"quarterly"`, `"semiannually"`).
- `maturity` — forward-looking maturity/expiration cues (e.g.,
  `"maturing in"`, `"expected maturity"`, `"due in"`, `"expiring in"`).
- `point_in_time` — reporting-period boundary cues (e.g., `"as of"`,
  `"fiscal year ended"`, `"year ended"`, `"december 31"`).
- `fy_relative` — relative fiscal-year slots (`{fy}`, `{fy-1}`,
  `{fy+1}`, ...) over 4-digit years within `[-5, +10]` of `fiscal_year`.

### 15.3 Mined template & dictionary translation map

| Archived / template source | Translated trie-native primitive |
| --- | --- |
| `archive/derivative_user/apps/generator2/data/templates/falsepos/partition/boilerplate.parquet` | `BOILERPLATE_CLASSES` in `classifier/boilerplate.py` (reusable sentence tags) |
| `archive/derivative_user/apps/generator2/data/arrays/{tenors,rem-term,frequencies}.parquet` | `DURATION_PHRASES` in `classifier/temporal.py` |
| `archive/derivative_user/apps/generator2/data/tables/maturity.parquet` | `MATURITY_CUES` in `classifier/temporal.py` (paired with `sections: ["table"]` / `EBetween`) |
| `classifier/forms/defs-acct-std.json`, `classifier/forms/defs-verb-acct.json` | `dictionary` leg terms & `ENearChain` / `EBetween` co-occurrence operands |

### 15.4 Source provenance: `acct-CIK` vs. `generator2`

`acct-CIK` is old and flawed (true in some places, wrong in others),
whereas `generator2` templates and rules are backed by fixtures and
eras. Any pattern mined from `acct-CIK` (including `defs-acct-std.json`,
`defs-verb-acct.json`, and related legacy word lists or templates) is
strictly an unverified **candidate seed** that must be priced and tested
against the fixture-and-era-backed gold set before adoption — never
treated as authoritative ground truth.

### 15.5 Cross-project spec patterns (candidate upstream promotions)

The following patterns from §15 are domain-independent and flagged for
promotion into `spec-driven-starter` rather than living only in
repo-specific skills:

- Reusable sentence-class boilerplate tagging (`boilerplate.py`) over
  indexed postings and `sentence_ends`.
- Duration-vs-time temporal role separation (`temporal.py`: `duration`,
  `maturity`, `point_in_time`, `fy_relative`).
- Source-provenance grading separating fixture-and-era-backed templates
  from unverified legacy candidate seeds.

## 16. Noise and evidence reason-tag audit and adaptation matrix

Inventory reconciling legacy/archived noise and evidence reason tags
(`generator2` `falsepos/` 30 parquet files / 95 fixture-and-era-backed
records, `generator2` `dedesignation.parquet` 24 records, and legacy
`acct-CIK` cleaner patterns) against what is actually implemented and
tested in `classifier/`. No legacy `acct-CIK` rule is copied verbatim;
per §15.4, any `acct-CIK`-origin pattern is strictly an unverified
candidate seed requiring gold-set pricing before adoption.

### 16.1 Implemented and tested in `classifier/`

| Family / tag | Source | Implementation | Era & class scope | State / orthogonality |
| --- | --- | --- | --- | --- |
| Closed tag kinds (`carriage`, `state`, `instrument`, `negation`, `era`) | `SCHEMA.md` §5 | `classifier/formset.py` + `classifier/forms/` (`carriage=398`, `state=380`, `instrument=127`, `era=34`, `negation=22`) | All 5 eras; `cp`, `cr`, `eq`, `fx`, `ir`, `gen` | `UNSPLIT_MENTION`, `ACTIVE_YE`, `EXITED_YE`, `EXPLICIT_NONE` |
| FP / FN ledger buckets (5+5+residue) | `SCHEMA.md` §11 | `classifier/rounds_ledger.py` (`FP_BOUNDARY_BUCKETS`, `FN_MISS_BUCKETS`, `unclassified_miss`) | All 5 eras; all classes | Diagnostic accounting |
| Boilerplate classes (9 classes) | `generator2` `partition/{boilerplate,furniture,libor-transition}`, `no-state/references`, `modality/immaterial` | `classifier/boilerplate.py` (`hedge_documentation`, `aoci_reclassification_policy`, `designation_definition`, `policy_may_use`, `equity_comp_plan`, `filing_furniture`, `cross_reference_pointer`, `libor_transition`, `immaterial_dismissal`) | `pre133`–`asu2017` (`libor_transition`: `offsetting`/`asu2017`, `ir`) | Sentence exclusion (never certifies `EXPLICIT_NONE`) |
| Duration vs. time taxonomy | `generator2` `arrays/{tenors,rem-term,frequencies}`, `tables/maturity` | `classifier/temporal.py` (`duration`, `maturity`, `point_in_time`, `fy_relative`) | All 5 eras; all classes | Separates tenor from `{fy}` anchor |
| Shared-anchor chains & beacons | §14.1–14.2 | `ENearChain`/`near_chain`, `EBetween`/`between` in `classifier/leaves.py` | All 5 eras; all classes | Bounded span evidence |

### 16.2 Untested / not yet added (adapted mapping onto Fiesta primitives)

| Adapted tag family | Origin (`generator2` count) | Target eras | Target classes | State / flag impact | Target primitive |
| --- | --- | --- | --- | --- | --- |
| `dedesignated_hedge` | `*/dedesignation.parquet` (24: `cp:4`, `cr:4`, `eq:4`, `fx:4`, `gen:3`, `ir:5`; `0` compiled tags today) | `fas133`, `fas161`, `offsetting`, `asu2017` | `cp`, `cr`, `eq`, `fx`, `ir` | Orthogonal `DEDESIGNATED` flag on `ACTIVE_YE` / `EXITED_YE` | `near_chain` + `{fy}` window + `sections: ["prose","table"]` |
| `partial_exit_mixed` / `historical_only` | `partial-exit/{historical,mixed}` (3) | `fas133`, `fas161`, `offsetting` | `ir` (extend to `fx`/`cp`/`eq`) | Distinguishes `EXITED_YE` vs. `ACTIVE_YE` when active + settled legs co-occur | `near_chain` + `temporal.py` (`{fy}` vs. `{fy-1}`) |
| `counterparty_credit_policy` | `modality/counterparty` (3) | All 5 eras | `cr` | Defeats false `cr` `ACTIVE_YE`/`UNSPLIT_MENTION` from master netting / collateral policy | `boilerplate.py` class candidate + `sections: ["prose"]` |
| `modal_sensitivity_hypothetical` | `modality/modal` (3), `unanchored/generic` (3) | All 5 eras | `gen`, all 5 | Prevents hypothetical/sensitivity prose from certifying `ACTIVE_YE` or `EXPLICIT_NONE` | `boilerplate.py` (`policy_may_use` extension) |
| `definition_recital` | `no-state/definitions` (4) | All 5 eras | `gen`, all 5 | Mention-only (`UNSPLIT_MENTION`); never `ACTIVE_YE` | `between` / sentence-scoped negation |
| `cross_class_plan_overlay` | `cross-class` (4) | All 5 eras | `eq`, `gen` | Excludes third-party fund / plan-asset / margin-loan holdings | `sections: ["prose","table"]` + `negation.scope="section"` |
| `wrong_sense_instrument` (13 subfamilies) | `wrong-sense/*` (38: `calls-puts`, `cap`, `cap-phrase`, `catalogue`, `derivative`, `floor`, `forward`, `futures`, `hedge`, `lock`, `misc`, `option`, `swap`) | All 5 eras (`cap-phrase`: `offsetting`/`asu2017`) | `gen`, `ir`, `eq` | Defeats non-derivative homonyms (e.g., loan floor/cap, freight forwarder, derivative works, lease option) | `near_chain` lookbehind/lookahead + dictionary exclusions |
| `near_trap_and_glue_span` | `proximity/{contextual,glue-spans,near-traps,year-forms}` (12) | All 5 eras | `gen`, `ir`, `cp`, `fx` | Prevents false cross-clause/year-pair/bank-list linkage | `ENearChain` (shared-anchor `Y`) + `temporal.py` |
| `no_state_mention_residue` | `no-state/mentions` (7) | All 5 eras | `cp`, `gen` | Keeps notional/name-only/crypto-payment mentions out of `ACTIVE_YE` | `sections` + `near_chain` |

### 16.3 Deprecated / flawed legacy tags to drop or rewrite

- **Flat whole-document cleaner regexes** (`acct-CIK` style): drop; replaced by sentence/section-scoped `boilerplate.py` classes and `negation.scope="section"` (Rules 9, 25).
- **Silence- or immateriality-as-`EXPLICIT_NONE`:** drop; `immaterial_dismissal` and missing mentions never certify `EXPLICIT_NONE` (Rule 8).
- **Query-length cap-split part tags** (legacy EFTS `compiledcache` / `QUERY-TREE-PLAN`): drop; local trie evaluation has no query-length cap.
- **Unscoped bare homonym triggers** (bare `"cap"`, `"floor"`, `"forward"`, `"option"`, `"call"`, `"put"`, `"swap"`, `"derivative"`): rewrite with `near_chain` / `between` context and `wrong_sense_instrument` guards before pricing.
- **Unverified `acct-CIK` tag/list imports:** never adopt directly; re-enter as unverified candidate seeds per §15.4 and price against the fixture-and-era-backed gold set.
