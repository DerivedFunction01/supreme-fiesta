# PACKET 1403077_2007 — GENERIC CALIBRATION READ (blinded)

- accession: 0001193125-08-070024
- era: fas133
- primary: d10k.htm (67392 bytes, sha256 a50c9a2a1bee69f2bc6d7d641dfb46f36847df2febd200843e2c5f64481469ba)
- guard: {'declared_type': '', 'role': '', 'alarms': [], 'blocks': ['shell primary (declared undeclared): no Part II headings and no financial-statements surface in the body']}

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

Deposit: queue/seen-pass1/deposits/1403077_2007-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.
