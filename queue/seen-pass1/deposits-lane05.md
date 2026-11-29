# Lane 05 deposits — seen-pass1 reader rounds

Deposits of record are the per-filing JSON files in `deposits/`
(`<cik>_<fy>-lane05.json`, the queue's standing form); this file is
the round accounting that travels with them. (Routing note,
corrected 2026-11-29: the three "chat not found" failures earlier
that day were against a mistyped chat ID at this seat; lane 13's
chat at its listed ID accepts delivery, and deposits are notified
there on landing.)

## Amendment-originals verification round (3 filings, 15 cells, keepers 4)

Commissioned by lane 13 (2026-11-29): the register rows for these
filings rested on amendment-only captures (all five classes
UNRESOLVED); the originals landed unread in `store/filings/`. Claim
discharged by the canonical two-source check (register + deposits
dir) and a claim notice to lane 13 at claim time; `reg.py claim`
refuses registered filings by design, noted to lane 13. Deposits
carry `supersede` for entry. Reads whole on the originals:

- **765880 FY2007** (HCP, Inc.; original accession
  0001047469-08-001116) — ir ACTIVE_YE (three swaps outstanding at
  Dec 31, 2007, $945.6M notional; panel ir=1 confirmed); eq
  ACTIVE_YE (two warrants on publicly traded corporations received
  in the SEUSA acquisition, carried at $2,560K in other assets at
  YE2007 — R-D6 positive leg; this cell was undecidable on the
  amendment); fx / cp / cr INACTIVE (panel 0s confirmed).
- **912544 FY2010** (Hollywood Media; original accession
  0001144204-11-022092) — all five INACTIVE; panel user=0 confirmed
  whole. The amendment read's named eq lead is decided: the firm
  holds the Theatre Direct warrant (5% at $0.01, received in the
  Dec 15, 2010 Broadway Sale) but the filing states it is not
  recorded (collectability not reasonably assured), so R-D6's
  carried-as-an-asset condition fails — INACTIVE under R-D6 as
  written, deposited as a named boundary specimen for the register
  seat.
- **1130464 FY2011** (Black Hills; original accession
  0001130464-12-000024) — ir ACTIVE_YE **dedesignated** ($250M
  swaps de-designated December 2008, outstanding at YE2011, plus
  $150M designated CF-hedge swaps; panel ir=1 confirmed); cp
  ACTIVE_YE (commodity derivative assets/liabilities at YE2011
  across Oil and Gas, Utilities and Energy Marketing; panel cp=1
  confirmed); fx INACTIVE (no FX line in the Dec 31, 2011
  fair-value table; the FX line stands at YE2010 only, inside the
  discontinued segment — panel fx=0 confirmed); eq / cr INACTIVE.

Accounting: stratum amendment-originals verification; reads 3;
keepers 4 cells (765880 ir + eq, 1130464 ir + cp); 15 UNRESOLVED
cells resolved, 0 carried.

## Round 1a — residue packets

### 1004434 FY2003 — accession 0001047469-04-008009 (Affiliated Managers Group, Inc.), FYE 2003-12-31

Packet `packets/1004434_2003/packet.txt`, read whole (full-text scan;
Notes 1(h), 8, 9, 15 and MD&A market-risk in full context).
read.coverage: whole filing.

- ir — INACTIVE. Note 8: at Dec 31, 2001 a $25,000 (thousands)
  notional interest rate swap was outstanding; a second $25,000 swap
  entered Feb 2002 closed in Q2 2002; the first expired Dec 2002;
  "At December 31, 2002 and 2003, the Company did not have any net
  unrealized losses on derivative instruments." MD&A: "we do not
  currently have any interest rate swap contracts in place." No
  position at YE2003 or during FY2003; exit completed FY2002, so
  INACTIVE not EXITED_YE. Locators: chars ~198365–199400, ~138315.
- fx — INACTIVE. No FX derivative named; translation only (Note 1(j);
  AOCI translation adjustment $(244)→$0; cash-flow FX effect
  48/50/244). Locators: chars ~179200, ~199916.
- cp — INACTIVE. No commodity position; sole commodity hit is an
  Affiliate's CFTC commodity-trading-advisor registration (First
  Quadrant, L.P.) — agency context. Locator: char ~37369.
- cr — INACTIVE. No credit derivative; "credit" is tax carryforwards
  and counterparty-nonperformance prose for the expired swaps
  (Note 15(a)). Locators: chars ~219826–220462.
- eq — INACTIVE. Option/incentive plans are equity compensation,
  stated "not considered derivative instruments under FAS 133"
  (EITF 00-19, char ~212943); an Affiliate's overlay strategy uses
  futures/options on client assets — agency (char ~89788).

Accounting: stratum residue (round 1a); reads 1; keepers 0/5; the
filing's residue cells (fx/cp/eq) all read INACTIVE; blind — no
stage label consulted, no agreement asserted.

### 1023313 FY2011 — accession 0001193125-12-106588 (Forrester Research, Inc.), FYE 2011-12-31

Packet `packets/1023313_2011/packet.txt`, read whole. read.coverage:
whole filing. Explicit non-use filing: the word "derivative" occurs
once, in the non-use statement.

- ir — INACTIVE. Item 7A: "We have historically not used derivative
  financial instruments"; no interest-rate instrument named; rate
  content is the investment portfolio's weighted-average rates.
  Locator: char ~100387.
- fx — INACTIVE. Item 7A Foreign Currency Exchange: transaction and
  intercompany exposure with realized FX losses of $1.3M (2011),
  $1.4M (2010), $1.1M (2009), and "Historically, we have not entered
  into any hedging agreements. However, we may enter into hedging
  agreements in the future…" Notes: "Forrester has no significant
  off-balance sheet or concentration of credit risk such as foreign
  exchange contracts, option contracts, or other foreign hedging
  arrangements." Locators: chars ~104016–104581, ~126647.
- cp — INACTIVE. No commodity term or position anywhere.
- cr — INACTIVE. No credit derivative; credit-risk content is the
  concentrations note above (cash equivalents, investments, AR).
- eq — INACTIVE. No equity derivative; stock-based compensation only.

Accounting: stratum residue (round 1a); reads 2 cumulative; keepers
0/10 cumulative; this filing's residue cells (ir/fx) read INACTIVE;
blind — no stage label consulted.

### 1095146 FY2010 — accession 0001158957-11-000073 (GamePlan, Inc.), FYE 2010-12-31

Packet `packets/1095146_2010/packet.txt`, read whole. read.coverage:
whole filing. Vocabulary-empty filing: zero occurrences of
derivative, hedge, swap, notional, futures, or forward contract in
86,790 chars.

- ir — INACTIVE. No instrument, no rate-risk disclosure of
  derivative kind.
- fx — INACTIVE. No foreign-currency content of any kind.
- cp — INACTIVE. The filing's single "commodities" token is Section
  16(a) boilerplate ("violated any federal or state securities or
  commodities laws") in an officer biography — no commodity
  exposure or position.
- cr — INACTIVE. No credit derivative or credit-risk instrument.
- eq — INACTIVE. No equity derivative.

Accounting: stratum residue (round 1a); reads 3 cumulative; keepers
0/15 cumulative; this filing's residue cells (ir/fx/cp) read
INACTIVE; blind — no stage label consulted.
