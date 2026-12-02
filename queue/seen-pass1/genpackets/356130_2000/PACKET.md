# PACKET 356130_2000 — GENERIC CALIBRATION READ (blinded)

- accession: 0000356130-01-500005
- era: pre2001
- primary: bus00.txt (130339 bytes, sha256 122f5d0da66ee92ad93daf0e1e2fcbceb8563856138c8510b4dea259bd4bd7b6)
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

Deposit: queue/seen-pass1/deposits/356130_2000-genread-<lane>.json — one
deposit object whose classes carry ONLY the gen row (state, evidence,
dedesignated false; UNKNOWN rows carry the named cause in evidence).
Commit per filing.

## COMPLETED SET — EX-13 LANDED (lane 13 re-issue)

Exhibit 13 set for accession 0000356130-01-500005 landed at lane 02
(commit 69fd0b1e, store/captures/356130ex13/) and is staged here,
sha256-verified against its index-manifest:
- exh13a.bin (8,439 B, sha256 a304fee813623554…)
- exh13b.bin (48,412 B, sha256 8f3c42bc0ae6880b…)
- exh13c.bin (106,331 B, sha256 ba6b2d727bc1c5f8…)
- exh13d.bin (2,685 B, sha256 dcb3df457d3a941c…)

COMPLETION READ: the standing gen UNKNOWN (incorporation boundary —
Items 7/7A/8 delegate to Exhibit 13(b)/(c)) completes on this set:
read primary + all four exhibits whole and return the gen row in the
standing genread form, superseding the UNKNOWN deposit.
