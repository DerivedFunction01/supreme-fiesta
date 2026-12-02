# Owner-discoveries checklist — standing register doc (v2)

Owner ruling 2026-12-01: programme time is spent rediscovering what
the owner already discovered manually, and the discoveries must
stand as a checklist that every pass reconciles against, instead of
living in prose. V2 re-derives the checklist from its true sources,
named by the owner: the tagging, the old2 generator, and the
superseded corrections over both. Every item cites its source —
tagging module, old2 template, ruling, or correction; an item with
no tagging source is marked as standing on its ruling alone. The
list is living: a new owner discovery is appended as a checkable
item when it lands.

Sources: the tagging = acct-cik's taxonomy
(`database_filter/defs/`: `prefiltered_lib.py`'s EvidenceReason /
NoiseReason tiers, `verb_core.py`, `verb_regex.py`, `gen_regex.py`,
and the per-class regexes `ir_regex.py` / `fx_regex.py` /
`cp_regex.py` / `cr_regex.py` / `eq_regex.py`); the old2 generator =
acct-cik's old template generator (`old/old2/`) — the
PHRASE-LOCK-PLAN's named inspiration source and SPEC.md's
phrase-form-first passage's basis. Its construction source of
record is `generator2.py` (4,655 lines): full-persona prose
generation — GenerationScenario / ScenarioArchetype
(`defs/scenario_definitions.py`; debt, FX, commodity, equity
exposures built per persona), the per-class narrative policy
generators (`_generate_debt_narrative`, `_generate_fx_narrative`,
`_generate_cp_narrative`, `_generate_eq_narrative`),
financial-statement tables, and in
`generate_narrative_from_scenario` a full Item 7A summary section
with its own drop probability (the persona sometimes omits 7A, as
firms do). The owner singles it out because the templates are close
to what firms actually use. The `defs/notional_definitions.py`
templates (`NotionalSentence.build()`, inventories in
`common_data.py`) remain a source for the zero and comparative
forms, subordinate to generator2 for narrative constructions.

## The checklist

1. **Permissive / potential-use language is not present use.** A
   statement of what a firm may hold or may enter into — the modal
   family ("may hold", "may enter", "from time to time") — does not
   attest a position at the fiscal-year anchor, whatever class it
   names. Sources: tagging — NoiseReason POT (hypothetical /
   potential) is a classification killer in `prefiltered_lib.py`,
   and Tier-2 evidence survives POLICY but dies to POT's kin (TIME,
   NEG); ruling — RULES.md's permissive principle (behind R-B5's
   programme-language INACTIVE reads and R-D4's potential_only
   state) + the NU-4 family + lane 07's near forms. Completion in
   flight: lane 03's modal-window mine. Check: modal language
   treated as usage evidence without engaging this item is a
   rediscovery, not a finding.

2. **Commodity underlyings are specific names, enumerated by a
   generator — never the generic word alone.** Sources: tagging —
   `cp_regex.py`'s instrument inventory is name-level (named
   underlyings and contract forms, not the bare word); old2 —
   `cp_data.py`'s commodity inventory is likewise enumerated;
   ruling — the commodity-name generator landed at lane 14 is this
   item's priced form. Check: a cp candidate whose instrument term
   is the generic word alone fails at authoring.

3. **A bare-phrase peel is not a hit.** Peeling counts only anchored
   to a class or instrument term; an unanchored peel is
   context/population, never evidence. Sources: tagging — the
   EvidenceReason tiers are subject-anchored by construction (Tier 1
   = strict subject + hard anchor; Tier 2 = strict subject + state,
   or weak subject + hard anchor); an anchorless phrase matches no
   tier. Ruling — the second-look register SL-29–38; the anchored
   twins are in flight at lane 02. Check: every peel-derived
   candidate names its anchor.

4. **Era and persona splits price separately.** A form priced on one
   era or persona does not carry to another: the 2020+ band shows
   its own J degradation; bank / REIT / utility personas carry their
   own surface forms. Sources: tagging — NoiseReason BANK stands as
   its own scoring class and the battery's extracts are era-split;
   ruling alone for the 2020+ degradation figure. Check: every price
   states its era and persona population; an unstated carry fails.

5. **Combinations revive singly-rejected features.** A feature
   rejected alone is not rejected in combination; candidate
   generation seeds from the singly-rejected stock as well as the
   accepted. Source: ruling alone — the delta-5 seeding rule. Check:
   a mining pass generating only from accepted forms fails.

6. **Every NEAR and search term is bounded in the leaf itself.** No
   query form stands unbounded: each carries its bound — by risk
   class, by derivative-and-hedging context, or by named risk
   instrument — inside the leaf. An unbounded form is a defect at
   authoring, not a finding at pricing. Sources: tagging — the
   per-class regexes are the bound form encoded (each class's
   instrument inventory inside its own module, matched at STRICT /
   SOFT levels in `fx_regex.py`'s form); old2 — the generator's
   templates are bounded constructions by design (item 7). Check: a
   leaf whose query carries no bound fails before it fires.

7. **generator2's narrative constructions are the bounded-form
   stock.** The constructions the owner already built ARE the
   bounded forms firms actually write: generator2's per-persona
   narrative constructions per class (`_generate_debt_narrative`,
   `_generate_fx_narrative`, `_generate_cp_narrative`,
   `_generate_eq_narrative` in `generator2.py`) and its Item 7A
   summary construction (`generate_narrative_from_scenario`,
   including the 7A-omission variant). Subordinate sources: the
   notional sentence forms (`NotionalSentence.build()` — subject,
   verb, notional/fair-value, anchor year, maturity, comparison and
   zero forms, `zero_notional_format` nil / zero / amount), the
   termination inventory (`common_data.py`: 12 present-tense
   termination verbs, 9 past-tense, 9 termination nouns), and the
   per-class sentence generators (`ir_data.py`, `fx_data.py`,
   `cp_data.py`, `eq_data.py`). A mining or delta candidate whose
   construction generator2 already covers is a rediscovery unless
   it prices beyond the template; a candidate diverging from
   generator2's constructions names the divergence and prices it —
   real firms do write off-template, and the divergence is priced,
   never assumed away. Check: new phrase-form candidates reconcile
   against generator2 first, the notional templates second, before
   they are claimed as new.

8. **The panel carries a generic/fallback class (gen) — NAMED GAP,
   owner correction 2026-12-01.** A firm-year whose derivative use
   is attested in present-use form but stated only generically has
   a home in the panel: Campbell carries the residual category
   (use attested, risk class not specified) and acct-cik carries
   the same fallback as its gen family (`gen_regex.py` + the
   generator's generic constructions; the counts battery's gen
   leaves are that family's leaves). A pass that forces generic
   present-use into a class INACTIVE, or drops it, without engaging
   the gen class is a rediscovery of this gap. Priced form in
   progress: the class's design, boundary rules, bound correction,
   and transfer pricing stand in `register/GENERIC-CLASS.md`
   (commissioned at lane 13, 2026-12-01).

## Corrections layer — superseded forms, carried corrected

Where a later ruling or the tagging supersedes an earlier form, the
checklist carries the corrected form and names the superseded one.
A superseded form re-applied is a defect wherever it appears.

- **"Currency swap" classes fx, not ir.** The delta register's leaf
  `ir_inst_cswap` classes a currency swap under ir — SUPERSEDED.
  The tagging's attribution is the corrected form: `fx_regex.py`
  carries "currency swap" and "cross currency swap" at STRICT; a
  currency swap is an fx instrument. (The register's R-B1 remains
  the read-side rule: ir grounds for a currency swap only where the
  filing's own text describes the interest exchange.) Wherever the
  checklist or a seeding register cites the delta leaf, it is named
  superseded.
- **The currency-swap guard (owner's question, verified first-hand
  from the tagging at the coordinator's seat, 2026-12-02).** The
  owner asked whether a guard exists — foreign-currency swap to
  FX, bare "currency swap" otherwise (Wikipedia's treatment
  classes currency swaps under IR). Verified in the acct-cik defs:
  NO foreign guard exists. `fx_regex` classes bare "currency
  swap" STRICT (line 345) unconditionally; "cross currency swap"
  and "foreign currency exchange swap" also STRICT. The only
  guard in the tagging runs the other way: "single currency
  contract (IR)" is NONE in FX, and `ir_regex` carries
  "single[- ]currency" plus "(cross|multi)-currency interest"
  compositions — the tagging's implicit rule is single-currency
  → IR territory, every other currency-swap form → FX, no
  "foreign" qualifier required. The delta registers meanwhile
  carry bare "currency swap" UNGUARDED IN BOTH CLASSES
  (`ir_inst_cswap` under ir; "currency swap"/"cross-currency
  swap" inside the fx packs): the defect is the double claim
  with no guard anywhere, not only the IR leaf's class.
  Proposed explicit guard, to be priced on gold before
  adoption: bare "currency swap" reads FX unless a
  single-currency context stands in the span (then IR);
  cross-currency and foreign-currency forms read FX always; an
  IR claim on a currency swap stands only through
  single-currency context or an interest-rate-swap composition
  in the same span. Pricing commissioned at lane 02: the bare
  form's span stock over decided gold, split by the filing's
  decided ir/fx heads, era-split — the guard adopts on that
  price, not before.
- **The currency-swap guard is ADOPTED on its price**
  (2026-12-02, run derivative-pricing-cswap-20261202T173941Z;
  cswap-account.json sha256 d06174b7…3ee). Basis: 20,757
  unique anchored spans over decided gold, each joined to its
  filing's register heads; a span counts on ≥1 bare
  "currency swap(s)" occurrence (an occurrence preceded by
  cross-/foreign-/single- within 24 chars excluded as a
  prefixed form). Bare-form spans: 52. By decided heads: both
  ACTIVE_YE 20, neither 19, fx ACTIVE_YE only 11, ir ACTIVE_YE
  only 2. Era split: fas133 19, pre2001 19, asu 8, fas161 3,
  offsetting 3. The guard's IR leg inside the 52:
  single-currency context 0 spans; interest-rate-swap
  composition in the same span 3; either 3. The bare form is
  almost never an ir-only usage — 50 of 52 spans sit in
  both-active, fx-only, or neither filings — so the guard as
  proposed is the carried form: bare "currency swap" reads
  FX; cross-currency and foreign-currency forms read FX
  always; an IR claim stands only through single-currency
  context or an interest-rate-swap composition in the same
  span. The delta registers' unguarded double claim is a
  defect wherever it seeds; the IR leg's measured size (3 of
  52) is the price of keeping it.
- **Unanchored leaves are withdrawn and stay withdrawn.** The
  unanchored "crack spread" and VPPA leaves were withdrawn on the
  anchor rule (checklist item 3); they do not re-enter any register
  or scoring in unanchored form.
- **Gate-6 reverts stand reverted.** The forms reverted at Gate 6
  are superseded in their pre-revert shape; a candidate re-deriving
  a reverted form reconciles against the revert before it prices.

## Reconciliation requirement

Every mining, intake, or pricing pass account carries a
reconciliation line against this checklist BEFORE any novelty
claim: which checklist items the pass's forms touch, what the
checklist already priced for them, and what (if anything) is
genuinely new. A pass that rediscovers a checklist item without
citing it is a reporting defect of the same class as a prose-only
offer. The convergence-look lanes' account form (lanes 09/11/14)
is the precedent; this requirement generalizes it programme-wide.

**Per-delta intake gate.** An external delta or research pass is
not seeded until its forms are reconciled against this checklist
AT INTAKE, per delta: unbounded forms, superseded corrections
re-applied, and checklist items ignored are named in the intake
account, and the delta's unreconciled forms do not enter the
seeding register. Reminders are not the mechanism; the intake gate
is.
