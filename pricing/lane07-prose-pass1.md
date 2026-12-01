# Lane 07 prose pass 1 — prose-shape pricing, both eras

Findings first. Data: `pricing/lane07-prose-pass1-data.json`, extracted by
`pricing/lane07_prose_pass1.py` from held priced artefacts (local form:
register/panel-side counting only, no body compute). The pass stays open:
shapes 1–2 carry no per-filing price in any held artefact and are specified
to lane 02 as a venue run (below).

## Dispositions

- **Shape 4, bare comparison phrases — ELIMINATED as standalone shapes, both
  eras.** Pre-133 panel basis (`mining/pre2001-pass1/2.json`, ir/fx/cp — the
  fixture panel join carries no cr/eq): every comparison candidate fires at
  the panel base rate. Precision (panel-active share of firings): "compared
  with" ir .456 / fx .304 / cp .463; "compared to" .439 / .306 / .456;
  "relative to" .480 / .335 / cp .516; "in the prior year" .342 / .266 / .380.
  A comparison phrase names no disappearance; nothing in the phrase leg
  separates a vanished position from ordinary comparative prose. The
  disappearance content is the compound — prior amount against current
  none/zero — priced as feature S3 below.
- **Shape 3, strategic-non-use compounds — priced per form** (basis
  `pricing/nonuse-pass1-data.json`, 1,115 heads; era and class are separate
  marginals in that artefact, the era × class cross-tab is not held):
  - NU-1 express non-use — KEPT. 92 INACTIVE rows, 0 ACTIVE, 0 EXITED;
    in-era 20 pre-133 / 20 FAS 133. The cleanest non-use form in both eras.
  - NU-2 none-outstanding at anchor — CARRIED ONLY IN COMBINATION. 58
    INACTIVE rows against 7 ACTIVE_YE + 3 EXITED_YE errors (row precision
    .853 for INACTIVE). The errors are the in-year-use-with-none-at-anchor
    population, and they sit in-era: ACTIVE errors 5 pre-133 / 1 FAS 133,
    EXITED errors 1 / 1. NU-2 alone cannot separate INACTIVE from EXITED;
    the S-features carry the separation (below).
  - NU-5 programme/permission/practice (R-B5/R-B8) — CARRIED with priced
    error. 35 INACTIVE rows, 3 ACTIVE_YE errors (1 pre-133, 1 FAS 133, 1
    other-era): filings carrying practice language beside a live position.
  - NU-4 potential-only compound — KEPT in-era. 18 INACTIVE rows, 2
    ACTIVE_YE errors, both outside this lane's eras (0 pre-133, 0 FAS 133).
  - NU-3 NPNS election, NU-6 strategic alternative — KEPT, thin. NU-3: 2
    INACTIVE rows (1 pre-133), 0 errors. NU-6: 2 INACTIVE rows (both
    pre-133), 0 errors.
  - NU-0 looked-and-absent is the absence bulk (469 INACTIVE rows), not a
    shape.
- **Shape 3/4 compound side — S-features** (basis
  `pricing/nonuse-pass3-data.json`: 13 EXITED heads, 58 NU-2 INACTIVE heads,
  era-stratified here from the keyed cik/fy/class lists). In-era cells are
  1–5 keys — specimens, not calibration (thin cells are hunted, not
  calibrated against):
  - S3 comparative disappearance (prior amount vs current none/zero) is the
    cleanest separator: EXITED keys 1 pre-133 / 1 FAS 133, NU-2-side keys 0.
    This is shape 4's surviving form — carried as the S3 compound only.
  - S1 in-year transaction statement fires on both sides in both eras
    (EXITED 5 pre-133 / 3 FAS 133; NU-2-side 3 / 1) — a joint feature, never
    a separator alone. S2 closure event: EXITED 5 / 2, NU-2-side 2 / 0.
    S1/S2 presence beside NU-2 is what flips the row toward EXITED; their
    absence leaves NU-2's .853 as the price of the unseparated form.
  - S4 prior-book reference: 1 EXITED key, pre-133 only. S5 explicit
    no-in-year-use: fires on both sides (EXITED 1 FAS 133; NU-2-side 1
    pre-133 / 1 FAS 133) — supports INACTIVE only beside S1/S2 absence.

## Shapes 1–2 — no held price; venue run specified

Dated position sentences (templates NVY/NVNY, ACT_NV_YEAR, ACT_FV_YEAR) and
future-maturity sentences (MAT_FUT_NV, MAT_FUT_FV) are occurrence-priced
only, over lane 03's era-mixed 1,000-body corpus (`mining/query-shapes.md`:
NVY/NVNY 1,813 occ / 250 docs; ACT_NV_YEAR 551 occ, ACT_FV_YEAR 546;
MAT_FUT_NV 429, MAT_FUT_FV 225). No held artefact records per-filing
template firings in joinable form, so per era × class precision/recall
against the current register cannot be computed register-side. Specified to
lane 02 as a venue run in counts-handoff form: fire the five templates over
held bodies for gold accessions FY1996–2008, return per-filing firings
joined to register keys, split pre-133 (FY<2001) / FAS 133 (FY2001–2008),
per class. On the return, this pass closes shapes 1–2 in kept/eliminated/
carried form; until then they are carried unpriced, named here, not
silently treated as priced.

## Shapes 1–2 — CLOSED on run 1's instrument, reproduced exactly (templates3v)

**Run 1 — the instrument of record** (lane 02, 2026-11-30): acct-cik's own
sentence checkers verbatim (`prefilter_evidence.tag_paragraph` over
paragraph-split bodies; fixture bodies MinimalTextCleaner-cleaned, processed
texts as-is) over 96 held bodies (58 pre-133 + 38 fas133), 480 records.
Price (data: `pricing/lane07-prose-pass1-templates-data.json`, basis
"96-body"; pricer `pricing/lane07_prose_pass1_templates.py`): the DATED
union recalls every gold ACTIVE record in both eras (R 1.000) at precision
.314 pre-133 / .205 fas133 — a recall instrument, not a spotter. Single
templates: NVY P .405/.219 at R .846/.921; NVNY pre-133 P .328 R .956 and
**zero firings in fas133** (the era's dated sentences carry their years, so
the year-split routes them to NVY — the split is era-real); ACT_NV_YEAR
P .357/.206; ACT_FV_YEAR is run 1's pre-133 precision leg (P .760, R .418),
dropping to .333 in fas133. MATURITY union: P .467/R .231 pre-133,
P .364/R .526 fas133 — thin in the pre-133 prose.

**Run 2 (templates2r) — a divergent instrument, not the re-run.** The
commissioned re-run (run 1's verbatim build over the tier-1 store's 130
bodies) failed on a missing venv module and its job directory was then
dropped as flagged content; the re-fire substituted a fresh re-derivation
from the repo's published TEMPLATES table with per-section firing. The
overlap cross-check commissioned with the re-run measures the substitution:
on the 480 shared (cik, fy, class) keys, gold states agree 480/480 (the
register join is sound) but **firing counts diverge on 475 of 480 keys**;
run 2's NVY and NVNY outputs are identical in both eras (the year split
that defines the two templates is absent from the re-derivation); run 2
emits 688 accession-rows over the 130 bodies, with 38 keys doubled and 9
sibling pairs disagreeing on firings or state. Run 2's price is recorded
in the data file (basis "130-body-rederived", unique-key form) as a second
instrument's reading; shapes 1–2 do not close on it, and its qualitative
agreement (DATED high-recall/low-precision in both eras) is the only use
made of it.

**Cure — templates3v, landed: run 1's instrument reproduced exactly.**
The calibration grid over the published checkers reproduced no variant
exactly (best 345/480); run 1's sealed job record then named its true
basis on all four dimensions, one outside the grid: body preparation
ASYMMETRIC BY SOURCE (processed texts fed as-is, fixture bodies through
MinimalTextCleaner first, keyed on store; where an accession exists in
both stores the processed text wins and the fixture body is skipped),
blank-line splitting with pieces under 40 characters dropped before
tagging, counting as evidence-tag occurrences in the tagged output summed
per paragraph, and the era/year taken from the gold row's fiscal_year.
The one targeted variant implementing that basis exactly (lane 02,
derivative-l07-templates3v) reproduces run 1's firings on all 480 records
(agreement 480/480) and emits the 688 tier-1 records on run 1's basis
over the 130-body store set. **Shapes 1–2 CLOSE on run 1's price as the
price of record** — DATED union R 1.000 both eras at P .314/.205 (a recall
instrument, not a spotter), the single-template and MATURITY prices as
stated above — now the price of a reproduced instrument, not of an
unreproducible run. Run 2's divergent reading stands in the data file as
a second instrument's reading, unused for the close.

## Bases and limits

- Pre-133 panel basis covers ir/fx/cp only; cr/eq have no panel join in the
  fixture corpus, so shape 4's elimination rests on ir/fx/cp plus the
  structural point (the phrase names no disappearance in any class).
- NU-form pricing is the register as lane 03's pass 1 froze it; the register
  has grown since. The era marginals are the held price; a re-price against
  the current register rides the same venue return as shapes 1–2 if lane 02
  can join the NU head lists — pass 1's data carries counts, not head keys,
  so that re-price needs lane 03's head list of record.
- Reconciliation: inventory of record `harvest/acct-cik-inventory-2026-11-29.md`;
  no gap in this lane's held artefacts found this pass — the shapes 1–2 gap
  is a firings-not-recorded gap in the mining artefacts, named above and
  routed as the venue run, not an inventory gap.
