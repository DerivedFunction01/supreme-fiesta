# acct-cik tagger/stripper apparatus — EFTS-testing analysis (lane 03, 2026-12-02)

## Reconciliation (owner-discoveries checklist, before any novelty claim)

- **Scope boundary against priced neighbours.** Lane 14's
  reconciliation covered the defs layer's INSTRUMENT forms;
  lane 11 received the verb/prefilter machinery's NU-relevant
  subset (absence, did-not-hold, termination, potential). This
  pass covers the rest: the stripping/survival stages, the
  exclusion and context modules, and the verb machinery beyond
  lane 11's receipt. Nothing here re-prices what those passes
  priced.
- **Item 1 (potential-use is not present use)** — touched by
  the hypo module and the potential verb forms; already priced
  (R-B8, R-D4, NU-4, the modal-window pass). No novelty claimed.
- **Item 3 (a bare-phrase peel is not a hit)** — the stripper
  is this item's ancestor in mechanism: acct-cik never lets a
  stripped fragment count without a context gate (hedging
  context, EQ context, quant anchor). The programme's priced
  form is the anchored leaf; the stripper's gates are analysed
  below as mechanisms, not re-claimed as findings.
- **Item 6 (every form bounded)** — applied throughout: an
  apparatus component counts as EFTS-expressible only if a
  bounded leaf or pack prices the same test; unbounded
  analogues are named as no-expression, not waved through.
- **Item 4** — era/persona pricing is not this pass's object;
  nothing here carries a price across eras.
- **Nothing is priced in this pass.** The inventory is the
  deliverable; pricing commissions follow from it.

## Findings

- The apparatus is a three-stage pipeline (Stage enum in
  defs/prefiltered_lib.py): **PF_DB** prefilter_database.py —
  strip and survive; **PF_TG** prefilter_tagging.py — sentence
  noise tagging; **PF_EV** prefilter_evidence.py — sentence
  evidence tagging with a tier survival matrix. The old
  filters (active_use / notional / termination) are the
  PF_TG/PF_EV ancestors, superseded in place. The defs modules
  are the shared vocabulary the three stages draw on.
- **Of the apparatus's survival tests, none survives whole as
  an EFTS mechanism.** What the programme EFTS-tested is the
  tests' load-bearing FORMS (anchored instrument leaves,
  termination forms, the NU family, the zero probe) and their
  DECISIONS as register rules (R-B5, R-B8, R-B9, R-B12, R-D2,
  R-D4, the warrant split R-B2/R-B7/R-D6). The survival
  ALGEBRA — buffer gates, tier-vs-noise kill matrix,
  density scores, sentence salvage — is post-harvest by
  construction: EFTS returns hit counts over raw filing text
  and cannot express "this paragraph's evidence dies to that
  paragraph's noise", "density ≥ threshold inside a
  paragraph", or "no context anywhere in the document".
- **The untested inventory (deliverable list, §3)** names 19
  components or sub-forms that stand translated-but-untested,
  never translated, or inherently post-harvest, each with its
  register home where one exists and its EFTS-expression
  verdict. The largest
  genuinely-available EFTS surface in it is small: the
  acct-std salvage's positive side, the definition/reference
  negative forms, and the shared-context context forms
  (valuation models, trading venue/clearing) — all
  population/context grade, none usage-grade. Everything
  else untested is untested because it is inherently
  post-harvest, and the inventory says so per item rather
  than leaving the gap ambiguous.

## 1. The survival tests — centre of the pass

Each test as acct-cik runs it, then its EFTS status.

**S1 · Document gate A (standard buffer).** After paragraph
filtering, the filing's clean buffer survives only if some
paragraph in it carries hedging context
(derivative_lib.find_hedging_context: a STRICT instrument
form, or a SOFT form with hedging context, or a double-base /
precise-loose form with context, sentence by sentence). Else
the whole buffer discards as HEDGE_FAIL / NON_USER.
*EFTS status:* the gate's MECHANISM — instrument forms count
only with hedging context beside them — is the cascade's
anchored-leaf form itself, EFTS-tested throughout (and the
attestation legs' "name NEAR(15) derivative/hedging" counts
are this gate's counting form). The GATE — a document-level
all-or-nothing survival — has no EFTS expression: a leaf
cannot assert "no context anywhere in this filing". Its
programme counterpart is adjudication-side (read coverage,
the register's states). **Verdict: mechanism translated and
tested; the survival gate itself inherently post-harvest.**

**S2 · Document gate B (sophisticated buffer).**
Convertible/warrant paragraphs survive only if the clean
text validates them (validate_sophisticated_buffer: an
EQ-gated sophisticated target, or sophisticated context with
EQ soft forms); is_standard_debt applies the same test
negatively at paragraph level. Failure discards as NO_SOPH
and sets the NST_WARR / NST_CONV flags the tagger consumes.
*EFTS status:* the gate's QUESTIONS are priced — bifurcation
as the embedded-derivative gate (R-B7), the warrant
classification split (R-B2 v2–v4), holding vs carrying
(R-D6 v2), the sophisticated-context vocabulary in the eq
leaves. The conditional-survival FORM (one buffer's fate
decided by another buffer's content) is not an EFTS form.
**Verdict: substance priced as rules and leaves; the gate
mechanism post-harvest.**

**S3 · Accounting-standards salvage.**
process_accounting_standards_paragraph: once a paragraph
enters standards boilerplate, sentences survive only if
quant-bearing (QUANT_REGEX), sophisticated-context-bearing,
or immediately before a quant sentence (lookahead).
*EFTS status:* never translated. An EFTS expression exists
in principle for the salvage's positive side — a bounded
pack (standards term NEAR amount/notional forms) would price
"quant stands inside standards prose" — unbuilt, and its
grade would be population/context, not usage. The salvage
operation (sentence surgery + lookahead) is post-harvest.
**Verdict: translated-but-untested in part (positive side,
register home: the prose-era / acct-std family); the
operation itself post-harvest.**

**S4 · Table survival.** Tables are converted to sentences
(TableToTextConverter; defs/table_definitions.py
GenericTable/HTMLTableConverter in the current tree),
footnotes separated, formatting stripped; each generated
sentence then faces the hard exclusions individually, and a
table yielding no sentences discards whole.
*EFTS status:* no EFTS expression — EFTS leaves hit table
text and prose indifferently, and the program prices tables
post-harvest (lane 08's table work; the fixture stores'
table texts). **Verdict: inherently post-harvest as a
mechanism; its output is priced at lane 08, not here.**
(The old2 namesake template_definitions.py is a different
file — generator prose templates, covered by the generator2
reading, not this item.)

**S5 · Hard exclusions (paragraph discard set).**
check_hard_exclusions: filing boilerplate, forward-looking
safe harbor, LIBOR transition, bankruptcy, litigation,
product catalogue, non-financial, competitor, non-derivative
treatment, bank-list noise, and the three density scores
(regul / contract / hypo), plus standard-debt and
non-derivative-commodity (CP soft without CP strict and
without hedging/trading context → NC).
*EFTS status:* exclusions are negative filters; the cascade
expresses exclusion only inside leaves (NOT clauses) and has
priced only a few: NPNS (the cp_regex exclusion's twin) is
R-B9, priced; non-derivative treatment overlaps the NU
family, priced in part. The boilerplate families
(safe-harbor, filing, litigation, bankruptcy, competitor,
catalogue, non-financial) have no EFTS expression and need
none at leaf level — they discard prose the leaves never
claimed; their programme home is post-harvest boilerplate
pricing (the boil families, lanes 07/09). The density
scores are S6-class: inexpressible on EFTS.
**Verdict: two members priced (NPNS, non-derivative
treatment in part); the rest never translated, inherently
post-harvest, correctly homed outside the cascade.**

**S6 · Evidence-tier survival matrix (PF_EV).**
scan_sentence_for_evidence grades each sentence
(EvidenceReason tiers: STRONG = strict subject + year/value
anchor — AS_YEAR, NVY/FVY/VY, MAT_FUT, ACT_YEAR family;
MEDIUM = strict subject + general state, weak subject +
hard anchor, self-validating BS_LOC/VAL_MODEL; WEAK =
ACT_GEN, CONT_USE_AMB, FVAINY; FLUFF = remaining-term and
PnL context), and should_mark_deadweight kills the paragraph
by set algebra: ambiguous-only kills, orphan kill (single
untagged sentence), IMMATERIAL kill, and the tier rules —
STRONG overrides all noise; FLOW dies to FLOW_KILLERS;
MEDIUM dies to TIME/NEG/TRADING and survives POLICY; FLUFF
dies to any noise.
*EFTS status:* the matrix as a mechanism was never
translated and cannot be — it is an adjudication algebra
over per-sentence tags. Its load-bearing cells stand priced
piecemeal as the programme's decision layer: TIME →
R-D2 (historical_only requires closure) + the termination
pricing line; NEG/absence → the NU family + R-B3 v2's zero
verdict; POLICY survival → R-B5/R-B8; the tier vocabulary
itself (notional/fair-value + year anchors) → the cascade's
quantity-anchored leaves. **Verdict: mechanism inherently
post-harvest; cells priced as rules and leaves, cited
above; no residual EFTS surface.**

**S7 · Sentence-noise tagging (PF_TG).**
prefilter_tagging.tag_paragraph tags sentences with:
temporal noise (year-relative TIME), intent noise (negation
ABSENCE/DID_NOT_HOLD, potential is_potential, no-mitigation),
termination (strict/loose), quantitative noise (values/years
extraction + quantitative zero), trading statements, hedge
documentation, immaterial, routine — consuming PF_DB's NST
flags.
*EFTS status, per member:* termination — **priced**
(pricing/term_pass1, term_pass2, term_contiguity,
term-near tranches; lane 10's EXITED machinery).
Quantitative zero — **tested, verdict negative**: lane 11's
pass-2 probe priced it and R-B3 v2 records that ZERO does
not join the non-use forms (pricing/nonuse_zero_probe.py).
Negation/absence — priced as the NU family (lane 11's
receipt). Potential — priced (item 1 forms). Hedge
documentation — priced as boilerplate (the boil families
carry formal-documentation patterns). Temporal year-relative
noise — counterparted in the decision layer (R-D2; the
reference-year-relative year machinery), not as a leaf.
**Immaterial and routine stand untested as forms** —
immateriality appears in adjudication reads but no leaf or
pack prices the IMM apparatus (build_immaterial_regexes);
routine-use ("we routinely use") is CONT_USE evidence in
acct-cik and programme-language under R-B5 in ours, a
partial counterpart only. Both enter §3.

**S8 · The old filters (ancestors, superseded in place).**
active_use_filter: sentence active-use classification whose
distinct apparatus is build_may_month_regex — a may/month
disambiguator. **No EFTS expression exists**: EFTS indexes
"May" the month and "may" the modal as one term, and no
bounded leaf separates them; the modal-window pass named
the contamination (yr0000 concentration 0.20 at offset +2)
without a cure. Inherently post-harvest.
notional_filter: company-level values/years extraction +
quantitative zero — the PF_TG quant machinery's ancestor;
disposition as S7's zero.
termination_filter: company-level termination roll-up —
its counterpart is the register state itself over lane 10's
priced forms.

## 2. The defs modules, component by component

- **exclusion_regex.py** — keyword-family builders
  (forward-looking, filing, legal, competitor, non-financial,
  plan-assets), the non-derivative instrument/treatment
  builders, bankruptcy, AOCI strict terms, and the entity
  mask (ENTITY_EXCLUSION_REGEX → ENTITY_TOKEN) applied to
  every paragraph before testing. Disposition: families as
  S5; AOCI strict terms' counterpart is priced on the
  positive side (the AOCI signature/phrase/table line in
  pricing/); **entity masking is a normalization with no
  EFTS expression in principle** — EFTS reads raw filings,
  and the programme's leaves carry no masked-text stage.
- **shared_context.py** — currency names/ISO/symbol builders
  (FX context + the count_information metadata),
  VALUATION_MODELS_REGEX, trading-venue and clearing
  context, mitigation verbs, the risk-management phrase
  builder. Disposition: currency vocabulary is EFTS-priced
  as FX instrument context; **the ISO/symbol builders as
  pure context forms are untested**; **valuation models
  translated-but-untested** (VAL_MODEL is a self-validating
  evidence tag in PF_EV; no leaf family prices
  model-name NEAR instrument — register home would be a
  gen/fair-value context family); **trading venue/clearing
  names never translated** (an EFTS form exists in
  principle — venue NEAR derivative — but prices a context,
  population grade only); mitigation verbs belong to the
  verb machinery below; risk-management glue is priced in
  part as false-friend/policy surface on the MODELS panel.
- **regul.py / contract.py / hypo.py** — keyword-density
  scorers (thresholds 4 / 4 / 8) behind NoiseReason REG /
  CONTRACT / HYP_SCORE. **Density inside a paragraph is not
  an EFTS-expressible quantity; never translated, inherently
  post-harvest.** Exception: hypo's strict-phrase side
  overlaps item 1's vocabulary, mined in the modal pass —
  the vocabulary is counterparted, the scoring is not.
- **refer.py** — reference and definition apparatus
  (exhibit/note references, "shall mean" definitions;
  NoiseReason REF/DEF). **Never translated as leaves.** An
  EFTS expression exists in principle for the definition
  side (instrument NEAR "shall mean" as a negative/
  population form); the boil families carry a thin
  "shall mean" pattern (2 patterns) as boilerplate pricing,
  post-harvest. Register home if built: the boilerplate /
  GENERIC-CLASS population families.
- **acct_std.py** — standards vocabulary (issuers, standards
  terms, adoption timing/verbs, effective-date and effect
  phrases), DER_STD_REGEX, the accounting-std exclusion
  behind S3. Disposition as S3: **translated-but-untested in
  leaf form**; its prose family is read post-harvest at
  lane 07 (prose eras) and in era-keyed register reads.
- **trading_regex.py / misc_regex.py** — class-shaped
  batteries (strict/soft/context + DO_NOT_MITIGATE builders)
  for two classes the register does not carry (the five
  classes are IR/FX/CP/CR/EQ). Their denial forms overlap
  priced boilerplate ("does not use for trading" is
  hedge-policy boilerplate, priced in the boil families);
  **as class batteries they were never translated and have
  no register home**; misc's restriction technique (volatility/
  variance disambiguated by left-context lookbehinds) is a
  prose device EFTS NEAR only approximates — untested.
- **verb_core.py / verb_regex.py** — VERB_MAP classes
  (POSS / PRU / ACT / ACCT), the negation apparatus
  (build_negation_prefix_pattern; verb_core's GAP_CHAIN —
  denial patterns spanning up to five filler/semantic gap
  units), POTENTIAL/ROUTINE suffix adverbs, PRIOR_INDICATOR,
  VAGUE_TIMING, immaterial builders. Lane 11 received the
  NU subset. Beyond it: **the ACCT verb class** (recorded /
  recognized / reclassified — the verb base under BS_LOC and
  valuation evidence) has **no EFTS leaf family** — a
  bounded form exists in principle (instrument NEAR
  accounting-verb NEAR balance-sheet location) at context
  grade; **PRIOR_INDICATOR and VAGUE_TIMING untested** as
  forms (temporal decision-layer counterparts only);
  **GAP_CHAIN negation is translated in spirit, untested in
  form** — EFTS NEAR prices fixed widths, and the programme's
  negation leaves (NU family) are exactly those fixed forms;
  the variable-gap chain itself is post-harvest.
- **prefiltered_lib.py (the lib itself)** — MinimalTextCleaner
  (normalization; post-harvest only), QUANT_REGEX (S3's
  anchor), the Reason/Stage/tag machinery (the pipeline's
  bookkeeping — the programme's counterpart is its own run
  records and register provenance, not a testable form), and
  is_pnl (PnL context: priced in part as false-friend/policy
  surface; the AOCI/PnL line in pricing/ is its nearest
  priced neighbour, not a translation).
- **derivative_lib.py** — STRICT/SOFT instrument forms and
  GLUE_MAP (per-class context glue). The glue map is the
  class-context apparatus whose operating form the register
  itself records as inherited (R-B12 provenance: "acct-cik's
  operating form, inherited under the convergence rule") —
  **translated and priced** via the anchored leaves.

## 3. Untested inventory (the deliverable list)

Status key: **T-U** translated-but-untested (a programme
form or home exists; no EFTS price stands) · **NT**
never translated · **PH** inherently post-harvest (no EFTS
expression; the correct home is named, no commission
implied).

1. Document gate A as a gate (S1) — PH. Mechanism tested;
   gate adjudication-side.
2. Document gate B as a gate (S2) — PH. Substance priced
   (R-B2/R-B7/R-D6).
3. Acct-std salvage, positive side (S3) — T-U. EFTS pack
   exists in principle (standards NEAR quantity forms),
   population/context grade. Home: prose-era/acct-std family.
4. Table survival conversion (S4) — PH. Priced at lane 08.
5. Boilerplate exclusion families — safe-harbor, filing,
   litigation, bankruptcy, competitor, catalogue,
   non-financial (S5) — NT/PH. Home: boil families
   (post-harvest pricing), not the cascade.
6. Density scorers regul/contract/hypo (S5) — PH.
   Inexpressible on EFTS.
7. Evidence-tier survival matrix as a mechanism (S6) — PH.
   Cells priced as rules/leaves (R-D2, NU, R-B5/R-B8,
   quantity-anchored leaves).
8. Immaterial forms (S7; build_immaterial_regexes) — T-U.
   No leaf or pack prices IMM; adjudication reads only.
9. Routine-use forms (S7) — T-U (partial). CONT_USE's
   positive reading has no programme form; R-B5 covers the
   programme-language side only.
10. May/month disambiguator (S8) — PH. No EFTS expression
    in principle; modal counts carry the contamination
    named.
11. Entity masking (exclusion_regex) — PH. Normalization;
    EFTS reads raw text.
12. Valuation-model context forms (shared_context) — T-U.
    EFTS form exists in principle at context grade. Home:
    a gen/fair-value context family, if commissioned.
13. Trading-venue / clearing context forms
    (shared_context) — NT. EFTS form exists in principle,
    population grade only.
14. Definition/reference negative forms (refer) — NT.
    EFTS form exists in principle (instrument NEAR
    "shall mean"); thin post-harvest counterpart in the
    boil families.
15. ACCT verb class forms (verb_core) — T-U. Context-grade
    bounded form exists in principle; no leaf family.
16. PRIOR_INDICATOR / VAGUE_TIMING forms (verb_regex) —
    T-U. Decision-layer counterparts only (R-D2).
17. GAP_CHAIN variable-gap negation (verb_core) — T-U in
    spirit. Fixed-width forms priced (NU family); the
    chain itself PH.
18. Trading/misc class batteries (trading_regex,
    misc_regex) — NT. No register class home; denial
    members priced as boilerplate.
19. Currency ISO/symbol context builders (shared_context)
    — T-U. FX instrument vocabulary priced; the pure
    context builders untested.

Items 3, 12, 13, 14, 15 are the inventory's only
EFTS-expressible untested surface, all at population/
context grade. The remaining items are closed by this
analysis: untested because post-harvest, with their priced
counterparts or correct homes cited — not open gaps.

## 4. Addendum — the detector lens (owner sharpening, 2026-12-02)

The inventory above grades by EFTS-expressibility. The
owner's widening: also grade by whether the apparatus is a
**standing detector the programme has been reinventing from
the outside** — pricing its effects specimen-by-specimen
while the detector itself sat in the defs source. The
method stated with the ruling: read the defs source for its
standing detectors before mining for their effects. The
definitional family is the named quarry of the current
pricing commission; the other four EFTS-expressible items
(§3 items 3, 12, 13, 15) queue behind it.

**Type specimens (named by the owner):**

- **DEFINITION_INDICATORS (refer.py)** — a definitional-
  sentence detector with typed subjects and safety grades.
  Glossary prose has been priced filing-by-filing as
  false-friend specimens on the panels while this detector
  stood in the source. Now under pricing commission
  (mining/definitional-frame-pricing-spec.md).
- **build_may_month_regex (old active_use_filter)** — a
  may/month disambiguator. The modal-window pass measured
  the contamination it cures (yr0000 concentration at
  offset +2) from the outside; the detector stood in the
  source the whole time. Post-harvest in form (no EFTS
  expression), detector in kind.

**Further standing detectors found by this inventory,
whose effects the programme prices specimen-by-specimen:**

- **scan_sentence_for_evidence + the EvidenceReason tiers
  (prefilter_evidence.py)** — a tiered sentence-evidence
  classifier. The programme's stage decision types
  (present_use / historical_only / potential_only / non_use
  / false_friend, MODELS.md) are an outside reinvention of
  this classifier's output space, rebuilt from panels.
- **The density scorers — is_hypothetical_noise (hypo.py),
  is_regulatory_noise (regul.py), is_contractual_noise
  (contract.py)** — standing boilerplate/hypothetical
  detectors. Their effects are priced specimen-by-specimen
  in the boil families and the potential-only reads.
- **is_standard_debt + validate_sophisticated_buffer
  (prefilter_database.py)** — a standing context-gate
  detector for convertibles/warrants. Its questions were
  priced as rules from specimens (R-B2, R-B7, R-D6); the
  detector's own gated form was never read as a detector.
- **is_bank_list_noise (ir_regex.py)** — a standing
  bank-list prose detector; bank-persona surface is priced
  specimen-wise under checklist item 4.
- **is_pnl (prefiltered_lib.py)** — a PnL-context detector;
  its surface is priced in part as false-friend specimens.
- **PRIOR_INDICATOR / VAGUE_TIMING (verb_regex.py)** — 
  temporal detectors; the decision they feed is priced
  (R-D2) from reads, the detectors untested as forms.
- **is_routine (verb machinery)** — a programme-language
  detector; R-B5 prices the decision from reads.
- **is_immaterial (verb_regex build_immaterial_regexes)** —
  an immateriality detector standing untested as a form
  (§3 item 8); the clearest next instance of the pattern
  after the definitional frame.
- **EXCLUDE_REGEX_ACCOUNTING_STD + the standards salvage
  (acct_std.py / prefilter_database.py)** — a standards-
  boilerplate detector whose positive side is §3 item 3.

**Contrast cases — detectors the programme did find and
price directly, named so the pattern is not overstated:**
quantitative zero (found, probed, verdict negative —
R-B3 v2); find_hedging_context (its mechanism is the
anchored leaf itself, adopted under the convergence rule);
NPNS (R-B9); the GLUE_MAP class-context apparatus (R-B12's
recorded inheritance). The reinvention pattern is real but
not universal; where a detector was read as a detector, it
priced quickly.
