# Instrument-classification census — first verdicts (lane 13, 2026-11-30)

Owner direction 2026-11-30: for every instrument family in the inventory and battery, two
verdicts — (1) is it a derivative at all under the programme's frame, and (2) is its class
the class of its underlying risk. The verdicts land here, in the register's rules/specimen
record. A family failing (1) leaves the battery as a detector and carries as context only;
a family failing (2) is reclassed at the leaf level, with the stage's class attribution
noted where they diverge. The inventory-wide completion follows this file's first verdicts
in the same form: per family — derivative yes/no, class of record, class verdicted,
specimen refs.

**The general rules the verdicts instance.** Classification is by underlying risk, not by
legal form, managing book, or stated purpose (R-B15, stated there as the general rule it
is). An instrument's phrasing class follows its underlying; a second class grounds only
where a construction rule says so (the R-B1 form: a fixed-to-fixed cross-currency swap is
fx by its phrasing, and grounds ir only where the filing frames the contract in
interest-rate terms — the ir grounding is the construction question, never the phrasing's
own class; recorded at lane 11, af2d3e4).

## Named first verdicts

- **Margin loans — NOT a derivative.** A margin loan is a collateralized receivable: a
  loan, not a derivative contract; it exchanges no underlying-contingent settlement and is
  not a usage instance of any class. Seeded under eq in acct-cik; the family **leaves the
  battery as a detector and carries as context only**. Lane 15's eq seed counting under
  the gold-variety commission excludes margin-loan leaves (notified at lane 15's seat
  before its counting, 2026-11-30).
- **NPNS-elected physical forwards — derivative in form, non-usage in the frame.** The
  forward contract is a derivative in form; the NPNS election scopes it out of derivative
  accounting and, under Campbell's frame as the register applies it (R-B9), the election
  prices non-usage: the family stays in the battery as a **nonuse detector** (it detects
  the election), never as a usage grounding. Where it appears as context, its class is its
  underlying commodity's (cp).
- **Own-share forms — the family splits by the filing's classification (the R-B2 line).**
  Freestanding own-share instruments the filing **liability-classifies** are derivatives
  of the issuer for the register and ground eq (R-B2 v3; specimens: Xos 1819493 FY2023,
  corrected at entry; 1005284 FY2009's down-round warrants, catch-up 53).
  **Equity-classified** own-share instruments are the issuer's equity, not its derivative —
  context and `eq.issuer` payload only, never an eq grounding. **Purchased** own-share
  instruments follow the same classification-governs line (R-B2 v4; specimen: Rapid7
  1560327 FY2019). **Silence is not classification** (26172 FY2016: the unclassified ASR
  prices on its stated form under R-B10).
- **Market-index forms — an index is an underlying, not a class.** Index derivatives
  class by the index's underlying risk: equity index → eq; credit index → cr (specimen:
  1628280 FY2018's CDX/CMBX positions, wave-2 adjudication); commodity index → cp; the
  dollar index → fx (specimen: PowerShares DB 1383151 FY2008, DX futures entered fx
  ACTIVE). No leaf classes to "index"; a leaf whose class of record is the index itself
  reclasses to the underlying at the leaf level.
- **Credit-contingent note forms (the R-B15 instances) — derivatives, class cr.** A
  credit-linked note and a bond put whose payout is credit-contingent are credit positions
  in note form: derivative yes, class cr, whatever book holds them or purpose is stated
  (specimens: AIG 5272 FY1997's credit-linked notes, $503.4M, lane 12's hunt keeper;
  Lincoln National 59558 FY1998/FY1999's credit-concern puts). The ASC 815
  credit-risk-contingent-features apparatus is NOT this family — it is corroboration over
  a host book, never a position (lane 12's closure, standing).
- **Currency swaps — fx.** The phrasing's class follows the underlying (fx); an ir
  grounding is the R-B1 construction question only (see the general rules above).

## Completion

The inventory-wide rows (per family: derivative yes/no, class of record, class verdicted,
specimen refs) assemble from `harvest/acct-cik-inventory-2026-11-29.md` and
`harvest/leaf-provenance.json` against the verdicts above and the standing rules; contested
families carry specimen refs, uncontested families carry the rule they instance. On the
census's completion, any leaf-level reclasses it names are entered in the register's record
with the stage's attribution noted where they diverge.
