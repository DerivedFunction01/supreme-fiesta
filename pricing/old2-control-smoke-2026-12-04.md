# old2 plausibility control — smoke account (lane 11, Item 3, 2026-12-04)

Instrument: `pricing/old2_control.py`. Output of record:
`pricing/old2-control-docs/smoke.jsonl` (37 records, seed 20261204,
`--docs 8`), document texts under `pricing/old2-control-docs/texts/`,
aggregates re-derived by `pricing/old2-control-docs/analyze_smoke.py`.
Smoke stage only — the full control has not been run.

**Reading (binding form):** the control is read on the prose/instrument
split, not wholesale. old2's prose frames are realistic SEC
usage-shaped prose — a firing on the prose leg is a firing, never
discounted because the specimen is generated. old2's instruments are
implausible — a discriminator that requires a real instrument or a
real position should stay silent on old2 even while its prose leg
reads plausible. Every firing leaf is therefore split three ways:
(a) fired on the prose frame alone, (b) fired with an instrument leg
participating, (c) silent.

## Arms and what each claims

- **Arm A — no-position financial prose (the binding control).**
  Custom `ScenarioArchetype` (deepcopy of Domestic Industrial): all
  five exposure ranges (0,0), propensities (0.0,0.0) ×5,
  `can_have_accounting_update` False, built through `ScenarioBuilder`.
  Two variants: `pure` (policy_coverage "none", general policy only)
  and `policy` (policy_coverage "full", general + per-category
  policies — policy prose, zero instruments, the harder control).
  8 docs (4 + 4). Claims the **instrument half strictly**; the
  exposure half is recorded per record and fails on GEN by generator
  design (defect 2 below) — named, not filtered.
- **Arm B — ordinary archetypes as generated.** `create_random_scenario`
  over the USER archetypes (indices 0,1,2,3,4,8,11,12,13): plausible
  prose + implausible instruments + generator-stated positions,
  labelled by the generator's own state. 8 docs. On this arm
  "instrument leg fired" means the leaf matched instrument-shaped
  surface in a document whose state carries (implausible) instruments.
- **Arm M — exposure-noise middle arm.** The "Noise Only" family
  (indices 14–18): exposures present, propensities zero, instruments
  never created. 5 docs. Claims the **instrument half only**; never
  labelled position-free.
- **Arm C — non-financial noise (weak arm).** Stock "Non-Financial
  Noise" archetype (index 19); narrative short-circuits to unrelated
  text, evidence []. 8 docs. Claims both halves. Its text comes from
  the generator's own cache seam (defect 1 below).
- **Arm P — positive control.** One instrument, one category, per
  class (see defect 3 for the construction). 8 docs (IR ×2, FX ×2,
  CP ×2, EQ, GEN).

## State proof (from generator state, never a prose read)

Asserted/recorded on every record: `scenario.instruments`,
archetype ranges + a fresh `get_exposure_counts()`,
`generate_exposure_map(scenario, evidence)`, and
`generate_json_from_scenario`'s derivatives/mitigation output.

| arm | n | instruments == 0 | fresh counts all 0 | exposure_map all False | json derivatives == 0 | mitigation all "none" |
|---|---|---|---|---|---|---|
| A | 8 | 8/8 | 8/8 | 0/8 — GEN True 8/8 (defect 2) | 8/8 | 0/8 — GEN "unknown" follows the GEN exposure |
| B | 8 | 0/8 (7–18 instruments) | 0/8 | 0/8 | 0/8 | 0/8 |
| M | 5 | 5/5 | 0/5 (exposures by construction) | 0/5 | 5/5 | 0/5 |
| C | 8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |
| P | 8 | 0/8 (exactly 1 each) | 0/8 | 0/8 — True for the instrument's category **only**, 8/8 | 3/8 (see defect 4) | 0/8 |

Arm A word counts 37–201: the pure variant is thin (37–56 words —
with zero exposures most narrative sections gate off; the statement
tables of `defs/noise_definitions.py` did not appear in any arm-A
document in this smoke), the policy variant 48–201 words. That
thinness is a property of the generator's zero-exposure surface,
recorded here; it bounds what arm A can convict at full scale and is
not repaired by filtering.

## Instrument leg — operationalization

Per firing leaf, the evaluator records whether an
instrument-bearing operand/sub-expression participated in the match,
against the lexicon `INSTRUMENT_TERMS` = {swap(s), forward(s),
future(s), option(s), cap(s), collar(s), floor(s), swaption(s),
contract(s), derivative(s), warrant(s)}:

- phrase leaf: the matched phrase contains an instrument term;
- NEAR leaf: either operand phrase contains an instrument term (both
  operands necessarily matched for the leaf to fire);
- AND: any child carries the leg (all children fired);
- OR: any *fired* child carries the leg.

JSONL fields per document: `fired_leaf_ids`,
`fired_prose_only`, `fired_with_instrument_leg`, plus the full
`state` block. The split below is leaves ever firing across the
arm's documents.

## Smoke firing counts

Per-document means: A 7.6 fired (3.9 prose-only / 3.8 with-instrument),
B 33.9 (18.4 / 15.5), M 12.0 (6.8 / 5.2), C 0.0, P 7.9 (5.0 / 2.9).
The differential is in the expected direction and large: arm B fires
~4.5× arm A per document; arm C is silent entire.

Three-way split, arm A (8 docs, 609 standing leaves): **13 prose-only,
17 with-instrument-leg, 579 silent.** Per tier (track × class):

| tier | total | prose-only | with-instr | silent |
|---|---|---|---|---|
| precision cp | 29 | 1 | 0 | 28 |
| precision cr | 83 | 1 | 0 | 82 |
| precision crypto | 16 | 0 | 0 | 16 |
| precision eq | 63 | 0 | 2 | 61 |
| precision fx | 46 | 2 | 0 | 44 |
| precision gen | 51 | 5 | 5 | 41 |
| precision ir | 97 | 0 | 6 | 91 |
| recall cp | 98 | 2 | 0 | 96 |
| recall cr | 11 | 0 | 0 | 11 |
| recall eq | 15 | 0 | 1 | 14 |
| recall fx | 9 | 0 | 0 | 9 |
| recall gen | 53 | 2 | 1 | 50 |
| recall ir | 38 | 0 | 2 | 36 |

Arm B (8 docs): **39 prose-only, 55 with-instrument-leg, 515 silent**
(per-tier table in `analyze_smoke.py` output; the ir tiers carry the
mass — precision ir 21 with-instrument, recall ir 13). Arm M (5 docs):
13 / 13 / 583. Arm C: 0 / 0 / 609. Arm P is not split-read; it is the
differential check.

Arm-A specimens that show the mechanism (all state-proven
zero-instrument): `gen.derivative` ("derivative OR derivatives")
fired on **all 8** arm-A documents — the pure variant's entire prose
is a non-use policy sentence ("Derivatives are uses exclusively for
hedging identified risks, not for trading gains"), so a usage-claiming
existence leaf fires on an explicit non-use frame. In the policy
variant, per-category policy sentences enumerate instrument forms
with no position behind them, firing e.g. `eq."equity swap"`,
`ir.swap`, `ir.swaption`, `cp.near_comm_designated`,
`gen.cash_flow_hedge` — the (b)-class conviction surface: the leaf
cannot tell policy enumeration from a position.

## Evaluator sanity

Hand-verification against an independent checker (separate code in
`analyze_smoke.py`: plain token-substring phrase search and an
independent NEAR gap recomputation), 14 checks spanning phrase, OR,
NEAR forms and negative (silent-leaf) cases across arm-A/B documents:
**agreement 14/14.** Distinct leaves verified: `gen.derivative`,
`gen.hedging`, `gen.nu_not_derivatives`, `gen.risk_management`,
`cr.credit_risk`, `gen.tail_derivative_activities` (all fired, as
recorded) and `cp.aluminum_near_contracts` (silent, as recorded).

## Generator defects found (named, not filtered)

1. **`names.xlsx` is an unresolved Git LFS pointer** in the repo
   (both `main/names.xlsx` and `union/names.xlsx`; oid sha256
   dd7792de…, 596,406 B). With cwd at `main/`, `defs/scenario_definitions.py`
   dies at import (`read_excel` ValueError, uncaught — only
   FileNotFoundError is handled). The instrument therefore runs the
   generator with cwd `pricing/old2-control-docs/run-cwd/`, holding a
   minimal real `names.xlsx` (12 synthetic company names) — the
   generator's own file seam, no generator edit. The same seam
   supplies `non_financial_noise.parquet` (5 locally authored
   non-financial texts) for arm C, in place of the stock behaviour
   (fetch 1,500 Wikipedia articles on first use). Arm C's text is
   therefore locally authored non-financial prose served through the
   cache, and is labelled as such.
2. **The policy layer manufactures a GEN exposure.**
   `_generate_narrative_policy` (generator2.py ~1710) always appends
   `ExposureEvidence(category="GEN", status="exposure_mention")` for
   the generic policy sentence whenever a policy object exists — by
   design, per its own comment. Consequence: no policy-bearing
   scenario can pass exposure-zero on GEN, and its mitigation reads
   "unknown" instead of "none". Arm A records carry this on their
   face; lane 03's re-derivation from the archetype definitions plus
   the records' exposure_map/evidence composition will find GEN True
   with `ExposureEvidence` the sole exposure-bearing evidence type.
   (Arm A's IR/FX/CP/EQ exposure halves are clean: False 8/8 each.)
3. **`generate_simple_notional_sentence_scenario` is broken as
   shipped.** It computes an instrument-class map but then always
   constructs `IRInstrument(...)` while passing
   `category=selected_category`; `IRInstrument.__init__` forces
   `category="IR"`, so every draw raises `TypeError: got multiple
   values for keyword argument 'category'` (reproduced in the pilot).
   The positive arm therefore replicates the function's own
   deepcopy-and-set step per class (archetype deepcopy, range (1,1)
   and propensity (1.0,1.0) for the named category) and builds
   through `ScenarioBuilder` — the construction lane 03 authorized.
   State-verified per record: exactly one instrument, of the named
   category, exposure_map True for that category only (8/8).
4. **Positive-arm JSON derivatives count is unreliable in both
   directions.** Re-derived from the smoke records (lane 03's
   independent validation): `json_derivatives_count` is 0 on 3 of
   8 arm-P records despite the state carrying exactly one
   instrument, exact (1) on 4 of 8, and 2 on 1 of 8 — an
   over-report of a single instrument. The JSON's derivatives
   list is built from NotionalEvidence, which the narrative does
   not always emit for the single instrument. The state proof
   for arm P rests on `scenario.instruments` and
   `exposure_map`, not on the JSON derivatives count.
5. **System python cannot import the generator** (missing `tqdm`,
   `wikipedia`, `num2words`, `openpyxl`). The instrument runs under
   `pricing/old2-control-venv/` (uv venv: pandas, tqdm, wikipedia,
   num2words, openpyxl, pyarrow). No EFTS/SEC fetch occurs anywhere
   in the instrument; all generation is local and synthetic.

## Readiness

The instrument is ready for the full run: all five arms generate,
the state proof is carried per record, the evaluator hand-verifies
14/14, and the three-way split is in the output shape. Two bounds
ride the full run as named properties, not blockers: arm A's prose
surface is thin and policy-shaped (its convictions are policy-frame
convictions), and arm A's exposure half is GEN-dirty by generator
design (its instrument half is strict). The full run should scale
arm A (both variants) and arm B, keep arm M labelled
instrument-half-only, and treat arm C as the weak arm it is.
