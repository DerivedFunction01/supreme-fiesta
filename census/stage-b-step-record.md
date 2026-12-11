# Compiler Step 4 — Stage B Machinery: Step Record

Branch `compiler/stage-b` from the fan-in tip `25f6f1806`; machinery commit `2822c314b`. Findings first; the contracts after.

## Findings

- The Stage B machinery stands as `families/` services, set algebra end to end: partition ingest (`families/partitions.py`), firing-plan execution and chain running (`families/stageb.py`), and the DistinctCount evaluator arm in `families/chainspec.py`. The evaluator still takes (spec, sets) and nothing else; no stage reads a filing body at evaluation time.
- The specimen demonstration verdicts as the inventory rules, every specimen gate-pinned in `families/tests/test_stageb_specimens.py`: the §4 emission fires on its sentence and its cross-over conjunct refuses the unbound-chains body at the root step; the §2 convicts credit at document level (the flat form's convicted behavior) and refuse in their span-bound forms; the token-path absence chain fires on the non-use sentence and refuses the same sentence without its negation link; not + designate fires the NOT_DESIGNATED chain and never the non-use chain (R-B6); the R-B8 permission specimen empties the ACTIVE chain at the modal fence and fires as potential only; the §6 governed product credits its targeted sentence and not the scrambled doc; the level specimens (cross-section, cross-row, header-only) refuse at their levels.
- The §10 amendment's evaluator arm is built as specified — no divergence found against §10's specification. The amendment's TemplateNode-side forms (the F1 year-comparison probe form, the count node's template shape) are step 3's contract surfaces and are not consumed by this machinery; the ChainSpec-side form landed here is the DistinctCount node below. If step 3's landed expectation of the count form's ChainSpec shape differs from the node landed here, the fan-in reconciles — named here, not built around.
- Gate: GREEN — venue replica job `deriv-compiler-stage-b-20261207` (per-lane, its own run dir and tree), verdict run `deriv-compiler-stage-b-20261207-20261207T120337Z`, CHECK_EXIT=0, 108 passed, every scanner at 0 findings; the staged tree verified from the run record before the verdict was read (tarball sha256 `8f4e783a…`, TREE_VERIFY on `families/stageb.py` exact). The job's first fire (`…T115224Z`) ran red on the gate script alone — its uv init log was written inside the scanned tree (infra-paths ×3, scratch-residue ×1; format and lint clean, pytest never reached) — cured in the script (all logs to the run dir), no tree change, and the re-fire above is the verdict of record.

## The machinery

### Partition ingest — `families/partitions.py`

Computes the missing hierarchy levels once, at ingest, over the bodies the store holds, as span sets on the store's own token axis (the whitespace-split stream of the canonical conversion, the axis `ingest_regex_leaf` records leaf spans against). A structural parse mirrors the canonical extractor's data rules (script/style dropped, character references converted) and the builder verifies its token stream against the canonical conversion token for token; a divergent body is refused with the divergence named, never partitioned misaligned.

- Sections: a block opening an Item (Item 1, Item 7A, ...), the notes-to-financial-statements heading, or a numbered Note heading starts a section, running to the next heading or the body's end. Sets: `partition:sections` and `partition:section:<label>` per section.
- Paragraph/table level: a span per block-level element (nested blocks nest their spans), and a span per table row covering its cells — `partition:paragraphs`, `partition:table_rows`. A joined span crossing a row boundary is contained in no row span, which is the machinery face of the cross-row refusal.
- Sentences: `families.spans.cut_sentences` over each block's text, mapped back to token offsets — `partition:sentences`. A block whose sentence cutting does not account for every token refuses the body rather than emitting a misaligned set.
- Furniture: page-number blocks and the table-of-contents run (caption plus its listing blocks; a contents listing never starts a section) — `partition:furniture`, in no section set.
- Phrase and word levels need no partition machinery: leaf span sets serve them, as the store already holds them.
- `PartitionIndex` accumulates bodies at ingest and serves a named set as the union over the indexed bodies; a name no indexed body carries returns None — a miss the provider names, never a silent empty.

### Firing-plan execution — `families/stageb.py`

The consumption contract is this module's dataclasses: a `FiringPlan` is ordered `FiringStep`s (name, leaf, expression, source, the earlier steps it depends on, its priced `CapSplit` when one is priced); construction refuses a duplicate step name and any dependency that is not an earlier step, so the plan's order is dependency order by construction. Stage A's landed emission form reconciles against this contract at the fan-in.

`execute_plan` fires through an injected transport (the harvest seam's form: (step, split part or None) → hit count + document set; counts return on every fire). Mechanics:

- Each (leaf, source) fires once; a later step naming the same leaf reads the stored set and its trace records the reuse — the shared legs the plan orders first are fired once, per §11's inheritance.
- The 10,000-hit cap (`HIT_CAP`): a leaf at or under the cap materializes whole. A breach fires the step's priced cap-split instead — each part fired separately, the document sets unioned — and every part must itself stand under the cap. A breach with no split priced refuses the plan at that step with the count named; a split part still over the cap refuses naming the part. A capped leaf is never truncated, and no later step runs on a partial plan (the un-run steps are named in the execution's `not_run`).

### The set provider and chain runner — `families/stageb.py`

`StoreSetProvider.materialize` assembles a chain's declared sets in hierarchy order (documents → section → paragraph/table → sentence → phrase → word) from three sources: the plan runner's materialized document sets by step name; leaf postings (document sets) and leaf spans (span sets) from the hit cache under the run's snapshot; partition sets from the partition index. Provenance discipline is the cache's own: a leaf registered under both sources is a miss until a run states its source, and a span set over an EFTS leaf is a miss (EFTS postings carry no positions, never degraded). Any set the provider cannot supply is a `SetMiss` naming the set, its level, and the reason; `run_chain` does not evaluate on a partial mapping.

`run_chain` evaluates through `chainspec.evaluate_chain` and shapes the detection: for a span-kind chain, the surviving spans grouped by document are the evidence; for a document-kind chain, the document set is the result. The evaluator's trace and named-step refusal ride the result unchanged.

### The DistinctCount arm — `families/chainspec.py` (shared-file touch)

§10's F2 form, as §11 assigns it to step 4: a `DistinctCount` node over 2+ span probe children with a threshold, optionally scoped by a span set. A unit (a document, or one scope span) meets the threshold when at least that many DISTINCT operands have a span in it — two spans of one operand count once, so the §10 refusal specimen (a same-anchor double-count) never satisfies a ≥2-distinct-anchor combination. The node projects the satisfying operands' spans inside the qualifying units. Form contracts pinned at construction: fewer than 2 children, a threshold outside 1..len(children), a document-kind operand, or a document-kind scope each refuse with a `ChainError`. The touch is confined to the evaluator side and the node's own contract block: the module docstring's operator list gains one bullet; `_refs`, `_kind_of`, the `_distinct_count` evaluation function, and the `run` dispatch gain the arm; no standing node's semantics change (the diff against the fan-in tip is 96 insertions, 1 deletion — the docstring bullet's line).

## Specimen demonstration — results

All specimens run in the gate suite (`families/tests/`: 108 tests, the 64 standing contract tests plus 44 new). Per specimen:

- Emission form (§4): FIRES on its sentence, joined span (1, 4); the distant body (the two phrase chains 35 tokens apart, no cross-over binding) REFUSES at the root step — the cross-over conjunct is load-bearing, as priced.
- Dedesignation flag convict (§2): the document-level Intersect credits the distant body (the convicted flat behavior, named as such in the test); the span-bound NearJoin chain refuses it (gap 25 over width 8) and fires on the bound sentence.
- List-bridge convict (§2): the document-level Intersect of the three legs credits the three-sentence body; the sentence-scoped OrderedJoin refuses it — the joined span stands in no sentence.
- Token path (plan ruling, §8): the absence OrderedJoin (does → not → use → interest → rate → derivatives, the negation a hop in the path) fires on "The Company does not currently use interest rate derivatives" and refuses the same sentence with the negation link removed. On "The swaps are not designated as hedges" the absence chain refuses and the NOT_DESIGNATED chain fires — the R-B6 separation at machinery level.
- Permission fence (R-B8): on "The Company may enter into interest rate swaps" the ACTIVE chain (position path minus the modal fence) empties; the potential chain (modal in the path) fires under NONUSE_POTENTIAL_ONLY.
- Governed product (§6): through the hit cache's evaluator over ingested leaves, the product expression credits the targeted sentence's document only; the scrambled document (third leg 39 tokens out) is not credited.
- Level specimens: a swap span in Item 1 scoped to Item 7A refuses (cross-section); the swap→notional OrderedJoin fires scoped to its table row and refuses when its legs stand in two rows (cross-row); a derivative occurrence standing only in a contents listing refuses scoped to the sections set (header-only), and no Note 4 section set exists for the listing to open.
- DistinctCount (§10): two distinct anchors satisfy ≥2; two spans of the same anchor never do; the sentence-scoped form refuses anchors standing in different sentences of one document and fires on anchors sharing one.

## Files

- `families/partitions.py` (new) — partition ingest.
- `families/stageb.py` (new) — plan runner, set provider, chain runner.
- `families/chainspec.py` (edited, flagged above) — the DistinctCount arm; the only standing file this step touches. Step 3's files (`families/twostage.py`, `families/eftsleaf.py`, the lowering modules) are untouched.
- `families/tests/test_partitions.py`, `families/tests/test_stageb.py`, `families/tests/test_chainspec_distinct.py`, `families/tests/test_stageb_specimens.py` (new) — 44 tests.
- This record.

Step 5's three-legged oracle proof is not this step's scope and nothing here pre-empts it: the demonstration above is the machinery over the standing specimen stock, not a priced verdict over the register.

Addendum (fan-in): the count-node unification stands at commit 57554df3b on compiler/two-stage — the DistinctCount arm of this record stands as the span arm of the unified chainspec.CountDistinct; see census/two-stage-fanin-record.md.
