# Restart reconcile e6e113c7 — lane 02 per-run account (ember-ridge-94 wedge)

Session disposition: ember-ridge-94 WEDGED (venue-state sampled 2026-11-29T14:09:10Z: 35 wedged + 2 stalled of 37 jobs, CPU delta 0). No further lane-02 fires onto it from the coordinator's stop (14:14Z). The two audit re-fires dispatched at 14:02Z/14:06Z (audit-1584480 T140254Z, audit-823277 T140629Z) predate the stop and stand in the not-collectable set. Disposition of the session itself (recover / replace / surrender the lease, deadline 17:33:04Z) is with the venue-runner owning thread; lane 02's re-drives wait on a healthy session and land locals-first per the venue order, Colab high-ram for the hits fan-out remainder.

## Collected terminal failures (13) — on-disk results secured to scratch/efts-hits-collected/ (collect-manifest.json carries per-file bytes + sha256)

- derivative-efts-hits-c02-20261129T123506Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 15; hits_stored: 68491; hits.jsonl 22888098 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c03-20261129T123506Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 14; hits_stored: 69663; hits.jsonl 23426776 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c04-20261129T123506Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 30; hits_stored: 74028; hits.jsonl 23743289 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c05-20261129T123507Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 8; hits_stored: 28882; hits.jsonl 9255602 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c07-20261129T123907Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 19; hits_stored: 26537; hits.jsonl 8897619 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c08-20261129T123907Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 8; hits_stored: 27553; hits.jsonl 10013920 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c09-20261129T123907Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 16; hits_stored: 21854; hits.jsonl 7364096 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c11-20261129T124237Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 0; hits_stored: None; hits.jsonl 0 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c12-20261129T124238Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 0; hits_stored: None; hits.jsonl 590205 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c13-20261129T124237Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 0; hits_stored: None; hits.jsonl 1059022 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c14-20261129T124237Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 0; hits_stored: None; hits.jsonl 1375242 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-efts-hits-c15-20261129T124237Z: efts-result {ok: false, returncode: 1}; harvested cells checkpointed: 0; hits_stored: None; hits.jsonl 806838 B secured. PARTIAL harvest — the shard's unharvested remainder re-drives from its staged progress on a healthy session; the secured hits stand as the harvested cells' set of record.
- derivative-blackhills-orig-20261129T122641Z: FAILED venue-side, AssertionError in resolve_accession — candidates [] for match {form: 10-K, report_year: 2011}. FINDING (lane-02 payload defect, not a filing absence): resolve_accession scanned only filings.recent, which does not reach a 2011 filing for a frequent filer; the FY2011 10-K lives in the additional submissions files. Cure landed in harvest/index_capture.py (resolver now walks filings.files when recent yields no candidate) and restaged into all 27 capture job dirs (14 submissions-match targets affected, incl. hcp-orig FY2007 and the ten period-pinned correctives). Black Hills re-drives with the fixed payload on a healthy session — not re-fired blind in its failed form. Wrap log secured in the collect manifest.

## Partial (1)

- derivative-efts-hits-c01-20261129T123507Z: only hits.jsonl.pulling (23,418,846 B) on disk, pull never completed, no result/progress. Secured as hits.jsonl.partial in the collect manifest; the range re-drives with the not-collectable set.

Note on c12-c15: hits.jsonl carries bytes (0.59-1.38 MB) with zero checkpointed cells — uncheckpointed first-cell output; the re-drive from staged progress is the set of record and the secured bytes stand as evidence only.

## Not collectable (42) — no local results; re-drive on a healthy session

- derivative-access-fy1996-20261129T133146Z (job derivative-access-fy1996, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-audit-1423902-20261129T130544Z (job derivative-audit-1423902, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-audit-4127-20261129T130544Z (job derivative-audit-4127, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-audit-790051-20261129T130544Z (job derivative-audit-790051, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-audit-91142-20261129T130544Z (job derivative-audit-91142, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-audit-95953-20261129T130544Z (job derivative-audit-95953, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-azz-fy2000-20261129T123325Z (job derivative-azz-fy2000, manifest leg stuck, record state starting): no collectable output; re-drive on the replacement/healthy session.
- derivative-azz-fy2000-20261129T132346Z (job derivative-azz-fy2000, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-cascade-fy2000-20261129T123327Z (job derivative-cascade-fy2000, manifest leg stuck, record state starting): no collectable output; re-drive on the replacement/healthy session.
- derivative-cascade-fy2000-20261129T132346Z (job derivative-cascade-fy2000, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-conagra-fy1996-20261129T133144Z (job derivative-conagra-fy1996, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-cp-pass4-20261129-20261129T122230Z (job derivative-cp-pass4-20261129, manifest leg stuck, record state starting): no collectable output; re-drive on the replacement/healthy session.
- derivative-csc-fy2000-20261129T123324Z (job derivative-csc-fy2000, manifest leg stuck, record state starting): no collectable output; re-drive on the replacement/healthy session.
- derivative-csc-fy2000-20261129T132346Z (job derivative-csc-fy2000, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-darden-fy1999-20261129T133147Z (job derivative-darden-fy1999, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c06-20261129T123907Z (job derivative-efts-hits-c06, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c10-20261129T123906Z (job derivative-efts-hits-c10, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c16-20261129T124512Z (job derivative-efts-hits-c16, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c17-20261129T124512Z (job derivative-efts-hits-c17, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c18-20261129T124514Z (job derivative-efts-hits-c18, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c19-20261129T124512Z (job derivative-efts-hits-c19, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c20-20261129T124512Z (job derivative-efts-hits-c20, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c21-20261129T124830Z (job derivative-efts-hits-c21, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c22-20261129T124831Z (job derivative-efts-hits-c22, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c23-20261129T124830Z (job derivative-efts-hits-c23, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c24-20261129T124831Z (job derivative-efts-hits-c24, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c25-20261129T124832Z (job derivative-efts-hits-c25, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c26-20261129T124831Z (job derivative-efts-hits-c26, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-efts-hits-c27-20261129T124832Z (job derivative-efts-hits-c27, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-energizer-ex13-20261129T133143Z (job derivative-energizer-ex13, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-hcp-orig-20261129T122640Z (job derivative-hcp-orig, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-heinz-fy1996-20261129T133144Z (job derivative-heinz-fy1996, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-hollywood-orig-20261129T133146Z (job derivative-hollywood-orig, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-ktron-fy2002-20261129T133144Z (job derivative-ktron-fy2002, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-ktron-fy2003-20261129T130057Z (job derivative-ktron-fy2003, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-propharm-orig-20261129T133146Z (job derivative-propharm-orig, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-smithfield-fy1998-20261129T123326Z (job derivative-smithfield-fy1998, manifest leg stuck, record state starting): no collectable output; re-drive on the replacement/healthy session.
- derivative-smithfield-fy1998-20261129T132346Z (job derivative-smithfield-fy1998, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-tranzonic-fy1996-20261129T123328Z (job derivative-tranzonic-fy1996, manifest leg stuck, record state starting): no collectable output; re-drive on the replacement/healthy session.
- derivative-tranzonic-fy1996-20261129T132346Z (job derivative-tranzonic-fy1996, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-verizon-ex13-20261129T125827Z (job derivative-verizon-ex13, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.
- derivative-wafed-ex13-20261129T125827Z (job derivative-wafed-ex13, manifest leg stuck, record state polling): no collectable output; re-drive on the replacement/healthy session.

Count check: 13 collected + 1 partial + 42 not collectable = 56 of 56 manifest entries. The manifest as read carries 56 entries (51 distinct jobs; the five fy re-drive pairs doubled), one more than the 55 in the coordinator's classing — the per-run lines above are the full manifest set, so the difference is in the classing count, not in coverage.

## Addendum — late completions found on the run records after the wedge sample (2026-11-29 ~14:41Z)

Three runs classed not-collectable from the wedge sample read terminal-complete/failed on their records with outputs pulled; collected in this movement:

- derivative-wintrust-ex13-20261129T133146Z: COMPLETE. EX-13.1 c93095exv13w1.htm (1,467,826 B, sha256 4072b684…) landed at store/ex13/1015328-fy2004/ with capture note harvest/wintrust-ex13-capture.md. Discharged.
- derivative-verizon-ex13-20261129T125827Z: COMPLETE. EX-13 dex13.htm (1,523,845 B, sha256 c7d7bf22…) landed at store/ex13/732712-fy2005/ with capture note harvest/verizon-ex13-capture.md. Discharged.
- derivative-efts-hits-c10-20261129T123906Z: FAILED terminal (efts-result {ok: false, returncode: 1}, 0 checkpointed cells, 0 hits) — joins the collected terminal failures in scratch/efts-hits-collected/; its range re-drives in the local fan-out (c10l).

Revised classes: collected 16 (13 + c10 + wintrust + verizon), partial 1, not-collectable 39.
