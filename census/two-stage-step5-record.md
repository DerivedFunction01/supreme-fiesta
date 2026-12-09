# Two-stage compiler — step 5 (proof) record

## Verdict

- **The step's gate is GREEN (by re-proof)** over the final tip
  `72dc454d4`: run `deriv-compiler-proof2-20261207-20261207T170657Z`,
  staged tree verified from the run record (TREE_VERIFY match on
  `families/proofplan.py` sha256 `522c0656f7…`; tarball sha256
  `ad45085686…`). Format and lint clean; scanners 0 findings;
  pytest 195 passed on the re-proof (153 standing + 42 proof).
  Attempt 1 read 2 failed / 193 passed — both failures
  pytest-timeout (>60.0s) under co-tenancy, mechanism at F6.
- **Leg 3 (generator face) is COMPLETE**: run
  `deriv-compiler-proof-leg3s-20261207-20261207T164308Z` finished
  venue-side RC=0 over tree `babcdedf8` (the leg-3 code path is
  byte-identical at the final tip; the intervening commit touched
  only leg-2's register/specimen inputs). 877 renders, zero
  false-positive fires, the bridge correspondence measured entire
  (§4). Its outputs reached this record by salvage (F7).
- **Leg 1 (Stage A counts) is CLOSED AS LOST**: run
  `deriv-compiler-proof-leg1-20261207-20261207T154645Z` (first
  lane's fire, tip tree `ba22e1270`; the successor cures do not
  touch leg 1's code path) was lost with the local-main node
  during the tailnet outage. Its launch was confirmed at
  17:39:56Z and its last evidence stands at 20:23:10Z; no
  terminal record, verdict, or collection is possible. Its
  product — the per-family register comparison — re-places on
  Colab as a fresh fire of a Colab-formed leg-1 job under a
  separate commission when the placement queue admits it (§7).
- **Leg 2 (Stage B register campaign) is UNEXECUTED**: eight
  fires across two lanes, every one a launch casualty on the
  packet-parts upload (F8). No leg-2 verdict stands on any tree.
  The successor job `deriv-compiler-proof-leg2s-20261207` stands
  sealed with the cured inputs (register and specimens as
  untracked JSON) and fires when the route sustains the upload.
  The per-class P/R report is leg 2's product and is outstanding
  with it.

## 1. The adapter and its proof

`families/proofplan.py` adapts the Stage A firing plan
(`census/stage-a-compiled.json`, 498 entries) to the Stage B
firing contract. The inversion (the artifact's dependents against
the contract's depends_on) is proven in both directions by
`test_proof_adapter.py::InversionTests`; cap-split parts derive
from the counts master by dependent name — the master is keyed by
the register's leaf ids and the artifact's named sets reuse those
ids (177 set names stand in the standing master), so set-only
dependents derive in production exactly as leaf dependents do
(the fixture defect that obscured this is F3). Form legs are
refused by name; `adapt()` raises on cap refusals always, on form
refusals unless `allow_form_refusals=True`.

## 2. Firing census (both lanes)

| Run | Tree | Face | Disposition |
|---|---|---|---|
| proof T143409Z | `902505c75` | ran-red | gate.md never collected; the format defect (F1) is proven on proofchains.py bytes identical in its tree |
| proof T154125Z | `ba22e1270` | ran-red | format leg — gate.md in evidence (proof.py, proofchains.py) |
| leg1 T143611Z | `3eb892e34` | launch | connection closed — storm casualty, no verdict |
| leg1 T143809Z | `3eb892e34` | ran-green | EMPTY GREEN — all 7 declared outputs missing; no verdict content stands |
| leg1 T154645Z | `ba22e1270` | lost | lost with the local-main node during the tailnet outage; last evidence 20:23:10Z, no verdict or collection; §7 |
| leg2 T150532Z–T160625Z (6 fires) | tip (campaign tarball) | launch ×6 | packet-parts upload died at chunk 0/2 over the forwarder — no verdict on any tree |
| leg3 T144212Z | `9f275b694` | ran-green | EMPTY GREEN — leg3.json and leg3-run.log missing; the 88s face cannot have executed the campaign |
| leg3 T154342Z | tip | launch | storm casualty |
| leg3 T155009Z | `ba22e1270` | ran-red | CRASH — the self-near defect (F2) |
| proof2 T164207Z (successor gate) | `babcdedf8` | ran-red | scanners leg (F5), both attempts; gate.md collected |
| leg3s T164308Z (successor) | `babcdedf8` | ran-green | COMPLETE venue-side; outputs' pull failed (F7), recovered by salvage T171654Z |
| leg2s T164651Z (successor) | `72dc454d4` inputs | launch | part0 upload, banner-exchange timeout |
| proof2 T165743Z (successor gate) | `72dc454d4` | ran-green | EMPTY GREEN — gate.md missing at settle |
| proof2 T170657Z (successor gate) | `72dc454d4` | ran-green | **the step's gate verdict: green (by re-proof)**, gate.md in hand |
| salvage T171458Z | — | launch | venue mkdir, connection closed |
| salvage T171654Z | — | ran-green | leg3.json + leg3-run.log recovered, hashes in the salvage log |
| leg2s T172225Z (successor, amended inputs) | `72dc454d4` | launch | part1 chunk 0, kex reset — 31.7 min dispatch |

## 3. Findings and cures

- **F1 — format/lint (the build's authoring form).** All seven
  step-5 files unformatted; 9 lint findings. The first lane's
  gates died here, before pytest — the proof tests had no verdict
  anywhere until this lane's pre-check. Cured at `babcdedf8`
  (ruff format + check --fix + one manual unused-variable rename).
- **F2 — document-tier self-near defect (binds the tip).**
  `proof.leg_doc_sets` built a ChainSpec declaring one slot set
  twice when a NEAR leg's operands are the same token — the
  compiled sets `gen.nu_nil_nil` (`near(nil,nil,4)`) and
  `gen.nu_zero_zero` (`near(zero,zero,4)`); chainspec refuses the
  duplicate and leg 3 crashed (T155009Z). Cured at `babcdedf8`:
  the leg's chain declares each distinct slot once. Pinned by
  `DocumentTierTests.test_self_near_set_evaluates` over the
  emitted artifact (the chainspec evaluator's self-pairing at
  gap 0 is the standing semantics and is unchanged).
- **F3 — test-fixture defect.** `synthetic_counts` modeled the
  counts master as keyed by compiled-leaf sources only; 19 of the
  38 capped legs have set-only dependents and refused derivation
  against the fixture while deriving against the real master
  (§1). The fixture now rows set dependents in the same form.
- **F4 — checklist condition 11 overstated.** The pin asserted
  the B-zero shape validates under the nonuse role; the standing
  validator refuses it ANCHOR_MISSING there — the role requirement
  met, the anchoring rule failed, the family standing in the
  artifact as fence material (`gen.zero_not_*` refused
  anchor-missing at lowering). The validator stands; the pin now
  asserts the refusal fact under the role, with the disposition
  on the condition's face — the condition-4 precedent form (an
  owner ruling supersedes the evaluation's form).
- **F5 — scanner findings on `census/run_proof.py`** (successor
  gate T164207Z, scanners leg, both attempts): live-specifics ×4
  (the SPECIMEN_DOCS register doc ids in tracked code) and
  csv-loader ×1 (load_register's csv.DictReader outside the
  sanctioned surfaces). Cured at `72dc454d4`: the specimen
  selection is a call-site input (`--specimens`, untracked JSON)
  per the file's own standing form, and the register input
  arrives as JSON rows (the call site's staging converts its CSV
  interchange export). Scanners read 0 on the cured tree.
- **F6 — gate attempt-1 timeouts.** Two tests
  (Condition06TableRowIsolation, TrapTests issuer-side) crossed
  the 60.0s per-test timeout on attempt 1 (106.02s wall) while
  leg 3's 16-worker campaign and leg 1's harvest shared the host;
  attempt 2 ran clean in 39.92s (195 passed) after leg 3
  finished. The verdict form is the venue contract's
  green-by-re-proof; the mechanism and both timings stand here,
  and the proof tests' cost shape is a step-6 inheritance (§6).
- **F7 — empty greens are a collection-leg class, not verdicts.**
  The first lane's two ran-green runs collected nothing. The
  successor window adds: gate T165743Z (gate.md missing at
  settle) and leg3s T164308Z, whose record carries the pull
  failures verbatim (leg3.json: connection closed 17:08:40Z;
  leg3-run.log: kex reset 17:08:48Z) — the run completed
  venue-side and its outputs stood in its run dir; salvage run
  `deriv-compiler-proof-salvage-20261207-20261207T171654Z`
  recovered both (leg3.json sha256 `5186ca0c7…`, 865,322 bytes).
  The transport defect itself routes to the venue seat; this
  lane does not fix shared infrastructure.
- **F8 — leg-2 transport class.** Eight fires, one failure mode:
  the 1.37 GB packet-parts upload (8 parts, byte-splits of one
  gzip stream, ~9,267 packet bodies) dies on the forwarder
  (chunk 0/2 resets, banner timeouts, a 31.7-minute dispatch
  dying at part1). Re-compression gains nothing (measured: the
  stream's head recompresses 180,000,000 → 179,121,678 at
  gzip -9); a register-filtered re-pack gains nothing (the pack
  was built for the register bodies). Leg 2 fires when the route
  sustains the upload or the packets are staged venue-side by
  another route.

## 4. Leg 3 — the generator face and the leaf-shape bridge

Population: the greenfield standing tip `9592c6e9b` (tarball
sha256 `cd60a3253…`), panels proof-panel + recurrence-panel × 5
seeds × 6 renders plus the falsepos/contexts/standards surfaces
× 4 eras × 3 seeds — 877 renders, 960 distinct proposed shapes.

- **False-positive face: zero fires** over the falsepos,
  contexts, and standards surfaces (`fp_fires` empty).
- **Detector fires on the synthetic population** (`fires_total`):
  termination_combination 55, termination_closure 16,
  termination_s3 8, none_at_anchor 17, nu_absence 17,
  nu_potential 5, nu_permission 7, aoci_live 51,
  futures_stance 15, mc1_ir 19, ir_anchor_ge2 26, fx_gate_ge2 23,
  fx_gate_any 36, fx_active_leaves 94, cp_active_leaves 35,
  cr_active_leaves 60, eq_active_leaves 4, dedesig_language 1.
  Zeroes as rendered: termination_completion, termination_
  causation, nu_programme, aoci_residue, issuer_side,
  npns_election, cp_prefix_family, eq_pairs, tree_mc1_ir — the
  synthetic population renders none of those shapes (its truth
  side carries grounds "none" and did_not_hold/denial nonuse),
  so the zeros are the population's face, not detector findings.
- **Bridge correspondence** (960 distinct shapes): exact 49,
  head-token 75, leaf-carried 3, phrase-chain 0, composition 0,
  **divergent 833** (by kind: phrase 488, near 267, term 78).
  Correspondence concentrates where the plan prices it:
  shared/designation 58/251, cr/denials 16/39, cr/positions
  11/51, ir/positions 11/95, cp/positions 6/44. The divergent
  mass is the generator's prose shapes (sentence fragments whose
  token sets exceed any single compiled leaf by construction)
  against an EFTS-measured leaf population. The bridge
  instrument classifies divergence but does not separate it into
  lowering loss / chain gap / leaf gap per specimen; the 833
  specimens stand itemized in the run's leg3.json and the
  sub-classification triage routes to the owning steps (§6) —
  it is named here as the bridge's residual, not explained away.

## 5. The 14-condition checklist

Gate-pinned entire by `families/tests/test_proof_checklist.py`
(one class per condition) in the closing gate's 195 passed.
Condition 11 stands as amended at F4; condition 4 stands in the
owner-ruled form noted on the test file's face. The leg-2-priced
conditions' campaign side (the register cells) executes with
leg 2 (§Verdict).

Named dispositions carried by `families/proofchains.py` and
standing: the dedesignation family and NOT_DESIGNATED carry no
detector — gaps by priced elimination (the plan's register
dispositions: R-B6 not-designated is not dedesignation; the
dedesignation family's cells stand as the accepted gap of the
failure-mode synthesis). The named failure specimens the plan
prices (R-D2 settled-swap AOCI residue, R-B9 NPNS elections,
R-B2/R-D6 own-share forms, R-B8 permission/practice) carry
detectors (`aoci_residue`, `npns_election`, `issuer_side`,
`nu_permission`) whose register verdicts execute with leg 2;
their synthetic-population faces are §4's zeroes.

## 6. Step-6 inheritance

- Leg 2's execution and the per-class P/R report (detector ×
  class × era cells) — the successor job stands sealed and
  amended; its fire is the first act when the transport sustains
  it (F8).
- Leg 1's per-family register comparison, re-placed on Colab
  under the separate commission named at §7; T154645Z itself is
  closed as lost and carries no successor amendment.
- The bridge correspondence table (leg3.json, run
  deriv-compiler-proof-leg3s-20261207-20261207T164308Z, salvaged)
  as the portfolio step's input, with the 833 divergent
  specimens' sub-classification triage (lowering loss / chain
  gap / leaf gap) routed per family to the owning step.
- The proof tests' cost shape: two tests exceed 60.0s under
  co-tenant load (F6) — the document-tier construction over the
  full compiled artifact is priced per test; an economics pass
  (shared construction) belongs to the optimization step's
  remit, not to a verdict change here.

## 7. Leg 1 closing disposition (successor amendment)

Run `deriv-compiler-proof-leg1-20261207-20261207T154645Z`
began at 15:46:45Z with a 21,600-second timeout, but its launch
was not confirmed until 17:39:56Z after the post-boot forwarder
storm; its execution window therefore keys on the confirmation,
not the dispatch stamp. The collector-sweep remained the active
collector (last collector stamp 21:01:20Z), while the run's last
evidence stands at 20:23:10Z.

The owner fact closing the item is that both local hosts stay
down until Saturday 2026-12-12, with no local-main restoration
in the intervening week. On that fact the run is **lost with
the local-main node**: the still-running-under-collector
disposition is superseded, no terminal record will land, and
no verdict or output collection is possible. Nothing is
re-fired for this item.

Leg 1's product, the per-family register comparison, is not
abandoned with the run. It re-places on Colab as a fresh fire
of a Colab-formed leg-1 job, under a separate commission, when
the placement queue admits it; that fire's outputs, not any
reconstruction of T154645Z, are the comparison of record when
they land.

## 8. Leg 2 — the renewed-teal fire (interim amendment; the step does not close)

The kill-and-renew return re-opened placement: the renewed
teal-mesa-87 (renewal lineage `teal-mesa-87-r1796782393`,
asia-east1) stood planted (plant fire complete / ran-green,
push ok) and probe-answered (~03:19Z, its early pulse episodes
cleared, last pulses ok). On that face the pre-authorized leg-2
fire issued on the renewed teal. Route-check at fire time read
BUSY — three live co-tenant job trees (the phase-3 probe fires)
— co-tenancy lawful, no re-placement. Payload-check over the
standing formation: all nine staged legs PARTITIONED; the
harness script and run.sh CONVERTIBLE on origin, the
formation's standing faces, no leg changed since authoring.
The sample bodies ride the HF clone route as formed
(`open-edgar-sec/derivative-corpus-leg2-sample` at the pinned
revision).

The fire: run
`deriv-compiler-proof-leg2-sample-20261208-20261209T040252Z`,
born 2026-12-09T04:02:52Z, daemonized agent-shell form — the
daemon (pid 13983) stood in its own session (SID 13983),
parented outside the launching exec's process group, verified
empirically; the record's `birth_form` field reads
"foreground" (the runner's classification of the venue-run
client process itself, as on both prior daemonized fires; the
setsid wrapper carries the detachment). The upload leg moved:
the runner script `shell_job.py` — the exact leg whose stall
killed the old teal's fire — completed in seconds at
04:04:47Z, then run.sh, the campaign tarball, knowns-slim, and
knowns-sample, 8,156,435 bytes cumulative by 04:07:21Z; the
launch window opened 04:07:23Z. The next leg did not land.

The failing leg, verbatim from the run record:

> manifest upload failed: ../../../../proof-specimens.json:
> channel stall: upload of proof-specimens.json exceeded its
> 600s wall budget after 655s (phase: verify probe) — the
> session's exec channel is stalling; the launch failed fast
> instead of stacking retries

Terminal: failed / launch at 2026-12-09T04:18:16Z. No payload
ever ran venue-side: no DERIVE face, no shard verdicts, no
aggregate, no results push; no directory for this run id
stands on the results branch. The daemon exited after writing
the terminal.

The class, named on this amendment's face: this is the third
upload-leg verify-probe stall in the leg-2 line — the old
teal's fire on the 6.5 KB runner script, brisk's channel
silence at the payload's checkpoint seam, and now the renewed
teal on a specimens file of no size — and it landed on a
renewed session that probe-answered and plant-pushed clean
within the same hour. The stall is phase-specific (the
manifest upload's verify probe) and file-independent; it is
not the session's general channel, which completed the plant
fire, the probe exec, and five of this fire's own upload legs.
The channel-class determination's standing caveat — a third
same-phase conviction in one night re-opens the fleet-level
fact — is triggered in its strongest form: the same phase
convicted on a fresh, probe-green, plant-verified session.
The determination therefore stands re-opened as a fleet-level
channel condition with a channel-side component under load;
its cure is the machinery seats', not a placement act from
this line. No re-fire was improvised from this lane.

Disposition: leg 2 remains OPEN. Step 5 does not close on
this amendment. The closing amendment — the full leg-2 account
entire with the per-class P/R report on the sampled basis
(frame 9,254; 59 strata; cap 100; seed 20261208; drawn 3,553)
— remains owed and lands only on a measurement of record.
