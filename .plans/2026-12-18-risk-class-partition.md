# Risk-Class Partition of the Detection Side

Status: draft, tranches 1 and 1b landed (see Steps); partition form
revised to the registry/module architecture by owner direction
2026-12-18 17:41 EST
Created: 2026-12-18
Executor: this partition thread, chat 2ae72a7c-ac52-4ff0-bd33-e974599bed0c
Analysis: 2026-12-18-risk-class-partition-analysis.md

## Objective

Bring the detection side to the generator side's partition form:
every detection artifact and workspace keyed by risk class
(ir, fx, cp, cr, eq, general), so a per-class question opens one
partition instead of filtering a pooled corpus or commissioning a
bespoke harness. Standing rule on landing: future detection work
lands within its class partition; a new pooled detection artifact is
a defect on its face, cured by partitioning it in the act that
creates it.

Revised form (owner direction, 2026-12-18 17:41 EST): the partition
is a registry/module architecture, not a bunch of loose per-class
files and not a monolith. Tranche 1's per-class files stand as the
verified staging step, not the end state.

## Partition definition — registry/module architecture

- ONE entry file: ir99-research/detection/registry.py is the entry
  registry. It registers each risk class by name; consumers import
  the entry registry, never individual class files directly. It
  exposes classes(), load_class(name), catalog(), coverage(), and
  verify().
- Each risk class is a MODULE: detection/classes/{ir,fx,cp,cr,eq,
  general}/ is a package (module.py + registry.py), loadable
  independently of every other class. General/misc is a class module
  on the same footing as the five named classes.
- Each class module carries its OWN sub-registry
  (detection/classes/<class>/registry.py): typed slots for anchors,
  anchor_families, forms, accepted_forms, eras, battery, harnesses,
  and its candidates source. Adding a feature is adding an entry or
  a file inside the class module and registering it in a slot,
  never appending to a class monolith. No class module may grow a
  single stacked file; growth goes through its sub-registry.
- The pooled catalog is a GENERATED VIEW: detection.registry
  .catalog() assembles it from the class modules. The modules are
  the source of truth; the pooled shape is derived (the reverse of
  tranche 1's split). Transition is staged: the pooled source file
  remains on disk and registry.verify() proves the assembled view
  set-equal to it at every step, so stage_next_batch.py and
  queue_price3.py keep working until they are re-pointed at the
  entry registry in the landing act.
- Battery per class: battery slices register in each class module's
  sub-registry battery slot. Tranche 1's index stands (no battery
  record carries a risk_class field); per-class slices land by a
  priced derivation of each form's class from its anchor/instrument
  semantics, gated by set-equality over form_ids, and register into
  the owning class module. No class label is ever fabricated from
  the branch field.
- Queue staging per class: staging scopes to one class module
  through the entry registry (stage_next_batch --class <name> loads
  that class via load_class, without loading or touching other
  classes); the pooled form remains the default until the executor
  loop adopts the scoped form.
- Harness home: class-specific harnesses register in their class
  module's harnesses slot; one shared module
  (ir99-research/shared_helpers.py) owns split(), fold(), and the
  streaming postings-scan helper. Technique-shared harnesses stay at
  the top level and import the shared module.
- Stays pooled: the postings/hit store (class-neutral text; documents
  carry multiple classes), the register (already keyed by class),
  the gold exports (already per class).

## Asymmetric testing and queries (first-class consequence)

The catalog is measurably unbalanced: CP 872 candidates against
CR 40, EQ 56, IR 68 (registry coverage, 2026-12-18), and the skew
runs deeper than totals — EQ and CR are 100% extension
anchor_family, with no core or specific candidates, while CP is
784 specific of 872. The battery carries no class field at all, so
its per-class testing depth is currently unmeasurable. The
registry/module form makes this a query, not a research project:

- Per-class coverage accounting is exposed BY the entry registry:
  registry.coverage() returns, per class, candidates by
  anchor_family, era, and lifecycle (the fields already on every
  candidate: risk_class, era, lifecycle, anchor, anchor_family,
  form, dedupe), extensible to tested / priced / accepted /
  rejected as those registers land in the class sub-registries.
- An imbalance report is a registry query
  (detection/coverage_report.py over registry.coverage()), not a
  bespoke harness — the contrast case is cr_stageb_census.py,
  written because no CR surface existed to query.
- Staging, pricing, and generation scope to ONE class module:
  load_class("cr") touches no other class's data, so an
  under-tested class gets targeted rounds and an over-tested class
  stops consuming shared queue slots.
- Acceptance asymmetry is visible per class because each class
  module registers its own accepted forms in its own sub-registry
  slot, separately from every other class.

## Consumer hard constraint

The ir99-executor loop reads the pooled catalog
(cascade-catalog-20261217.json), queue-next.json, stage_next_batch.py,
and queue_price3.py. No step may break those paths: a consumer is
re-pointed only in the same act that proves its per-class replacement
set-equal, and the pooled original is removed only after every
consumer has been re-pointed and smoke-verified. A partition that
breaks the loop is a defect, not a landing.

## Steps

### Serial prefix (one lane, in order)

- [x] S1. Analysis and this plan landed; workbench line armed
  (todos/exe-risk-class-partition.md in the closure-lines bundle).
- [x] S2. Additive per-class catalog partition built from the pooled
  catalog; pooled file untouched.
- [x] S3. Set-equality gate written and green:
  catalog/by-class/verify_partition.py — candidate_id sets equal,
  per-class counts identical (CP 872 / FX 508 / general 204 / IR 68 /
  EQ 56 / CR 40, total 1,748), no record mutated.
- [x] S4. Battery index landed (fireable/by-class/manifest.json,
  README stating the no-field finding); shared helpers module landed
  (shared_helpers.py, split/fold canonical, no consumer rewritten).
- [x] S5. Consumer smoke: stage_next_batch dry-run stages 0 on the
  exhausted catalog; AST parse green for stage_next_batch.py and
  queue_price3.py. Recorded in catalog/by-class/VERIFICATION.md.
- [x] S6. Tranche 1b, registry/module skeleton (owner direction
  2026-12-18 17:41 EST): detection/ package landed — entry registry
  (registry.py: classes / load_class / catalog / coverage / verify),
  six class modules each with its own sub-registry (typed slots:
  anchors, anchor_families, forms, accepted_forms, eras, battery,
  harnesses, candidates_source; each class's slice loads from its
  tranche-1 per-class file as its data source). Verify PASS:
  assembled view set-equal to the pooled source, 1,748, per class
  CP 872 / FX 508 / general 204 / IR 68 / EQ 56 / CR 40, full
  records equal. Import independence proven: each class module
  loads alone in a fresh interpreter with zero other-class modules
  loaded. Coverage report prints the asymmetry table from data
  (CP 872 vs CR 40, ratio 21.8x; EQ and CR 100% extension family).
  Consumers unmodified; AST smoke green. Recorded in
  detection/VERIFICATION.md.

### Fan-out (parallel after the serial prefix; one lane per class)

- [ ] F1 (per class x6). Battery derivation: derive each battery
  form's class from anchor/instrument semantics, register the slice
  in the owning class module's battery slot, prove form_id
  set-equality against the pooled waves (103 records). Lanes are
  independent per class; the shared derivation rule is fixed in the
  serial prefix of this fan-out by the first lane and reused
  verbatim.
- [ ] F2 (per class x6). Harness migration: register class-specific
  harnesses in their class module's harnesses slot, re-point them
  at shared_helpers (delete the local split/fold copies),
  equivalence check per file (identical DEV/OOS assignment and
  folded keys on the drawn face) before the local copy is removed.
- [ ] F3. Queue staging per class: stage_next_batch.py --class form
  loading exactly one class module through the entry registry,
  dry-run per class staging 0 on the exhausted catalog, pooled
  form preserved as default.
- [ ] F4. Postings-scan helper: extract the streaming postings scan
  recurring across the census/sweep harnesses into shared_helpers,
  migrate two consumers as the proof pair, equivalence on counts.
- [~] F5. Class data re-homing: PARTIALLY LANDED by the Gate 10
  cure (2026-12-18). Each class module now carries its own slice
  at classes/<class>/catalog.json in both homes and its
  sub-registry loads from inside its own package;
  registry.verify() is slice-internal against
  detection/catalog-manifest.json (per-class counts + canonical
  slice hashes, total 1748) and passes in a git-archive tree in
  isolation. Remaining: the loose catalog/by-class files in the
  live home retire once no live consumer reads them (L1).

### Landing

- [ ] L1. Consumer re-pointing: the executor loop's catalog read
  moves to the entry registry (registry.catalog() as the generated
  view, or registry.load_class for scoped reads) only after F1–F3
  are green; the pooled source file is retained as the verify
  baseline for one full loop cycle, then retired by a named act.
- [ ] L2. Standing rule entered in the research home README and the
  closure-lines plan: new detection work lands inside its class
  module and registers in its sub-registry; pooled additions and
  class-monolith appends are refused at review.

## Landing rule

Each step lands independently when its gate is green: set-equality
for data partitions, equivalence checks for harness moves, dry-run
smoke for consumer changes. No step waits on another lane's class.
The pooled originals are never deleted by the step that creates a
partition — deletion is L1/L2 work, after consumers prove equal on
the partitioned form.

## Sync placement (2026-12-18)

The working home is ir99-research (not a git tree). The synced home
of record, visible to the fork on origin/finalized, is this repo
under `research/`: `research/detection/` mirrors
`ir99-research/detection/`, with `research/catalog/by-class/` and
`research/fireable/by-class/` beside it. Gate 10 cure
(2026-12-18): the class modules are self-contained — each carries
its slice inside its own package
(`research/detection/classes/<class>/catalog.json`, synced as
module source data, not regenerable data) and
`research/detection/catalog-manifest.json` records the counts and
canonical slice hashes `registry.verify()` checks, so the
archived tree verifies with no pooled catalog present. The pooled
catalog file itself stays live-home-only;
`research/detection/regenerate_catalog_slices.py` is a
live-home-only refresh tool that rewrites the module slices and
the manifest from it.

## Out of scope

No EFTS fire, no pricing, no register writes. No fork material is
adopted, run, or copied at any step. Gold exports and the register
panel need no act (already partitioned / keyed).
