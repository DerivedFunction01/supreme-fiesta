# Catch-up 589 — lane 08 round 120 (Batch 3 tranche 10) entered

Twenty deposits entered whole: ten filings decided, ten
interim shells. Decided filings 4,287 → 4,297; knowns.csv at
26,744 events.

Decided: 1403008 under FY2010 (ir ACTIVE_YE — interest rate
corridor outstanding at the anchor); 1172178 FY2011 (eq
EXITED_YE on the 1815903 counter-form — freestanding
liability-classified lender warrants at the opening instant,
ended in-year); 1258831 under FY2011; 1289441 under FY2009;
1405858 under FY2010; 1509261 FY2011; and the four FY2009
packets whose documents designate FY2008, entered under
FY2008: 1360886, 1366430, 1375793, 1415306 — the FY2009 keys
stand as named gaps. No dedesignated flags.

Interim shells (UNRESOLVED ×5, catch-up 486 convention; each
names its missing annual; captures commissioned at lane 02):
1288750_2010, 1308137_2010, 1431835_2010, 1329606_2011,
1345865_2011, 1364560_2011, 1437925_2011, 1321508_2012,
1344736_2012, 1355790_2012.

Face-form note from the round: tranche-10 PACKET.md faces
carry no FY token in the form lane 08's face regex expects, so
its face check read all 20 as mismatches; the claim machinery's
own cover check passed them and the reads anchored each
document's year from the document itself. No entry turned on
the face token.
