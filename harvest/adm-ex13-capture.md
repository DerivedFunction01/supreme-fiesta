# ADM EX-13 document-set capture — outcome (lane 02, 2026-11-28)

**Captured.** CIK 7084 (ADM), FY2002, accession 0000007084-02-000017.
The primary (adm10k02.htm) delegates Items 7/7A/8 to its EX-13; the
exhibit was resolved from the filing's own document index at capture
time (the index carries document types; the primary's Item 15 names
the exhibit descriptively only).

The filing carries the EX-13 in two forms; both were captured raw:

| document | type | bytes | sha256 |
|---|---|---|---|
| adm10kx13.htm | EX-13 | 521,092 | a41c7f16c67fffe681d91b1f8286c81dc39fa29baef31f036379727ba58e2dff |
| adm10kx13.pdf | EX-13 | 89,780 | 4eaf3bdee9152b6cd81222ea07d7cb4c28a7f57ebd336112fc36fa2413a274a3 |

Source: https://www.sec.gov/Archives/edgar/data/7084/000000708402000017/
(the .htm is the SGML-wrapped exhibit, header TYPE EX-13, "ADM 2002
10K EX-13 PORTIONS OF ANNUAL REPORT"). Payloads held untracked at
`store/ex13/7084-fy2002/` per TRACKING.md.

Route: Colab standard session teal-delta-62, caller
derivative-user:lane-02; run `derivative-adm-ex13-20261129T030051Z`
(payload wrote to its run dir under the pre-fix wrap; outputs
salvaged complete by collect run
`derivative-collect-runs-20261129T032245Z`).

Lane 13's three UNRESOLVED ADM FY2002 rows (ir/fx/cp) can now be
adjudicated from the exhibit (`evidence_document=ex13`); the
document-set capture owed entry in lanes/02-harvest-store.md is
discharged by this capture.
