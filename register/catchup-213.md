# Catch-up 213 — corrections to catch-up 211: two re-keys, the 1391390 flag, the liability-host line narrowed, a flag-form defect cured

Register at 14,459 entry events; decided filings stand
unchanged at 2,021 (two keys re-keyed, their draw keys
reverted to UNRESOLVED).
RE-KEYS (the 1301075 disposition; lane 08's round-33
account named both, and the covers verify): 1485003's
packet document is the 10-K "For the fiscal year ended
December 31, 2023" and 1581908's is the 10-K "For the
fiscal year ended December 31, 2016"; the register held
no prior key for either accession (0001485003-24-000005;
0001581908-17-000011), so both reads are entered under
their documents' designations — (1485003, 2023) and
(1581908, 2016), lane 08's reads entire, 1485003's eq row
carrying catch-up 211's adjudication. The draw keys
(1485003, 2024) and (1581908, 2017) — filing-year keys,
the counts file_year trap in register form — are
superseded to UNRESOLVED x5 with the miskey named on each
row; their fiscal-2024 and fiscal-2017 reports stand as
the named gaps. Both draw keys were verified unclaimed
after entry.
1391390 FY2010 ir dedesignated TRUE SUSTAINED (catch-up
211's face omitted the round's one flag; recorded here):
the caps priced ACTIVE on the row were initially
designated cash flow hedges, and the filing states
expressly "As of January 1, 2009, we no longer have
interest rate derivatives designated as cash flow hedges"
after the LIBOR-to-base-rate election change broke the
critical-terms match — an R-B6 express designation-removed
statement attaching to the very instruments carried at
the anchor. The 1618673 dating line governs later events
(a following year's dedesignation cannot set an earlier
read's flag); a prior event attested in the read document
for the anchor position is the flag's ordinary content.
THE LIABILITY-HOST LINE, BASIS NARROWED (no state moves):
catch-ups 208 and 211 stated the line as "a bifurcated
embedded feature of the issuer's own financing prices
eq.issuer" — overbroad as stated. The discriminator is
the UNDERLYING: a bifurcated feature whose underlying is
the issuer's own equity prices eq.issuer (1657214,
1301075, and the seven flipped cells of rounds 32-33, all
own-share conversion/redemption/price-protection
features); any other bifurcated feature classes by its
underlying as a position under R-B7/R-B15 — the standing
counter-form is 1166036 FY2010 (catch-up 206), whose
bifurcated puts in the filer's own notes price cr EXITED
because their payout is contingent on the filer's credit
events, not its share price. Lane 08's named boundary on
1485003 is sustained on its own point — the redemption
feature's settlement is an own-equity event, not a credit
event, so the cr line never engaged; the flip rests on
the own-equity scope alone. R-B7's letter ("bifurcated
features class by underlying like freestanding contracts")
and the line reconcile on the eq.issuer scope: own-equity
underlyings class to the issuer scope.
FLAG-FORM DEFECT, found and cured in this catch-up: the
first correction deposits for the two draw keys carried
dedesignated as the string "False"; reg.py's conversion
(line 274, raw truthiness) entered all ten rows as
dedesignated=true. A tree-wide scan confirms no lane
deposit carries the string form — the defect was confined
to lane 13's two authored files. Cured by supersession
carrying the boolean false; both keys now stand
UNRESOLVED with dedesignated false. Standing authoring
rule at this seat: deposit dedesignated values are JSON
booleans, never strings.
