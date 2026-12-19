# Branch model — transition states, era requirements, and conditional burden

Status: DRAFT, unadopted. A design proposal for the cascade's next form, written for owner review and extension. Nothing in this spec displaces gold production, the register's read-based states, or the standing cascade until a section prices to the register's bar under §7.
Companions: STRATEGY-SPEC.md (states, eras, sequence), QUERY-TREE-PLAN.md (the boolean tree this model restructures), the precision-pricing rule (bare instrument names price as recall only), the sliding-window pass account and the template emission (phrases as [INSTRUMENT] templates), the termination and nonuse lane records (the exit and nonuse sets), the seed library's evidence taxonomy (`defs/prefiltered_lib.py`, `defs/verb_core.py`, `defs/acct_std.py`) as the branch grammar's seed — every shape derived from it enters loose, under STRATEGY-SPEC §1's provenance rule.

## 0. The claim

The peel cascade's leaves compete for the same filings in a fixed order, and its known failure mode is a leaf earning its place from rarity: a bare instrument name whose precision is a property of the negative pool, not of corroborated structure (the precision-pricing rule). The branch model replaces the peel's ordering question — which leaf fires first — with a structural one: **what kind of mention is this, what does that kind owe, and does the filing produce it.** Three components:

1. A **transition model** over the register states: EFTS binds state-transition and boundary evidence — a zero or negation to an instrument, an instrument with verbs to a year — so the cascade reads state changes, not just presence.
2. A **burden-of-proof branch structure**: a filing enters by any instrument mention; the mention's kind sets a branch, and each branch carries the evidence slots the filing must produce to earn a state. Boilerplate routes and raises the burden; it never scores.
3. **Era inventories** that define the branches in advance: per era, a requirement inventory (what a holder must disclose — the slot set) and a noise inventory (what a non-holder's filing predictably says anyway — the explaining-away set). The burden a mention carries is conditional on which noise contexts the filing actually contains.

This side of the model is neither recall-shaped nor precision-shaped: a branch is a compliance structure, priced by slot coverage and conditional usage rates (§7), not by leaf precision/recall. Precision is minted only at evidence slots, which are structural (amounts, anchors, constructions, footing tables) — the property that lets a slot survive a change of pool, era, or instrument where a rare phrase does not.

## 1. The transition model

States per CIK × class × fiscal year are STRATEGY-SPEC §1's (INACTIVE / ACTIVE_YE / EXITED_YE, with the DEDESIGNATED flag orthogonal); this model binds transition evidence to them. Four marker families, each an EFTS-bindable form:

- **Entry** — instrument + entry verbs (entered into, executed, purchased) bound to a year: a transition into holding.
- **Held at the anchor** — instrument + a quantified position (notional / fair value) bound to the fiscal year-end date: the amount+anchor construction the tagger credits as position evidence.
- **Exit** — instrument + closure verbs (terminated, settled, matured, expired, unwound, de-designated) bound to a year: a transition out of holding, in-year.
- **Zero at the anchor** — instrument bound to an express zero or negation at the anchor ("no interest rate swaps outstanding", a notional of none): a stated value, not silence.

Compositions: held = position-at-anchor ∧ ¬zero-at-anchor; exited = exit-in-year ∧ zero-at-anchor. The zero family is the model's new leg: EXITED's second condition — none held at the anchor — has stood as attested-only-by-read, because silence is not absence; an *express* zero is a statement of absence and is therefore a candidate EFTS form for that leg, as a spotter for the conjunction, with the read still disposing.

Two priced cautions bind the construction. (a) A filing narrates several years at once (comparative columns, prior-year activity), so verb-to-year binding inside one document is approximate: transitions are read over a firm's *filing sequence*, not within one filing alone. (b) Hit vectors measure vocabulary presence, not live-book presence — the mechanism on which the earlier t+1 collapse input was eliminated. The model is therefore built from the bound forms above, never from hit sets.

## 2. Mention kinds and branches

The tagger's taxonomy is a survival logic — each mention kind carries what it would take to promote it (an untensed usage form is Policy and dies to Policy; a past-tense form is Fact and dies to Time; a quantified position bound to the reporting year survives both). The branch structure is that logic as a cascade:

- **Position branch** — a quantified position at the anchor is present: the burden is already discharged; the filing prices as ACTIVE on the combination.
- **Boilerplate / policy branch** — the filing's derivative prose is policy, definition, standards, or hypothetical in form: the mention *owes* evidence (§5's slots). Slots unfilled, the filing stays population — unpromoted, not rejected.
- **Exit branch** — a closure event in-year: owes the zero at the anchor (§1).
- **Nonuse branch** — an express nonuse statement: credited directly; the one branch where the words alone are the evidence.
- **Hypothetical mentions** (Item 7A shock constructions, `defs/hypo.py` forms) are a mention class of their own, excluded from every branch's evidence.

Boilerplate is a detectable class with stable per-era signatures, not a residual: the long-phrase pass found each era's phrase-table heads are standards and boilerplate prose (the SFAS 133 family in FAS 133 cells, Black-Scholes prose in FAS 161 cells, ASC citations post-2013). A boilerplate leaf's job is routing — it raises the filing's burden — so it cannot masquerade as precision.

**Tree form and depth.** The branch structure is a tree, and its depth is not fixed in advance: it can be as deep as it needs. Internal nodes are typed tests (mention kind, noise-context detection, slot checks, transition markers); leaves are dispositions (a state, or route-to-read). Depth is per-path, not uniform — a path runs only as deep as the filing in front of it requires. An express nonuse statement disposes at depth one; a boilerplate-carrying filing descends through genre identification into slot demands and slot sub-checks until the evidence disposes or the era's inventory is exhausted. Depth is therefore bounded by inventory, not by design: an era's tree can grow exactly as deep as its requirement and noise inventories (§3, §4) support tests, and no deeper — pre-133 trees are shallow because that era offers few slots to test, FAS 161-and-later trees descend into table structure because that is where the era puts the evidence. Each level must earn its place: a node exists because its parent could not dispose the population that reaches it, and a node whose split does not change dispositions is pruned (§7, node value; §8, R9).

## 3. Era requirement inventories — the slot sets

Era boundaries are STRATEGY-SPEC §3's; this section states each era's slot set, not the framework. Each era's slot set is the disclosure its standards require of a holder; X/Y/Z are not invented categories, they are the era's checklist.

- **Pre-FAS 133 (before FY2001)** — SFAS 105/107/119: fair value disclosure (107); notional/contract amounts encouraged, not required (119). The slot set is thin by construction: the burden tree is genuinely weak in this era, positions surface in prose and in odd locations (debt footnotes, commitments), and the model's output must say so rather than borrow later eras' strength.
- **FAS 133 (FY2001–FY2008)** — ¶44–45: objectives and strategies; the designation category (fair value / cash flow / foreign currency hedge); notional and fair value; gains and losses and where they are reported; AOCI amounts for cash flow hedges. The first full slot set.
- **FAS 161 (FY2009–FY2012)** — the slots change medium: fair values and gains/losses in required tabular form by category; credit-risk contingent features. Slot evidence becomes table shapes and captions — EFTS spots presence, the slot check itself is read-stage over linearized table evidence (STRATEGY-SPEC §2: no table geometry anywhere in this programme).
- **Offsetting (FY2013–FY2018)** — ASU 2011-11 / 2013-01: the gross / offset / net table for positions under master netting. The slot is arithmetic in form (gross = offset + net) — the strongest slot shape, because boilerplate cannot fake a footing table.
- **ASU 2017-12 (FY2019– )** — hedge presentation and disclosure amendments; cumulative-basis-adjustment and de-designation language changes shape, and the exit branch's vocabulary changes with it.

**Combinations in the later eras (hypothesis, untested).** As the requirement inventory grows, single elements lose separating power: a non-holder's policy prose produces individual elements (a designation policy, a fair-value caption) without any position behind them. In the later eras, eligibility for ACTIVE_YE is therefore a *combination* — a priced conjunction of required specifics, no one of which is decisive. The modern inventory is large enough that the combination is the evidence: designation ∧ quantified position ∧ tabular location, or the offsetting table's footing arithmetic, separates holders from mentioners where each element alone does not. The branching problem is the search over the era's combination space, and the tree (§2) is that search — each node an element test, node value (§7) the measure of whether testing it there earns its place. This is the mirror of the pre-133 problem: that era's difficulty is scarcity (few slots exist to demand), the later eras' difficulty is abundance (slots are plentiful and individually cheap), and the model handles both with the same instrument — the burden is set by what the era requires, in combination.

## 4. Era noise inventories — conditional burden

Each noise genre is created by the standards calendar: a new standard floods filings with its own prose for its adoption window, then the language settles into policy boilerplate. The inventory is derivable before any pricing, from the standards calendar, the source study's identification design, and the tagger's noise taxonomy (accounting-standard prose is one of its named kill categories).

- **Pre-FAS 133** — SFAS 107 fair-value boilerplate (derivatives named as a *category* of financial instruments in nearly every filing's fair-value footnote); SFAS 133 adoption prose in "recently issued accounting pronouncements" sections (c. 1998–2001); SFAS 130 comprehensive-income discussion.
- **FAS 133 era** — the standard's own language copied into policy notes ("in accordance with SFAS 133…"); adoption and transition disclosures, including cumulative-effect entries.
- **FAS 161 era** — standardized note titles and tabular captions ("Derivative Instruments and Hedging Activities"); the table furniture itself as prose noise outside the tables.
- **Offsetting era** — ASU 2011-11 adoption prose; master-netting policy boilerplate.
- **ASU 2017-12 era** — adoption and early-adoption prose; ASC 815 codification language as settled boilerplate.

**The burden rule.** A mention inside a detected noise context is explained away: a usage verdict then requires the era's full slot set, produced outside the noise contexts. A filing containing *none* of the era's noise genres, with an instrument named anyway, has no competing explanation for the mention: the burden falls — the era's weaker slot form suffices, with route-to-read as the disposition (the pre-133 case: a swap named in a debt footnote with a notional attached). A mention does not die to Policy in the abstract; it dies to the specific genre that contains it, and survives genres the filing does not have.

## 5. Evidence slots (generic form)

- **X — quantified position:** notional or fair value bound NEAR the instrument (the combination the precision-pricing rule requires: instrument + at least one non-instrument slot, NEAR-bound where the binding is the claim).
- **Y — usage construction:** designation, maturity structure, settlement terms, or agreement structure — what policy prose does not carry.
- **Z — position location:** the evidence located where positions live (the notes' position disclosure, the position tables) rather than in the policy paragraph or the Item 7A text.

Slots are instantiated per era from §3 and per class by [INSTRUMENT] template substitution (the template form of the sliding-window emission): the boilerplate signatures and slot forms are instrument-agnostic, only the anchor token changes. A substituted instance earns precision only priced in a usage construction for its own class, never from the source instance's price (precision-pricing rule, template clause).

## 6. EFTS executability

Every branch condition and slot carries one of three dispositions, stated on its face: (a) an EFTS-executable form — quoted phrase, NEAR form, or cascade conjunction ("instrument phrase" AND frame) where a NEAR cannot bind a multi-token instrument; (b) a read-stage check, where EFTS cannot bind the relation (a number to a year-end column; a table's footing); (c) non-instantiable, marked as such in the output (the template emission's standing form). Year binding is window-approximate throughout; where the anchor test is the claim, the disposition is (b).

## 7. Measures

- **Slot coverage, per era × class:** among gold ACTIVE filings, the fraction producing each required element; among mention-carrying gold INACTIVE filings, the fraction producing none. A branch separates if holders reliably produce the checklist and mentioners reliably do not. Combination prices (elements jointly) are the cascade's precision source. In the later eras the combination is the unit priced (§3): each candidate conjunction's coverage among ACTIVE against its rate among mention-carrying INACTIVE is the eligibility price, and single-element coverage is reported as the combination's basis, never as a verdict.
- **Combination transfer, per era:** a combination priced in one class is substituted across classes ([INSTRUMENT] form, §5) and re-measured in each; the account names, per era, the transferred set (combinations that hold their price across classes) and the class-specific set (combinations whose price is one class's own), with counts. Transfer is measured, never assumed from the phrase-level transfer results.
- **Conditional usage rates, per era:** P(user | mention, noise genre present) against P(user | mention, genre absent) on gold. The size of the split is the burden adjustment. Pre-FAS 133 is the predicted widest split and the first cell to price: if the conditional-burden form does not show there, it does not show anywhere.
- **Node value, per internal node:** the split a node makes is priced by the change in conditional usage rates and slot coverage across its children, measured on the population that reaches the node. A node that does not change dispositions in its subtree is pruned; depth is retained only where it is measured to matter.
- **Transition compositions** price as combinations under the precision-pricing rule (held and exited forms, §1), per era × class, CIK-grouped.
- Detectors spot, reads dispose: branch outputs are routing decisions and candidate verdicts. A register state changes on a branch's word only when that branch has priced to the register's bar; until then the read remains the disposition of record.

## 8. Requirements

- **R1 — Requirement checklists.** Per era, the holder-disclosure checklist written from the standard (the seed library `defs/acct_std.py` as seed, extended per era), each element bound to its as-filed surface forms from that era's prose census.
- **R2 — Noise genre detectors.** Per era, the §4 genres as detector forms, priced as routers (their measure is the §7 conditional split, not precision).
- **R3 — Marker families in template form.** The §1 families plus the boilerplate family, emitted as [INSTRUMENT] templates with counts and an EFTS form or disposition per template (§6).
- **R4 — Gold coverage.** Slot-coverage and conditional-rate pricing need gold ACTIVE and mention-carrying INACTIVE per era × class at the register's standing floors; sub-floor cells (pre-2001/cr named; the standing thin-cell list) are targeted draws, never a stall basis.
- **R5 — Venue compute only.** All counting runs on the venue fleet over stored bodies and the harvest store; nothing runs on the Muse VM.
- **R6 — Table slots.** FAS 161-and-later tabular slots are checked over linearized table evidence in captured fixtures; no geometry is preserved or required.
- **R7 — Sequence.** Noise inventory + conditional-burden pricing first (pre-133 cell), requirement inventories per era second, transition composition third. Nothing in this spec displaces gold production; the branch build staffs alongside it.
- **R8 — Provenance.** Every seed-derived shape enters loose (STRATEGY-SPEC §1) and is promoted only on stored counts and adjudicated specimens, as elsewhere in the programme.
- **R9 — Depth discipline.** Tree depth grows only where a node prices a split (§7, node value); no level is added by symmetry, completeness, or analogy to another era's tree. Each era's tree is built to that era's inventories and measured population, independently.

## 9. Open questions — extension points

- **In-year dating.** 10-Q filings date entries and exits inside the year (STRATEGY-SPEC §4 names 10-Q for in-year initiation/termination dating): does the transition model run at quarter grain, with the 10-K as the year-end anchor read?
- **DEDESIGNATED as its own state machine.** Designation state and position state are coupled but distinct (a contract can outlive its designation; AOCI can outlive the contract). Two coupled transition models, or one model with the flag as a sub-state?
- **Comparative-column disappearance** as an exit signal (STRATEGY-SPEC §1 names it as candidate EXITED evidence): a position present in the prior-year column and absent in the current — a transition read from table structure, priced how?
- **Firm-level boilerplate profile.** Genre presence is a property of the filing, not of the class: compute the noise-context map once per filing and share it across all five classes, rather than detecting per class.
- **Graded burden.** The burden rule as stated is binary per genre (present → full slots; absent → weak form). Should partial slot sets grade the disposition (route-to-read thresholds) instead?
- **Industry strata.** Financial firms' disclosure regimes differ inside every era (SFAS 119's population was largely financial): does the noise inventory split by industry stratum, and does the burden rule follow the split?
- **Zero-leg forms beyond negation words.** Zero-valued and dashed table rows, "none" in amount columns, and comparative columns that zero out — which of these are EFTS-spottable, and which are read-stage only?
- **Scope-exception kinds.** NPNS physical contracts, equity-compensation sentences, and legal senses of "derivative" (STRATEGY-SPEC §1's candidate non-evidence): branch kinds of their own, or noise genres inside §4?
