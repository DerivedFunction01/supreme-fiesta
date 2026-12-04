# Programme checklist extraction — lane 14 supplement (2026-12-04)

Supplement to `pricing/checklist-extraction-lane14-20261204.md`
(30cdd49d), per the plan amendment at 223f37e1 (archetypes,
form forms, and the shelved register). Three parts: the
SHELVED re-classification of the extraction's reject lines,
the multiregistrant archetype's cascade-side entries, and
the form-forms axis over this seat's carrier-shell stock.
Nothing re-priced; every figure is its record's face figure.

**Findings first.** Of the extraction's 16 reject-bearing
lines, exactly one rejection rests on the evidence of its
day and moves to SHELVED: V27-6 (eq_gl_warr_asc815_v27),
priced on a partial walk (34 of 50 cells) with the caveat
standing on its fragment's face — it revives on the v27-a
rd3 landing's full-frame price. One line is marked
REJECTED-WITH-PREJUDICE (V27-16, the slop form —
mechanism-closed). The remaining 14 stand as plain
rejections on full-population body-basis prices, bases
named in the census below. The multiregistrant archetype
carries 7 specimen keys at this seat across 5 treatments;
the carrier-shell stock stands at 11 discharged entire,
3 open, 1 terminal.

## Part 1 — SHELVED re-classification of 30cdd49d

Census: 16 reject-bearing lines audited (BC-2..BC-7,
V27-2..V27-6, V27-9, V27-12, V27-13, V27-16, GT-7) —
1 moved to SHELVED, 1 marked REJECTED-WITH-PREJUDICE,
14 stand as plain rejections and are not listed. The 14
standing rejections rest on full-population body-basis
prices: the beacon branch prices on the family's completed
walks (62 of 62 leaves priced; basis ≈6,029–6,879 decided
per fragment), the shard-B v27 rejects on the complete rd3
walk (basis 6,587 decided, face-stated), the shard-A v27
full-walk rejects on the 23 full-walk leaves (basis
≈6,359), and GT-7's 34 screen-zero rejects on the
completed full-population counts screen (25 years × 3
forms, zero fires — a zero on a completed screen is a
body-basis result, not a partial yield, and the historical
population does not grow under register growth).

- V27-6 eq_gl_warr_asc815_v27 — SHELVED (was: REJECT as
  eq guard, 725e5412). What shelved it: the rejection
  rests on a partial walk — 34 of 50 cells banked when the
  rd2 harvest died; the leaf is one of only two partial
  leaves in shard A and its verdict carries the fragment's
  own caveat ("priced, caveat on its verdict"). On the
  landed cells its hits run 61% usage (P(usage) .613,
  n = 111) — the guard direction inverts against the
  programme's warrant-liability ACTIVE population — but
  16 cells of its population stand unpriced, so the
  rejection is a verdict of its day, not a closed price.
  Revival condition: the full-frame price on the v27-a
  rd3 landing (the closing named in 30cdd49d OG-4) — if
  the completed walk still prices the hits majority-usage,
  the rejection re-enters as priced; if the completed
  population prices the form as a burden stratum, it
  re-enters at that price. [725e5412 face, lines 21–22,
  49, 194, 227–228]
- V27-16 sh_gl_not_use_slop_v27 — REJECTED-WITH-PREJUDICE
  (was: REJECTED, 725e5412 citing lane 02's verification).
  Mechanism-closed: the slop form returns the identical
  10 hits of its exact phrase — by construction it cannot
  add a single document over the exact form, on any
  population, at any register size. No revival condition
  exists; the ledger keeps it distinct from shelved.
  [pricing/slop-verification-2026-12-03.md, commit
  1c16f541; cited on 725e5412's face]

## Part 2 — Multiregistrant archetype, cascade-side entries

The archetype: a registrant whose filing consolidates, or
is filed beside, another entity's derivative book — a
subsidiary's, a sponsored trust's, a guaranteed project
entity's. The ledger question is never whether a book
exists in the document but whose book it is: the
consolidating parent's own (it grounds), the entity's
alone (it is attributed away), or the registrant's by its
own party stance (it grounds on the stance). Census
method: grep over this seat's lane-14 deposits for
parent/consolidation grounding language, every hit
inspected — 7 specimen keys carry the treatment, in 5
forms. (R-B13 is cited in 161 lane-14 deposits overall;
that is the rule's general run — guarantees and exposure
borne — not the archetype's population.)

- MR-1 COMBINED-LINE CONSTRUCTION (the filer's own
  taxonomy carries one line across both legs): 701286_1995
  — Note 4's financial-futures line covers interest rates
  and stock indices in one taxonomy, so ir and eq both
  ground ACTIVE_YE on the same anchor-dated table (the
  825521 principle; construction named on both rows).
  Population at this seat: 1 specimen. State: standing
  construction, adjudicated at catch-up 694.
  [deposit 701286_1995-lane14.json]
- MR-2 SUBSIDIARY BOOK GROUNDS THE CONSOLIDATING PARENT
  (R-B13 positive leg): 354707_2015 — subsidiary ASB's
  IRLCs ($22,241K notional) and forward commitments
  ($23,644K) classed as derivatives by the filer ground
  ir ACTIVE_YE at the parent; 34782_1995 — Trustcorp
  Mortgage Company, a wholly-owned consolidated
  subsidiary, held $56M of forward delivery commitments
  at the anchor (Note M, EX-13), grounding ir ACTIVE_YE
  at the consolidating parent. Population: 2 specimens.
  State: standing treatment — a subsidiary's book the
  filer itself classes as derivatives is the parent's
  book for register purposes. [deposits
  354707_2015-lane14.json, 34782_1995-lane14.json]
- MR-3 SUBSIDIARY EXIT AT THE PARENT: 1529377_2016 —
  ACRE Capital LLC, the wholly owned mortgage-banking
  subsidiary, ran the IRLC pipeline until its sale on
  September 30, 2016; the parent's ir row prices
  EXITED_YE (in-year use through the subsidiary, none
  held at the anchor after the sale). Population: 1
  specimen. State: standing treatment — the exit is
  measured at the registrant key, through the subsidiary.
  [deposit 1529377_2016-lane14.json; entered t19]
- MR-4 SEPARATE-ENTITY BOOK ATTRIBUTED AWAY (R-B13
  negative leg): 73902_2002 — the $130.6M FX swaps were
  entered into by the Centre, a separate project entity
  whose debt the registrant guarantees; terminated by the
  counterparties in May 2002, they ground neither fx nor
  cr at the registrant (adjudicated: a guarantee of a
  terminated settlement cost is a fixed sum, not a live
  exposure); 1520048_2011 — the commodity book in the
  filing is sponsor Enduro's, captioned as Enduro's
  throughout Note 4; the Trust is party to none of it and
  bears exposure only through its Net Profits Interest,
  so cp prices INACTIVE. Population: 2 specimens. State:
  standing treatment. [deposits 73902_2002-lane14.json,
  1520048_2011-lane14.json]
- MR-5 REGISTRANT PARTY BY NOVATION (R-B11): 1524769_2011
  — on November 16, 2011 Chesapeake novated its
  fixed-price oil swaps to Chesapeake Granite Wash Trust
  itself; the Trust became party facing the counterparty
  directly, so cp prices ACTIVE_YE at the Trust. The
  MR-4/MR-5 pair is the standing specimen for the
  attribution/party-stance boundary: same trust form,
  opposite prices, decided entirely by whose book it is.
  Population: 1 specimen. State: standing treatment.
  [deposit 1524769_2011-lane14.json]

## Part 3 — Form forms, this seat's carrier-shell stock

Each line: what was done with the form, what it decided,
where it failed. The stock: 11 shells discharged entire,
3 open, 1 terminal.

- FF-1 WRAP-ONLY 40-F/20-F SHELL, DISCHARGED:
  1518419_2011 (Wi-LAN) — the staged packet was the 40-F
  wrap alone; the read priced UNRESOLVED ×5 partial
  naming EX-99.1/99.2/99.3 as the missing carriers. The
  exhibits landed at store/ex13/1518419-fy2011 (AIF at
  root, MD&A and audited statements in caps/
  subdirectories), an audit-claim was taken, and the
  completion read priced the full core: eq EXITED_YE
  (bifurcated conversion feature of the 6.0% extendible
  debentures, extinguished November 1, 2011), rest
  INACTIVE, coverage whole. Entered at catch-up 1484.
  The form's completion route — landed EX-13 set +
  audit-claim + completion read — is proven entire on
  this specimen. [deposit 6ebf1662;
  queue/seen-pass1/deposits/1518419_2011-lane14.json]
- FF-2 WRAP-ONLY 40-F SHELL, OPEN: 1158399_2012 (Burcon
  NutraScience, FYE March 31, 2012) — same form as FF-1:
  UNRESOLVED ×5 partial deposited 2026-12-04, missing
  carriers named on every row (Exhibit 99.1 AIF, 99.2
  audited statements, 99.3 MD&A). The form decided
  nothing yet; it fails only on capture, which is lane
  13's to commission to lane 02. Completion prices only
  on the landing at store/ex13/1158399-fy2012 plus a
  commissioned completion read. [deposit a0743467;
  queue/seen-pass1/deposits/1158399_2012-lane14.json]
- FF-3 10-K DELEGATE-TO-EXHIBIT-13, OPEN: 1490906_2010
  (LyondellBasell) — the primary delegates Items 6/7/7A/8
  to Exhibit 13, which is not in the packet; the read
  priced UNRESOLVED ×5 partial and entered at catch-up
  1315. EX-13 capture commissioned to lane 02; completion
  prices only on the carrier's landing at
  store/ex13/1490906-fy2010 plus re-issuance. [deposit;
  queue/seen-pass1/deposits/1490906_2010-lane14.json]
- FF-4 PAPER-FILED 40-F, TERMINAL: 16875_2000 — lane
  02's probe (derivative-probe-16875-paper-20261203T133818Z)
  censused the filer's full EDGAR record: the banked
  submission for accession 9999999997-02-035505 is the
  complete electronic submission — header and placeholder
  only — for a paper-filed Form 40-F. No electronic
  carrier exists and none was designated; the form fails
  at the source, not at capture. This seat takes a
  completion read only if a carrier designation on the
  732485 pattern is made and a landing follows.
  [queue/seen-pass1/deposits/16875_2000-lane14.json]
- FF-5 MISSING-EXHIBIT FORM, OPEN: 23738_1999 (CNG) —
  five UNRESOLVED rows stand; the completion carrier is
  Exhibit I to CNG's Form 8-K filed January 27, 2000. The
  landed 10-K405 bundle at store/filings/23738-fy1999/
  was verified not to contain it; the read waits on lane
  02's capture of the exhibit. [deposit of record;
  queue/seen-pass1/deposits/23738_1999-lane14.json]
- FF-6 AMENDMENT SUPERSEDES ORIGINAL: 713676_2008 — this
  seat read the original 10-K (accession
  0001193125-08-019228, deposit ba4ff930) and lane 12 read
  the 10-K/A (accession 0001193125-09-042518); the two
  deposits carry identical states on all five classes.
  The amendment's accession stands as the accession of
  record — an amendment supersedes the original for the
  same fiscal year — and this seat's deposit was not
  entered as a second event set (catch-up 665). Standing
  rule for future reads at this seat. [deposits
  713676_2008-lane14.json (this seat), lane 12's deposit;
  catch-up 665, 60c3dd3a]
- FF-7 DISCHARGED-SHELL CENSUS: 9 further shells at this
  seat discharged entire by the FF-1 route (landed
  carrier + completion read): 1174169_2009 and
  1370416_2009 (catch-up 1080), 1308648_2010 and
  1389170_2010 (1248), 1127248_2011 and 1341335_2011
  (1370), 1456346_2011 (1423), 1362898_2011 (1431),
  1470683_2009 (1057) — with 69733_1996 (catch-up 979)
  and 1518419_2011 (FF-1), 11 shells discharged entire at
  this seat. Open stock: FF-2, FF-3, FF-5; terminal:
  FF-4. That stock is this axis's living record.
  [deposits under queue/seen-pass1/deposits/, one per
  key, lane14]
