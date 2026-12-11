# R-3 combination census — the instrument combination generator

## Findings

- The register's premise holds: the machinery was never the gap. The
  compound seam (`Inventory.compound`) crosses a modifier with a head
  only where a compound cell attests the pairing for class and era,
  and the stock carried 9 cells. The gap was breadth. This act fills
  16 attested cells; the stock stands at 25 (IR 9, CP 6, EQ 4,
  FX 3, generic 3, CR 0, cross-class 0).
- Forward-starting × interest rate swap, the standing cell's family,
  attests in all four eras: the census adds pre2001, fas133 and
  fas161 specimens to the standing offsetting_asu cell. The standing
  inventory pin that held the pre2001 crossing refused was updated
  in this act (era discipline re-pinned on the cancelable crossing,
  which attests pre2001 only); the change is named on the pin's face.
- Credit carries no compound cells and gains none: its combinations
  stand as whole composition records (single-name CDS, first-to-
  default basket, insured CDS, credit-linked note), and the one
  combination form the census attested without a home — index CDS —
  is a composition gap, named below for the seat, not a cell.
- Two near-misses are named rather than filled: the overnight index
  swap attests in the corpus as a rate index and a glossary term,
  never as a held position; leveraged options attest denial-only.
  Both stand refused at the seam, pinned in the tests.
- One citation defect in standing stock, named for the seat below:
  the standing amortizing × interest rate swap (fas133) cell's cited
  source does not carry the form. The cell is not touched by this
  act; narrowing standing stock is not the lane's act.
- One standing-stock render observation, named for the seat below:
  `eq-pos-menu-collar` draws its subject from an array slot, so its
  paradigm verb is not selected against the drawn subject ("the
  Company use"). Outside this lane's scope; no cell depends on it.

## The row's scope as read

Register row R-3: the instrument combination generator — old2
compounds instruments systematically (prefix × base type × suffix ×
placeholder components, DERIVATIVE_COMPONENTS); the greenfield
carries the machinery in attested form only (entity records declare
prefix axes; compound cells are attestation-bounded and
UnattestedCrossing refuses the rest) — breadth, not machinery, is
the gap. Act: combination-coverage extraction, fixtures-first census
of attested compound forms per class × era from the fixture stores,
cells filled to the attested breadth, naming grammar unchanged. 6h.

Cross-references, discharged:

- O-12 (CARRIED): the naming grammar's home is entities/instruments;
  no naming change in this act — every filled cell's modifier and
  head are the attested surfaces, hyphenated as the standing cells
  hyphenate.
- O-13 (CARRIED, cured form): compounded lists are a LIST slot form;
  no list was converted into a cell or a record in this act.
- O-14 (DROPPED): common-suffix distribution is a falsepos trap,
  never a position form; nothing in this act distributes a modifier
  over a list — each cell is a single modifier × head pairing.
- V-5 / V-23 (CARRIED): cross-class cooccurrence and NEAR-pair
  realization ride their own machinery; no cell in this act crosses
  classes except where the cell's own class field carries the
  discipline on its face (the generic_options cells, whose record is
  classless by construction and whose cells declare ir / fx).

Boundary held, per the R-1 census and the spec: a menu enumerates a
class's placed instruments through a LIST slot; a compound cell is a
name-level pairing on one composition record. Pairings carried by
their own composition record are not also cells (cross-currency
swap in all eras, non-deliverable forward, participating forward,
the credit records above, variable-to-variable × interest rate swap
— carried by the basis_swap composition's conversion statement).

## Base state

Worktree `gen2/greenfield` at `60ae83d81` (the R-1 check-off
commit), tree clean, verified before building. Standing stock at
base: 45 compositions, 9 compound cells, `validate_all()` zero
findings. Attestation standard applied throughout, the standing
cells' own: the filer carries the form as its own instrument — held,
written, entered, tabled as a position, or menued as used. Below
the line, no cell: permission ("may enter into"), glossary-only,
denial-only, index-only, and leg-description attestations.

## Sources

Fixtures-first, in the register's order:

1. S6 mined templates, all five class files read in full (the main
   checkout's `census/mined-templates-{ir,fx,cp,cr,eq}.md`).
2. The greenfield stock's own combination-carrying records: a
   structured census over `generator2/data/templates/**` and
   `intents/**` (record id, eras, grounds, realizes, provenance per
   compound-carrying record).
3. S7 local fixture stores: full-text pair extraction over both
   sqlite stores (937 cases: pre2001 487, post2001 450; bodies are
   zstd blobs, decoded in-process), 939 candidate modifier × head
   pair hits, every candidate group read in context first-hand
   before disposition.

Accession specifics for the S7 specimens cited in this census
stand in the workspace scratch record
ir99-research/r3-combination-specifics.md, keyed by cell
(record, modifier, head, class, era) and, for the exclusion
specimens, by their named form; the census, the entity evidence
strings, and the test comments cite by source, fiscal year, and
attested content.

Census bound, named: the 1,972-case `store/filings/` sweep was
attempted twice and did not complete at this machine's rate; the
attested breadth above is bounded by the mined corpus, the stock,
and the 937-case stores. The venue route is the named remainder for
any wider sweep. No acct-cik read was needed (the R-1 precedent
form); no automated regex-stripping was used at intake — extraction
produced candidates only, every disposition is a reviewed read.

## The cells filled (16)

On `interest_rate_swap` (ir.json):

| Modifier | Era | Evidence |
|---|---|---|
| forward-starting | pre2001 | S7 fixture stores (FY2000, swaps entered to hedge future debt issuance); second specimen (FY2000) |
| forward-starting | fas133 | S7 fixture stores (FY2003, forward starting receive/pay-fixed swaps in the held table); second specimen (FY2002) |
| forward-starting | fas161 | S7 fixture stores (FY2012, five swaps entered); second specimen (FY2010) |
| cancelable | pre2001 | S7 fixture stores (FY2000, entered; counterparties' cancellation options exercised) |
| leveraged | pre2001 | S7 fixture stores (FY1999) + (FY2000), settlement gain stated — one registrant, two filings; breadth noted as such |

On `interest_rate_cap` (ir.json): index-amortizing × pre2001 — S7
fixture stores (FY1996, three written index-amortizing cap
agreements outstanding). The modifier is the exact attested form;
plain amortizing × cap is unattested and was not generalized.

On `interest_rate_collar` (ir.json): zero-cost × pre2001 — S7
fixture stores (FY1996, held collars with percentage ceiling
and floor rates; the percentage denomination is decisive for the
rate collar against the same filing's metals collars).

On `generic_options` (generic.json; cells carry their own class):
forward-starting × options, ir, fas133 — S7 fixture stores
(FY2003, embedded-derivative table line); forward-starting ×
options, ir, fas161 — S7 fixture stores (FY2010, same line);
cross-currency × options, fx, pre2001 — S7 fixture stores
(FY1996, held cross-currency option and forward position).

On `commodity_collar` (cp.json): three-way × fas161 — S6
mined-templates-cp T12 (FY2012); zero-cost ×
pre2001 — S7 fixture stores (FY1996, non-ferrous metals) +
(FY2000, oil and gas); zero-cost ×
offsetting_asu — S7 fixture stores (FY2016).

On `currency_collar` (fx.json): zero-cost × fas161 — S7
fixture stores (FY2012, the filing's FX programme menu);
zero-cost × offsetting_asu — S7 fixture stores (FY2019,
programme attestation).

On `equity_collar` (eq.json): zero-cost × fas133 — S7
fixture stores (FY2007, collar over the Sprint Nextel share
investment, terminated on the shares' sale).

Named asymmetry: the template record `act-three-way-inputs` claims
eras [fas161, offsetting_asu], but offsetting_asu carries no
three-way specimen in the local corpus, so no offsetting_asu cell
was filled; the template record's era claim is not this lane's to
narrow. Cells and template eras are separate axes throughout (the
IR forward-starting template records claim [fas133, fas161,
offsetting_asu] on a FY2019 specimen; the cells now attest fas133
and fas161 by specimen and pre2001 where no template record claims
the era — no contradiction).

## Exclusions, each with its reason

- Record-carried, not cells: cross-currency × swap, all eras (the
  CCIRS record's surfaces, including cross-currency basis swap);
  non-deliverable forward (the NDF record); participating forward
  (record; fas133 specimen (FY2008) confirms);
  single-name / first-to-default / insured CDS and credit-linked
  note (records); variable-to-variable × interest rate swap
  (pre2001, FY1999 specimen — carried by the basis_swap
  composition).
- Below the attestation line: overnight index swap (index and
  glossary attestations, plus permission; no held position — the
  named near-miss, filled by a future pass with a held specimen);
  leveraged × options (denial-only, AIG FY1996/97); constant
  maturity swap (an index designation in swaption table footnotes
  in this corpus — an index lives on the rates underlying axis,
  outside the cell act).
- Leg and side descriptors, not name compounds: payer / receiver ×
  swaps; pay-fixed / receive-fixed (the forward-starting table rows
  ride the fas133 cell's form).
- Decomposition description, not a held composition: zero-premium ×
  interest rate options (FY2023 — the collar's
  legs described; the collar cells carry the economics).
- Product-name attestation, not the general form: forward-starting
  × Floor Income Contracts (SLMA FY2002 — one
  issuer's named product; does not license a floor cell).
- Hedged-item and non-derivative senses (the modifier inventory's
  noise floor, spot-verified in context): amortizing / extendible /
  callable / putable × notes and funding agreements; cancelable ×
  leases and commercial agreements; callable CDs as a funding leg;
  "plain vanilla options" as employee stock options (SAB 107
  prose); participating × agreements and insurance; two-way ×
  contracts; digital × distribution and medical senses (no
  derivative digital-option name attests in this corpus); barrier ×
  structured notes (mechanism carriage stands on generic_options);
  inverse floaters (structured notes); forward-starting × reverse
  repurchase agreements (repo start dates).
- Unattested as name forms in the corpus, named not manufactured:
  accreting, bermudian, step-up / step-down × heads, extendable ×
  swap, quanto, dual-currency, nth-to-default, settled-form × heads
  (settlement rides the settlement stock), knock-in / knock-out /
  barrier / digital / binary × derivative heads as names
  (mechanisms stand on generic_options).

## Named findings for the seat

1. Citation defect (standing cell untouched): the standing
   {amortizing × interest rate swap, fas133} cell cites "S6
   mined-templates-ir: amortizing forms", but the current mined IR
   record carries no amortizing instrument form, and the 937-case
   local corpus attests no "amortizing swap" name form (amortizing
   × cap and × notes only). The form's likely true provenance is
   the S4 pools. Disposition is the seat's.
2. Record gap (outside the cell act): index CDS — mined-templates-cr
   T19 (FY2010) attests "credit derivative index CDS" as a held
   form; no index-CDS composition exists in the stock, and an
   {index × credit default swap} cell on the single-name record
   would misclass the form. The seam refuses the pairing, pinned in
   the tests.
3. Render observation (outside this lane's scope):
   `eq-pos-menu-collar` (eq/positions) draws its subject from an
   array slot; under a drawn "the Company" subject its paradigm verb
   renders the base form ("the Company use a no-cost … collar").
   The R-2 mechanism governs state-subject records; this record's
   subject carriage predates it. No R-3 cell or test depends on the
   record.

## Verification

- `validate_all()` over the filled stock: zero findings.
- Scoped pre-check (local, scratch venv): test_combinations.py +
  test_inventory.py + test_validate.py — 60 passed. The new test
  file pins: every cell in the stock crosses at the seam; the
  breadth count with its arithmetic on the pin's face (25 = 9
  standing + 16 filled, per-record counts stated); each filled cell
  crosses with its specimen cited; seven era refusals; nine named
  non-cells refusing with their reasons in comments (mechanism,
  record gap, cross-class bleed, wrong head, composition-carried,
  product name, descriptor, side descriptor, the OIS near-miss);
  three carrier renders (the costless collar carrier placed and
  agreeing under both persona subjects through the R-2 mechanism;
  the forward-starting options carrier placed under both subject
  draws; the collared ASR carrier rendered through a leg render
  with its state carried by the placed leg's facts).
- The standing inventory pin's era-refusal leg moved (named above);
  its barrier refusal is unchanged.
- Venue gate: run id and verdict recorded on register row R-3 at
  check-off.
