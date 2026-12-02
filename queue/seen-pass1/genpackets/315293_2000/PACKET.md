# PACKET 315293_2000 — GENERIC CALIBRATION READ (blinded)

- accession: 0000948572-01-000011
- era: pre2001
- primary: 0001.txt (95067 bytes, sha256 1978edac09388150289115a652bccdf8a394bc08dadb4986faae9f462732e54c)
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

Deposit: queue/seen-pass1/deposits/315293_2000-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.

## COMPLETED SET — EX-13 LANDED (lane 13 re-issue)

Exhibit 13 for accession 0000948572-01-000011 landed at lane 02
(717321ce, store/captures/315293ex13/) and is staged here as
exhibit.bin (264,438 B, sha256 206774f1b109ee0f…), verified against
its index-manifest.

COMPLETION READ: the standing gen UNKNOWN (incorporation boundary)
completes on this set — read primary + exhibit whole and return the
gen row in the standing genread form, superseding the UNKNOWN deposit.
