# Risk-Class Partition — Two-Side Structural Analysis

Status: findings, 2026-12-18. Companion plan:
2026-12-18-risk-class-partition.md. Fork material read as text only;
nothing run, imported, or copied from any fork drop.

## Findings

1. Our generator side is partitioned by risk class; our detection
   side is pooled on every surface except the gold exports and the
   register panel. Every per-class detection question therefore pays
   a filter-or-build cost the generator side never pays.
2. The fork has the same asymmetry in stronger form: its modules are
   split by class family in name (ir_vNN, fx_cp_cr_vNN, eq_vNN) but
   the tree is organized by version, not by class — classes are
   bundled (FX/CP/CR in one module), old versions are never removed,
   and one pooled private basis serves all classes. The owner's
   observation holds on the text record: the fork tree should have
   been split by risk class and was not.
3. The pooling cost is already priced twice in our own record: a CR
   census needed a bespoke harness, and the EQ fiscal-year sweep ran
   as an all-class single pass. Both costs recur for every future
   per-class question until the partition lands.

## Our side — generator (partitioned)

- Templates live per class:
  derivative_user/apps/generator2/data/templates/{ir,fx,cp,cr,eq},
  plus a shared directory for genuinely class-neutral stock.
- Gold exports are per-class files in the research home: gold_ir,
  gold_fx, gold_cp, gold_cr, gold_eq (plus gold_full_ir).
- The register panel is keyed by risk class.
- Consequence: a generator-side per-class act (author a form, export
  gold, read the panel) opens exactly one class partition.

## Our side — detection (pooled)

- Cascade catalog: one file, cascade-catalog-20261217.json, 1,748
  candidates with risk_class as a field, not a partition. Census:
  CP 872, FX 508, general 204, IR 68, EQ 56, CR 40. A per-class read
  loads and filters all 1,748 records to reach, at the extreme, the
  40 CR candidates (2.3% of the file).
- Battery: organized by generation wave, not class — fireable/d1
  (44), d2 (14), d3 (25), d4 (20), 103 records. No record in any wave
  carries a risk_class field at all, so the battery cannot even be
  filtered by class without a derivation pass.
- Queue staging: stage_next_batch.py stages mixed-class batches of
  25 from the pooled catalog (order: IR first, then CP/FX/EQ/CR/
  general round-robin). A class-specific pricing push cannot be
  staged without editing the staging order or hand-building a batch.
- Harness home: 92 flat Python files in ir99-research, organized by
  technique and date, not by class. The shared helpers are
  copy-pasted: split() (the deterministic DEV/OOS assignment) is
  defined in 50+ top-level harnesses; fold() (the record-key dedupe
  fold) in at least loo_exact.py and loo_prune.py, with the same
  bodies recurring across the pricing line. A semantics change to
  either helper is a 50-file edit, or silently a partial one.
- What pooling costs, priced from the record:
  - CR census: cr_stageb_census.py exists because no CR partition
    does — a bespoke single-purpose harness (streaming pass, per-doc
    A–E classification over CR ACTIVE_YE docs) written to answer one
    class's scoping question. With a CR partition and the shared
    postings-scan helper, the census is a parameter choice, not a
    new file.
  - EQ fy sweep: fy_expand.py / fy_pin_sweep.py screen all five
    classes in one bounded streaming pass and report EQ and CR first
    only by convention in the report. The EQ question pays the
    all-class pass every run; there is no EQ-only entry point.
  - General form: every per-class question (a class census, a class
    sweep, a class recall read) starts by filtering a mixed corpus
    and usually by writing a bespoke harness, because the harness
    home has no per-class workspace to land the answer in.

## Fork side (text-read only)

From the delta accounts (gemini-delta-account-*.md, v1 through the
v281–v289 bundle accounts) and the watch inbox layout:

- Module names gesture at class (ir_vNN, fx_cp_cr_vNN_chainspec,
  eq_vNN_chainspec) but the partition axis of the tree is version:
  each drop adds version-numbered modules and re-points the runner;
  old modules are never edited or removed (9 script files at v4,
  85 at v34, growing thereafter). FX, CP, and CR share one module —
  the three classes are pooled inside a single file even where the
  naming splits.
- The basis is pooled across all classes and frozen: every module in
  every drop reads the same private provenance caches (n = 3,182
  local records). A per-class basis question has no surface to ask
  against.
- Iteration pooled unevenly: IR stops moving at v26 while FX/CP/CR
  continue — visible only from the delta accounts' runner-wiring
  census, not from the tree, because the tree carries no per-class
  face.
- Cost form: the same as ours, compounded by version accretion — a
  per-class question on the fork requires identifying which version
  of which bundled module is live, then filtering a pooled basis.
  Nothing in this analysis adopts any fork material; the fork is
  evidence for the partition rule, not a source.

## What stays pooled, and why

- Postings / hit store: class-neutral text. The corpus does not
  partition by class; documents carry multiple classes. Pooling is
  correct here.
- Register: already keyed by risk class; no act needed.
- Gold exports: already per class; no act needed.

## Decision

Partition the detection side to match the generator side: catalog
per class, battery per class (by priced derivation, not by field —
the field does not exist), queue staging per class, harness home
restructured around one shared helpers module and per-class
workspaces. The pooled originals remain the consumers' source of
truth until each consumer is re-pointed in the same act that proves
its per-class replacement equal. Form and order are in the companion
plan.

## Target architecture — registry/module form (owner direction, 2026-12-18 17:41 EST)

Neither a bunch of loose per-class files nor a monolith: one entry
file registers each risk class, and each class is itself a module
with its own sub-registry.

- Entry registry (detection/registry.py): registers ir, fx, cp, cr,
  eq, and general by name. Consumers import the entry, never an
  individual class file. It assembles the pooled catalog as a
  GENERATED VIEW from the class modules — modules are the source
  of truth, the pooled shape is derived — and answers coverage()
  and verify() against the pooled source the loop still reads.
- Class modules (detection/classes/<class>/): one package per
  class, independently loadable, each carrying a sub-registry with
  typed slots (anchors, anchor_families, forms, accepted_forms,
  eras, battery, harnesses). Growth inside a class is a new
  registered entry, never an append to a class monolith — the
  sub-registry is the anti-monolith mechanism inside the class,
  the same way the entry registry is between classes.
- Tranche 1's per-class catalog files are the verified staging
  step into this form (each class module's skeleton data source),
  not the end state; tranche 1b landed the skeleton with
  set-equality PASS (1,748) and per-class import independence.

## The asymmetry argument

Pooled files hide imbalance. A single catalog total of 1,748 reads
as coverage; the class split reads differently: CP 872 (49.9%)
against CR 40 (2.3%), EQ 56, IR 68 — a 21.8x ratio between the
largest class and the smallest named class. The skew is also
inside the classes: EQ and CR candidates are entirely extension
anchor_family (no core, no specific), CP is 784 specific of 872,
and the battery has no class field at all, so per-class testing
depth there is not even measurable. Per-class files alone do not
cure this: consumers would glob six files, and no single place
answers a coverage question — the next CR census would still be a
bespoke harness over files. The entry registry is that place:
coverage by class x anchor_family x era x lifecycle is one
registry call, an imbalance report is a registry query, staging
and pricing scope to one class module so under-tested classes get
targeted rounds without an over-tested class consuming shared
queue slots, and each class module registers its own accepted
forms, so acceptance asymmetry is read per class by construction.
