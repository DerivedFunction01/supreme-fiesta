# Design note — the classifier as a declarative spec

Findings first. The programme's classifier, when built, is a
declarative spec in the edgar-sec engine/reflow form — an
ordered rule cascade over a single feature registry — not a
learned model in the Gemini form. Every component the
architecture needs already exists in the programme in an
unregistered shape; the build is a registration and pricing
exercise, not an invention. The LLM decision stage's place
in this architecture is the residual reader for what the
spec leaves undecided, not the primary classifier. Adoption
follows measurement, on the comparison stated in §4. No
build is commissioned by this note.

## 1. The reference form (owner's, from edgar-sec)

- An ordered RuleEngine cascade: rules fire in a stated
  order, each decision a pure function returning confidence,
  evidence, and trace.
- A single FEATURE_REGISTRY: every FeatureSpec carries its
  predicate, its measured optimal threshold, and its
  hypothesis provenance.
- GroupQuota caps on correlated evidence: a correlated
  family counts once against the quota, never as independent
  votes.
- SynergyRule combinations: features priced in combination,
  so a singly-weak feature can still earn its place paired.
- ML's role is offline: discover and price the feature list.
  Nothing learned sits in the production decision path.
- The tables taxonomy's FAMILY_SPECS registry is the second
  reference form: family specs with vocabulary tiers and
  shape constraints, typed evidence.

## 2. The mapping onto what the programme already holds

- **Leaves and locks are predicates awaiting a registry.**
  Every priced cascade leaf (phrase leaves, NEAR forms,
  anchor and lock conditions) is a FeatureSpec predicate in
  prose form; registration gives each its measured threshold
  and provenance instead of a place in a prompt.
- **The seeding rule is thresholds plus SynergyRules.**
  Features are priced singly AND in combination, and single
  rejections stay provisional — that is exactly the
  FeatureSpec threshold discipline with synergy pricing
  beside it. The bake-off's combination cells become
  SynergyRules with their measured gains as the rule bodies.
- **Named synergy type: pairwise clique decomposition
  (owner, via the coordinator, 2026-12-02).** A
  multi-instrument list construction ("derivative
  instruments, including interest rate swaps, caps, floors
  and collars, with aggregate notional amounts of…")
  decomposes into narrow pairwise leaves —
  instrument–instrument adjacencies and
  instrument–position-term pairs — whose JOINT firing in
  one filing is the evidence; no member is priced as a
  standalone feature. In registry terms it is a
  SynergyRule whose members are pairwise leaves and whose
  evaluation needs accession-level hit-set intersection
  (lane 02's stores carry it; raw counts do not). Lane 14
  holds the pricing commission — clique form vs the
  wide-window list leaf on the same gold specimens — and
  the form enters the registry vocabulary now, ahead of
  that price, so the build has it from the start.
  Lane 14's construction parameters (its priced account
  stands at pricing/instrument-menu-family.md: 112
  leaves, 5,600 cells): instrument–instrument adjacency
  pairs at NEAR(5), instrument–position pairs (to
  notional / fair value) at NEAR(6); a filing is a clique
  hit when ≥1 instrument–position pair fires and the
  instrument–instrument pairs connect ≥2 instruments,
  scored by sub-clique size (2 / 3 / 4+). Singly the
  pairs are weak co-occurrences whose single prices read
  as rejections — provisional and revivable in
  combination under the seeding rule, as the synergy form
  provides.
- **Named synergy type: CHAIN (owner's mapping, via the
  coordinator, 2026-12-02).** GLUE is the NEAR chain, as
  acct-cik carries it: GLUE_MAP (derivative_lib.py) holds
  the class modifiers, and classify_users.py's
  chained-instrument logic strips conjunctions and other
  categories' glue so a strict instrument matches the
  residue — the modifier distributes over conjoined
  nouns. The compiler's form: one specific anchor phrase
  (a double-quoted AND leg) plus a path of connecting
  links — narrow NEAR pairs, or document-level
  co-presence over hit sets — priced as a conjunction.
  Target construction: shared-modifier distribution over
  conjoined instrument nouns ("interest rate and
  currency swaps" prices both classes from the one
  modifier). Lane 14 prices chain vs clique vs the
  incumbent construction per class on the same specimens.
  The chain's structure (owner's extension, 2026-12-02):
  an AND spine carrying OR-JUNCTION nodes — points where
  the semantics fork (termination vs nonuse vs
  potential-use realizations) become branches at one
  node, priced per branch, instead of separate families.
  A named variant is the BEACON-ANCHORED chain: a beacon
  node (the class's strong indicator, carrying class
  certainty) with the chain walking outward through its
  junctions carrying state semantics. Lane 11 re-states
  its three families in this form; lane 14 prices the
  enumeration link-by-link, the closing-in curve
  reported as evidence. The form localizes despite its
  document-level links because of the enumeration
  property: each link is a narrow, separately priced
  step, so the chain's reach closes in on the beacon's
  neighbourhood link by link rather than asserting
  document-wide co-presence at once.
  First worked form: lane 11's nonuse chains
  (pricing/nonuse-chains-beacon-2026-12-02.md, its local
  master 70f987ed) — termination / nonuse / potential-use
  as beacon-anchored chains with junctions J-T1..T3,
  J-N1, J-P1 and cross-chain gates J-X1/J-X2. Junction
  form, as stated there: a chain is its spine plus its
  named junctions; a branch's price is stated on its own
  basis (evidence-string / body / read) and never pooled
  across bases; a cross-chain gate is part of both
  chains' forms; eliminated branches are carried as
  CLOSED branches, not gaps. One junction stands open in
  the register: at J-N1 the physical-contract family
  (from lane 14's instrument reconciliation) is a named
  unpriced sibling branch to the NPNS election branch,
  pricing when lane 14's split lands.
- **GroupQuota is the standing answer to correlated
  evidence.** OR packs and twin families are one evidence
  group, not independent votes — the twin family's
  construction defect (catch-up record, lane 02's account)
  is what un-grouped counting costs. The quota form prices
  the correction once, in the registry, instead of in every
  downstream consumer.
- **The checklist and corrections layer are the provenance
  field, already being written.** Every FeatureSpec's
  hypothesis provenance is a checklist item, a corrections-
  layer ruling, or a catch-up citation; the registry inherits
  them by reference rather than restating them.
- **The register's rules are the cascade's ordered head.**
  R-B1–R-B15, the designation-year rule, the interim
  convention, and the adjudication forms are already an
  ordered rule set with named precedence; the spec's cascade
  opens with them as hard rules, and the feature tiers score
  only what the rules leave open.

## 2a. Beacon-anchored chains — the junction form
(lane 11's chains, landed at commit 70f987ed; account of
record `pricing/nonuse-chains-beacon-2026-12-02.md`,
carried here per lane 11's stated spec-note form)

A chain is its spine plus its named junctions. The spine
is AND, in order: **L0 beacon** (the class's strong
indicator term — the beacon carries class certainty, the
chain carries state) → **L1 class context** (a priced
anchor companion within its priced width) → **L2 state
realization** (the chain's junction) → **L3 anchor-date**
(every date read relative to the fiscal year-end, R-A1)
→ **L4 attestation** (whole read, R-B3 — no chain closes
on hit sets alone).

- A junction is an OR node: its branches are alternative
  realizations at that one node, each priced per branch,
  and no branch competes with another family's chain.
  Termination: **J-T1** closure realization (branches
  T1a–T1f; eliminated at the node: dated closure,
  rights-settled as a form), **J-T2** the anchor leg
  (none-at-anchor by NU-2 surface, comparative zero, or
  the whole read's attestation — branch (iii) carries,
  and no hit-set realization of J-T2 stages as a verdict
  leg), **J-T3** the dedesignation fork (exits the state
  chain; the flag is orthogonal to state). Non-use:
  **J-N1** absence realization (N1a express denial, N1b
  none-outstanding, N1c NPNS election — the
  physical-contract family is NOT a sibling realization
  at this junction: on lane 14's split and lane 11's
  priced verdict (`pricing/nonuse-n1c-physical.md`) it
  stands as a routing branch only, carrying no state
  weight in either direction (leg A on gold: 8 INACTIVE
  / 15 ACTIVE_YE; leg A ∧ an NPNS realization grounds 0
  true election-grounded INACTIVE rows — an election
  retires the elected contracts, never the class row,
  and INACTIVE closes only at L4) — N1d strategic
  alternative as a compound leg only, N1e
  looked-and-absent; the ZERO branch is carried as
  eliminated, R-B3 v2). Potential-use:
  **J-P1** potential realization (P1a potential-only
  compound, P1b stated programme with specificity, P1c
  boilerplate exits to false_friend, P1d practice /
  permission without specificity; the temporal /
  discretion population anchors carry no branch).
- A cross-chain gate is part of both chains' forms.
  **J-X1** (at J-N1's N1b node): none-outstanding ∧ an
  in-year transaction realization for the same class
  exits the non-use chain and enters Chain 1 at J-T1 —
  NU-2 alone does not separate INACTIVE from EXITED_YE.
  **J-X2** (Chain 3's terminal node): potential-only ∧
  no anchor position anywhere in the document set,
  attested at a whole read, converts to INACTIVE
  (NU-5 / R-B5 / R-B8); without the whole-read leg the
  chain's output stays the span verdict potential_only,
  a routing verdict, not a filing state.
- A branch's price is stated on its own basis
  (evidence-string / body / read) and never pooled
  across bases. The standing example is J-T1's own
  divergence: the combination of record prices 12/15
  EXITED at 0/73 NU-2 false on the evidence basis, and
  8/13 EXITED on the body basis (eliminated body legs
  removed) — one construction, two bases, both carried.
- Eliminated branches are not fired: ZERO, dated
  closure, dedesignation-as-detector, and the J-P1
  population anchors stand named in the account of
  record and carry no realization in the compiler.
- **The fourth family — the boilerplate chain — is the
  genre chain** (lane 11's account,
  `pricing/nonuse-chains-boilerplate-2026-12-02.md`,
  commit daa2c662, in the same form). It realizes no
  state: its terminal output is a genre verdict on a
  span or surface, and every state it appears to carry
  is decided by another chain. Spine: L0 beacon → L1
  boilerplate surface (a boil.* form within its priced
  window of the beacon) → L2 genre realization → L3
  position-surface test → L4 attestation. Junctions:
  **J-B1** genre realization (branches: definitional
  naming, policy exposition with its valuation-
  methodology sub-branch, standards reference with its
  adoption/transition sub-branch, and attestation —
  which is not a genre and exits at J-X3); **J-B2**
  the position-surface fork (pure stays in this chain
  and feeds the L4 share computation; mixed/anchored
  exits to the position side, where the anchor is what
  the ACTIVE-side chains price). Cross-chain gate
  **J-X3**, the attestation exit, is part of all three
  chains' forms beside J-X1/J-X2: a boilerplate-genre
  span carrying an express non-use attestation enters
  the non-use chain at J-N1 and prices as that chain's
  branch; an express use/position attestation exits to
  the ACTIVE side; with no attestation the span stays a
  genre verdict and yields no filing state. The chain's
  only filing-level act is a routing act, the strip
  combination (scored-noise share ≥ t ∧ zero
  position-anchored windows; candidate of record A1 ×
  t = 0.90), which grounds no row. Branch prices are
  stated per basis (body / span / register-evidence)
  and never pooled; eliminated at J-B1 and not fired:
  the SFAS 133 transition form as a NOT-context, the
  NPNS occurrence re-form as a strip leg, and AOCI
  phrase forms as separators.

## 2b. Compiler requirements (owner, via the coordinator,
2026-12-02) — binding on the finalized query compiler

1. **Chain traversal with a terminal residue price.** The
   compiler traverses the feature chain in the cascade's
   order and knows when it stands at the last feature in
   the chain. At the terminal node it assembles the
   chain's accumulated feature set — every feature the
   traversal has carried to that point — and prices the
   ANCHORLESS RESIDUE: the features (and the filings they
   select) that price positive or negative while carrying
   no actual derivative or risk-class anchor. The residue
   is a priced output of the compilation, not an
   afterthought — it is the audit that keeps unanchored
   signal visible instead of silently carried into a
   class row. Price form, per chain, on gold: the
   anchorless share of the chain's positive price and
   the anchorless share of its negative price.
2. **Exemption registry with reasons.** A feature that
   does not need the anchor requirement does not simply
   lack it — it stands in an exemption registry beside
   the feature registry, each entry naming the feature,
   the requirement it is exempt from, and the reason.
   Standing reason shapes (enumerated from the stock):
   the form IS its class's anchor; the gen context-bound
   forms, whose subject is the anchor; shared/frame forms
   whose anchor is the filing frame itself;
   definitionally-anchored forms. **An exemption without
   a reason does not compile** — the enforcement form,
   matching the checklist's intake gate: unregistered
   anchorlessness is a defect; registered exemption with
   a reason is a decision.

   Seed population: `pricing/anchor-exemption-seed.json`
   (lane 14's census of its 17 authored registers, 1,167
   leaves, landed 2026-12-02) — gen context-bound forms
   (34), definitionally-anchored discontinued-hedge-
   accounting forms (3), form-is-the-anchor forms (6),
   and a defensive registration of the menu guarantee
   members (7). The seed also records the coordinator's
   ruled decision that the ASR forms are ANCHORED (the
   phrase names the equity instrument itself) and take
   no exemption. Registers authored from here carry the
   exemption on the leaf's face, so the registry
   populates from the registers.

## 3. The decision stage's place

The LLM stage (Jev / d1.2 under MODELS.md's bars) becomes
the residual reader: it decides only the filings the spec
leaves undecided — the UNKNOWN and conflict queue — under
the same bars. Consequences: the decided bulk carries no
per-decision token cost; the gen leakage/blinding apparatus
retires with the primary-classifier role (a residual reader
sees one filing at a time, on the queue's terms); and every
spec decision is reproducible from its trace, which the
register's audit form already demands of a read.

## 4. The adoption comparison

Per the standing pattern, the architecture adopts on
measurement, not on this note. The comparison that adopts
it: the spec classifier against the current decision stage
over current gold — file-order labels, per class and per
era — priced on the register's bar (the MODELS.md adoption
rule). Disagreements are specimen-named, not averaged away:
each disagreement files as a specimen with its trace, and
the architecture adopts only where its disagreements price
as the decision stage's errors or as named, accepted losses.
The comparison's population and price are stated by whoever
commissions it; this note fixes its form.
