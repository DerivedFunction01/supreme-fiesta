# PACKET 1763731_2020 — GENERIC CALIBRATION READ (blinded)

- accession: 0001104659-21-041129
- era: asu
- primary: tm211172d1_10k.htm (1014540 bytes, sha256 a57c75254827d96bfe35994c152e8f8d01c67be3d9d72d822d78eb64683c35c7)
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

Deposit: queue/seen-pass1/deposits/1763731_2020-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.