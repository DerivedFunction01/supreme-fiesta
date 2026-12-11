# Derivative user — boolean query-tree plan

Status: plan, for adoption with SPEC.md. Companions: SPEC.md (strategy and states), DISAMBIGUATION-PLAN.md (loose set, anchors, oracles, NEAR approximation of the ≥20 rule).

## Objective

Find derivative users with EFTS alone, by evaluating a boolean graph/tree over EFTS queries in passes — the same logic acct-cik runs over sentences, re-expressed in the operators EFTS actually has: AND, OR, NOT, NEAR(n). No normalisation, no partitioning, no local text work unless a later measurement forces it (DISAMBIGUATION-PLAN.md, partitioning section).

Outputs are tiered, and the tiers degrade gracefully:

- **Tier 1 — USER_ANY / NOT_ACTIVE_IN_YEAR (the Campbell boolean).** The filing shows derivative activity at some point in the year, or it does not. This tier needs no date anchoring and is expected to price first and highest.
- **Tier 2 — ACTIVE_YE.** Tier 1 plus year-end anchoring: the position was alive at the fiscal year-end date. Attempted with the date-anchored probes; adopted only where it prices at the bar.
- **Tier 3 — EXITED_YE and the DEDESIGNATED flag.** Tier 1 plus termination/de-designation evidence in-period. Priced separately, per era; expected to be the weakest tier and the first candidate for the contingent sentence-level stage.

If Tier 2 cannot be priced at the bar in an era, that era ships Tier 1 only. A boolean active-sometime-in-year versus not-active is still a working panel — it is, to within the threshold approximation, Campbell's USER.

## The tree

The tree is data (YAML), not code: nodes are typed, leaves are EFTS queries, internal nodes are set operations evaluated locally over the stored hit sets. A filing is classified by evaluating the tree over the hit sets it appears in.

**EFTS queries are flat — nesting lives in the tree, locally (verified 2026-11-28 against the API's own parsed-query echo).** The parser accepts, in one query: bare terms and quoted phrases under implied AND; one OR series (should-clauses, minimum-one-match); NOT terms; and a NEAR clause alongside other terms (a NEAR plus an implied-AND term returned live results). It does **not** nest: parentheses are not grouping — the parser converts "(" and ")" into literal phrase terms in the must set, which silently zeroes the query; and NEAR takes exactly two term/phrase operands — a group operand ("(swap OR cap)") corrupts into a literal "(swap" term. Query construction therefore never emits parentheses except NEAR's own distance argument, never groups, and never chains NEAR inside an operator. Every leaf query is a flat statement; all nesting — the entire tree above the leaves — is set algebra evaluated locally over the stored hit sets. This is not a workaround but the architecture's justification: the tree exists precisely because EFTS cannot hold it.

Node types:

- `TERM` — one lemma's surface forms OR'd in a single query (`hedge OR hedges OR hedged OR hedging`). Attribution is at lemma level, which is the level the store records.
- `PHRASE` — one exact quoted n-gram.
- `NEAR(a, b, n)` — an EFTS proximity query; the sentence-tag layer. NEAR cannot be derived from separate TERM hits (document co-occurrence is not proximity), so every NEAR node is its own query and its own stored hit set.
- `AND` / `OR` — set intersection / union of child hit sets, evaluated locally. Free: no EFTS call.
- `NOT` — set difference, used **only at evaluation**, never at harvest: the harvest stays unfiltered (SPEC.md §2); false-friend exclusions subtract at the tree, where the subtraction is visible, priced, and reversible.
- `COUNT ≥ k` — the filing must appear in at least k distinct child hit sets. This is the accumulation node: distinct-probe count, the quantity the ≥20 approximation is built from.
- `REL ≥ p% of max sibling` — acct-cik's dynamic threshold as a node: a class whose accumulated count reaches at least p% of the strongest class's count for the same filing is carried; below it, it is residue.

## Where the sentence structures come from (owner note, 2026-11-28)

Acct-cik already shows the sentence structure that needs to be matched to tag: its evidence tags are not keyword lists but **sentence templates** — a subject in a stated relation to an anchor with a year component (instrument outstanding *at* a date, value *as of* a date, use *during* a year). Those templates are the specification of the NEAR/tag layer: each template names the two ends a NEAR probe must join and the relation the width must span. **The fixtures support the rest** — the parameters the templates do not fix (empirical widths per pair, surface variants, section vocabularies, and the residual forms no template covers) are mined from the fixture corpus, not invented.

And although acct-cik's machinery is a *generator* (its regexes are produced combinatorially, BASE × SUFFIX × tier), its transferable content for this programme is not the generated text — it is **how the pieces combine**: tags accumulate into tiers, tiers carry differential immunity to killers, thresholds are relative to the strongest sibling. Read as combination logic, acct-cik *is* a set-operation program over sentence sets; the cascade is that same program re-expressed over EFTS hit sets, with the combinations made explicit as tree nodes (COUNT, REL, NOT, tier gates) instead of remaining implicit in a scoring function. The extraction owed is therefore structural: per tag — its template (subject class, anchor class, year component), its tier, and the killers it dies to — as data the tree is built from.

The generator is also a query-shape source in its own right (owner, 2026-11-28: "same with how acct cik tags them, or one of its modules that generates derivatives prose"). Lane 03's derivation therefore carries three sourced families, labelled per shape: **mined** (the fixture corpus's own n-grams and co-occurrence distributions), **tag-template** (the structures above, each priced by whether its surface forms occur in the corpus and at what widths), and **generator-proposed** (the phrase space the acct-cik generators can produce — BASE×SUFFIX instruments, the risk-phrase generator's verb × glue × class combinations — sampled by construction strata and priced by fixture occurrence). A generator-proposed shape with no corpus occurrence stays a probe, not a leaf; a tag-template shape the corpus contradicts is demoted on that evidence. The framing matters for how the two acct-cik families are read: most of acct-cik was seeded from filing prose in the first place — its lists and generators are prose-derived, with the provenance never recorded — so mining does not test theory against prose; it **restores the provenance** (which filings, how often, at what widths, with what adjudicated behaviour) that the seed lost. The harvest consumes the labelled file, so every query shape's provenance — corpus-earned, tag-spec'd, or generator-proposed — is visible where it is used.

## How acct-cik maps onto the tree

Acct-cik's classifier is already this shape, run over sentences; the tree is a translation, not an invention:

| acct-cik mechanism | Tree form |
|---|---|
| STRICT detection: one unambiguous instrument name decides the category alone | A `PHRASE`/`TERM` leaf for an unambiguous instrument, wired straight to the class output |
| SOFT detections: ambiguous names count only in accumulation | Ambiguous leaves feed only `COUNT ≥ k` nodes, never an output directly |
| Evidence tags (FVY, NVY, AS_YEAR, MAT_FUT, ACT_YEAR, CONT_USE) | `NEAR` probes: instrument NEAR value-anchor, instrument NEAR date-anchor, use-verb NEAR instrument (DISAMBIGUATION-PLAN.md, sentence-tag section) |
| Smoking-gun score (≥2000) short-circuits a sentence | A strong-tag NEAR probe (e.g. AS_YEAR form) wired to Tier 2 output directly |
| Dynamic category threshold: max(min_mentions 5, 25% of the heaviest category) | `REL ≥ 25%` node with a `COUNT ≥ 5` floor — acct-cik's own constants as the starting calibration, tuned against the oracles, not re-derived |
| Noise/dead classes (policy text, definitions, NPNS, equity-comp) | `NOT` nodes at evaluation, one per named false-friend class, each priced before it is allowed to subtract |
| Termination machinery (termination beats current-use on ratio) | Tier 3 subtree: termination NEAR probes evaluated against Tier 2 probes for the same filing and class |

## Design-time mining: n-grams from the 10-K fixtures already on hand

Probe vocabulary and NEAR widths are not guessed — they are mined, once, from fixtures already held: the renderer fixture store on this VM carries **1,000 10-K HTM bodies** (verified 2026-11-28), which is ample for design-time statistics. This is fixture work in the spec's sense (SPEC.md §2: EFTS first, fixtures second) — it designs the queries; it is never a runtime stage over the universe.

What the mining extracts, per era slice of the fixture set:

- **Co-occurrence profiles**: for each instrument lemma, the distribution of distances (in words) to each candidate anchor lemma in real text. NEAR widths are set from these distributions (e.g. the width that captures the bulk of true co-occurrences), per anchor class, instead of a uniform 10 or 20 asserted for everything.
- **Query shapes are mined, not asserted** (owner, 2026-11-28): the fixture text and n-gram mining over it give us what the EFTS query should look like — leaf forms, NEAR pairings and widths, and phrase candidates all derive from the held fixture corpus's own distributions (lane 03's full-store mining), priced against the register; lane 02's harvest leaf list is built from that derivation, so no query shape enters the harvest on assertion alone.
- **Section vocabularies**: the n-grams that actually surround derivative discussion under the Item 7 (MD&A), Item 7A (quantitative and qualitative disclosures about market risk), and Item 8 notes headings — including the heading-adjacent phrases themselves. Item 7A is the market-risk section: its characteristic compounds ("risk management", "market risk", "derivative and hedging activities", "foreign currency exchange rate risk") are section signatures that prose elsewhere in the filing does not share.
- **Candidate compound phrases**: recurring n-grams near derivative mentions that deserve PHRASE leaves of their own, and the false-friend n-grams that deserve NOT nodes — both lists earned from text, not from theory.

**Acct-cik already had the header half of this, sort of.** Its prefilter treated headers as boundaries, never as evidence: ALL-CAPS header runs were stripped before counting, a mega-split rule broke merged text *at* headers (the pre-2000 plain-text filings run everything together), filing-header keywords were a named noise class (FILING, "10-K Headers"), table headers were processed separately from table rows, and strict matches in headers were used to *learn definitions* rather than to score. Its paragraphs therefore carried implicit section context — a tag fired under a heading, not in a void. Two consequences for this plan. First, the fixture mining does not start its segmentation from zero: acct-cik's header patterns (caps-run detection, the mega-split rule, filing-header keywords, table-header handling) are the seed rules for splitting fixture bodies into headed sections before n-grams are counted. Second, a genuine asymmetry to price: **EFTS counts headers; acct-cik did not.** A hit that lives only in a table of contents, a note title, or a running header is a hit in the EFTS store and was *not* evidence in acct-cik's counts. Header/TOC-only hits are therefore a named false-positive class in the cascade — mitigated by the NEAR probes (heading terms sit far from anchors) and priced in the adjudicated sample like every other class.

**On chaining NEAR**: EFTS's NEAR is a binary operator between two terms/phrases; there is no true ternary chain, and a query carrying two NEAR clauses ANDs them at document level — both proximities must hold *somewhere*, not in the same passage — which is weaker than a chain. The mining therefore resolves most would-be chains into one of two stronger forms: a mined compound PHRASE leaf ("derivative and hedging activities" searched as a phrase *is* the chain, collapsed), or a NEAR between the two end terms at the empirically mined width ("risk management" NEAR(n) derivative-lemma, with n from the co-occurrence profile for that pair). Document-level double-NEAR is used only where the pricing shows the weaker form still separates.

## The candidate unit is the filing's document set, not the primary document

EX-13 forces this. A 10-K that incorporates its financial statements by reference has a **stub primary**: no derivative hits, or minimal hits (a reference sentence), while the exhibit carries the entire derivative disclosure. A cascade whose leaf pass eliminates on the primary document alone would eliminate exactly those filings. Conversely, many filings carry hits in **both** — primary MD&A discussion plus exhibit statements — where the same content may be duplicated or complementary.

So the unit of classification is the accession's document set (primary + EX-13 where designated), and:

- **Evidence unions over the document set.** A probe firing in any document of the set fires for the filing. The leaf pass's no-hit elimination applies only when *no document in the set* hits.
- **A targeted EX-13 statement series exists in its own right.** Because EFTS indexes exhibits as documents and returns their document type, a dedicated series of statements runs the battery against EX-13 documents specifically (harvest partitioned by document type), so exhibit-carried derivatives are found *in that page*, not inferred from the primary's reference to it. Primaries the catalog designates as delegating (SPEC.md §5) get their exhibits' hits promoted to filing-level evidence by construction.
- **Duplication is deduplicated at filing level, by probe.** Where primary and exhibit carry the same content, a probe fired in both counts **once** for the filing — COUNT and REL nodes operate on distinct probes per filing, never on document-hits, so duplicated disclosure cannot inflate an accumulation score. Where the two carry *different* content (discussion in the primary, position tables in the exhibit), both contribute their distinct probes.
- The three configurations — stub primary + carrying exhibit, both carrying, primary only — are reported per era in the pass reports; the stub configuration's share is the measure of how much of the panel depends on the exhibit surface (expected: concentrated pre-2011, ~zero in the XBRL era).

## Passes

**Pass 0 — leaves and counts.** Every TERM and PHRASE leaf runs once per period partition (quarter → month → week, only as the 10,000 cap forces; DISAMBIGUATION-PLAN.md). Output: the unfiltered hit store, counts per leaf × era. No-hit firm-years are non-users by construction at every tier.

**Pass 1 — NEAR probes.** The sentence-tag probes run for each instrument class × anchor class pair. This is the expensive pass, so it is ordered by expected yield: strong tags first (AS_YEAR, FVY, NVY), then MAT_FUT / ACT_YEAR, then CONT_USE. Probes are still queries over the full period partition — a probe is never restricted to filings already known to hit a leaf, because the store must stay an unbiased frame for pricing (a probe run only where a leaf hit could not measure its own recall).

**How many cascades? Unknown — and the plan does not pretend otherwise.** A cascade exists per (era × class × tier) wherever the pricing supports one, plus the specialist sets (SPEC.md §7) that run as cascades of their own over a single phenomenon. Whether the total is a small number or a large one is an empirical outcome of the separation reports: cascades multiply where eras and classes genuinely separate differently, and collapse where one cascade prices several slices at once. No budget, staffing plan, or schedule in this programme assumes a count in advance; the count is reported as it emerges, with each cascade's separation report as its justification for existing.

**Pass 2 and onward — candidate refinement, not one-shot evaluation.** Classification is a cascade. Every (filing × class × tier) unit starts as a CANDIDATE, and each pass applies one probe family to the surviving candidates only, moving each unit to KEPT (evidence for), ELIMINATED (evidence against), or CARRY (undecided — the next pass sees it). Passes run cheap-and-broad to specific-and-expensive:

1. *Leaf pass* — TERM/PHRASE hits: no-hit units are eliminated at every tier at once (no hits, no user); STRICT leaves keep their units outright.
2. *Accumulation pass* — COUNT/REL nodes over leaf hits: units meeting the dynamic threshold are kept at Tier 1; units far below it with no tagged evidence pending are eliminated at Tier 1.
3. *Tag passes, one family at a time* — AS_YEAR / FVY / NVY first, then MAT_FUT / ACT_YEAR, then CONT_USE: a strong tag keeps its unit at the tier the tag speaks to; units that survive accumulation but draw no tag at all carry downward in confidence, not out.
4. *Year-anchor pass* — **historical activity itself contains hits.** A filing for year Y narrates other years: positions entered, terminated, and matured in Y−3, comparative columns for Y−1, forward maturities in Y+2. An unanchored hit therefore evidences *some* year, not necessarily Y. This pass anchors each kept unit's evidence to the filing's fiscal year, using date-anchored probes (instrument NEAR the year token, instrument NEAR a "December 31, Y" pattern, dated notional/fair-value probes whose date resolves to Y) read against the same probes anchored to the *other* years present in the filing. Outcomes: evidence anchored to Y keeps the unit for Y; evidence anchored **only** to other years marks the unit historical-only — a candidate for elimination for Y, under the earned-elimination rule; unanchored evidence (CONT_USE and its kin, which acct-cik likewise filed as its weakest tier precisely for having no year) carries as unanchored, priced separately from anchored keeps. The pass is priced like every other: per era × class, how many keeps were historical-only, and what eliminating them costs in false eliminations on the adjudicated sample. Acct-cik's design is the precedent — its strong tags all carry a year component (AS_YEAR, FVY, NVY, ACT_YEAR) and its year-less tag is the weak one; the cascade makes that implicit discount an explicit, measured pass.

**Scope of the elimination (owner, 2026-11-28, on IR pass 2's window-scale negative):** the year-anchor pass is not expected to eliminate everything, and its pass-2 price (0 of 8 carrier-fired INACTIVE at ±600-char window scale) is a price for the *general* case, not for the subsets where anchoring actually binds. The elimination is priced — and adopted, if earned — on the subsets: (a) **sparse-prose units**, whose derivative evidence is a handful of windows, where an all-historical profile is a property of the whole evidence rather than of one window among many; and (b) **historical-only units**, whose evidence anchors exclusively to other years. The anchor year is the **filing's year** — years are read relative to when the filing was made, never against a fixed calendar. And the current-year side of the pass is affirmative, not just permissive: a large share of filings state their current-year position as a **zero** — nil / 0 / none and the zero-lexicon forms (DISAMBIGUATION-PLAN.md, float bins) anchored to the filing's year — which is ZERO evidence for INACTIVE at that year, a first-class keep for the INACTIVE side rather than an absence of hits. Pass 3 prices the subset eliminations and the current-year-zero keep separately from the general window price. The anchor is likewise a **required input to the typed-decision stage** (SPEC §7): every decision call carries the filing year and fiscal year-end as named fields and reads span dates relative to them — the decision-stage diagnosis (register/MODELS.md) found its worst errors were year-anchor-shaped decisions made without the reference date, and a benchmark priced without the anchor prices the missing input, not the model.
5. *Exclusion passes* — the NOT nodes, one false-friend class at a time, each applied only to units whose keep-evidence runs through the ambiguous term the exclusion governs.
6. *Tier gates* — among year-anchored Tier 1 keeps, the year-end-anchored probes decide ACTIVE_YE; termination probes split keeps into ACTIVE_YE / EXITED_YE.

Two discipline rules govern the cascade. **Elimination must be earned**: a pass may eliminate only where its false-elimination rate is measured at ~zero on the adjudicated sample — absence of a NEAR tag, on its own, eliminates nothing, because a position can be real and untagged in EFTS's window; weak passes rank and carry, they do not cut. **Every pass reports its separation**: units kept, eliminated, carried, and the priced error of each move, per era × class. The cascade ends when the carry pool separates, or when the remaining pool is *irreducible by these operators* — and that residue is itself the priced result: its size and composition are exactly what decides whether the contingent sentence-level stage is needed, and for which classes. The contingent stage has a first priced candidate form (2026-11-29): the **typed-decision stage** (SPEC §7; register/MODELS.md) — schema-constrained per-candidate verdicts from a cheap decision model, benchmarked against gold, with readers taking its routed residue. Its first panel priced the form without the year anchor and on truncated excerpts; both defects are named in the register and the re-price on the fixed panel supersedes those rows.

**The cascade order is the staged FP form's recall-first side** (SPEC §7, owner 2026-11-29). The passes above are not one false-positive solution: each pass family attacks one FP stage (boilerplate mass, false-friend prose, context/documentation forms, residue shapes), priced per stage on the adjudicated sample, and a stage's price discharges only its own class. The precision-first direction enters this plan as the specialist sets and precision-first draw legs priced on the same gold; the two directions are tested against each other (lane 03's direction-pairing pass), and their disagreement is a draw stratum, not a defect to average away.

**Calibration and pricing (continuous, not a phase).** Tree outputs are read against the two oracles: the acct-cik reference panel (the stored 20-hit labels; calibrates Tier 1 and the COUNT thresholds) and Campbell's published aggregates (sample user share; sanity only). Per era × class × tier: precision/recall against the adjudicated sample drawn from the store (SPEC.md sampling), with the disagreement band — tree vs panel — as the first sampling stratum. Constants (COUNT floors, REL percentage, NEAR widths) are tuned on evidence, per era; a constant that only works pooled across eras is not adopted.

**Degradation decisions.** Per era × tier: adopt, or fall back. ACTIVE_YE falls back to USER_ANY; EXITED_YE falls back to "Tier 1 + termination flag unpriced" (reported, not asserted). The fallback is a recorded per-era outcome, not a programme failure: the Tier 1 panel is the deliverable every era guarantees.

## Worked shape (IR class, Tier 1 → Tier 2)

- Leaves: `swap`, `cap`, `floor`, `collar`, `swaption` (TERM, surface forms OR'd). **Caps and floors exist for IR** (owner, 2026-11-28, correcting any pass-1 reading that their low phrase counts retire them): they stay in the tree as leaves on the instrument terms alone — **verbs and other phrases do not enter in at the leaf stage**. What separates a true IR cap from a market cap, or an IR floor from floor space, is the cascade's work (context conjunction and the priced NOT passes below), applied to the leaf's hit set at evaluation — never a condition baked into the leaf, and never a pass-1 verdict that the instrument is absent from the class.
- STRICT path: `swaption` alone → IR user.
- Accumulation path: ambiguous instruments feed `COUNT ≥ 5` over distinct probes, gated by `REL ≥ 25%` against the filing's strongest class.
- Tag probes: `swap NEAR(20) "fair value"`, `swap NEAR(20) "notional"`, `swap NEAR(20) outstanding`, `swap NEAR(20) "mature"`-family — any strong tag promotes the filing's IR evidence from accumulated to tagged.
- Tier 2 gate: a date-anchored probe (AS_YEAR form: instrument NEAR an "at <fiscal year-end>" pattern, or a dated notional/fair-value probe whose date resolves to the year-end) must fire; otherwise the filing stays Tier 1 for IR.
- Exclusions at evaluation: `cap` hits under a market-cap NOT node, `floor` under a floor-space NOT node — each NOT priced on the sample before it subtracts anything.

## Survival matrix: which noise kills which tier (from acct-cik's logic sets)

The cascade's passes are not uniform: acct-cik's central structure is that evidence tiers have *differential immunity* to noise, and a pass may only kill the tiers it is licensed to kill. A termination mention in a filing does not touch a Tier 1 keep — a position outstanding at year-end is not un-existed by the firm also having terminated another one. The matrix (rows = evidence tier, columns = killer class; ✕ = kills, · = survives):

| Evidence tier | TERM | TIME/HIST | NEG | ZERO | POT | POLICY/DEF | IMM |
|---|---|---|---|---|---|---|---|
| Tier 1 strong (AS_YEAR, MAT_FUT*, NVY, FVY, VY, TABLE) | · | · | · | · | · | · | · |
| Tier 1.5 flow (ACT_YEAR and value variants) | ✕ | · | · | · | · | · | · |
| Tier 2 medium (CONT_USE, NVNY/FVNY/VNY, BS_LOC, weak-subject duals, VAL_MODEL) | ✕ | ✕ | ✕ | ✕ | · | · | ✕ (short evidence only) |
| Tier 3 weak (CONT_USE_AMB, FVAINY, ACT_GEN) | ✕ | ✕ | ✕ | ✕ | ✕ | ✕ | ✕ |
| Tier 4 fluff (PNL_REC, REM_TERM, ACT_AMB_GEN, UNCAT) | ✕ | ✕ | ✕ | ✕ | ✕ | ✕ | ✕ |

Cascade passes are therefore scoped: the exclusion and tier-gate passes name the tiers they may act on, and a killer firing outside its licence is recorded as context, not applied. EXITED_YE is decided by acct-cik's ratio rule, not by any termination mention: termination evidence for a class must outweigh current-position evidence for that class in the same filing before a keep converts to exited.

## Taxonomy audit additions (acct-cik classes the first draft missed)

- **Weak-subject duals** (ASAIY, MAT_AMB_FUT, FVAIY, ACT_AMB_YEAR, FVAINY): a weak subject ("contracts", "agreements") with a *hard* anchor counts only when a derivative subject also appears in the same context — EFTS form: weak-subject NEAR anchor probe AND a subject-lemma hit in the same filing. Neither half alone keeps.
- **Disclosure views**: acct-cik rolls sentence tags up into paragraph views — position (POSDQ), flow (FLOWDQ), strategy (MGMTDQ/MGMTD), credit/collateral (CREDITDQ). Probes are grouped by view, and tier gates read views: position view speaks to ACTIVE_YE, flow view to in-year activity and EXITED_YE, strategy view is the weakest keep, and credit/collateral with quantities (collateral posted, netting) is a genuine keep signal for live positions, not noise.
- **ZERO**: quantitative zero ("no derivatives outstanding", "$0 notional") is affirmative INACTIVE evidence, distinct from NEG (negated intent) — it feeds the non-user side, priced, rather than merely failing to keep.
- **POT**: potential/hypothetical modality ("may use", "could enter", sensitivity-table hypotheticals) kills weak tiers and never keeps alone; it is the modal half of the strategic-non-use compound.
- **IMM**: "amounts were immaterial" kills fluff and short weak evidence.
- **BS_LOC**: a balance-sheet/earnings location statement ("recorded in other comprehensive income", "included in other assets") is self-validating Tier 2 evidence — existence implied by location, no instrument+value pattern needed.
- **VAL_MODEL**: valuation-model mentions (Black-Scholes and kin) are Tier 2 evidence, mainly for the option/warrant extension classes.
- **Scored noise**: several acct-cik noise classes are *scores*, not verdicts (contractual boilerplate, regulatory boilerplate, hypothetical-simulation) — a unit dies of accumulated boilerplate, not of one mention. Tree form: a `COUNT` node over noise-class hit sets with its own priced threshold, alongside the binary NOT nodes.
- **FLR_CAP**: caps/floors *as features of a debt agreement* (a rate cap inside a credit facility) are a debt-feature false friend, distinct from standalone cap derivatives — a named exclusion class, not folded into the generic cap false-friend.
- **REF**: cross-reference sentences ("see Note 5") are non-evidence; at document level this prices as a discount on hits whose only probes are referential, and it is a named candidate for the contingent sentence stage rather than an EFTS pass.
- **TABLE**: acct-cik files tables as Tier 1 ("table usually refers to current usage"). EFTS indexes table text but cannot see table structure, so the position-table vocabulary probes are the EFTS approximation, and true table evidence is the single most likely occupant of the contingent partitioning stage if the cascade's residue prices it so.

## What is deliberately not in this plan

- No occurrence counting, except the near-threshold verification band (DISAMBIGUATION-PLAN.md).
- No sentence segmentation, masking, or section partitioning — contingent stage, scoped to a measured shortfall only.
- No value extraction (notionals, fair values as numbers) — a later programme; this plan classifies use, it does not measure positions.
