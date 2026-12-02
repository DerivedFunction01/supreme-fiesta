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
acct-cik's old template generator (`old/old2/defs/`,
`NotionalSentence.build()` in `notional_definitions.py`, inventories
in `common_data.py`) — the PHRASE-LOCK-PLAN's named inspiration
source and SPEC.md's phrase-form-first passage's basis.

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

7. **The old2 template inventory is the bounded-form stock.** The
   constructions the owner already built ARE the bounded forms: the
   notional sentence forms (`NotionalSentence.build()` — subject,
   verb, notional/fair-value, anchor year, maturity, comparison and
   zero forms, `zero_notional_format` nil / zero / amount), the
   termination inventory (`common_data.py`: 12 present-tense
   termination verbs, 9 past-tense, 9 termination nouns), and the
   per-class sentence generators (`ir_data.py`, `fx_data.py`,
   `cp_data.py`, `eq_data.py`). A candidate construction the
   templates already cover is a rediscovery unless it prices beyond
   them. Check: new phrase-form candidates reconcile against the
   template inventory before they are claimed as new.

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
