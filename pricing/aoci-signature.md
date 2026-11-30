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
  cash-flow-hedge AOCI only). Panel bodies are unregistered (stage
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
