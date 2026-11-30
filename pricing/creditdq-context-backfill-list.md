# creditdq.context — backfill population (lane 12)

Population of record for the `creditdq.context` FEATURES backfill, named by the
pricing lane per lane 13's request (catch-up 45 cycle). Derivation, checkable
against the committed deposits: every lane-12 deposit under
`queue/seen-pass1/deposits/` whose cr evidence carries CREDITDQ-shaped language
(collateral / downgrade / netting / counterparty / ratings / contingent stems)
over at least one ACTIVE_YE host class among ir/fx/cp/eq. The key tags the host
rows listed; the cr row's own absence basis stays in cr.evidence.

## Elimination-priced population — cr INACTIVE (65 filings)

| filing | ACTIVE host classes | cr state |
|---|---|---|
| 1142750_2004 | ir | INACTIVE |
| 13239_1996 | ir,fx | INACTIVE |
| 13239_1997 | ir,fx | INACTIVE |
| 1383062_2007 | cp | INACTIVE |
| 1383151_2008 | fx | INACTIVE |
| 14803_1998 | cp | INACTIVE |
| 14957_1999 | ir,fx,cp | INACTIVE |
| 16099_2000 | ir | INACTIVE |
| 16732_1998 | ir,fx,eq | INACTIVE |
| 16732_1999 | ir,fx,eq | INACTIVE |
| 2186_1998 | ir | INACTIVE |
| 22444_1996 | fx | INACTIVE |
| 22444_1997 | fx | INACTIVE |
| 22444_2000 | ir,fx,cp | INACTIVE |
| 23194_2004 | cp | INACTIVE |
| 23217_1996 | ir,cp | INACTIVE |
| 23217_1998 | ir,fx,cp | INACTIVE |
| 23259_2000 | ir | INACTIVE |
| 23666_1996 | ir,fx | INACTIVE |
| 23666_1997 | ir,fx,cp | INACTIVE |
| 23666_2000 | ir,fx,cp | INACTIVE |
| 23738_1998 | cp | INACTIVE |
| 23738_2000 | ir,cp | INACTIVE |
| 24454_1996 | fx | INACTIVE |
| 24454_1997 | fx | INACTIVE |
| 25890_1996 | ir,fx,cp | INACTIVE |
| 25890_1997 | ir,fx,cp | INACTIVE |
| 25890_1998 | ir,fx,cp | INACTIVE |
| 25890_1999 | ir,fx,cp | INACTIVE |
| 25890_2000 | ir,fx,cp | INACTIVE |
| 2601_1999 | ir | INACTIVE |
| 2601_2000 | ir | INACTIVE |
| 26172_1996 | fx,cp | INACTIVE |
| 26172_1999 | ir,fx,cp | INACTIVE |
| 26172_2000 | ir,fx,cp | INACTIVE |
| 276327_1997 | ir,cp | INACTIVE |
| 278041_1997 | fx | INACTIVE |
| 2852_1996 | cp | INACTIVE |
| 31462_2003 | ir,fx | INACTIVE |
| 36270_2002 | ir,fx | INACTIVE |
| 40730_1996 | ir,fx | INACTIVE |
| 72741_2000 | ir,cp | INACTIVE |
| 72909_1997 | ir | INACTIVE |
| 73020_1996 | fx,cp | INACTIVE |
| 745907_1997 | cp | INACTIVE |
| 75149_1998 | ir,fx,cp | INACTIVE |
| 75594_1997 | ir,fx,cp | INACTIVE |
| 76605_2005 | ir | INACTIVE |
| 766421_2005 | cp | INACTIVE |
| 77476_1996 | ir,fx,eq | INACTIVE |
| 78716_1997 | ir,fx,cp | INACTIVE |
| 78890_1996 | ir,fx,cp | INACTIVE |
| 78890_1997 | ir,fx,cp | INACTIVE |
| 799167_2000 | cp | INACTIVE |
| 831259_1998 | ir,fx,cp | INACTIVE |
| 831259_2000 | ir,fx,cp | INACTIVE |
| 888228_1999 | ir | INACTIVE |
| 895126_2006 | ir,fx,cp | INACTIVE |
| 89629_1997 | ir,cp | INACTIVE |
| 89629_1998 | ir,fx,cp,eq | INACTIVE |
| 908255_2003 | ir,fx,cp | INACTIVE |
| 91142_1996 | fx,cp | INACTIVE |
| 91767_1997 | fx | INACTIVE |
| 91767_2006 | fx,cp | INACTIVE |
| 93410_1996 | ir,fx,cp | INACTIVE |

## Same shapes over an ACTIVE host book, cr ACTIVE (2 filings)

Carried for completeness of the tagging population; these are the R-B15
specimens, where the shapes accompany a cr position rather than substitute for one.

| filing | ACTIVE host classes | cr state |
|---|---|---|
| 59558_1998 | ir,fx,cp,eq | ACTIVE_YE |
| 59558_1999 | ir,fx,eq | ACTIVE_YE |
