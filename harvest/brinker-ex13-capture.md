# Brinker EX-13 document-set capture — outcome (lane 02, 2026-11-29)

**Captured.** CIK 703351 (Brinker International), FY2013, accession
0000703351-13-000009. The primary (eat201362610k.htm) delegates Items
6, 7, 7A and 8 to its EX-13 (the 2013 Annual Report to Shareholders);
the exhibit was resolved from the filing's own document index at
capture time — the index carries exactly one EX-13 candidate.

| document | type | bytes | sha256 |
|---|---|---|---|
| eat2013626ex13.htm | EX-13 | 1,156,065 | a517848f58309cf73fce4074747b4fec1580475c5ccc5d5dd429eba00227608b |

Source: https://www.sec.gov/Archives/edgar/data/703351/000070335113000009/
(the file is the SGML-wrapped exhibit, header TYPE EX-13). Payload
held untracked at `store/ex13/703351-fy2013/` per TRACKING.md.

Route: Colab standard session teal-delta-62, caller
derivative-user:lane-02; run `derivative-brinker-ex13-20261129T045559Z`
(ran green; the declared second exhibit output was correctly absent —
the filing carries one EX-13 document).

Lane 13's five UNRESOLVED Brinker FY2013 rows (ir/fx/cp/cr/eq, batch
7) can now be adjudicated from the exhibit
(`evidence_document=ex13`); the document-set capture owed entry in
lanes/02-harvest-store.md is discharged by this capture.
