# PACKET 831641_2003 — GENERIC CALIBRATION READ (blinded)

- accession: 0001047469-03-041045
- era: fas133
- primary: a2124434z10-k.htm (194614 bytes, sha256 f6993b41e88377e0cf02793f32e7f814a2cd217154983a1f52fe5569d65729a9)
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

Deposit: queue/seen-pass1/deposits/831641_2003-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.

## COMPLETED SET — EX-13 LANDED (lane 13 re-issue)

Exhibit 13 for accession 0001047469-03-041045 landed at lane 02
(cf04dd43, store/captures/831641ex13/) and is staged here as
exhibit.bin (584,298 B, sha256-verified against its index-manifest).

COMPLETION READ: the standing gen UNKNOWN (incorporation boundary:
Items 5, 6, 7, 7A, 8 delegated to the 2003 Annual Report to
Stockholders) completes on this set — read primary + exhibit whole
and return the gen row in the standing genread form, superseding
the UNKNOWN deposit.
