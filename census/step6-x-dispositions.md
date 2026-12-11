# Step 6 — Lane X dispositions (embedded-carrier extraction, F15)

Scope: gap-register act G-11's stock side — the embedded/bifurcation
carriers for F15's 16 cells (`census/step6-coverage-measurement.md`:
F15 0/16 at measurement; the BCF carrier renders in the corpus but
its cells do not prove on the persona path). Sources read first-hand
this pass: the acct-cik tree on local-main over the venue forwarder
(`main/old/bert/template/w_emb.py` read in full; the tagger defs
`ir_regex.py`, `eq_regex.py`, `gen_regex.py`, `exclusion_regex.py`,
`prefiltered_lib.py`, `defs/old/derivative_regex.py`), the register
(`RULES.md` R-B7, `FEATURES.md` `<class>.embedded`, and the
`knowns.csv` embedded payload values per class × era, extracted with
the coverage census's own `present()` rule), and
`census/mined-templates-cr.md` T23 / `mined-templates-eq.md` T10.
Reviewed extraction only; no automated regex-stripping anywhere.

**Result: 26 records authored; F15 proves 16/16 on the persona
path** under the measurement harness's own seed scheme (36
persona-first draws per class × era, `BASE_SEED` + 7000 offsets),
replicated exactly. Baseline on the stock as this lane received it:
3/16 (the EQ fas133+ cells, via the step-6 top-up's `w_emb` issuer
carriers). Loaders load 712 templates (686 + 26);
`validate_all()` over the whole tree returns **zero findings**.

## The proof standard, and what a carrier had to be

A cell proves when a persona-first draw for its class × era renders
a record whose id or skeleton carries "embedded"/"bifurc". On the
production path a persona leg renders exactly one record drawn
uniformly from `sections.candidates` for the leg's kind, so a
carrier must (i) home in the class's own scope (shared-scope records
are candidates only for GEN legs — the standing
`sh_cls_no_bifurcation` can never prove an F15 cell), (ii) realize
HOLD with grounds ACTIVE_YE (or `eq.issuer` on an issuer-side leg),
(iii) carry no entity slot pinning a composition other than the
leg's, and (iv) carry no list slot (a list slot demands
standing_pairs ≥ 2, which single-class persona draws rarely reach).
Every carrier below meets all four; era ranges are priced per
record from its specimen, never defaulted.

## Records authored, per home

Standing scope (no exception): `templates/eq/issuer.json`,
`templates/shared/classification.json`. Scope exceptions, named per
the brief's class-home rule (step-4 tables precedent): the four
class positions files — an embedded FX/CP/IR/CR feature classes by
its underlying under R-B15 / R-B7's bifurcated limb, so its carrier
homes in that class's positions family, not in eq/ or shared/.

### IR — `templates/ir/positions.json` (+9, ACTIVE_YE, HOLD)

| Record | Eras | Source |
|---|---|---|
| `pos_embedded_written_option` | pre2001 | register specimen, Reed Elsevier FY1997: a swap contract containing an embedded written interest rate option |
| `pos_embedded_cap_floor_feature` | pre2001 | tagger defs `ir_regex` embedded cap/floor logic: a debt host containing rate cap/floor features |
| `pos_embedded_identified` | fas133, fas161, offsetting_asu | bert `w_emb` embedded_identification, typed to the debt host |
| `pos_embedded_bifurcated_carried` | fas133, fas161, offsetting_asu | bert `w_emb` embedded_identification (bifurcated, recorded separately at fair value) |
| `pos_embedded_reset_features` | fas133, fas161, offsetting_asu | bert `w_emb` embedded_type_descriptions × embedded_types (interest rate reset features — the EQ lane's routed cross-class fill) |
| `pos_embedded_modco_bifurcated` | fas133 | register specimen FY2005: modco agreements, interest on funds withheld by reference to a pool of fixed maturity securities |
| `pos_embedded_forward_starting_options` | fas161 | register specimen: bifurcated forward-starting options embedded in issued life and annuity contracts |
| `pos_embedded_reinsurance_premium` | offsetting_asu | register specimen: Eagle Re XOL agreements, premium varying with one-month SOFR plus a constant spread |
| `pos_embedded_prepayment_feature` | offsetting_asu | register specimen: PGC senior secured notes' mandatory prepayment feature, bifurcated under ASC 815, carried at fair value through interest expense |

### FX — `templates/fx/positions.json` (+5, ACTIVE_YE, HOLD)

| Record | Eras | Source |
|---|---|---|
| `fx_pos_embedded_commercial_contracts` | fas133, fas161, offsetting_asu | bert `w_emb` embedded_fx_identification (payments indexed to foreign currency exchange rates) — the EQ lane's routed list |
| `fx_pos_embedded_bifurcated_carried` | fas133, fas161, offsetting_asu | register specimen FY2005: bifurcated embedded currency derivatives carried at fair value |
| `fx_pos_embedded_structured_note` | fas161, offsetting_asu | register specimen FY2011: derivative component of capital-protected index-linked notes, classed by the filer as foreign exchange contracts |
| `fx_pos_embedded_lease` | fas161 | register specimen FY2011: embedded derivatives in USD-denominated / ruble-payable headquarters leases (landlord's USD-depreciation protection) |
| `fx_pos_embedded_currency_mismatch` | fas133 | bert `w_emb` embedded_fx_identification (bifurcation required due to currency mismatches) |

### CP — `templates/cp/positions.json` (+4, ACTIVE_YE, HOLD)

| Record | Eras | Source |
|---|---|---|
| `pos-embedded-provisional-pricing` | fas161, offsetting_asu | register specimens: provisionally priced copper/gold sales and purchase contracts (FY2012); concentrate trade receivables (EX-99.2) |
| `pos-embedded-park-and-loan` | fas161 | register specimen: NJR FY2012 park-and-loan gas-borrowing embedded derivative, accounted for as a forward sale of the borrowed gas (R-B7's own specimen) |
| `pos-embedded-commodity-escalation` | fas161, offsetting_asu | bert `w_emb` embedded_type_descriptions × embedded_types (commodity price escalation clauses — routed cross-class fill) |
| `pos-embedded-precious-metals-hybrid` | offsetting_asu | register specimen: bifurcated commodity forward embedded in unallocated precious metals hybrid instruments |

### CR — `templates/cr/positions.json` (+5, ACTIVE_YE, HOLD)

| Record | Eras | Source |
|---|---|---|
| `cr_pos_embedded_basket_structured` | fas133 | register specimen FY2008: basket CDS embedded in structured securities (trust-preferred CDO / structured notes), bifurcated in substance |
| `cr_pos_embedded_modco_treaties` | fas133 | register specimen FY2006 (Issue B36): embedded derivatives bifurcated from funds-withheld / modco treaties, total-return-swap-like, fair value tied to credit spreads |
| `cr_pos_embedded_synthetic_cdo` | fas161 | register specimen FY2010: bifurcated CDS embedded in synthetic CDOs (ASU 2010-11 adoption) |
| `cr_pos_embedded_securitized_interests` | fas161, offsetting_asu | mined-templates-cr T23: embedded credit derivatives in interests in securitized financial assets, bifurcated unless created solely by subordination |
| `cr_pos_embedded_term_loan_call` | offsetting_asu | register specimen: bifurcated embedded call option in the firm's term loan, exercisable by the lender on an event of default |

### EQ — `templates/eq/issuer.json` (+2, grounds `eq.issuer`)

| Record | Eras | Realizes | Source |
|---|---|---|---|
| `eq-iss-embedded-annuity-adoption` | pre2001 | INITIATE, HOLD | register specimen: GAFRI FY2000 — equity-based component of equity-indexed fixed annuity contracts bifurcated under SFAS 133 on adoption (October 1, 2000), carried at fair value; the host is the firm's own issued annuity contracts (R-B7 carve-out) |
| `eq-iss-codes-embedded-clause` | fas133 | HOLD | mined-templates-eq T10: the CODES embedded clause standing alone — companion to `eq-iss-codes-embedded` (see isolation, below) |

The annuity record's INITIATE realization is load-bearing, not
decorative: in pre2001 the availability probe (which reads
candidates without the issuer-side flag) finds no HOLD candidate for
the issued compositions, so persona legs for them project as
INITIATE, and the carrier renders on that leg — 8 renders in the
cell's 36 seeds. Multi-realize (INITIATE, HOLD) follows the standing
activity records' precedent.

### Shared — `templates/shared/classification.json` (+1)

`sh_cls_ccr_conclusion` (all classes; fas133, fas161,
offsetting_asu; realizes none; grounds none) — bert `w_emb`
ccr_bifurcation_not_required: the embedded features are considered
clearly and closely related to the host contract, and accordingly
no separate derivative recognition is necessary. This is the
**not-bifurcated side of R-B7's gate**, homed beside the standing
`sh_cls_no_bifurcation`. No class denials record was authored for
the not-bifurcated side, on the build's grounds discipline (the
step-6 EQ lane's ruling, followed here): a clearly-and-closely-
related conclusion speaks of a host contract's features and grounds
no class state — a filing may hold freestanding positions in the
class while concluding its embedded features are CCR — so the
conclusion is classification/no-state prose, not class non-use.
The bifurcated side is the side that grounds class states, and it
is the side F15 measures.

## Cell proofs (final smoke, harness seed scheme)

All 16 cells PROVED. Embedded renders per cell in 36 draws:
ir/pre2001 12 (written_option 7, cap_floor 5) · ir/fas133 26 ·
ir/fas161 20 · ir/offsetting_asu 21 · fx/fas133 8 · fx/fas161 9 ·
fx/offsetting_asu 6 · cp/fas161 4 · cp/offsetting_asu 3 ·
cr/fas133 18 · cr/fas161 5 · cr/offsetting_asu 10 ·
eq/pre2001 8 (annuity-adoption) · eq/fas133 8 · eq/fas161 1 ·
eq/offsetting_asu 3 (the three EQ fas133+ cells prove via the
standing `w_emb` issuer carriers, as they already did at baseline).

Two authored carriers are stocked and candidate-verified in their
cells' HOLD pools at standing_pairs = 1 but drew zero times in the
36-seed sets — the measurement's own named cap limit (low-probability
draws sit below the caps): `pos-embedded-provisional-pricing`
(pools of 20–21; both its cells prove via sibling carriers) and
`eq-iss-codes-embedded-clause` (pools of 11–14).

## EQ cell-proof isolation for the two standing carriers (G-11)

Measured in isolation over the same 36 persona seeds per cell
(renders of the named record alone):

- `eq-iss-bcf-bifurcated` (eq/fas161): **0/36.** No candidacy
  defect — the record is in the fas161 warrant leg's HOLD pool
  (15 records); fas161 has a single issued composition of six, so
  ≈6 issuer-side draws meet a 1-in-15 pool share. No field of the
  record governs draw share, and its era (fas161, the T15
  specimen's) and form are the step-4 lane's priced calls — the
  isolation limit is named, not cured. Its cell proves via
  `eq-iss-embedded-fv-change`.
- `eq-iss-codes-embedded` (eq/fas133): **0/36.** Mechanism
  verified against `sections.candidates`: the record's list slot
  (`multi-class-conjunction`) admits it only at standing_pairs ≥ 2
  (pool 13 → 14 on the warrant leg when a second pair stands),
  which single-class persona draws reach only when the 35% extra
  leg fires, compounded by pool share. The list slot is intrinsic
  to the mined T10 inventory form and was not falsified. Cure
  authored instead: `eq-iss-codes-embedded-clause` carries T10's
  embedded clause without the list slot, restoring the form's
  candidacy on every issuer-side HOLD draw (candidate-verified at
  standing_pairs = 1; undrawn in the 36 seeds, per the cap limit
  above). Its cell proves via the `w_emb` carriers.

## Named non-carriers (attested, deliberately not authored)

- **CR credit-agreement embedded pair** (register specimen FY2016):
  the two bifurcated embedded derivatives in the firm's credit
  agreement carry non-class underlyings — a default contingency on
  the firm's own borrowing and a tax-deduction contingency — which
  under R-B7's outside-the-five-classes limb ground no class state.
  No CR carrier was built from them; the register records them as
  non-class positions.
- **ASU 2010-11 standards prose** (mined-templates-cr T23's
  pronouncement form): standards scope, realizes nothing, not a
  persona-path carrier. It remains unstocked in the standards tree
  (verified absent); the position-side form of the same guidance is
  carried as `cr_pos_embedded_securitized_interests`. Routed to the
  standards scope, named here so the routing is on a record.
- **EQ pre2001 second register row**: the cell's other embedded
  payload reads "0 hits" — an absent-form artifact that passes the
  census's `present()` head check. Only one attested EQ pre2001
  carrier form exists (GAFRI); no second was invented.
- **w_emb earnout lists**: contingent consideration's underlying
  is acquisition performance — no risk class (the EQ lane routed
  them to gen). Not F15 carriers.
- **Non-class underlyings generally** (revenue, contingency,
  change-of-control embedded forms in the register): recorded on
  row notes under R-B7, grounding no class; no carriers.

## Fixity licensing note

Register- and mined-specimen prose spans carry SPECIMEN_LITERAL
(the validator's license rule: a span carrying a conjugated verb,
an instrument form, or a subject form is licensed by
SPECIMEN_LITERAL or TERM_OF_ART — the specimens' wording is the
priced object); bert pool spans carry ATTESTED_ONLY, following the
step-6 EQ lane's form; "embedded derivative(s)" and the
pronouncement names stand as TERM_OF_ART under `rule:R-B7` /
`pronouncement:sfas-133`.

## Observed, out of scope

EQ pre2001 persona draws error in 10 of 36 seeds, before and after
this lane: `CategoryMismatch` — no record realizes INITIATE for the
`equity_collar` composition in pre2001 (the ACTIVE_YE INITIATE pool
is empty for that leg). A pre-existing EQ stock gap outside the
embedded family; the F15 cell proves on the surviving draws. Named
for the gap register; not cured here.

## Fan-in note

`generator2/tests/test_loaders.py` pins the loaded template count
at 686; the merged stock is now 712. The pin moves with the stock
at fan-in (the step-6 top-up fan-in's own precedent), as does the
count comment above it. This lane did not touch the test.
