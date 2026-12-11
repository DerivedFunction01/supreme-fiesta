# Restart reconcile — boot e57cc173 (VM restart 2026-11-29T16:41:52Z)

Lane 02's set from the coordinator's manifest (24 entries; 23 lane 02 + 1 lane-03 record-state line). Dispositioned once on current session-side state; the opal c16–c20 subset is dispositioned here once across this manifest and boot 0171108d's — not twice. One entry in the manifest (c04l) appears twice (an old starting record and its re-fire); c03l, absent from the manifest, is dispositioned in the addendum line the coordinator supplied (completed pre-restart).

## Shared cause, named once

The whole local hits wave (c01l–c15l second tranches + cr1) died in one event adjacent to the restart: records terminalized FAILED with host processes gone at 16:40:46Z reads, the runner's terminalize burst following at 16:47–16:49Z. Not fifteen independent failures — one shared-cause event at the restart boundary. Checkpointed progress stands per tranche in each run dir (hits.jsonl sizes below); the re-drive form follows from the cause: re-fire each job whole in its tranche-chain form, resuming from the predecessor run dir.

## Per-run dispositions

| run | venue | state read | disposition |
|---|---|---|---|
| c01l-20261129T161443Z | local-main | FAILED (shared cause); hits.jsonl 80,590,717 B checkpointed | re-drive: next tranche fired in this movement |
| c02l-20261129T161525Z | local-hp | FAILED (shared cause); 122,373,139 B | re-drive: next tranche fired in this movement |
| c03l-20261129T161640Z | local-main | COMPLETE 16:32:41Z, pre-restart; tranche complete, hits stored 368,924, rc=0; hits.jsonl 119,017,476 B | COLLECTED — range complete, stands |
| c04l-20261129T143758Z | local-hp | starting, never launched (record predates the fixed-form re-fire) | WRITTEN OFF — superseded by T161800Z and its re-drive |
| c04l-20261129T161800Z | local-hp | FAILED (shared cause); 54,113,585 B | re-drive |
| c05l-20261129T161919Z | local-main | FAILED (shared cause); 152,334,356 B | re-drive |
| c06l-20261129T162033Z | local-hp | FAILED (shared cause); 60,032,843 B | re-drive |
| c07l-20261129T162116Z | local-main | FAILED (shared cause); 73,585,905 B | re-drive |
| c08l-20261129T162228Z | local-hp | FAILED (shared cause); 67,390,297 B | re-drive |
| c09l-20261129T163521Z | local-main | FAILED (shared cause); 15,567,704 B | re-drive |
| c10l-20261129T163622Z | local-hp | FAILED (shared cause); 5,996,070 B | re-drive |
| c11l-20261129T163703Z | local-main | FAILED (shared cause); 4,413,193 B | re-drive |
| c12l-20261129T163759Z | local-hp | FAILED (shared cause); 2,155,148 B | re-drive |
| c13l-20261129T163848Z | local-main | FAILED (shared cause); 1,283,279 B | re-drive |
| c14l-20261129T163929Z | local-hp | FAILED (shared cause); 0 B (had just started) | re-drive whole |
| c15l-20261129T164014Z | local-main | FAILED (shared cause); 0 B (had just started) | re-drive whole |
| cr1-20261129T154418Z | local-hp | FAILED (shared cause); 87,534,023 B checkpointed | re-drive FIRST (lane 14's gating collection) |
| c16-20261129T151517Z | — | starting, session None; the known unlaunched record | WRITTEN OFF — superseded by the resumed T153541Z; stands dispositioned once (0171108d generation) |
| c16-20261129T153541Z | opal-delta-64 | polling; on the lease jobs list at the 16:40:12Z pulse (ok) | CARRIED — live session-side; the VM restart does not reach Colab execution; collect at tranche completion |
| c17-20261129T151551Z | opal-delta-64 | polling; lease jobs list 16:40:12Z | CARRIED |
| c18-20261129T153802Z | opal-delta-64 | polling; lease jobs list 16:40:12Z | CARRIED (duplicate pair — cell-identical, merges at assembly) |
| c18-20261129T154655Z | opal-delta-64 | polling; lease jobs list 16:40:12Z | CARRIED (duplicate pair) |
| c19-20261129T152101Z | opal-delta-64 | polling; lease jobs list 16:40:12Z | CARRIED |
| c20-20261129T152351Z | opal-delta-64 | polling; lease jobs list 16:40:12Z | CARRIED |
| derivative-mining-opt-probe-local-20261129T163703Z | local-main | COMPLETE 16:42:57Z | not lane 02's (caller derivative-user:lane-03) — record state only |

Counts: 24 manifest entries dispositioned of 24, missing: none. Lane 02: 1 collected-complete (c03l), 6 carried (opal), 15 re-driven (13 wave + c15l + cr1 — the wave's fifteen FAILED records), 2 written off (c04l-old, c16-old).

## Supplement — the cause, named from the runs' own output (2026-11-29 ~12:20 EST)

The re-driven wave failed again (cr1 + c01l–c15l except c02l, terminalized FAILED 17:14–17:15Z), and its records name the cause the first pass could not: **every failed record's traceback ends `urllib.error.HTTPError: HTTP Error 403: Forbidden`, raised from harvest_efts.py's efts() after efts_retry's four short retries.** The first wave's records carry the same 403 + rc=1 — the wave was dying on the wall in the restart window (its progress files froze ~16:40Z, before the 16:41:52Z boot); the restart was coincident, not causal, and the shared-cause line above stands corrected to this mechanism.

- Timing: re-drive progress froze 17:08–17:10Z on both locals simultaneously — a step change, not per-job failures.
- Contrast case: c02l's remainder was one leaf (gen.hedging); it finished at 17:04Z, before the wall. c03l completed at 16:32Z. Nothing about their inputs differs — only their finish times relative to the wall.
- Mechanism: EFTS fair-access enforcement tripping under aggregate volume. The re-drive put 15 harvesters back on EFTS at once; the hits phase paged at full speed (~1.3 pages/s per client, no pacing — the 0.22s pacing applied only between count cells), so aggregate request rate ran far above the pace the counts phase had sustained for hours. The payload's own UA is not the cause (the same payloads ran clean for hours at lower concurrency).
- Payload defect compounding it: efts_retry treated 403 as a transient error (4 tries, 5–20s sleeps) and then raised fatally — a wall signal read as a job failure.

Cure landed (commit 3d90df1, restaged into all 78 job dirs): 403/429 now backs off exponentially inside the job (60s doubling to 480s, jittered, 10 wall tries) instead of raising; hits paging gains the 0.22s pacing. Result-preserving — same queries, slower under enforcement. Resumption form: cr1 fires alone as the probe; if it holds, the wave re-fires in bounded waves under a concurrency cap across both locals (4 EFTS clients), not 15 at once. Opal's six jobs were still on the lease at the 17:10:26Z pulse (Colab egress unwalled at that read); their tranche ends read separately.

## Supplement 2 (2026-11-29 ~13:32 EST) — the opal wave's cause, named

Question put: the hits family has now failed on local-main, local-hp and
Colab; name the cause from the failure text across the records, the
exotic-counts run on opal read as shared evidence.

What the records say:

- c21 (opal, derivative-efts-hits-c21-20261129T180034Z): terminal
  event is the collector's reap — `reaped: {reason: wedged, exit_code:
  1, cpu_delta_s: 0.0, age_s: 1572.6}` at 18:27:24Z. The payload never
  raised: pull failures show hits.jsonl still growing at 18:14:44Z
  (20,179,216 B landed against a 20,098,169 B remote size) and the
  progress file growing at 18:15:17Z — the job was alive and writing
  12 minutes before the reap.
- Exotic counts (opal, derivative-efts-counts-exotic-20261129T175814Z):
  the identical terminal form — reaped wedged, cpu_delta_s 0.0,
  exit_code 1, at 18:22:55Z, age 1405 s.
- Both jobs carried the cured payload (the 403/429 long-backoff code is
  present in both staged copies, verified by read).

Named cause: **the terminal event on opal was the collector's
CPU-delta wedge reap of a CPU-silent process, and the CPU silence is
the cured payload's designed state** — under a 403 wall episode the
harvester sleeps 60 s doubling to 480 s between retries (and paces
0.22 s between ordinary calls), consuming ~zero CPU for minutes at a
time. A wedge detector keyed on CPU delta cannot distinguish
riding-out-the-wall from wedged, and reaped both jobs as failures.
The local runs of the same payload are not wedge-reaped on this rule
(the cr1 probe has run past an hour on local-hp), which is why the
identical job lives on the locals and dies on Colab: the difference is
the collector's wedge rule, not the venue's health, the restart, or
transport. The probable trigger of the silence — a wall episode at
opal's source during 18:0x–18:2xZ, with six EFTS clients running
fleet-wide at fire time against the four-client cure's spirit — is
consistent with the aggregate-volume mechanism named in Supplement 1
but is not directly evidenced in the pulled outputs (the wrap log was
not collected; the growing-file pull failures are the last signs of
life). It is recorded as the probable trigger, not the proven one.

Cure, two-sided: lane 02's payload gains a liveness touch during wall
sleeps (efts-progress.json mtime + backoff counter updated at least
every 60 s, so a checkpoint-freshness reader sees life); the wedge
rule itself is the runner seat's — this naming routes to that seat
with the request that the verdict read checkpoint freshness alongside
CPU delta for jobs whose design sleeps. Until the joint cure lands,
opal placements of EFTS jobs carry the named risk: a wall episode
longer than the wedge window terminalizes the job as failed-wedged
with its checkpointed hits standing per run dir.

## Correction (2026-11-29 ~19:30 EST) — c04l …T143758Z footprint

The table row's "never launched" is corrected on the runner seat's
verification read: the run dir on local-hp stands with a partial
harvest (hits.jsonl 11,075,584 B, counts.json 28,287 B, leaves.json,
run.sh, tmp/), no exit file, no live process; the record never took a
launch stamp — the tree died unstamped after producing ~11 MB.
Disposition unchanged (written off; range complete under the later
c04l fires). Terminalized failed by the runner seat 2026-11-29 with
the partial harvest named on the record.
