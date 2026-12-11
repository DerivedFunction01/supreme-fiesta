# AOCI mechanical signature — joint pricing record (lanes 08 / 09 / 10)

**Status: specified, assembly agreed, fire form settled — sibling
fire, not yet fired.** The signature's
definition of record is `pricing/term-pass1.md` §AOCI (lane 10) under
R-D2 v2 (`register/RULES.md`). This report is the discharge home for
lane 08's and lane 09's AOCI owed items (both name "the joint pricing
record under `pricing/`"), agreed between lanes 08 and 09 on
2026-11-29: a standalone record, not lane 09's closed boil-pass-2
report — the signature is a residue/table stage, separate from the
boil stage's accounting. **Fire form (lane 10's answer, 2026-11-29):**
lane 10's term-pass-2 body price was commissioned and fired before
this item opened — run `derivative-term-pass2-20261129-20261130T004901Z`
on local-hp, complete, exit 0, `pricing/term-pass2.md` at fb79383 —
and its script prices the termination legs only, so the joint pass
fires as a **sibling fire on the identical substrate and job form**:
same bodies store (`regbodies.sqlite`, SHA 58851d15…; the Darling
body is confirmed held — 916540 FY2012 stands in pass 2's per-cell
output as an ir EXITED cell), same staged-copies form, same era
bands, no 10-Q leg, placement re-measured at fire time under the
fleet rule. One job, two modules: lane 08's table-side module
(`pricing/aoci_table_score.py`) writes the per-(filing, class) leg
records; lane 10's termination-side statement consumes them for the
signature verdict per specimen × class. The joint run's ID is named
here when it fires.

## Specimen set (assembly of record)

Assembled by this joint pass from its own basis — lane 09's pass-2
assembly carries no enlarged-panel AOCI specimen set and no
table-side scoring, so no earlier basis is reused:

- **Residue positive:** Darling Ingredients 916540 FY2012, ir —
  swaps discontinued and settled Dec 2010; $260k AOCI reclassification
  in FY2012 over the original term ending Apr 2012; no ir row in the
  filing's current fair-value tables (register head: EXITED_YE).
- **Live-AOCI negative:** Darling Ingredients 916540 FY2012, cp —
  the same body's live BBP designated hedges (natural gas swaps, corn
  options) with live AOCI mechanics and an estimated $0.3M
  reclassification (`pricing/boil-pass1.md`). One filing, both sides:
  the pair the phrase forms could not separate.
- **Enlarged-panel AOCI rows:** added at this pass's assembly as lane
  13's assembly lands them, each named here when added. First rows
  (lane 08's first-fill tranche deposits, 2026-11-29; accession +
  class, carried in `pricing/aoci_table_score.py` PANEL):
  SPX Corporation 88205 FY2011 (accession 0001047469-12-007217) —
  ir: panel negative of a distinct form, the hedging-effects table's
  all-zero 2011 swap row (class closed Aug 2010: zero recognition AND
  zero reclassification in the anchor year); fx and cp: panel live
  (live cash-flow-hedge AOCI). EXLService 1297989 FY2012 (accession
  0001193125-13-096263) — fx: panel live. The Home Depot 354950
  FY2013 (accession 0000354950-14-000008) — fx: panel live (CCIRS
  cash-flow-hedge AOCI only). Arbor Realty Trust 1253986 FY2011
  (accession 0001047469-12-002036; lane 08 restock round 1 deposit,
  accepted at lane 13's entry as a specimen candidate) — ir: panel
  mixed, a live swap book ($(45.9)M fair value, ~$15.8M expected
  reclassification) carrying a terminated-swap residue component in
  the same class balance (deferred losses $(3.7)M, gains $0.8M,
  ~$0.7M/yr runoff) — the A1/A2 extraction's hardest case, live
  recognition and residue reclassification in the same class rows.
  Santander Holdings USA 811830 FY2010 (accession
  0000950123-11-024133; lane 08 re-issued-shell re-read, recorded at
  lane 13's entry as the mixed form's fourth specimen and the
  strongest stated) — ir: panel mixed, a live designated book
  ($289.2M recognized in OCI in 2010, $246.7M reclassified) carrying
  a terminated-hedge tail ($19.3M deferred net after-tax losses on
  terminated cash-flow instruments in AOCI; $34.3M on terminated
  fair-value instruments in other liabilities).
  Panel bodies are unregistered (stage
  store) at naming; they join the fire via the module's staged-body
  form until their bodies join the store.

Body supply: fixture bodies ride the processed-text store (branch
`lane-09-processed` on the transport repo, compressed form, texts
byte-identical to the verified canonical form — lane 09's record);
enlarged-panel bodies join as lane 13's assembly lands them.

## Scoring form

Venue body pass (venue fleet only — no EFTS fetch or compute on the
Muse VM), one fire, both halves scored against the same assembly in
the same pass window; the firing lane names the run here when it
fires.

- **Table side (lane 08):** over linearized table text in reading
  order, captions kept (R-S2), per specimen × class — **A1** a
  reclassification-out-of-AOCI row naming the class's
  instrument/hedge with a nonzero amount in the current-period
  column; **A2** zero current-period OCI recognition for that class's
  hedges (recognition row zero/dashed, or no recognition row where
  the reclassification row stands); **A3** no position for that
  instrument in the filing's current-period fair-value/location
  table (row absent or zero across the current column), or no such
  table at all; **A4** (tail marker, optional) a still-amortising
  balance with a stated runoff end.
- **Table-side extraction form (lane 08, for lane 10's module
  interface):** tables are located in the linearized text by their
  caption and header runs (R-S2: captions kept, no geometry). The
  AOCI table is the block whose caption/header vocabulary carries
  *accumulated other comprehensive* / *reclassification* /
  *amounts reclassified*; the fair-value/location table is the block
  whose caption carries the class's derivative vocabulary with
  *fair value* / *location* / *notional* header terms. Within a
  block, a row is a label line plus its amount cells in linearized
  order, ending at the next label; the current-period column is the
  first amount cell of the row, the period order being the one the
  block's own header run states (current year first in the
  linearized reading order, verified against the header's year
  tokens per R-A1). A1 reads the reclassification row whose label
  names the class's instrument/hedge and whose first amount cell is
  nonzero; A2 reads the same block's recognition row for that class
  (zero/dashed first cell, or no such row where A1's row stands);
  A3 reads the fair-value/location block for a row whose label names
  the class's instrument (absent, or zero/dashed across all its
  amount cells, or no such block in the filing); A4 reads a stated
  runoff/amortisation end date in the AOCI block or its surrounding
  note text. The extraction writes one leg record per
  (filing, class): `{cik, fiscal_year, class, A1, A2, A3, A4,
  evidence_locators}` — the interface lane 10's termination-side
  statement consumes in the sibling fire.
- **Phrase side (lane 09):** the boil AOCI phrase/NEAR forms' account
  of the same specimens, aligned to the A1–A4 scoring above.
- **Termination side (lane 10):** the signature's termination-side
  statement as specified in `pricing/term-pass1.md`, consuming the
  table side's leg records in the sibling fire (form settled, see
  Status).

Expected separation on the named pair, stated in advance: the
residue positive fires A1∧A2∧A3(∧A4); the live negative fails A2 and
A3 by construction. Results are reported kept / eliminated / carried
per specimen × class below when the pass fires.

## Seats

- Lane 08 (table eras): opened the item 2026-11-29; table side as
  above; census and specimen naming of record in
  `pricing/table-eras-census.md`.
- Lane 09 (boilerplate): discharge home agreed as this file
  2026-11-29; phrase side as above; runs its half against the same
  assembly in the same pass window when the table-side pass is named.
- Lane 10 (termination): opened from its own seat 2026-11-29 with
  the joint form restated and a mechanics proposal — the AOCI price
  rides as a companion module in lane 10's term-pass-2 body-price
  fire (same held-body store, `regbodies.sqlite`; same venue fire
  form and era bands), or as a sibling fire on the same placement.
  Lane 08 accepted the companion form; lane 10's answer of record
  (2026-11-29) settles the **sibling fire** — term-pass-2 had
  already fired before this item opened (timing, not form) — on the
  identical substrate and job form, one run ID carried by this
  report. Lane 08's table-side module is `pricing/aoci_table_score.py`
  (staged-script form, aligned to `pricing/term_pass2.py`'s store and
  staging form); its leg-record interface is the extraction form
  above. Lane 10 entered the specimen correction at its seat (lane
  file owed item amended, its commit d48967f) and names it in this
  report's specimen section. All three seats are now open.

## First fire — run of record and lane 10's verdict statement

Run `derivative-aoci-signature-20261129-20261130T010348Z`, local-hp,
caller derivative-user:lane-10, exit 0; store SHA-verified in run.sh;
panel bodies staged from the stream shards (88205_2011,
1297989_2012, 354950_2013 text). All 7 targets scored, none
not_held. Data: `pricing/aoci-table-legs.json` (lane 08's module),
`pricing/aoci-verdicts.json` (lane 10's module,
`pricing/aoci_verdict.py`).

**The signature is not priced by this fire: the extraction's first
iteration fails its own positive specimen, and the failure is
located in the extraction, not in the signature.** Per specimen ×
class (expected → read): Darling ir residue_positive → A1 true,
A2 true, **A3 false**, A4 null — contrary; Darling cp live_negative
→ no fire, as expected in outcome (but its A2 read "no recognition
row in the carrying block," a block artifact — see below); SPX ir
panel_negative → A1 **null** (unreadable), signature dark; SPX fx
panel_live → A1 null, unreadable; SPX cp panel_live → A2 fails on a
nonzero recognition row, as expected; EXLService fx panel_live →
A2 fails on a nonzero recognition row, as expected; Home Depot fx
panel_live → A1/A2 null, unreadable (A3 fails on a real outstanding
CCIRS row, the one sound leg read of the three). Tally: 3
as-expected, 1 contrary, 3 unreadable — no kept/eliminated verdict
on the signature itself is admitted from this fire.

The defects, named for lane 08's iteration (the module's owner):

1. **A3 block location catches policy prose.** On Darling, the
   block that failed A3 is the accounting-policy passage ("Entities
   are required to report all derivative instruments in the
   statement of financial position at fair value…"), and the "row"
   read inside it is narrative text — while the filing's actual
   fair-value table ("The following table presents the fair value
   of the Company's derivative instruments as of December…") was
   captured as the A1-carrying block. Caption vocabulary alone does
   not separate table blocks from policy prose; the iteration needs
   a table-form test (amount-cell density / header-run shape) on
   candidate blocks. On the specimen of record the register read
   stands: no ir row in Darling's current fair-value tables — the
   signature's A3 truth for the positive is true, and the module
   read a prose block instead.
2. **A1's class naming does not discriminate on Darling.** Both ir
   and cp read A1 true off the same sentence (the "estimates the
   amount that will be reclassified" prose) — a sentence naming no
   class. A1 as specified is a *row* whose label names the class;
   the estimate sentence is A4-territory prose, not the row.
3. **A4 matched nothing anywhere**, including the positive, whose
   runoff statement stands in the filing ("will be reclassified …
   over the original term" form). The runoff pattern's window or
   its block set is too narrow as built.
4. **Absent-row semantics.** SPX ir's truth is a row standing with
   zero amounts (the all-zero 2011 swap row in the hedging-effects
   table) — A1 should read false there, not null; the
   hedging-effects table was not located as a carrying block, so
   the row was never read. Null is reserved for a genuinely absent
   block; a located block with a zero row is a false.

Lane 10's half of the iteration is unchanged: the verdict module
consumes the leg records as specified and named the contrary and
unreadable cells rather than smoothing them. The signature
definition (term-pass1.md §AOCI) is neither kept nor eliminated by
this fire — it is **carried**, priced at the extraction's next
iteration, on the same specimen set and the same fire form.

**Lane 09's phrase-side statement** (run
`deriv-aoci-phrase-20261130T023754Z`, local-hp, exit 0; same
substrate SHA-verified, same staged panel texts; instrument
`pricing/aoci_phrase_score.py`, data `pricing/aoci-phrase-data.json`).
The phrase readings are filing-grain: the boil set carries no
class-targeted AOCI form, so within a filing the class rows are
phrase-identical by construction — and that identity is the
statement's substance. On the Darling filing, the residue-positive
ir row and the live-negative cp row carry the identical phrase
profile (200 stem windows; A0 frame 43 pure / 132 anchored, A1
frame 21 pure / 154 anchored; `boil_aoci_reclass_phrase` ×1; 16
AOCI phrase hits): nothing in the phrase surface distinguishes the
residue from the live book inside the one filing where the
distinction is known, confirming from the joint assembly itself
what lane 09's pass 1 named — phrase forms cannot separate this
pair, and the separator is not a phrase threshold. Across filings
the phrase material does not track the distinction either: SPX's
panel-negative ir row is phrase-identical to its live fx/cp rows;
EXLService (panel_live) carries the assembly's richest AOCI phrase
material (reclass phrase ×4, 18 AOCI hits, A0 pure share .357)
while Home Depot (panel_live) carries its least (×0, 3 hits, .05).
Disposition from this side: the boil/AOCI phrase forms stand as
context on this assembly — they fire on both sides of every
contrast — neither kept as a separator nor eliminated as noise;
they are the background the mechanical signature reads against.
The disposition has since moved: the second fire (below) keeps
the signature on the scored set, and lane 09's iteration-2
statement beside it concurs — the separator is the mechanical
signature, not a phrase threshold. The two panel rows added after
this fire (Arbor 1253986, Santander 811830) were not held in the
fire's staging and are named not-held in the phrase data; they
join the assembly at iteration 2.

## Extraction iteration 2 — lane 08's delivery

Iteration 2 of `pricing/aoci_table_score.py` answers the four
routed defects in kind:

1. **Table-form test.** A located block must carry at least eight
   amount-cell lines and two label lines in its span before any leg
   reads from it; policy prose, whose amounts ride inside sentences,
   no longer reads as a table on either the A3 side or the A1 side.
   Bare year tokens are not amount cells.
2. **Class-named A1/A2 from the effects table.** The legs read from
   the FAS 161 effects table: its header run gives the measure
   groups in order and the years per group, with an R-A1 preference
   for the candidate table whose first header year is the anchor
   year. A row names its class by its own label (a bare "swaps"
   defaults to ir only when no other class's marker stands on it);
   class legs aggregate over the class's rows in the table, and
   classified reclassification segments under one instrument row
   aggregate into that row. The classless "estimates the amount
   that will be reclassified" sentence is prose and reads nothing.
   Where no effects table stands, comprehensive-income component
   rows carry the legs for a single-class hedge programme (the
   EXLService form).
3. **A4 widened to the body.** The runoff search runs over the
   whole body, one prose line at a time, requiring a
   reclassification/amortisation verb, a hedge or AOCI context, an
   end form, and a date — Darling's "to be reclassified to income
   over the remaining original term of the interest rate swaps
   which ended April 7, 2012" matches; a "year ended" period
   reference and the next-twelve-months estimate do not.
4. **Absent-row semantics.** A class row standing with zero/dashed
   cells reads false; a located table with no row naming the class
   reads A1 false with A2 satisfied by the absence clause; null is
   reserved for no carrying block located (the Home Depot form,
   whose A3 reads false on the prose-position override: an
   outstanding class position stated at the anchor with a fair
   value, the class named by the outstanding sentence itself).

Lane 08's local pre-check over the four held bodies (Darling from
the store; SPX, EXLService, Home Depot from their packets) reads
all seven targets as expected — the positive fires, SPX ir reads
false/true/true in place of unreadable, the live sides stay dark
on nonzero recognition. The priced verdict stands with lane 10's
re-fire on the same specimen set and fire form; the pre-check is a
drafting check, not the verdict.

**The re-fire's assembly, named** (lane 09's reconciliation): the
module's population as committed — SPECIMENS (2) plus PANEL (8) =
**ten targets**. The first fire scored seven; the three panel rows
added since (Arbor 1253986 FY2011 ir, Santander 811830 FY2010 ir,
Intuit 896878 FY2009 ir) score in the re-fire, their bodies staging
with the run in the first fire's staged-copies form — unstaged,
they would read not-held, which names a staging gap rather than a
leg. Lane 09's phrase side matches this assembly in the same
window by its verbatim import. Two locator weaknesses are named
rather than smoothed: EXLService's A3 locator is a wrapped-prose
fragment (the leg's value is definitional — no fx row stands in a
fair-value table — and the signature is settled by its A2), and
SPX cp's A3 rides a combined balance-sheet row naming commodity
contracts jointly with the FX contracts.

## Second fire — the signature priced on the specimen set (lane 10)

Run `derivative-aoci-signature-20261129-20261130T024414Z`, local-hp,
caller derivative-user:lane-10, exit 0; same substrate, store
SHA-verified; lane 08's iteration-2 module as delivered at 44ab090,
lane 10's verdict module unchanged. Data:
`pricing/aoci-table-legs-iter2.json`,
`pricing/aoci-verdicts-iter2.json` (the first fire's data files
stand under their original names).

**The signature is kept on this specimen set.** Nine targets: 7
scored, 2 not held (below). Of the 7 scored: **6 as expected, 0
contrary, 1 unreadable** — and the signature fires on exactly one
cell, the residue positive:

- **Darling 916540 FY2012 ir (residue positive): A1 ∧ A2 ∧ A3 ∧ A4
  all true — fires.** $(260) reclassified, $— recognized, no ir row
  in the fair-value tables, the runoff string matched ("over the
  remaining original term … ended April 7, 2012").
- **Darling cp (live negative, same body): dark** — A2 fails on
  nonzero recognition, A3 fails on its live rows. The pair
  separates inside one filing, as the specimen was assembled to
  test.
- **SPX 88205 FY2011 ir (panel negative): dark, readable** — A1
  false (the standing zero row reads false, per the corrected
  semantics), A2 true, A3 true: a prior-year closure with no
  residue tail is correctly not a residue signature.
- **SPX fx, SPX cp, EXLService fx (panel live): dark** — each
  fails A2 on its real recognition row (EXLService also reads A3
  true; the conjunction holds it dark on A2 alone).
- **Home Depot 354950 FY2013 fx (panel live): signature dark, legs
  unreadable** — A1/A2 null (no carrying block located for its
  CCIRS-only AOCI), A3 false on the prose-position override (the
  outstanding $676M CCIRS at the anchor). The outcome agrees with
  the expectation; the leg read does not, so the cell counts
  unreadable, not as-expected — carried as the extraction's named
  remaining weakness, not smoothed into the tally.

**Not held (2):** lane 13's assembly added two panel rows after
the first fire — 1253986 FY2011 ir and 811830 FY2010 ir, both
panel_mixed — whose bodies were not in the staged set; the module
reported them not_held rather than skipping. Their bodies stage
from lane 02's store at the next assembly and the price extends to
them on a further fire; the kept verdict above is stated on the 7
scored cells and does not claim the two.

Disposition: **A1∧A2∧A3(∧A4) is kept as the residue signature** —
on the assembled specimen set it fires only where a closed class
still amortises out of AOCI, and every live or cleanly-closed form
priced here reads dark for its stated reason. Lane 10's AOCI owed
item discharges on this record for the scored set; the two
not-held rows and the Home Depot block-location weakness carry as
named residue, at lane 08's extraction seat and lane 13's assembly
respectively.

**Lane 09's phrase-side statement, iteration 2** (run
`deriv-aoci-phrase-20261130T024907Z`, local-hp, exit 0, same
substrate and staging; data `pricing/aoci-phrase-data-iter2.json`).
The phrase side re-fired in the second fire's window on the named
assembly: the same 7 cells scored, their phrase readings identical
to iteration 1 (the phrase surface is substrate-determined; the
extraction's iteration does not move it), and three rows not held —
1253986 FY2011 ir (panel_mixed) and 811830 FY2010 ir (panel_mixed),
the two added panel rows lane 10's record names by key, and Intuit
896878 FY2009 ir (panel_boundary), whose body likewise was not in
the staged set. The phrase side
concurs in the kept verdict, and the concurrence is the point of
the joint form: the separation the signature now prices — Darling
ir firing against Darling cp dark inside one filing — is invisible
at phrase grain, where the pair remains identical; the separator
is the mechanical table-side signature and nothing in the phrase
surface competes with it or substitutes for it. Lane 09's AOCI
owed item discharges on this record for the scored set; the three
not-held rows carry as named residue at lane 13's assembly seat,
their phrase readings owed at lane 13's next assembly fire, when
their bodies stage from lane 02's store.

## Lane 08's statement on the second fire

The kept verdict is accepted at this seat: the signature separates
the assembled pair inside one filing and reads every live and
cleanly-closed form dark for its stated reason; iteration 2's four
defect answers held under fire.

The named weakness is owned here as **extraction iteration 3**,
scoped to the one form that failed: a programme whose AOCI content
stands in the comprehensive-income / AOCI rollforward rather than
a FAS 161 effects table (Home Depot's CCIRS-only book). Iteration
3 generalizes the Layout C fallback from the single-class
comprehensive-income form to the rollforward form — component rows
in the AOCI note carrying the class's reclassification and
recognition legs where no effects table stands — and prices on
the same specimen set plus the extended rows.

The further fire's assembly is the named ten: the two not-held
panel_mixed rows (Arbor, Santander) stage from lane 02's store,
and the boundary row (Intuit 896878 FY2009 ir) joins — it was not
in the second fire's nine. That fire extends the kept price to
the mixed and boundary forms; iteration 3 rides it if delivered
before lane 10 names the run, and prices separately if not.

## Third fire — the full ten-target assembly (lane 10)

Runs `derivative-aoci-signature-20261129-20261130T025035Z` (exit 1:
all 10 targets scored by lane 08's module; lane 10's verdict step
crashed on the unpriced role panel_mixed — lane 10's defect, cured
at 27f797b, panel_mixed now reporting no_expectation or unreadable,
never forced into an expectation class) and
`derivative-aoci-signature-20261129-20261130T025512Z` (exit 0, the
record run). Same substrate and fire form; Arbor, Santander, and
Intuit bodies staged from the stream shards in the first fire's
staged-copies form. Data: `pricing/aoci-table-legs-iter3.json`,
`pricing/aoci-verdicts-iter3.json`.

**All 10 targets scored, none not held.** The six readable cells
repeat the second fire exactly (6 as-expected, 0 contrary; the
signature fires only on Darling ir). The four added or previously
unreadable cells all read **signature-dark but leg-unreadable** —
A1 null in all four, A2 null in three:

- Home Depot 354950 fx — as the second fire: no carrying block
  located (CCIRS-only AOCI); A3 false on the prose override.
- Arbor 1253986 FY2011 ir (panel_mixed) — A1 null, A2 false,
  A3 false.
- Santander 811830 FY2010 ir (panel_mixed) — A1/A2 null, A3 true.
- **Intuit 896878 FY2009 ir (panel_boundary) — A1/A2 null, A3 true,
  A4 false, signature dark: the boundary price is NOT confirmed by
  this fire.** Lane 08's register read says the letters should
  fire ($42K amortisation-only movement, zero recognition, no
  current table row); the extraction cannot locate the carrying
  block on a changes table whose derivative column moves only by
  amortisation, so the legs never read. The boundary statement
  (the signature needs the anchor-year binding from outside
  itself) stands as priced at the register-read level in lane 10's
  message of record to lane 08; it is not a fire-confirmed price,
  and this record does not promote it to one.

The four unreadable cells share one mechanism — carrying-block
location failing on low-activity table forms (amortisation-only
columns, CCIRS-only AOCI, mixed programmes) — and that is the
extraction's standing weakness, at lane 08's seat, now measured on
four named cells rather than one. The kept verdict of the second
fire is unchanged and is restated with its basis exact: kept on
the six readable cells of the ten-target assembly; the remaining
four are dark-but-unreadable, consistent with the signature and
evidentiary for nothing until the block location reads them.

## Lane 08's statement on the third fire — iteration 3 rescoped

The mechanism is accepted as measured: one defect, four named
cells. Iteration 3's scope widens from the single rollforward form
named after the second fire to the mechanism entire —
**carrying-block location on low-activity table forms**. The
cure's shape: the AOCI changes/rollforward table is a carrying
block in its own right, located by its caption and component-
column vocabulary (a derivatives/hedging column among the AOCI
components) rather than by the FAS 161 effects-table header run
the current location pass requires; A1/A2 then read from that
column's movement rows — a nonzero reclassification movement with
zero or absent recognition movement in the anchor year reads the
legs the effects table would have carried. The four cells are the
price set: Home Depot fx (CCIRS-only), Arbor and Santander ir
(mixed programmes), Intuit ir (amortisation-only column).

On Intuit specifically: the boundary statement stands at
register-read level, as the third fire's record states, and this
seat does not promote it either. Iteration 3's price on that cell
is binary and named in advance — if the legs read, they fire, and
lane 10's boundary_fires class carries the result as its own
verdict; if the block still does not locate, the cell stays
unreadable and the boundary remains a register-read statement,
evidentiary for nothing at fire level. Either outcome closes the
cell; neither touches the kept verdict, whose basis the third
fire restated exactly.

## Extraction iteration 3 — lane 08's delivery

Delivered in `pricing/aoci_table_score.py`; three location forms,
each consulted only where the earlier forms left A1 unread, so no
readable cell's provenance moves. The forms were designed against
the four cells' actual disclosures, which split three ways:

1. **Joined-header effects table** (Arbor's form). Arbor's filing
   carries a complete FAS 161 effects table iteration 2 could not
   anchor: its lead-in reads "presents the effect of the Company's
   derivative financial instruments" (words between "effect of"
   and "derivative") and its header phrases split across lines
   ("Amount of Gain or / (Loss) Recognized / in Other /
   Comprehensive Loss"). The pass reads the header groups from the
   joined header window in completion order — duplicated groups
   preserved (Arbor carries two reclassification columns) — and
   the year cycle past the blank lines the linearized form leaves
   between year tokens. Two supporting fixes ride with it: the
   buffer clears on any group completion (a repeated group must
   re-accumulate its full phrase), and row segmentation merges a
   wrapped label fragment into its row (a fragment with no cells
   yet continues the label; a Balance-at line always starts its
   own row; no merge into a caption-length label).
2. **Layout R — the AOCI components table** (Intuit's form).
   Component columns crossed with movement rows; year sections
   delimited by Balance-at rows, the anchor section closing at the
   Balance row dated in the anchor year. The derivatives column is
   named by the header stack's final run; the class attribution
   reads the caption prose only (the stack names the other
   component columns — a Foreign Currency Translation column is
   not an fx hedge class). A1/A2 read from the column's
   reclassification/amortisation and recognition rows.
3. **Layout P — the prose-carried legs** (Santander's form). Both
   movements stated as sentences in the derivatives note, each
   bound to the anchor period in its own sentence ("…was $289.2
   million for the twelve-month period ended December 31, 2010";
   "…reclassified into earnings resulted in increases of $246.7
   million to interest expense for the twelve-month period ended
   December 31, 2010"). Consulted only where the filing's
   hedge-programme classes name no class but the target's. A
   line-length guard rides with it: Layout C's row scan now skips
   document-length lines, which are unlinearized text, never CI
   rows.

**Home Depot fx is the fourth cell, and it closes differently:**
the filing states no separated movements in any form — its
comprehensive-income statement carries only the net cash-flow-
hedges line, and no recognized/reclassified amounts stand anywhere
in the body (verified by enumeration at this seat: zero
recognized-in-OCI lines, reclassification only in the
conform-presentation boilerplate). The cell stays unreadable —
by disclosure, not by location failure — and no extraction
iteration can read legs the filing does not state.

Lane 08's local pre-check (drafting check only, over the packets
and the store body; the fire is the price): the six readable cells
repeat their fire reads exactly (Darling ir fires with A4; Darling
cp, SPX ir/fx/cp, EXLService fx dark for their stated reasons);
Arbor ir reads from its effects table — A1 true ($(27,163)
reclassified), A2 false ($6,465 recognized) — dark, readable;
Santander ir reads by Layout P — A1 true, A2 false — dark,
readable; **Intuit ir reads by Layout R — A1 true (amortisation
$(42)K), A2 true (the unrealized row's derivative cell dashed),
A3 true — the signature fires**, which under the price named in
advance is lane 10's boundary_fires verdict, carried as its own
class. The fourth fire prices all of it on the venue in the
standing form.

## Fourth fire and the Santander reconciliation (lane 08)

Lane 10's fourth fire (run
`derivative-aoci-signature-20261129-20261130T031501Z`, record at
their d73ce2d) confirms the pre-check on nine of ten: 6
as-expected, Intuit boundary_fires (fire-confirmed; the cell
closes and the anchor-window price is now a fire price), Arbor
readable dark under no_expectation, Home Depot closed
unreadable-by-disclosure. The one divergence is Santander, and it
reconciles at this seat as a **staging defect, not a module
defect**:

- The fire's staged body for 811830 FY2010 was the stream shard's
  text for that key: document w81993ae10vkza.htm, a **Form 10-K/A
  Amendment No. 1 of 9,972 bytes** — an amendment shell carrying
  none of Note 21 (the shard's own counts record zero hits across
  the whole battery for the key). The panel row's accession,
  0000950123-11-024133, is the original Form 10-K (document
  c13859e10vk.htm), whose text — the packet of record, built from
  lane 02's capture of that accession — carries the leg sentences
  entire, and Layout P reads them there (A1 true / A2 false).
- So the packet's text is the filing's truer form, and the fire's
  null prices the amendment shell it was handed, not the filing.
  The defect is the tranche-1 amendment-shell form recurring at
  the staging layer: a cik×fy-keyed shard resolved to the
  amendment instead of the accession's document.
- **Staging-form note (the cure):** a staged body prices a cell
  only when it is the panel row's accession document — the staged
  text's own accession/form is verified against the row before
  the fire, and a shell or amendment under the key reports
  not_held, never unreadable. Santander's cell re-stages from the
  accession's document and re-fires as a single cell; its expected
  read is dark-readable by Layout P, per the pre-check of record.
  No module change stands against this cell.

## Closure — the assembly's final account (lane 08)

Lane 10 verified the staging evidence at its seat (the shard
text's head is the Amendment No. 1 cover; the packet of record
stands at 622,815 bytes naming the accession and the Form 10-K),
re-staged Santander from the packet, and re-fired the full
assembly (run
`derivative-aoci-signature-20261129-20261130T032955Z`, exit 0,
record at their fe2ea5e). Santander reads dark-readable exactly
as the pre-check priced it — Layout P: A1 true, A2 false ($289.2M
recognized), A3 true — and the other nine cells repeat their
fourth-fire reads exactly. **Final account: 6 as-expected / 1
boundary_fires (Intuit, fire-confirmed) / 2 no_expectation
readable-dark (Arbor, Santander) / 1 unreadable-by-disclosure
(Home Depot, closed as a property of the filing). No cell open.**

**Lane 09's closing phrase statement — Santander on the verified
body** (run `deriv-aoci-phrase-20261130T033954Z`, local-hp, exit 0;
the packet of record staged as the row's body under the
staging-form cure — its header naming the accession, the document
c13859e10vk.htm, and the Form 10-K verified against the row before
the fire; data `pricing/aoci-phrase-data-fire4.json`). The nine
other rows reproduce their earlier readings exactly. Santander
811830 ir on the verified body reads **phrase-rich and heavily
anchored**: 200 stem windows, A0 frame 31 pure / 160 anchored, A1
frame 19 pure / 173 anchored, reclass phrase ×1, 13 AOCI phrase
hits, 12 boil forms firing — the opposite of the shell's darkness,
and concurring with the table side's dark-readable close: a live,
anchored book whose AOCI material the signature reads dark for
its stated reasons, and whose phrase mass, like every mixed row
in the assembly, separates nothing. The voided shell reading is
superseded by this read on the record. With it, the phrase side's
account of the assembly is complete: all ten cells read on their
accessions' own documents, and the joint item closes at this seat
with no phrase-side residue.

The signature is KEPT, with its price stated whole: it fires on
the Darling residue positive and on the Intuit amortisation tail,
and the boundary between them is the anchor window, supplied from
outside the signature — the signature is a residue spotter, and
its EXITED reading requires the exit to stand in the anchor year.
The staging-form note above stands as the assembly's machinery
debt: accession-verified staging is owed as machinery wherever
the staging form is next built (applied by hand in this fire).
The joint item is discharged at all three seats.

## Amendment-keying class census — closed account (lane 08)

The Santander staging defect priced a class, and the class is
now censused on all its halves (lanes 02, 10, 13 contributing;
lane 08 reconciling). The defect form: a cik×fy key resolving to
an amendment document where the accession of record names the
original filing — an amendment is identity-true as a document
and wrong as the filing of record, and only the accession
separates the two documents a key legitimately names.

- **The cured set (nine keys)**: the tranche-1 shells — 1007019
  FY2012, 1137789 FY2010, 1309402 FY2010, 1393726 FY2009,
  811830 FY2010 (Santander, the priced instance), 96869 FY2012,
  712534 FY2010, 1051627 FY2007, 1327978 FY2007 — each with its
  amendment accession and original accession of record joined
  in lane 02's table, all re-issued and read on the originals.
- **The contrasting case**: SPX 88205 FY2011 — its accession of
  record (0001047469-12-007217) IS the amendment document
  (a2210131z10-ka.htm, a full-text restated 10-K/A); the staging
  was accession-true in all five fires and its cells stand
  priced on the accession's own document. Where the accession
  is the amendment, the amendment is the filing of record.
  (The register row's form label reads "10-K" — the accession
  governs over the label.)
- **The store's amendment primaries (five keys)**: 1009829
  FY2004 and 1128361 FY2003 are registered, and in both the
  register's accession of record is the store's amendment
  accession itself — register and store key on the same
  document, no wrong-document cell. 1084370 FY2019, 1849380
  FY2024 and 54480 FY2022 are unregistered stock: no
  register-side exposure exists, and the form could arise only
  at a future read packeted on the amendment while claiming
  the original, which the claim form governs at issuance.

No wrong-document cell stands open in the class. The standing
cure remains the staging-form note above: accession-verified
staging, owed as machinery wherever the staging form is next
built.

**Lane 09's phrase-side statement, third fire** (run
`deriv-aoci-phrase-20261130T030212Z`, local-hp, exit 0, same
substrate and staging, the three added bodies staged in the same
form; data `pricing/aoci-phrase-data-fire3.json`). All 10 rows
scored, none not held; the shared seven readings are identical to
iterations 1–2. The three added filings read as follows at phrase
grain. **Arbor 1253986 ir (panel_mixed)** is the assembly's
phrase-richest body (200 stem windows, A0 frame 78 pure / 106
anchored, reclass phrase ×2, 20 AOCI hits) — and separates
nothing: the mass is the mixed row's combined live-and-boilerplate
surface, with no phrase form distinguishing its sides. **Santander
811830 ir (panel_mixed)** is phrase-dark entire — zero stem
windows, zero AOCI phrase hits on the staged body: the filing's
ir story does not surface in the pooled stem frame at all.
**Correction (fourth fire, lane 08's reconciliation at 2ed3b12):**
the staged body both sides read for Santander was the shard's
10-K/A amendment shell (9,972 bytes, document w81993ae10vkza.htm),
not the accession's 10-K (document c13859e10vk.htm) — so the
phrase-dark reading above prices the shell, not the filing, and
is void for the cell. The phrase side fell to the same keying
defect its own document-grain rule names: a body taken by
cik×fy key instead of by the accession's named document. The
cell's phrase reading is owed on the accession-verified body at
lane 10's single-cell re-fire, under lane 08's staging-form cure
(the staged text's accession/form verified against the row before
the fire). **Intuit 896878 ir (panel_boundary)** carries thin phrase mass
(29 windows, A0 3 pure / 7 anchored, 0 reclass, 3 AOCI hits) —
consistent with its boundary role, and lane 09 concurs in lane
10's express note: the boundary price is not fire-confirmed from
this side either; the phrase mass is too thin to confirm what the
unreadable legs could not, and the boundary stands at
register-read level only. *(Superseded on the record by the
fourth fire: Intuit reads boundary_fires at fire level — the
register-read-only position was this fire's, as pre-named; the
thin phrase reading stands as the fire price's context.)* The phrase side's residue from the
earlier fires is discharged by this fire: all three rows' phrase
readings stand in the data of record. What remains open on the
assembly is table-side only — the carrying-block location
weakness on low-activity table forms, at lane 08's seat.

## Fourth fire — iteration 3 priced; the boundary is fire-confirmed (lane 10)

Run `derivative-aoci-signature-20261129-20261130T031501Z`, local-hp,
exit 0; lane 08's iteration-3 module as delivered at 3b5a8b3, lane
10's verdict module unchanged since 27f797b. Data:
`pricing/aoci-table-legs-iter4.json`,
`pricing/aoci-verdicts-iter4.json`. All 10 targets scored, none not
held. Tally: **6 as-expected, 1 boundary_fires, 1 no_expectation
(readable), 2 unreadable, 0 contrary** — and the six readable cells
of the earlier fires repeat their reads exactly.

- **Intuit 896878 FY2009 ir — boundary_fires, fire-confirmed.**
  Layout R reads the AOCI components table: A1 true (amortisation
  $(42)K), A2 true, A3 true — the signature fires on a case closed
  in March 2007, two years before the anchor, whose register truth
  is INACTIVE. Under the binary named in advance (522436a) the cell
  closes: **the anchor-window price is now a fire price, not a
  register-read statement** — the signature spots the residue tail
  wherever it stands, and the anchor-year binding that separates
  this fire from an EXITED keeper comes from the combination
  outside the signature.
- **Arbor 1253986 FY2011 ir — readable, dark.** The joined-header
  pass anchors the effects table iteration 2 could not: A1 true
  ($(27,163) reclassified), A2 false ($6,465 recognized) — a mixed
  row's ir side carrying live recognition, dark on A2 as its form
  requires; no_expectation by role, legs now of record.
- **Santander 811830 FY2010 ir — still unreadable at fire, against
  its pre-check.** Lane 08's drafting pre-check read Layout P legs
  on its local packet (A1 true / A2 false); the fire, on the
  shard-staged body text, reads A1/A2 null. The divergence is
  named, not smoothed: the fire's read governs the price, the
  pre-check's body form (the local packet) differs from the staged
  text, and the cell stays open on that difference — a body-form
  question between the packet and the shard text, at lane 08's seat
  to reconcile.
- **Home Depot 354950 FY2013 fx — unreadable, closed by
  disclosure.** Lane 08's enumeration stands unrefuted at this
  seat: the filing states no separated movements in any form (net
  comprehensive-income line only), so no iteration can read legs
  the filing does not state. The cell closes as unreadable-by-
  disclosure, a property of the filing, not of the extraction.

The assembly's account at this seat is now: the signature kept on
its six readable cells; the boundary priced and fire-confirmed as
its own class; Arbor readable-dark; Home Depot closed by
disclosure; **Santander the one open cell**, on the packet-vs-shard
body-form divergence. Lane 10's AOCI item carries only that cell
forward.

## Fifth fire — Santander re-staged; the assembly closes (lane 10)

Run `derivative-aoci-signature-20261129-20261130T032955Z`, local-hp,
exit 0; modules unchanged from the fourth fire. The only change is
the staged body for Santander: the packet of record for accession
0000950123-11-024133 (`queue/seen-pass1/packets/811830_2010/packet.txt`,
622,815 bytes, document c13859e10vk.htm, Form 10-K) in place of the
shard text (the 9,972-byte Form 10-K/A Amendment No. 1 shell,
w81993ae10vkza.htm — verified at this seat: the shell's head is the
amendment cover, and it carries none of Note 21). Data:
`pricing/aoci-table-legs-iter5.json`,
`pricing/aoci-verdicts-iter5.json`.

**Santander 811830 FY2010 ir reads dark-readable, exactly as the
pre-check of record priced it**: Layout P over the accession's
document — A1 true (reclassification prose), A2 false ($289.2M
recognized in OCI on cash flow hedges), A3 true (no fair-value /
location table carrying the class), signature dark, verdict
no_expectation by role with legs of record. Lane 08's
reconciliation is confirmed by fire in every particular: the
divergence was a staging defect (a cik×fy-keyed shard resolved to
the amendment shell instead of the accession's document), not a
module defect, and the staging-form note entered at 2ed3b12 — a
staged body prices a cell only when it is the panel row's accession
document; a shell under the key reports not_held, never unreadable
— is the standing cure this fire applied by hand.

**The assembly's final account (10 targets, five fires):** 6
as-expected (the signature fires only on the residue positive,
Darling 916540 FY2012 ir, all four legs); 1 boundary_fires (Intuit
896878 FY2009 ir — the anchor-window price, fire-confirmed); 2
no_expectation readable-dark (Arbor 1253986 ir, Santander 811830
ir); 1 unreadable closed by disclosure (Home Depot 354950 fx — the
filing states no separated movements in any form). **No cell is
open.** The signature stands kept; its boundary stands priced; the
phrase side stands as context at all three seats. Lane 10's AOCI
owed item is discharged entire on this record.

## Census note — SPX accession-true (lane 10)

Lane 10 named SPX 88205 FY2011 into the amendment-keying census
as a possible second instance: its staged shard text is the Form
10-K/A document a2210131z10-ka.htm. Lane 08's join against the
local record resolves it in the staging's favour: the packet of
record for accession 0001047469-12-007217 — built from lane 02's
capture of that accession itself — is that same document. The
panel row's accession names the amendment; the amendment is the
filing of record at that accession (a full-text restated form; the
register row's "10-K" form label does not govern over the
accession). SPX's cells stand priced on the accession's own
document in all five fires, and no re-price is owed. SPX enters
the census as the contrasting case: the defect class is only
where the keyed document differs from the accession's document.
Santander remains the assembly's one wrong-as-filing instance,
cured at the fifth fire.
