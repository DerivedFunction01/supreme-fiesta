# Catch-up 1685 — actuator pass 2026-12-07T07:08Z: 41 concordant deposits entered

Decided filings: 9,105 → 9,146. Registered: 9,300 → 9,340. Events: → 54,839 after export. Distance to the 7,500 target: −1,646 (target exceeded).

Forty-one whole, concordant unentered deposits from the measure window entered in the standing catch-up form (audit-entry copies with supersede true, built at scratch/actuator-entry-20261207T0708; fiscal_year verified against each packet stem; every deposit carried its accession and dict-form classes, so no accession_number or string-payload conversions were needed). Lane 07 (19): 71428_1998, 351903_1998, 1085098_2000, 1009672_2000, 9801_2001, 12779_2002, 1142417_2003, 1351546_2006, 922864_2007, 1075348_2008, 27367_2010, 78311_2011, 1515317_2013, 828146_2015, 1437557_2015, 1479419_2017, 351569_2019, 1585790_2019, 1013033_1997. Lane 14 (20): 1017793_1996, 922981_1998, 884939_1999, 1069157_2000, 764765_2001, 75252_2002, 860744_2002, 814856_2004, 24751_2005, 854171_2006, 1419423_2007, 883107_2009, 805993_2010, 877212_2012, 1581312_2014, 881790_2015, 1577966_2017, 1785844_2019, 1062822_2019, 1811972_2021. Lane 12 (2): 312258_2002, 1495320_2019. One of the 41 resolved a standing partial/UNRESOLVED head set (registered +40, decided +41). Store verified against knowns.csv after export: 54,839 events both sides, no shortfall.

Concurrency note: catch-up 1684 (ENTRY WINDOW 17, on disk at lane 13's seat) names 40 deposits of this same window as its entry set. The store's event delta for this pass is exactly the 205 events of these 41 deposits, so window 17's entry had not reached the store when this pass exported; lane 13 to reconcile its window-17 set against the entered heads and not re-enter.

Not entered — adjudication owed (5, lane 14): 61500_2008 eq head INACTIVE vs deposit ACTIVE_YE; 948320_2021 eq INACTIVE vs ACTIVE_YE; 72207_1997 cp ACTIVE_YE vs INACTIVE; 1135264_2003 eq INACTIVE vs ACTIVE_YE; 1065598_2011 eq INACTIVE vs ACTIVE_YE.

Malformed deposit named for lane 13's disposition: 354707_2006-lane07.json (residue form).

Supply: pool after audit-hold exclusion stands at 0 and the seed-20261206 draw queue is consumed through position 500 — supply gap for lanes 08/12; the cure is commissioned to lane 02 in this pass (next draw authoring in the Batch-3 composition form, exclusions updated to the current register and all prior draws/batches).
