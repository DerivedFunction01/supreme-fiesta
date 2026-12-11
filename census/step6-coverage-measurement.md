# Step-6 coverage measurement — generator2 greenfield vs the step-1 bars

Findings first. All figures are from the production path only
(`generate()` / `composer.assemble` / `generate_panel` and the falsepos,
contexts, and standards surfaces over the one engine), measured in the
venue run `deriv-gen2-greenfield-step6-20261206-20261206T202404Z`
(local-main, ran-green, exit 0; first run `…T200546Z` reproduced every
figure except the three harness defects named under Limits, which the
second run cured). Base seed 20261206; every probe is seeded and
reproducible from `census/step6_coverage_harness.py`. Corpus: 2,477
specimens retained across all sweeps. Register of record at measurement:
50,769 deposited rows, 43,315 current keys (grown from the last pass's
50,469 / 43,015).

## Bar verdicts

| Bar | Verdict | Figure |
|---|---|---|
| Coverage ≥346/394-equivalent | **NOT MET** | 235/385 realized on the re-derived basis (0.610) against the bar fraction 0.878; every class below its standing floor |
| Recurrence ≤0.010 | **NOT MET** | 0.417 exact-sentence recurrence on the seeded panel form; 356 sentences in more than 2 documents; worst sentence in 303 documents |
| Nonsense: zero unattested realizations | **NOT MET** | Crossing classes N1/N2/N3/N4/N6 clean (0 hits); collapsed forms NOT zero (genuine prose collapses, below); N5 manufactured-truth not cleared (320 candidate instances, mechanism unattributed per instance) |
| Attestation: zero unattested/collapsed forms | **NOT MET** | Collapsed forms present in generated prose ("the the Company's", "rate rate falls"); no unattested composition, crossing, or era violation was produced |

Per-class realized counts against the standing floors (floors are the
disowned build's realized counts on the standing 394 basis; the
re-derived class totals differ — see Basis):

| Class | Realized | Re-derived total | Standing floor |
|---|---|---|---|
| IR | 51 | 82 | 74/80 |
| FX | 47 | 77 | 69/78 |
| CP | 49 | 81 | 71/80 |
| CR | 44 | 62 | 59/70 |
| EQ | 43 | 79 | 69/82 |
| GEN | 1 | 4 | 4/4 |

What stands proven, for the record: ACTIVE (F1 20/20), absence (F5
20/20), NEAR co-occurrence at all six priced widths (F9 20/20, 16 cells
at all six widths), boilerplate (F24 20/20), tables with era discipline
(F25 20/20 — hierarchy/impact kinds render only fas161+), standards
(F28 20/20), CCIRS in both classes (F16 8/8), nonuse semantics (F6
19/20), crypto as a CP position in the offsetting era only (F21 1/1),
EXITED (F4 15/19), AOCI (F13 15/19), termination forms (F14 17/20).

## Coverage — basis and result

The basis was re-derived mechanically per the old record's §7
direction: the fresh census run over the current register carries each
family's signal wherever the census can see it (state presence, flags,
NU forms, key: signals, evidence probes); the standing record's stated
scopes (§3 of `census/generator2-coverage.md`) carry the families the
census cannot see (F11, F12, F14, F19, F23, F24, F25, F28). The
re-derived basis is **385 cells**, not 394/395. Named divergences from
the standing basis:

- F7 carries 7 cells, not 10: the census NU-form signal attests 7
  class×era cells (the standing §3 coded count said IR 3 NU-form cells;
  the census signal attests IR 2 — the divergence the snapshot
  reconciliation flagged, settled here for the census).
- CR totals 62, not 70: CR carries EXITED attestation in 3 eras (F4),
  creditdq in 2 cells (F20), EX-13 in 3 (F22); the standing basis's CR
  split of the 24 account-form cells was never published, so the
  re-derived CR total is signal-bound and smaller.
- F17 is EQ-only (4 cells) by the standing derivation; the one IR
  key:issuer cell the census sees is excluded with that reason.
- F26 (compounds) and F27 (era-gated subjects) are scored as
  cross-cutting verdicts, not additive cells (below).

A cell counted only when a generation run produced it with its
StateRecord proving the cell's state (requirements-first facts proved
against a computed StateRecord; persona-first draws read off placed
positions, flags, and proofs) — never when a template merely exists.

Family results (realized/cells): F1 20/20 · F2 0/15 · F3 7/14 · F4
15/19 · F5 20/20 · F6 19/20 · F7 0/7 · F8 13/20 · F9 20/20 · F10 8/20 ·
F11 5/15 · F12 1/4 · F13 15/19 · F14 17/20 · F15 0/16 · F16 8/8 · F17
2/4 · F18 3/4 · F19 0/12 · F20 0/16 (+1 partial) · F21 1/1 · F22 0/12 ·
F23 0/15 · F24 20/20 · F25 20/20 · F28 20/20 · G1 1/4.

The shortfall concentrates in five mechanisms, each a gap-register act:

1. **The StateRecord's classification fields are never set on the
   production path.** `Position.designation` is `not_designated` in
   every specimen generated (F2's 15 cells: designation values observed
   = {not_designated} only); `Position.side`, `Position.bifurcated`,
   and `Position.futures_stance` likewise never stand (futures
   positions placed — FX 29 across eras, CP 9 — stanced 0), and
   `StateRecord.cp_crypto` never stands although the crypto position
   itself places. F2, F19, and the state side of F15/F17/F21 all rest
   on this one foundations act.
2. **No docsets surface exists.** Requests carrying `documents=2`
   produce `documents == ("doc-1",)` and a single registrant (the
   persona's own) in every era: F22 (EX-13, 12 cells) and F23
   (third-party docforms, 15 cells) have no realization path as built.
3. **Class context forms never render inside a composed book.** F20
   (creditdq host-book integration, 16 cells): no class context-family
   record rendered inside any composed specimen in any sweep; the
   corroboration fact stood once (CP fas161 — the family's one
   partial). The context families render only on the contexts surface.
4. **Dedesignation derivation refuses where records exist.** IR
   carries three dedesignation records per fas133+ era, yet every IR
   dedesignated fact fails with `CategoryMismatch` (4/4 attempts, all
   eras incl. pre2001, where IR carries no carrier at all — the R-B6
   substance forms are unstocked for IR pre2001). CP and FX prove in
   one attempt. EQ has no carrier (Q4a).
5. **Mention and conjunction machinery is class-partial.** F8 mention
   fails for CR and FX in every era (13/20); F10 conjunction/list
   forms never prove for CP or EQ in any era (8/20 — IR/FX/CR cells
   prove in part).

## Recurrence

Method: the standing `recurrence-panel` form, seed 20261206, 900
draws. The production panel entry point **crashed**: `generate_panel`
raised `UnresolvedReference` on the falsepos record
`falsepos/wrong-sense/cap:market_capitalization` ("state field
'notional' is unbound for slot 'notional' in this render") — a
falsepos record carrying a state-field slot no falsepos render can
bind. The panel was therefore replicated through `generate()` over the
panel's own draw definitions (same eras, classes, arms, derived
seeds); 896 of 900 draws produced specimens. Sentences split with the
engine's sentence splitter; recurrence = 1 − distinct/total over
whitespace-normalized sentences.

Result: 7,074 sentences, 4,125 distinct, **recurrence 0.417**; 356
sentences appear in more than 2 documents (bar: none); the worst
sentence appears in 303 documents. The masked variant (digits,
persona name, and ticker masked) is **0.618** — worse than the exact
measure, which means the raw distinctness is carried substantially by
entity fills: the prose frames repeat and only the names and numbers
differ. This is not the disowned build's measure: its 0.0014–0.0017
was computed by a method the records at hand do not publish, over its
own panel; the comparison is stated, not equated. On this build's own
panel form, by the census's stated method (distinct-sentence
recurrence on the seeded panel form), the bar is missed by a wide
margin, and the mechanism is visible: three cycling draw configs over
a 542-record stock, with the falsepos and contexts arms drawing from
small families.

## Nonsense

Corpus: all 2,477 retained specimens (panel + every probe sweep).

- **N1 unguarded crossings: 0.** Every placed position's composition
  is attested for its class and era; compound realizations in text:
  one, `no-cost equity collar` in fas133 — its attested cell. The
  remaining attested compound cells did not surface as modifier+head
  strings in the corpus (forward-starting, three-way, and collared-ASR
  forms realized through their carrier records instead — see
  Tail-true).
- **N2 `interest_rate_spread` as instrument: 0.** The id is absent
  from the inventory; no IR position is realized as a spread. The
  spread-as-context text form also never occurred in the corpus (see
  Tail-true).
- **N3 class-by-label: 0.** Underlying-classed records (equity TRS,
  credit-contingent) never stand in another class.
- **N4 era-impossible forms: 0.** No crypto outside offsetting_asu;
  no designation-language occurrence in any pre2001 specimen text
  (0 occurrences of the `designat*` stem pre2001).
- **N5 manufactured truth: NOT CLEARED — 320 candidate instances.** A
  specimen-class instance counts when the class stands ACTIVE_YE and
  no render names any placed instrument of that class, under a
  realization-aware standard (instrument fill detail, or any of the
  composition's surface forms as prose text). 320 instances survive
  that standard (panel 220, persona 54, active 29, F9 16, F10 1). The
  per-instance mechanism is not isolated by this measurement: table-row
  naming and pair-prefixed realizations are known blind spots of the
  standard. The count is reported as candidates, not convictions; the
  attribution act is priced in the register.
- **N6 unanchored generics: 0.** No generic composition grounds a
  class without its glue proof (`gen_resolved_to`).
- **Collapsed forms: NOT ZERO.** Doubled-token scan over the corpus:
  358 occurrences, of which 280 are a table-render boundary artifact
  (a positions-table caption ending "…by year" followed by the header
  row "Year | Notional amount | Fair value…" — the caption/header seam
  reads as a doubled token) and 78 are genuine prose collapses at
  slot seams: "the the Company's" (26 — skeleton segment ending "the"
  before the subject fill "the Company"), "rate rate falls / rate
  rate on the settlement date" (51 — "…Treasury rate" / "…prime rate"
  against a following fixed span opening "rate …"), "zero-premium
  Premium Income Equity Securities" (1). Each is a named finding with
  its seam mechanism; the census bar (zero collapsed forms; old2
  measured 32 hits per 60 documents) is not met.
- **Falsepos control: holds.** No falsepos-surface specimen carries a
  position.

## Tail-true forms

Realizable = produced on the production path in an attested era (for
compositions: placed, with prose naming attested at specimen level;
for record forms: rendered in the corpus).

- **IR:** treasury lock ✓ (all eras), FRA ✓, basis swap ✓, swaption ✓
  (fas133+), forward-starting swap ✓ (carrier record rendered),
  mortgage-pipeline rate-lock commitments ✓ placed fas133+ (the
  fixture attestation's "partial" stands: no pre2001 form), CCIRS ✓
  (below). Interest-rate spread as composition context: **not
  realized** — the text form never occurs in the corpus.
- **FX:** CCIRS ✓ incl. the mirror IR position under BOTH configs;
  NDF, deal-contingent forwards, currency futures, currency collars,
  participating forwards — all **placed in attested eras** through
  the persona path; per-form prose naming is not isolated by the
  fill-detail standard (FX naming runs through pair-prefixed
  realizations) and is named as a measurement limit, not a stock gap.
  Net-investment-hedge CCIRS form: **not realized** (text form absent
  from the corpus).
- **CP:** forward freight agreements ✓, weather derivatives ✓,
  commodity basis swaps ✓ (pre2001, its attested era), three-way
  collars ✓ (carrier record rendered), crypto futures ✓
  (offsetting only). Costless collars: **not realized** as a text
  form. NPNS documentary forms: the election forms render in fas161
  only (F12 1/4); the remaining documentary carriers (scope
  conditions, presentation factors, title exchange) stand in stock
  unprobed by form.
- **CR:** first-to-default baskets ✓ (fas161+), insured CDS ✓,
  issued CLNs ✓, swap participations ✓, credit-contingent forms ✓
  classed by underlying.
- **EQ:** PRIDES ✓, FELINE PRIDES ✓, ASR ✓ with collared ASR ✓
  (carrier record rendered), prepaid forwards ✓, BCF ✓ (carrier
  record `eq-iss-bcf-bifurcated` rendered in the corpus — its F15
  cell proof is a separate standard, below), equity TRS ✓ classed
  EQ. **Not realized:** CODES (`eq-iss-codes-embedded` rendered
  nowhere in 2,477 specimens), the convertible hedge/warrant overlay
  carrier, the PRIDES settlement carrier.
- **CCIRS configurations:** all five configurations the code carries
  were observed through the production path (floating_leg,
  fixed_fixed_framed, pre133_combined, plain_beside_no_ir,
  fixed_fixed_unframed). The census priced "four priced
  configurations (R-B1 v3)"; the code carries five — the divergence
  is named, not settled here.
- **Cross-class mechanisms** (barrier, lookback, knock-in/out, range
  accrual, binary, digital): **not stocked** — zero hits in the
  template stock scan and the compound inventory, zero occurrences
  in the corpus. Named-missing on stock evidence.

## Standing step-6 note items (spec §10 Q4/Q5, F1)

- **Q4a — EQ dedesignation: zero, confirmed in the new stock.** No
  `eq/dedesignation` records exist; the loaded index carries zero EQ
  dedesignate realizers and zero EQ discontinue realizers in every
  era. The class-general forms in `shared/designation` remain the
  only carriers. F3's three EQ cells are unrealized on this basis.
- **Q4b — gen × change: empty, confirmed.** No gen- or shared-scope
  record realizes INCREASE or DECREASE; requirements-first GEN change
  facts refuse at the composition draw ("no attested compositions for
  gen"). G1: held ✓ (persona-first); inactive ✗ — the requirements-
  first GEN nonuse derivation raises `UnattestedCrossing` because the
  gen denials record `gen_den_did_not_hold` carries an instrument
  slot the derivation tries to fill from the (empty) GEN composition
  pool, although a NONUSE leg places no instrument; dedesignated ✗
  and exited ✗ refuse at the same draw. GEN states remain reachable
  persona-first only.
- **Q4c — contexts top-up: in flight, measured as the tree stands.**
  The contexts tree carries 12 genres, 69 records (proceedings 8,
  safe-harbor 7, bankruptcy 6, business 6, contractual 6,
  risk-factors 6, benefits 5, compensation 5, market-risk 5,
  statements 5, competitors 4, genres-pre2001 6). The business/
  statements top-up from the alt's `bert/template/other.py` and the
  EQ `w_emb` residual remain unextracted here — 3 records in the
  standing stock carry w_emb/S3 provenance — and are being extracted
  by two sibling lanes in parallel; this measurement neither counts
  them as present nor as dropped.
- **Q5 — paradigm-lexeme foundations act: still deferred.** None of
  the six lexemes (`adopt`, `evaluate`, `apply`, `assess`, `measure`,
  `recognize`) stands as a paradigm lexeme in the stock. The
  harness's collision recount over fixed spans, under a wider stem
  regex than the spec's census, finds 57 occurrences across 10
  scopes (spec census: 27 across nine); the lexemes-plus-re-slotting
  act remains one foundations act, priced below.
- **F1 — standards `effective_window` ambiguity: stands.** Computed
  per record: 9 pronouncements' windows open at `adoption_at`; 2 open
  one year before (SFAS 119: window 1994, adoption 1995; SFAS 155:
  window 2006, adoption 2007). The only package module referencing
  `effective_window` is `entities.py` (the loader) — no consumer
  reads a threshold year off it, and no standing record depends on
  the answer.

## F27 — era-gated subject draw

Era gating exists in the machinery and is defeated on the persona
path by the archetype stock, exactly the new-build form the census
predicted. Persona-path subject draws (24 per era): {the Company,
we} in **every** era. Surface-path draws recover the full register
sets (pre2001 adds "the registrant"; offsetting_asu adds "the
partnership"). The four standing archetypes carry only [we, the
Company] / [the Bank, we] subject forms, so era-typed forms can never
be drawn persona-first.

## Gap register

Prices are hours per act under the spec's supervision-rules Estimates
passage (`docs/supervision-rules.md` in the starter repo), cited as
the governing source and not restated. Total: **≈89h**. Largest
families: the recurrence stock-breadth act (20h), the docsets surface
(27 cells, 10h), the classification-fields foundations act (15+ cells,
6h), the in-book context act (16 cells, 6h), the embedded-carrier
extraction (16 cells, 6h).

| # | Act | Cells / scope | Price |
|---|---|---|---|
| G-1 | Set the StateRecord classification fields on the production path (designation, side, bifurcated, futures stance, cp_crypto) at state build from plan/render facts | F2 15; F19 stance side; F15/F17/F21 state side | 6h |
| G-2 | Docsets surface: multi-document specimens and registrant diversity on the production path | F22 12, F23 15 | 10h |
| G-3 | In-book class-context composition: creditdq context forms render inside a composed book carrying the class; corroboration wiring | F20 16 | 6h |
| G-4 | IR dedesignation cure: the CategoryMismatch between the dedesignation records and the derivation's category demand; IR pre2001 substance-form carriers (R-B6) | F3 4 (IR) | 3h |
| G-5 | Mention machinery for CR and FX | F8 7 | 3h |
| G-6 | Conjunction/list machinery completion for CP and EQ (and IR/FX residue) | F10 12 | 5h |
| G-7 | Not-designated forms reachable for IR/CP/EQ legs (class-scope carriers or shared-scope reachability for class legs) | F11 10 | 3h |
| G-8 | NPNS election era coverage: carriers for pre2001, fas133, offsetting_asu | F12 3 | 2h |
| G-9 | AOCI pre2001 carriers/routes (consequences prose; the aoci table kind already renders pre2001) | F13 4 | 2h |
| G-10 | EXIT/discontinue residue: CR offsetting exit proof; EQ exit cells (fas161, offsetting, pre2001) | F4 4, F14 3 | 3h |
| G-11 | Embedded/bifurcation carriers for the 12 non-EQ cells (register-attested, unstocked — extraction), plus EQ cell-proof isolation for the two standing carriers | F15 16 | 6h |
| G-12 | NU priced-form provenance: tag the standing nonuse carriers with their priced-form ids so F7 is provable per form; any missing carriers | F7 7 | 3h |
| G-13 | GEN derivation acts: a NONUSE leg demands no instrument fill (the gen denials record's slot); the G1 dedesignated/exited forms' register-truth route | G1 3 | 4h |
| G-14 | Archetype subject-form stock: era-typed subject forms in the archetype stock or a persona-draw union with the era register | F27 | 2h |
| G-15 | Panel crash cure: the falsepos cap record's unbound 'notional' state-field slot (stock fix or a clean engine refusal) so the standing panel runs on the production path | recurrence panel | 1h |
| G-16 | Collapsed-form cures: doubled-token seams at subject fills and fixed-span boundaries, the table caption/header seam, plus a gate validator for the seam class | nonsense/attestation bars | 3h |
| G-17 | Recurrence stock breadth: template-frame expansion across families and classes plus panel draw diversity, re-measured on the standing panel form | recurrence bar | 20h |
| G-18 | N5 attribution pass: per-instance naming-channel attribution over a regenerated corpus; cures for the genuine residue | N5 320 candidates | 4h |
| G-19 | EQ issuer carrier reachability: CODES, overlay, and PRIDES-settlement carriers render on the production path; FX per-form naming isolation | tail-true residue | 3h |

Attestation-bound, carrying no build price: EQ dedesignation and EQ
discontinuation (Q4a — no attested form exists in any source to build
from; the cells stay unrealized until one is attested), and the
gen × change forms (Q4b, same basis). The Q5 paradigm-lexeme act is
priced inside G-16's validator work only for its seam overlap; the
act itself remains deferred per the spec, unpriced here.

## Limits of this measurement

- Seed caps bind: ACTIVE cells were probed to 12 seeds (CP
  offsetting 30), persona cells to 36, facts to 4. A cell marked
  unrealized is unrealized *within those caps on the stated paths*;
  low-probability draws (F17's two unrealized EQ eras are the
  standing example) can sit below the caps.
- F15's standard is the persona path (positions and issuer renders
  co-occurring). The BCF carrier demonstrably renders somewhere on
  the production path (corpus evidence) without an isolated
  cell proof; the verdict stands as measured, with the limit named.
- F7's standard requires the priced form's id in a rendered record's
  provenance; the standing stock does not tag carriers that way, so
  F7 measures the provenance standard, not the prose's existence
  (the underlying nonuse *state* proves 19/20 under F6).
- The recurrence panel ran through a replicated draw because the
  production panel entry point crashed (G-15); the replication uses
  the panel's own draw definitions and the same `generate()` path,
  and the crash is itself a finding, but the figure is not from
  `generate_panel` as built.
- The first venue run carried three harness defects (a verdict-key
  collision that collapsed G1's four forms into one, an N5 standard
  blind to surface-form naming, and a collapsed-form scan without
  context); all three were cured in the harness and the second run
  is the record of record. Every other figure reproduced identically
  across both runs.
- The basis is the fresh census over the register as it stood at
  measurement (43,315 current keys); the register grows between
  passes, and a later census re-derives a later basis.

## Re-price of the gap register (owner correction, fan-in)

The ≈89h total does not stand. The register priced families as
from-scratch authoring that are search-and-carry from the fixture
stores; the build-out's measured actuals correct the basis.
Eight build-out lanes (R1, R2, R3, X, T, E1, E2, N) each landed
in single passes of roughly 15–60 minutes including venue gates
(≈6h combined), the fan-in and its cures ≈2h, the fan-in
completion lane ≈1.5h: **≈9–10h actual against ≈89h priced**.
The overprice's mechanism: extraction priced as authoring, and
machinery acts priced at greenfield rates. Verdicts below are
the re-measurement's (`census/step6-remeasurement.md`, run
`deriv-gen2-greenfield-step6-remeasure6-20261206-20261207T001619Z`).

Closed at the actuals above, their priced figures retired:
**G-1** (E1; F2 15/15, F15/F17/F21 state sides stand — its F19
residue re-prices below as a stock act), **G-2** (E1; F22/F23
full), **G-3** (E1; F20 16/16), **G-4** (E2 derivation cure;
F3's whole residue is attestation-bound — EQ dedesignation
Q4a and the IR pre2001 carrier absence), **G-11** (X; F15
15/16), **G-13** (E2; G1 4/4, gen × change refusal stands
attestation-bound), **G-15** (E2 + R3; the panel runs natively),
**G-16** (E2 seam-aware assembly; collapsed forms zero
occurrences), **G-18** (N attribution + fan-in cure 4 + the M4
tier in the harness; N5 zero hits, 88 tier-covered). Priced
43h of the 89h closes here.

Standing open, re-priced on the fixtures-first basis:
**G-5 residue** (FX mention, 4 cells) 1h · **G-6 build part**
(conjunction proof machinery; the position-side carriers are
attestation-named and carry no price) 3h · **G-7 residue**
(not-designated reachability, 6 cells) 1h · **G-8** (NPNS era
carriers, F12 0/4) 2h · **G-9 residue** (AOCI pre2001 routes)
2h · **G-10 residue** (3 cells) 1h · **G-12** (F7 provenance
tagging only — the carriers stand; re-priced 3h → 1h) ·
**G-14** (archetype subject forms) 2h · **G-17 residue**
(recurrence: stock breadth is spent at +187 records and the
bar stands unmet at 0.522 on the native panel; the remaining
act is a panel draw-diversity mechanism, re-priced 20h → 6h) ·
**G-19 residue** (the EQ issuer tail: BCF, CODES, PRIDES
settlement placed-and-named) 2h · **F19 stance stock** (IR/FX/
CP carriers; the G-1 residue as a data act) 3h.
**Standing total ≈24h re-priced**, attestation-bound parts
excluded by the standing convention. The corrected register
total is therefore ≈10h actual (closed) + ≈24h standing,
against the ≈89h first stated.
