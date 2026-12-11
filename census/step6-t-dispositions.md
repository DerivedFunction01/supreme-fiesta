# Step-6 lane T — tail-true missing carriers: dispositions

Findings first. Of the seven named-missing carriers, three already
stood in stock as attested records and their gaps are reachability,
each with a distinct mechanism; two were cured by data acts in this
lane (the CP costless-collar text form authored new; the
NI-hedge CCIRS form made true by pinning); one stood in stock in
both its attested forms with one form's slots unbindable on its only
render path (cured in data); one was stocked in its designed form
(the M12 mechanism values on the generic option composition). Two
reachability blockers are code properties outside this lane's files
and are named below as scope exceptions for the fan-in; no record
was regrounded or relabeled to route around them. Nothing was
invented: every authored form is reviewed extraction from a named
source.

Verification: loaders + `validate_all()` over the whole tree —
**0 findings**. Generation smokes per carrier are stated with each
disposition (production path = `generator2.generate`; record-level
proofs go through `sections.render_leg` / `engine.render` over the
full production index). No venue gate (the step-6 union gates at
fan-in); pytest is not installed on the agent VM.

Sources searched first-hand: local-main over the venue forwarder,
the acct-cik clone at HEAD `ad0a762c` —
old2 (`main/old/old2/generator2.py` + `defs/*`), the tagger-side
records (`main/database_filter/defs/*`), the alt
(`main/old/bert/template/other.py` — business-description lists, no
derivative prose); plus the program's mined records
(`census/mined-templates-{ir,fx,cp,cr,eq}.md`), the step-1 census
(`census/generator2-redo-census.md` §3), the register, and the
standing stock.

## 1. CODES (contingent convertible securities) — attested-and-authored (already in stock); renders

`eq-iss-codes-embedded` (`templates/eq/issuer.json`, mined
T10, fas133, grounds `eq.issuer` per R-B2/R-D6 — issuer-side, the
filing's own form) stood in stock. The measurement's zero is a
corpus-composition artifact, with two named causes: (a) the
record's list slot (`multi-class-conjunction`) demands at least two
standing placed positions, which the measurement's capped panel and
probe draws rarely combine with an EQ issued-side HOLD leg in the
record's single era; (b) requirements-first draws can never render
any `eq.issuer` record (see the scope exception under carrier 2).
Smoke: candidate for a HOLD/EQ/prides leg at standing_pairs ≥ 2;
rendered on the production path persona-first — 5 renders in 200
fas133 specimens under the measurement persona form, 11 in 800 in
the wider diagnostic — naming the contingent convertible
securities form. No data change: narrowing the list slot to widen
reachability would falsify the attested T10 prose.

## 2. Convertible hedge/warrant overlay — attested-and-authored (already in stock); reachability blocked outside this lane's files

`eq-iss-overlay` (`templates/eq/issuer.json`, mined T14, fas161,
realizes INITIATE, grounds `eq.issuer`) stood in stock and is a
live candidate: it stands in the INITIATE/EQ/warrant candidate
pool (3 records) and renders cleanly through `sections.render_leg`
— "In connection with the issuance of our convertible notes, we
purchased a call option covering 39,977,740 shares … Concurrently,
we sold warrants to purchase shares … exercisable only after the
maturity of the notes."

**Scope exception (composer, code):** no production path issues a
leg this record can serve. Persona-first projection makes the main
leg INITIATE only when the class's HOLD availability is empty
(never for EQ), and its extra legs are never INITIATE;
requirements-first derivation does issue INITIATE legs but
`composer.assemble` populates `issuer_instruments` only from the
persona-first projection, so `issuer_side` is false for every
requirements-first leg and every `eq.issuer`-grounded record is
filtered out. The cure is a composer act (project the issued-side
compositions on the derivation path, as the persona path does),
not a data act: adding HOLD to the record's realizes would
mislabel an issuance narrative as a holding form. The same block
binds every issuer record on the requirements-first path and is
part of carrier 1's corpus story.

## 3. PRIDES settlement — attested-and-authored (already in stock); reachability blocked outside this lane's files

`eq-iss-prides-settlement` (`templates/eq/issuer.json`, mined T5,
fas133, realizes EXIT, grounds `eq.issuer`) stood in stock. Record
soundness proved by direct `engine.render`: "41,803,225 shares of
common stock were issued in 2005 related to the settlement of
purchase contracts issued in conjunction with the Premium Income
Equity Securities financing."

**Scope exception (sections, code):**
`sections._GROUNDS_BY_KIND[EXIT]` is `("EXITED_YE",)` — the only
kind whose grounds tuple omits `"eq.issuer"` — so an EXIT leg's
candidate pool structurally excludes the issuer family's EXIT
records, although the family's documented discipline (step-6 EQ
dispositions, on the T5 precedent) carries issuer EXIT legs under
`eq.issuer` grounds. The cure is the one-line grounds-table act in
`sections.py`, outside this lane's data files. Regrounding the
record to `EXITED_YE` was refused here: it would break the family
discipline and, for the sibling records that pin no instrument
(`eq-iss-embedded-settled`, `eq-iss-embedded-past-settled` — same
grounds, same exclusion, named here so the cure covers all
three), would let issuer settlement prose render over any EQ exit
leg. The EXIT pool for a prides leg today is the AOCI-residue
record and two swap event records.

## 4. Costless-collar text form (CP) — attested-and-authored (new record)

Attested first-hand in the mined record: mined-templates-cp T4
(FY2000 10-K, fixture-pre2001; the accession id stands in the
mined record itself) —
"{Company} entered into several {commodity} costless collars (put
and call options) and {commodity} basis swaps to correlate the
{exchange}-based costless collars back to the various index
delivery points…". Old2 carries no costless/zero-cost form (grep
over `defs/` + `generator2.py`: no hits); the tagger attests the
sibling form "zero-cost collar" as a STRICT trading term
(`trading_regex.py` test cases). In stock, "costless" survived
only in the CP tables family (section-excluded) and in the
fas133 compound cell; the standing `act-collar-basis-pair` drops
the word and the construction.

Authored: `act-costless-collar-basis-pair` in
`templates/cp/activity.json` — the full T4 entry prose, INITIATE,
pre2001 (the specimen's era), grounds `ACTIVE_YE`. The basis-swap
slot is an entity pin on `commodity_basis_swap` (the composition
the step-4 CP lane found missing and a later lane stocked,
pre2001-only — era-exact), so the record is a candidate only for
basis-swap legs; the collar rides as the attested fixed phrase
(SPECIMEN_LITERAL — the wording is the priced object). The
production-share sentence of T4 is not carried: it stands as the
step-4 CP lane's named gap 3 (no slot home for a hedged-share
percentage) and is not forced here. The tabled tail of T4 already
stands as `tab-collar-open-caption`.

Companion act: `entities/instruments/cp.json` gains the pre2001
compound cell (costless × commodity collar, attestation
mined-templates-cp T4) beside the standing fas133 cell, so the
crossing is attested in the era the specimen attests.

Smoke: renders through `render_leg` on a pre2001
INITIATE/CP/commodity_basis_swap leg ("we entered into several
West Texas Intermediate crude oil costless collars (put and call
options) and electricity basis swap to correlate the Chicago
Mercantile Exchange-based costless collars back to the various
index delivery points where our West Texas Intermediate crude oil
is produced") and on the production path — 20 renders in 150
requirements-first INITIATE specimens (pre2001).

## 5. Net-investment-hedge CCIRS form — attested-and-authored (in stock; made true by pinning)

Attested: mined-templates-fx T20 (FY2023 capture — fixed-to-fixed
CCIRS designated as a net investment hedge, the priced R-B1 v3
configuration, double grounding declared on the `ccirs` record per
R-B1); the tagger carries "net investment hedges?" / "hedges of
the net investment" as FX-specific phrases
(`derivative_regex.py` fixed phrases); old2's only NI material is
table machinery grouping FX instruments under the hedge type (no
CCIRS prose form).

The carrier `fx_pos_ccirs_fixed_fixed_framed`
(`templates/fx/positions.json`, fas161 + offsetting_asu as the
step-4 lane set them) stood in stock and rendered often — but its
instrument slot was an unbound state `position_form` fill, so the
fixed-to-fixed NI-hedge prose rendered over whatever FX instrument
the leg had placed (observed over a currency collar, an NDF, and a
deal-contingent forward): the CCIRS form never truthfully
occurred. Cure, in the record: the instrument slot is now an
entity pin on the `ccirs` composition (the
`pos_nondesignated_pair_ccirs` form), so the record is a candidate
only for CCIRS legs and its fill names a CCIRS surface form. The
same defect and cure were applied to the family's two sibling
records (`fx_pos_ccirs_floating`,
`fx_pos_ccirs_fixed_fixed_unframed`) — one mechanism, one family,
named here rather than left standing. Residual, named for the
fan-in: no configuration seam exists in the machinery, so the
framed record's fixed-to-fixed prose is not bound to the drawn
CCIRS configuration; binding record to configuration is a
foundations act, not a data act.

Smoke: candidate-pool proof (absent from NDF and
currency-forward HOLD pools; present in the CCIRS HOLD pool) and
production renders — 2 in 240 fas161/offsetting specimens under
the measurement persona form, every render naming a CCIRS surface
form beside the net-investment prose (pre-cure renders in the same
form: 56 in 600, over arbitrary instruments).

## 6. Interest-rate spread as context — attested-and-authored (in stock; one form's slots cured)

The instrument exclusion stands untouched (`interest_rate_spread`
unrepresentable; the inventory refusal and its test pin verified
in the smoke). The literal phrase "interest rate spread" as prose
is attested in **no** source searched — acct-cik full tree
(.py/.md), the tagger defs, the mined records — and stays absent.
The attested context forms are the two the step-1 census names
("the spread context on an attested IR composition is a different,
attested thing"):

- Facility pricing (mined IR T2, FY1996): `ctx_facility_pricing`
  (`templates/ir/context.json`, MENTION) — index-plus-spread in the
  underlying's pricing role, no position claimed. **Defect found:**
  its spread slots were state `notional` fills, which bind only
  from a placed leg's facts; a MENTION leg never carries facts, so
  the record raised `UnresolvedReference` on its only render path
  (the G-15 defect class). Cured in data: the spread slots are now
  amounts-array fills under a new `spread` amount context
  (percent scale, 1–8) — **scope exception named:** `arrays/
  amounts.json` extended by one entry, on the tables lane's
  header-arrays precedent; quantity parameters are array-kind
  data. Smoke: renders on a MENTION/IR/pre2001 leg — "The
  revolving loan carries an interest rate equal to the lower of
  prime rate plus 1%, or the prime rate rate plus 2%." (The
  "prime rate rate" doubling is the standing record's fixed text
  against an index fill, a seam-class item for G-16, not this
  lane's.)
- Spread on an attested composition (mined IR T19, FY2022):
  `pos_layered_coverage` (offsetting_asu, pinned to
  `interest_rate_swap`) — "plus the applicable spread" over the
  swap position; renders on the production path (4 in 600
  fas161/offsetting specimens) and through `render_leg`.
  `evt_early_settlement_swap` carries the same context in its
  "based on {index} plus a spread" clause.

## 7. Cross-class exotic mechanisms — attested-and-authored (stocked in the designed form)

Attested as combination forms, never as standalone instruments:
the tagger grid's TRADING_OPTION compound family
(`derivatives_core.py`) joins lookback, barrier, binary, digital,
knock-in/knock-out, and range-accrual over the OPTION base; the
trading test cases carry "barrier option" and "binary option" as
STRICT terms. Old2 and the alt carry no exotic prose (the alt's
hits are business-description lists). The step-1 census (matrix
M12) rules the form: combination-only context on compositions —
they describe a complex and never ground a class alone.

Stocked in exactly that form: `entities/instruments/generic.json`
— `generic_options` now declares `mechanisms: [barrier, binary,
digital, knock-in, knock-out, lookback, range accrual]` (the
inventory's M12 value set), its attestation extended to name the
grid family. The composition stays classless: a mechanism value
grounds nothing, per the spec §4.3 rule. Smoke is inventory-level
(the values are context values on a composition, not prose): the
record loads with all seven mechanisms and no class; the
guard pins hold — `interest_rate_spread` still refuses, and
`compound("barrier", "interest rate swap", IR, fas133)` still
raises `UnattestedCrossing` (the grid attests barrier over option
bases only; no cell was added over a swap head).

## Files changed

- `generator2/data/templates/fx/positions.json` — instrument slot
  of the three CCIRS records pinned to the `ccirs` composition
  (carrier 5).
- `generator2/data/templates/cp/activity.json` — new record
  `act-costless-collar-basis-pair` (carrier 4).
- `generator2/data/entities/instruments/cp.json` — pre2001
  costless × commodity collar compound cell (carrier 4).
- `generator2/data/templates/ir/context.json` —
  `ctx_facility_pricing` spread slots rebound to the amounts
  array (carrier 6).
- `generator2/data/arrays/amounts.json` — `spread` amount context
  added (carrier 6; scope exception named above).
- `generator2/data/entities/instruments/generic.json` —
  `generic_options` mechanisms declared (carrier 7).
- `census/step6-t-dispositions.md` — this record.

## Scope exceptions carried to the fan-in (code, not data)

1. `composer.assemble` never projects `issuer_instruments` on the
   requirements-first path — every `eq.issuer` record is
   unreachable there (carriers 1–2).
2. Persona-first projection issues INITIATE legs only against an
   empty HOLD pool — INITIATE-only issuer carriers (carrier 2)
   have no persona-path leg either.
3. `sections._GROUNDS_BY_KIND[EXIT]` omits `"eq.issuer"` — the
   issuer family's three EXIT records are unreachable (carrier 3).
4. No record-to-configuration seam exists for the CCIRS records
   (carrier 5 residual).
