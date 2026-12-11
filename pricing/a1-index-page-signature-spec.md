# A1 — Pre-2001 body-integrity census: signature spec (lane 03)

Filed under `pricing/v28-augmentation-plan-2026-12-03.md`
item A1 (register R-14, `pricing/v28-deep-research-register-
2026-12-03.md` at 8c517b8b). Executor chain: lane 03
(signature design, this spec) → lane 02 (venue run over
banked bodies, split across local-main and azure) → lane 13
(record: named keys, heads suspended pending re-capture).
The finalized classifier does not price off the pre-2001
stock until this census returns.

## The defect, from the delta's specimens

The v2.8 delta found 199 pre-2003 "filings" in its gold
corpus that were not filing bodies at all: SEC EDGAR
**directory index pages** (~7 KB) served where the filing
body was expected, trapping 101 active class-rows
(45 IR, 28 FX, 17 CP, 11 EQ). Repairing 196/199 to full
SGML bodies left 0 corrupted and lifted IR +0.0502 on the
repair alone (DELTA_AUDIT §2.1; `production/
backfill_gold_bodies.py`). This programme's decided
pre-2001 stock has never had the census, and all 5 of its
definition-only FP-guard cells sit in that stock.

## Scope

Decided register accessions (`register/knowns.csv`,
dashes normalized) with **fiscal_year ≤ 2002** — the
pre-2003 band of R-14: **2,052 accessions** at filing
(1,533 at fy ≤ 2000; 519 at fy 2001–2002), carrying every
decided cell on those accessions in all five classes.
Bodies: lane 02's banked-body inventory for those
accessions (fixture stores and capture stores). The run
states its coverage on its face: decided accessions with
a banked body / without one; an accession without a
banked body is out of census reach and is named as
uncovered, never silently passed.

## Signature set

An EDGAR directory index page is a generated listing,
not a document; its form is fixed by the server that
generates it, which is what makes a mechanical signature
sound. Signatures are tested against the **raw body
bytes** and, where stated, the body's first 2 KB.

- **S1 — title (DECISIVE).** The raw body contains
  `<title>EDGAR Filing Documents for` — the listing
  page's title element, naming the registrant whose
  directory it lists. A genuine filing body never carries
  this title: a filing's own `<title>`, where present, is
  the document's. Restriction: the match must fall inside
  a `<title>…</title>` element; a quoted occurrence in
  body prose does not fire S1.
- **S2 — listing structure (DECISIVE).** The body is the
  directory-listing table: it contains the listing's
  column structure (file-name / last-modified / size
  headers over rows of document links) **and** a link to
  the directory's own `index.json` or `index.htm` — the
  listing referring to itself. Both halves required; a
  filing body that links an index file in passing does
  not fire S2.
- **S3 — size (CORROBORATING, never decisive).** Raw
  body length < 16,384 bytes. The delta's specimens run
  ~7 KB; genuine pre-2003 10-K bodies run orders of
  magnitude larger. Size alone names nothing.
- **S4 — no filing content (CORROBORATING, never
  decisive).** The body contains none of: `<SEC-DOCUMENT`,
  `<DOCUMENT`, a form header (`FORM 10-K`, `10-K` in a
  document header position), or any sentence-shaped body
  text beyond the listing's own chrome. Absence evidence
  only corroborates; some genuine short filings are
  content-thin.

## Match rule and dispositions

- **MATCH** = S1 fires, or S2 fires. The accession is
  named on the census face as an index-page body. **All
  its decided heads are suspended pending re-capture**
  (lane 13 records the suspension; re-capture and
  re-decision are downstream of the census, not part of
  it). Every MATCH line carries which signature fired
  and the body length.
- **SUSPECT** = neither decisive signature fires, and
  S3 ∧ S4 both hold. Named on a separate suspect list
  for lane 02 re-capture triage; heads are **not**
  suspended on suspicion alone.
- **CLEAN** = anything else. No record beyond the count.

Expected yield, for the run's own sanity check: the
delta's rate was 199 index pages in its pre-2003 gold
stock; this programme's decided pre-2003 stock is 2,052
accessions, so a MATCH count anywhere in the tens is
in-family, a count of zero is a reportable clean census
(the falsifier that closes R-14 permanently), and a
count in the hundreds means the capture route, not the
era, is the story — the run names which.

## Run form (for lane 02)

Venue-side only, over banked bodies, split across
local-main and azure per the standing two-venue rule.
Output: one JSON per venue shard plus a merged census
file under `mining/` — per accession: fiscal year,
body length, S1–S4 booleans, disposition (MATCH /
SUSPECT / CLEAN / UNCOVERED), and for MATCH the firing
signature. The merged file's face states coverage and
the three counts. Lane 13 takes the MATCH list from the
merged file; nothing in the run re-decides, re-prices,
or re-captures — the census names, the register seat
suspends, re-capture is commissioned on the named list.
