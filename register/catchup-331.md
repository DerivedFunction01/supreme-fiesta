# Catch-up 331 — 773141 FY2019 completion entered; entry_seq drift cured

1 completion read, 5 events; register at
19,184 events. Decided filings 2,914 (the key
was already counted in no decided total while
UNRESOLVED; it decides now). Lane 08's read on
the completed set: ir ACTIVE (HomeAmerican's
rate locks and MBS forward sales outstanding
at the anchor, the forward-sale-commitment
genus), the other four INACTIVE.

MACHINERY DEFECT FOUND AND CURED AT INTAKE:
the deposit entered whole but did not govern
— the store's entry_seq stood at 1,766 against
a standing max entry_id of 17,419 (a recovery
had re-seated a differently named sequence),
so the new set drew ids 1761–1765 and sorted
before the UNRESOLVED sets it supersedes in
both the store's heads view and the CSV's file
order (the catch-up 285 class, root-caused
this time). Cure: the completion set's ids
re-seated to 17420–17424, entry_seq restarted
at 17425, the stray sequence dropped, and a
supersession guard landed in cmd_deposit —
before inserting, it re-seats entry_seq
whenever its next value would not exceed the
standing maximum. Post-cure verification:
store heads and CSV file-order heads agree on
every key (0 diffs), and this key's heads are
the completion set in both orders.
