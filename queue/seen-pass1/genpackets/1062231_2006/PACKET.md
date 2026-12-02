# PACKET 1062231_2006 — GENERIC CALIBRATION READ (blinded)

- accession: 0001062231-07-000009
- era: fas133
- primary: form10-k.htm (553792 bytes, sha256 5465824a0123d456d158f84d129d63e93002238f3c8727f50ae590834122fdf0)
- guard: {'declared_type': '10-K', 'role': 'primary', 'alarms': [], 'blocks': []}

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

Deposit: queue/seen-pass1/deposits/1062231_2006-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.

## COMPLETED SET — EX-13 LANDED (lane 13 re-issue)

Exhibit 13 for accession 0001062231-07-000009 landed at lane 02
(0e051577, store/captures/1062231ex13/) and is staged here as
exhibit.bin (2,556,917 B, sha256 e83d6233f0ca0e07…), verified
against its index-manifest.

COMPLETION READ: the standing gen UNKNOWN completes on this set —
read primary + exhibit whole and return the gen row in the
standing genread form, superseding the UNKNOWN deposit.
