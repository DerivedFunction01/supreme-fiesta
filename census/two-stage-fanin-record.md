# Two-Stage Compiler — Steps 3+4 fan-in record

Branch `compiler/two-stage`. The step-3 branch
(`compiler/stage-a`) and the step-4 branch (`compiler/stage-b`)
merged over their shared base, the fan-in tip `25f6f1806`; the
one cross-branch divergence — the F1/F2 amendment's count node,
landed twice — reconciled into one node. Findings first; the
gate closes the record.

## Findings first

- **Both merges are in, each its own commit**: stage-a at
  `a4f058e24`, stage-b at `ae0db0c66`. All three tips were
  verified before the first merge (stage-a `4a1c53467`,
  stage-b `32e33896c`, two-stage `25f6f1806`); no ref had moved.
- **One textual conflict in the whole fan-in**:
  `families/chainspec.py`, five hunks, every one the two count
  arms landing in the same regions. The merge carried both
  arms; the unification (`57554df3b`) is its own commit.
- **The count node is one node**: `chainspec.CountDistinct`,
  kind-dispatching over like-kind operands — the document arm
  (stage-a's) and the span arm (stage-b's) under one contract,
  the stricter reading on every point where the two differed.
  One specimen could not be satisfied under the unified shape;
  it is named in §2 with its evidence and its re-point.
- **The union gate** stands at §3.

## 1. Merges and conflicts

Merge 1 (`compiler/stage-a`, commit `a4f058e24`) was clean: 14
files — the chainspec CountDistinct arm, `families/twostage.py`
(the F1/F2 node forms), `families/stagea.py`,
`families/stagea_nodes.py`, the census population tooling and
outputs, the step-3 record, and tests in
`families/tests/test_chainspec.py`, `test_twostage.py`,
`test_stagea.py`.

Merge 2 (`compiler/stage-b`, commit `ae0db0c66`) added
`families/partitions.py`, `families/stageb.py`, the step-4
record, and four new test files without conflict; the single
conflict was `families/chainspec.py`, in five hunks:

1. The module docstring's operator list — both bullets carried.
2. The node definitions after `Within` — both dataclasses
   carried (`CountDistinct`, then `DistinctCount`).
3. The `ChainExpr` union — both members carried.
4. `_refs` — both walk branches carried (stage-b's with its
   scope walk).
5. The `evaluate_chain` dispatch — both evaluation arms carried.

Stage-b's `_kind_of` block and its `_distinct_count` helper
landed in non-overlapping regions and auto-merged. No other
file conflicted: outside chainspec the two branches are
disjoint.

## 2. The count-node unification — commit `57554df3b`

The two implementations, as landed:

| | stage-a `CountDistinct` | stage-b `DistinctCount` |
|---|---|---|
| Operands | document sets only | span sets only |
| Scope | none (documents are the units) | optional, span sets |
| Threshold | 2..operand count | 1..operand count |
| Duplicate operands | refused at validation | not checked |
| Projection | the qualifying document set | the satisfying operands' spans inside qualifying units |
| Trace op | `count_distinct` | `distinct_count` |
| Consumers | the verdict-gate lowerings (stagea_nodes' count compositions name it as their evaluator arm; the twostage COUNT distinct form is its contracts twin) and `test_chainspec.py` | the chain runner's evaluator path and `test_chainspec_distinct.py` (stageb.py constructs none directly) |

The survivor is **`CountDistinct`**, shape `(operands,
threshold, scope=None)` — the name the verdict tier's lowering
already names as its arm, and the chainspec twin of the
template-side `count_distinct`. Validation and evaluation
dispatch on the operands' kind:

- **Like-kind operands only.** All-document operands take the
  document arm (stage-a's accumulation and projection,
  unchanged); all-span operands take the span arm (stage-b's
  per-unit satisfaction and projection, unchanged, scope
  included). A mixed list refuses.
- **Threshold floor 2 on both arms** — stage-a's reading (the
  form's office is the distinct tier; 1 is a union: over spans
  a threshold-1 count projects exactly the operands' union).
  Stage-b's suite pins no threshold-1 success — its threshold
  pins are 0 and above-count, both still refused — so the
  stricter floor satisfies both suites.
- **Duplicate operands refused on both arms** — stage-a's
  rule, and it closes a latent double-count in the span arm:
  two structurally identical operands are two indexes in its
  satisfaction map, so one probe's spans would have satisfied
  a ≥2 threshold, against the arm's own docstring.
- **Scope**: refused on the document arm (its units are the
  documents themselves); on the span arm it must be a span
  set, as stage-b pinned.
- **Trace op** `count_distinct` (stage-a's suite pins the op
  name; stage-b's pins none).

**The one specimen that cannot be satisfied under the unified
shape, named**: stage-a's `test_span_operands_refused`
(`families/tests/test_chainspec.py`) pinned an all-span operand
list as a construction refusal — the document arm's
kind-exclusivity. Stage-b's span specimens pin the identical
shape (span operands, threshold 2) as the form's success case,
including the §10 sentence-scoped demonstration the step-4
record carries. The two pins contradict on the identical input;
no unified shape satisfies both. The span-success reading
stands (it carries the step-4 record's named demonstrations),
and the refusal pin is re-pointed, not dropped:
`test_mixed_kind_operands_refused` now pins the like-kind rule
(a document set and a span set do not accumulate into one
count) — the discipline the original pin protected, no
cross-kind accumulation — with the re-point commented in the
test and named here.

Consumers re-pointed: `families/tests/test_chainspec_distinct.py`
(import, constructions, class names) runs on the survivor;
stage-a's suite runs on it as before, the one pin above
excepted. `stagea_nodes`' obligation text and
`census/stage-a-compiled.json` already name
`chainspec.CountDistinct` — no change. The template-side
`twostage.count_distinct` is untouched. No `DistinctCount`
reference remains in code; the step-4 record's text stands as
written, its addendum pointing here. Both step records carry
the one-line addendum naming the survivor.

Process note: the hourly trimmer auto-committed the
unification's working-tree edits mid-act (`ffbd64449`); the
lane reset soft to the merge tip and re-committed the identical
content as the single unification commit `57554df3b`. The trim
commit is unreferenced and no history was rewritten past it.

## 3. Union gate

Per-lane venue replica job `deriv-compiler-steps-fanin-20261207`
(own clone dir; the pre-sealed `deriv-compiler-fanin-20261207`
script is the census fan-in's gate — it verifies the census
inventory's hash and runs the census form — so this fan-in
authored its own job in the same form rather than firing a
script written for a different tree). The run script executes
`check.py families/tests/ --workers 2` once, with a single
re-proof on red inside the same fire; all logs and TMPDIR
stand in the run dir, never in the scanned tree. The staged
tree is verified from the run record (the tarball's sha256 and
the staged `families/chainspec.py` hash against the merged
tree's) before any verdict is read.

- First fire `deriv-compiler-steps-fanin-20261207-20261207T125409Z`
  was lost to the MSI host outage (the venue state read its
  tree dead; the record never settled and carries no output —
  a lost fire, not a verdict). The gate of record is the
  re-fire on the restored local route.
- Run: `deriv-compiler-steps-fanin-20261207-20261207T134621Z`,
  complete, exit 0. Staged tree verified from the run record
  before the verdict was read: the run's tarball sha256
  `39ab122c…` is the tarball built from this branch's
  `23a94d77b`, and its TREE_VERIFY reads the staged
  `families/chainspec.py` at `d9f0a2b2…`, the merged tree's
  hash.
- Verdict: **GREEN** — CHECK_EXIT=0 on the first run (no
  re-proof needed): ruff format clean (147 files), lint
  passed, every policy scanner at 0 findings (denylist
  UNPROVISIONED, the standing owed act, not a finding).
- Merged suite count: **153 passed**, reconciling exactly:
  stage-a's 109 + stage-b's 108 double-count the 64 shared
  base tests; 109 + 108 − 64 = 153. Both suites'
  count-distinct tests run against the unified node in that
  count — stage-a's document-arm pins (with the one re-point
  of §2) and stage-b's span-arm pins entire.

## 4. Step-5 inheritance state

What the proof step consumes, as it stands in this tree:

- **The firing plan form**: stage-a's compiled set
  (`census/stage-a-compiled.json`): 298 emitted leaves + 3
  compositions, 183 named sets, 104 refusals, and the plan —
  498 entries in dependency order (80 shared legs first), 38
  carrying a priced cap split. Its entries carry `leg` (the
  fire's expression), `order`, `class`, `recorded_total`,
  `shared`, `dependents`, and `cap_split` as a priced note
  (basis, partitions, priced-into).
- **The machinery**: stage-b's `families/partitions.py`
  (partition ingest) and `families/stageb.py` — `FiringPlan`
  of `FiringStep`s (name, leaf_id, expression, source,
  depends_on, `CapSplit{key, parts}`) with construction
  refusing duplicate names and non-earlier dependencies;
  `execute_plan` firing each (leaf, source) once with the
  10,000-hit cap mechanics (a breach fires the priced split,
  every part under the cap, or refuses naming the step; never
  a truncation, never a partial plan); `StoreSetProvider` and
  `run_chain` evaluating through the algebra.
- **The seam between them, stated exactly**: the plan artifact
  and the execution contract correspond in kind — expression,
  order, and the cap-split dimension align — and differ in
  three named places the proof step's adapter closes: stage-a
  records `dependents` where the contract carries
  `depends_on` (the same edges, read from the other end;
  mechanically invertible); the contract's `name`, `leaf_id`,
  and `source` are construction fields the artifact's leg
  string and provenance supply; the artifact's cap split is a
  priced note (its partitions named, "year x form") where the
  contract's `CapSplit` carries the partition values
  themselves, which the adapter derives from the note's basis.
  No adapter was built at the fan-in; building it is step 5's
  first construction, and nothing in either form blocks it.
- **The unified contracts**: `families/twostage.py` (the
  TemplateNode forms entire, F1's YEAR_COMPARE and F2's
  distinct COUNT among them), `families/eftsleaf.py` (the
  merged validator), and `families/chainspec.py` — the set
  algebra end to end, the evaluator taking (spec, sets) only,
  with the one count node of §2. The verdict-grade gates (IR
  ≥2-anchor at both widths, FX carrier ∧ ≥2 families, MC-1)
  lower through the distinct COUNT form and evaluate through
  the unified node's document arm; the machinery's scoped
  demonstrations evaluate through its span arm.
- **The specimen stocks**: stage-a's equivalence specimens
  over the 118 quoted-operand leaves
  (`census/stage-a-phrase-near-specimens.json`, 118/118 on the
  canonical path with both looseness classes confirmed) and
  stage-b's gate-pinned specimen demonstrations (the §4
  emission and its cross-over refusal, the §2 convicts in both
  forms, the token-path absence chain, the R-B6 and R-B8
  separations, the §6 governed product, the level specimens) —
  the stock the three-legged oracle proof reads against.
