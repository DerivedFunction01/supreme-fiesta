# Two-Stage Compiler — Step 3 record: Stage A lowering

Compiler step 3 on branch `compiler/stage-a` (base: the fan-in
tip `25f6f1806`). The F1/F2 contracts amendment landed first,
gated on its own; the lowerings and the phrase-NEAR equivalence
specimens followed over the census population as dispositioned.
Counts below are the population run's (`census/run_stage_a.py`
over `census/stage-a-population.json` and
`census/stage_a_templates.py`); the compiled set and firing
plan stand at `census/stage-a-compiled.json`, the specimen set
at `census/stage-a-phrase-near-specimens.json`.

## Findings first

- **The battery reconciles mechanically: 478 of 478 leaves
  accounted** — 298 emitted leaves (189 lowers-clean as
  authored, 107 via standing successor, 2 new re-expressions),
  3 list-bridge compositions, 104 refusals (every one
  `anchor-missing` under the merged validator, each carried
  additionally as operand/fence material), 21 withdrawn-nonuse
  leaves carried as nonuse-marker sets under the source
  record's disposition. No leaf is double-counted.
- **The census's emitted total (399) does not survive the
  merged validator.** Census lane A counted 284 leaves
  lowers-clean on a validator read that predates the anchor
  branch's merge; the merged validator's every-leaf anchor arm
  and loose-anchor rule refuse 98 of the census's emitted forms
  as standalone leaves. Each convicted family is named in §4
  with its evidence; none was loosened to pass. The refused
  forms' priced content is the union of their anchored
  compounds, and their forms ride the compiled set as operand
  and fence material for exactly those compounds.
- **The F1/F2 amendment is consumed, not just landed**: the
  structures' year components ride inside their probe nodes as
  YEAR_COMPARE nodes and the lowering reads the obligation off
  the node (census lane B's F1 loss is cured at the form);
  the verdict-grade gates (IR ≥2-anchor at both widths, FX
  carrier ∧ ≥2 families, MC-1) lower through the distinct
  COUNT form and evaluate through `chainspec.CountDistinct`.
- **The equivalence specimen set is complete over the 118**
  quoted-operand leaves: every derived chain fires on its
  canonical token path (118/118), and both priced looseness
  classes are confirmed mechanically on every specimen — the
  chain survives an interrupted path and a permuted path
  (118/118 each). Relations to the compiled forms: 65
  compiled-superset, 24 token-identical, 20
  compiled-restructures (the CR ndv family), 3 list-bridge
  compositions, 3 refused, 3 withdrawn markers.
- **Cap splits are priced into the firing plan**: of the 33
  battery leaves carrying a counts-master cell at the 10,000
  cap, the engine emits 8 as leaves/compositions, refuses 2,
  and carries 23 as named set material (the shared-core and
  context forms); 38 distinct plan legs carry a priced
  year × form cap split. The plan fires 498 distinct legs
  (80 shared) in dependency order.

## 1. Act 1 — the F1/F2 contracts amendment

Commit `90d274949` on this branch. Two node forms across the
contracts, per inventory §10:

- **F1 (year-comparison probe form)** — `TemplateNode`
  YEAR_COMPARE: a year element child (TERM/PHRASE/SLOT),
  a `YearRelation` (AT_LEAST the priced floor test, AT_MOST,
  EQUAL), and an optional literal year operand; with no literal
  operand the comparison reads against the bound year anchor
  the evaluation supplies, never document metadata.
  `TemplateNode.year_compare(...)`; `substitute()` carries the
  form.
- **F2 (distinct-anchor count form)** — `TemplateNode` COUNT in
  its distinct form (`count_distinct(children, k)`): ≥2
  children, 2 ≤ k ≤ n, structurally duplicate children refused
  (the same-anchor double-count); and its evaluator arm
  `chainspec.CountDistinct` over document sets (each document
  counted once per distinct operand set containing it).
  The plain COUNT form's exactly-one-child arm is unchanged.

17 pinning tests (12 node, 5 evaluator) in
`families/tests/test_twostage.py` / `test_chainspec.py`;
the gate-scope suite reads 81 passed with them. Gate: per-lane
venue replica job `deriv-compiler-stagea-amend-20261207`
(own clone dir; the staged tree verified by module hash from
the run record before any verdict was read). The first fire
(`…T114840Z`) was launch-lost at the 2026-12-07 VM restart and
written off by the coordinator; the amendment was re-fired
fresh as run `deriv-compiler-stagea-amend-20261207-20261207T115626Z`.

## 2. The battery (478 leaves)

| Census A disposition | Census | Engine outcome |
|---|---|---|
| lowers-clean | 284 | 189 emitted as authored; the balance convicted (§4) |
| via standing successor | 109 | 107 emitted; 2 register forms convicted (§4a) |
| new re-expression | 5 | 2 emitted as leaves; 3 lowered as list-bridge compositions (§4c) |
| width-basis | 1 | 1 emitted — basis found (§4h) |
| refuses — unanchored | 44 | refused, facts named (the engine's refusal total is 104; §4) |
| shared legs, not emitted standalone | 35 | carried as named sets (anchor/context/statement-location/generator-pool/contamination) |

Engine totals: 298 leaves + 3 compositions emitted; 104
refusals; 183 named sets (incl. the refused forms' material
carries and the withdrawn markers); 21 withdrawn. Refusals by
family: instrument/stance phrases 17 (treasury locks,
pay/receive fixed, credit-linked forms, protection contract,
risk participations, strike prices, CfD forms), CP commodity
operands 16, EQ generator-question operands 16, AOCI/reclass/
stance phrases 12, FX currency operands 12, generic-operand
NEARs 11 (the currency/credit/equity NEAR-instrument forms,
commodity NEAR pairs, warrant NEAR derivative), nonuse/
negation NEAR forms 10, crypto operands 8, register
convictions 2.

## 3. Templates and structures

- **Structures (36)**: 33 compositions + 3 refusals — 22 probe
  compositions, 6 probe-composites (the three-ends forms, their
  OrderedJoin sentence obligation named), 5 view compositions,
  ZERO among the probes carrying its three obligations and the
  R-B3 v2 target constraint. Refusals: TABLE
  (`syntax:table-structure-invisible`), PNL_REC
  (`no-source-form`), UNCAT (`residue-by-definition`).
  Census dispositions reconcile: 11 clean / 17 with-loss /
  3 refuses / 5 views, carried per entry in the transcription.
- **IR anchor set**: the 6 term-anchor rows lower to 12 leaves
  over the {swap, swaps} carrier draws; the 2 fair-value rows
  lower to 4 pair-form compositions (the bare pair as a
  NearJoin obligation over the phrase-bound spans, the phrase
  leg under AND — §4f); the 4 combination rows lower as
  compositions (2 Union, 2 distinct-COUNT verdict gates); the
  callable/CMS draw families lower by the standing
  re-expression (2 leaves); the EXITED cell stands as a named
  detector gap; the prefixed verb family (16 rows) lowers as
  phrase + instrument leaves with its NearJoin(35) obligation
  and forbidden-link negation property named.
- **CP**: the 85-cell matrix is carried as its two priced
  families (70 single-token cells lowers-clean, 15 multi-token
  cells as flat cascades) with representative draws lowered;
  the pooled anchors, prefix family, options anchor (second
  join as obligation), bare-form anchors, mechanism vocabulary
  (refused standalone, carried as context-leg material), and
  negative anchors (refused) dispositioned as census B states.
- **FX**: the carrier stands as the battery's fx leaf set
  (lowers-clean); the three post-2001 gates lower as
  compositions over the distinct COUNT and the family probes;
  the pre-2001 gates refuse (priced) as a named matrix gap;
  the exchange family refuses (priced) with its 2 survivors
  lowered (one convicted, §4e); generic forms compile as
  combination inputs under R-B12, never verdict queries; the
  currency specifics lower in their conjunction form only;
  the two named specimen forms lower with their losses named.
- **EQ (47 forms)**: the 9 priced NEAR pairs lower as NearJoin
  pair compositions targeting ISSUER_SIDE (§4d); the 14
  contract keeps, 2 keep-with-review, 5 issuer-category, 3
  caption (context only), and 10 contamination forms
  (NOT-gate sets only) are carried by form id as named material
  (their texts stand in the eq-pass1 record); comp_composite
  and the 2 bare forms refuse (priced); stockopt-blackscholes
  refuses (unanchored) as evidence.
- **Tree/matrix**: MC-1 lowers as the adopted composition
  (anchor phrase ∧ distinct-COUNT ≥2 over the anchor probes,
  position pair as its path obligation); the J-X pairs stand
  as fence-pair material (60 intake, 57 do not stand); the
  detection matrix reconciles as a view over the family
  lowerings — 87 FORM cells through the families above, 55
  GAP cells (50 unpriced, 5 by anchor refusal), 8 n/a.

## 4. Census dispositions the lowering evidence convicted

- **(a) The CR register successors for `cr.near_ref_entity` /
  `cr.near_ref_obligation`** refuse under the merged validator:
  `entity NEAR(15) credit` / `obligation NEAR(15) credit` pair
  a content token with `credit`, a generic operand that cannot
  be a NEAR anchor's content side, and the "reference entity" /
  "reference obligation" phrase legs carry no anchor term.
  Census lane B's own account prices the pair's union (1,124)
  and refuses it as an emitted leaf form; the register's leaf
  is convicted, and the pair's content stands as the CR union
  composition's material.
- **(b) Census A's lowers-clean for the operand vocabularies
  and instrument phrases** (its "0 violations over the 252
  non-NEAR leaves"): the merged validator raises
  `anchor-missing` on every one — the commodity tokens, the
  currency names, the crypto tokens, the EQ generator-question
  phrases, and the instrument phrases carrying no
  anchor-vocabulary term (treasury locks, strike prices, CfD
  forms among them). A bare class operand is not a derivative
  leg; their compiled form is operand material for the
  compounds census B prices over them.
- **(c) Census A's five new re-expressions**: two emit as
  leaves (`ir.near_ir_swap`, `fx.near_fx_notional`, reproducing
  the census's proposed forms leg-for-leg). The three
  fair-value forms' proposed leaves refuse — `swap NEAR(20)
  value` / `commodity NEAR(20) value` pair an anchor token
  with a fragment/value token, which does not anchor — and
  the inventory's §3 kind correction governs instead: the
  three lower as list-bridge compositions (set conjunction,
  intra-list chains only).
- **(d) Census B's warrant NEAR pairs as leaves**: the leaf
  form chains two anchor tokens (warrant × derivative and its
  siblings), the loose-anchor class itself; they lower as
  NearJoin pair compositions over the two sets.
- **(e) `fx.survivor.exchange-contracts` "lowers-clean"**: the
  phrase carries no anchor token or anchor phrase; it refuses
  `anchor-missing` and stands as context material.
- **(f) The fair-value anchor rows' re-expression as a leaf**:
  the bare pair (fair ⋈ value) plus the phrase leg refuses as
  a leaf on the same fragment-token ground as (c); the
  compiled form is the pair-form composition.
- **(g) The governed product's T8 cell as a flat leaf**: its
  chain legs anchor pairwise nowhere (fragment and
  dual-anchor links); cells compile as path compositions
  carrying every leg, compound binding entire. The product
  discipline otherwise stands as censused: swap is the only
  strict core admitted; loose heads refuse
  (`product-loose-core`), unmeasured heads refuse
  (`product-unmeasured-core`), and a group-NEAR over an OR
  operand refuses (`product-form`) at the node lowering.
- **(h) The width-basis leaf**: census A left
  `ir.nu_nil_swaps_last`'s basis owed. The basis stands in
  `pricing/nonuse-near-tranche3.md` — the lane-11 slot widths
  derived as instrument → descriptor → value spans, counted at
  corpus scale (nil-swaps last = 14). The leaf emits on that
  basis; widths 5/12/14 are admitted on the tranche basis
  wherever a slot-family leaf otherwise validates.
- **Bookkeeping divergences (no form changes)**: census A's
  44 refuses fold in the 21 leaves the source record withdraws
  as nonuse forms; the engine counts those 21 as withdrawn and
  carries them as nonuse-marker sets — the B-zero three among
  them, whose standing under the completed role contract is
  pinned by test (the shape validates its B-zero arm only
  under the nonuse role and refuses standalone on
  anchor-missing, exactly the composition-material standing).
  Census A's capped split (15 emitted / 12 legs / 6 refused)
  re-derives under the engine as 8 emitted / 2 refused / 23
  carried as the named shared sets they are; the cap price
  itself is unchanged and rides the plan (§5).

## 5. The firing plan and cap splits

498 distinct legs over 376 emitted leaves and 194 named sets;
80 legs are shared (≥2 dependents) and fire first, by
descending dependent count; class legs follow grouped by
class × era, most selective (smallest recorded dependent
counts) first, uncounted legs last in their class; compositions
stand after the legs they consume and never fire. Compilation
is per class × era over the shared core: a leaf carrying a
designated leg prices post-2001 eras only; notional-bearing
and all other leaves price all eras. 38 legs carry a priced
cap split (year × form partitions, priced into the shared
leg's fire once) for a dependent leaf standing at the 10,000
cap in the counts master.

## 6. The equivalence specimens

`census/stage-a-phrase-near-specimens.json`: for each of the
118 quoted-operand leaves — the quoted form, the derived
chain emission (adjacent gap-1 links plus the cross-over
conjunct at the source width; the quoted operand never
reaches the emission), the three mechanical path checks, and
the compiled form with its token relation. The chain form is
an equivalence specimen, not an emission: each emission takes
its own price, and the compiled forms are the registers'
re-expressions (65 supersets carrying the subject-proximity
legs, 24 token-identical), the CR family's restructured verb
bindings (20 — the register drops the verb phrase's function
tokens and binds the verb by subject proximity), the 3
list-bridge compositions, and the 6 leaves with no compiled
leaf form (3 refused, 3 withdrawn markers), each named in its
specimen.

## 7. Files and gates

Engine: `families/stagea.py` (parser, derivations, CSE
canonical key, battery lowering), `families/stagea_nodes.py`
(TemplateIR and structure lowering, the governed product, the
firing plan), tests `families/tests/test_stagea.py` (28 tests;
the families suite reads 109 passed with the amendment's).
Population tooling: `census/build_stage_a_population.py`,
`census/stage_a_templates.py`, `census/run_stage_a.py`;
outputs `census/stage-a-population.json`,
`census/stage-a-compiled.json`,
`census/stage-a-phrase-near-specimens.json`.

Step gate: per-lane venue replica job
`deriv-compiler-stagea-step-20261207` (own clone dir, staged
tree verified from the run record), `check.py families/tests/
--workers 2`. Run id and verdict are reported with the branch
tip in the lane's handoff; the amendment's gate stands at §1.

Addendum (fan-in): the count-node unification stands at commit 57554df3b on compiler/two-stage — the evaluator arm of §1 is the unified chainspec.CountDistinct; see census/two-stage-fanin-record.md.
