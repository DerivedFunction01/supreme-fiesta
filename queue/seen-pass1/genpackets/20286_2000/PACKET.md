# PACKET 20286_2000 — GENERIC CALIBRATION READ (blinded)

- accession: 0000950152-01-500561
- era: pre2001
- primary: l87259ae10-k.txt (77458 bytes, sha256 47a3a80917bb329cbfde3b50234bae70136653f1fc9cd8f7f04feae3155d3218)
- guard: {'declared_type': '', 'role': '', 'alarms': [], 'blocks': []}

## READ INSTRUCTION — GENERIC QUESTION ONLY

Read the filing whole and answer ONLY the generic question: does this
filing carry present-use-anchored generic derivative or hedging language
attesting ACTUAL derivative use that no named instrument in the text
grounds in one of the five classes (ir/fx/cp/cr/eq)?

- gen ACTIVE_YE: generic language attests a carried position or an
  in-year derivative activity, present-use anchored (the filing's own
  year in the assertion's date position, or a present-usage word).
- gen INACTIVE: the generic language is boilerplate only — policy or
  mechanics prose, hedge-accounting or valuation exposition, capability
  or modal programme language. Boilerplate is a decision, never an
  UNKNOWN.
- UNKNOWN only with a NAMED CAUSE on the row (anchor form ambiguous
  between two readings; span truncated at its evidence boundary;
  self-reference unattributable). A row without a named cause is a
  form defect.
- If the text names a specific instrument position the generic surface
  pointed at, record it as a PROMOTION NOTE on the gen row's evidence —
  do not return class verdicts.

Deposit: queue/seen-pass1/deposits/20286_2000-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.

## COMPLETED SET — EX-13 LANDED (lane 13 re-issue)

Exhibit 13 for accession 0000950152-01-500561 landed at lane 02
(477a9374, store/captures/20286ex13/) and is staged here as
exhibit.bin (174,367 B, sha256 521904c86aa93367…), verified against
its index-manifest.

COMPLETION READ: the standing gen UNKNOWN (incorporation boundary,
lane 13's Aon-form ruling) completes on this set — read primary +
exhibit whole and return the gen row in the standing genread form,
superseding the UNKNOWN deposit.
