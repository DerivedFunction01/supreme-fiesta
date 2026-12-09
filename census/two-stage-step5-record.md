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
- **Leg 2 (Stage B register campaign) is COMPLETE** on the
  owner-ruled cap-40 subset basis (§9): the two original hazel
  subset fires (T114544Z, T120334Z) computed behind the frozen
  channel and landed VERDICT GREEN entire — DERIVE
  1826/1826/0 on both runs, all eight shard verdicts present,
  manifest-hash-verified at collection. The aggregate
  (`census/two-stage-step5-leg2.json`, 360 cells) carries the
  per-class P/R report entire as stratified
  Horvitz–Thompson estimates over the frame (9,254 docs;
  59 strata; cap 40; seed 20261209; drawn 1,826).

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

## 9. Leg 2 — the closing amendment (the step closes)

Leg 2 is COMPLETE, and step 5 closes on this amendment. The
measurement of record is the cap-40 subset measurement carried
by the two original hazel subset fires —
`deriv-compiler-proof-leg2-subset-a-20261209-20261209T114544Z`
(shards 0–3) and
`deriv-compiler-proof-leg2-subset-b-20261209-20261209T120334Z`
(shards 4–7) — both VERDICT GREEN on their own logs, their
outputs collected from the results branch
(`results/derivative-user`, per-run directories +
result-manifests) and verified at this seat. The basis
supersedes the one §8 named: §8's closing basis (cap 100;
seed 20261208; drawn 3,553) was re-based by the owner's
shorter-size ruling (2026-12-09 ~06:35 EST: "Step 5, if it
can run on a shorter size, should be done, and done now") —
the measurement of record is the stratified sub-sample of
the standing sample over the same 59 strata (per-stratum
SRS without replacement, cap 40, seed 20261209, strata
at/under cap taken entire; drawn union 1,826 docs, 2,056
memberships; per class cp 390 / cr 313 / eq 439 / fx 443 /
ir 471; worst-case stratum-proportion standard error
0.079). The prepared historical draft of this amendment
(the olive-fire draft) is ADOPTED in its account entire and
DISCARDED in its premise: it named the olive fire T052738Z
as the measurement of record on the cap-100 basis; that
fire was superseded-in-flight and landed nothing (§9,
subset fires). Its historical passages stand below with
the basis corrected where they touch the measurement.

Sampling block, verified entire at collection: frame 9,254
adjudicated docs; 59 strata (class × era × register state);
cap 40; seed 20261209; drawn 1,826. Both runs' logs read
identically on the derivation face: every staged input
STAGE_OK at its pinned SHA (campaign tarball ad450856…,
subset-draw dc76f0b3…, full-manifest 03354d8b…, full-register
bacec6b8…); DOWNLOAD_OK attempts=1; DERIVE_DONE seen=3553
found=1826 missing=0; DERIVE_OK (every body sha256-verified
against the subset manifest); PROVISIONED workers=8;
SHARD_EXITS s0=0 s1=0 s2=0 s3=0 (run a) and s4=0 s5=0 s6=0
s7=0 (run b); VERDICT GREEN. All eight shard verdict files
stand present and non-empty (85,603 / 51,179 / 49,668 /
51,283 / 50,430 / 42,879 / 40,641 / 40,875 bytes), and every
collected file's sha256 matches its result-manifest entry
exactly. The aggregate `leg2.json` stands committed beside
this record as `census/two-stage-step5-leg2.json`: 360
priced cells (detector × class × era), per-cell
precision/recall as stratified Horvitz–Thompson estimates
(w = N/n per stratum, the draw carrying per-stratum frame
n_population), recall against each cell's exact frame
target population; refused_bodies 1,129 carried as measured
(the tracked aggregate carries the count; the refused
documents' keys stand in the shard verdict files of record
on the results branch, per the live-specifics discipline).

### The per-class P/R report (subset basis, era = all)

Estimates are the aggregate's Horvitz–Thompson projections
to the frame; sample counts are the drawn docs' own. The
per-era cells stand entire in the committed aggregate.

| class | detector | P | R | tp | fp | fn | frame target | sample tp/fp/fn |
|---|---|---|---|---|---|---|---|---|
| cp | cp_active_leaves | 0.5499 | 0.7247 | 812.4 | 665.0 | 308.6 | 1,121 | 115/49/45 |
| cp | cp_prefix_family | None | 0.0000 | 0.0 | 0.0 | 1,121.0 | 1,121 | 0/0/160 |
| cp | termination_combination | 0.0080 | 0.3286 | 23.0 | 2,868.7 | 47.0 | 70 | 23/111/47 |
| cr | cr_active_leaves | 0.3022 | 0.7249 | 288.5 | 666.1 | 109.5 | 398 | 98/26/35 |
| cr | termination_combination | 0.0007 | 0.1000 | 2.0 | 2,824.4 | 18.0 | 20 | 2/97/18 |
| eq | eq_pairs | 0.1334 | 0.9017 | 1,043.3 | 6,779.0 | 113.7 | 1,157 | 141/241/19 |
| eq | eq_active_leaves | 0.2489 | 0.7256 | 839.5 | 2,533.5 | 317.4 | 1,157 | 108/123/52 |
| eq | termination_combination | 0.0098 | 0.1323 | 25.9 | 2,610.2 | 170.1 | 196 | 24/107/95 |
| fx | fx_gate_any | 0.2492 | 0.9508 | 1,721.9 | 5,188.3 | 89.1 | 1,811 | 152/222/8 |
| fx | fx_gate_ge2 | 0.2450 | 0.9026 | 1,634.6 | 5,038.1 | 176.4 | 1,811 | 144/217/16 |
| fx | fx_active_leaves | 0.4216 | 0.8824 | 1,598.0 | 2,192.0 | 213.0 | 1,811 | 141/148/19 |
| fx | termination_combination | 0.0184 | 0.3966 | 57.5 | 3,067.5 | 87.5 | 145 | 52/111/71 |
| ir | ir_anchor_ge2 | 0.7137 | 0.6294 | 1,456.4 | 584.1 | 857.6 | 2,314 | 101/92/59 |
| ir | tree_mc1_ir | 0.9281 | 0.2553 | 590.8 | 45.8 | 1,723.2 | 2,314 | 42/31/118 |
| ir | mc1_ir | 0.7334 | 0.0896 | 207.3 | 75.4 | 2,106.7 | 2,314 | 17/9/143 |
| ir | termination_combination | 0.0220 | 0.2731 | 57.6 | 2,559.2 | 153.4 | 211 | 51/107/100 |

### How leg 2 got here — the account entire

**The shipment form and its cause.** Leg 2's original form
shipped the packet bodies themselves: eight local fires plus
three Colab deaths on the full-corpus job, every one a
transport casualty on the 1.37 GB packet-parts upload (the
record's F8 class). The shipment form closed when the venue
side was re-formed to derive the packet at the venue from
pinned sources instead of receiving it.

**The derivation form and the corrected accounting.** The
derivation job reconstructs the packet venue-side from two
pinned sources: the HF corpus dataset at a pinned revision,
and the residue dataset carrying the docs the corpus cannot
supply. The fallback lane's full-stream verification
corrected the derivation accounting: the pinned corpus
(the HF dataset derivative-corpus-phase3 @ a361558b066d,
under the program's HF org)
derives 8,255 of the packet's 9,267 docs — 8,085 body-form
records plus 170 chunk-carried records whose body is the
join of their primary-kind chunks in order (170/170
hash-verified; the as-formed derive crashed on them and was
cured to the join form) — and 75 body-form corpus records
are divergent documents under the same keys (a different
TYPE/SEQUENCE of the same submission) that derive under no
decoding. The true local-only residue is therefore 1,012
docs (937 absent + 75 divergent), published as the residue
dataset (derivative-corpus-leg2-residue @
34aa163125735455ba8c73c74da829d883c55740, same org) and
streamed FIRST
by the job, so its verified copies win the found-set over
the corpus's divergent copies. That full-stream verification
pass is named here as the RETIRED form under the owner's
sample-verification ruling (2026-12-08): verification of a
migration or change reads a drawn sample sized to the
claim, and a whole-corpus verification pass is a defect of
the verification, not diligence. The correction it produced
stands; its method is not a precedent.

**The derivation fires.** Fire 1 of the derive form
(T022333Z) died at DERIVE_DOWNLOAD_RED: the corpus dataset
was concurrently re-formed two minutes after launch (the
JSONL files deleted as the Parquet conversion landed), so
the named file no longer existed at main — not auth, not
egress; the cure was pinning the corpus revision. Fire 2
(T035409Z) staged clean and died at the corpus download
(curl HTTP/2 stream reset at ~430 MB). The re-fire
(T041005Z) proved the cured form entire — corpus and
residue downloads OK on resumable retries, DERIVE_OK
packet-docs 9267 with every body hash-verified — then
measured ~2.4 h and was ORPHANED with no shard outputs ever
pulled; no verdict stands from it.

**The sample steer and the sampled form.** The owner ruled
(2026-12-08 ~00:24 EST): "You dont need the full corpus to
find diversity" — the full-corpus form of leg 2 stood
superseded by a sampled form. The sample: frame = the
register's 9,254 adjudicated docs over the packet; strata =
class × era × register state, 59 strata; per-stratum SRS
without replacement, cap 100, seed 20261208, strata at/under
cap taken entire; drawn union 3,553 docs (351 residue-
sourced); worst-case stratum-proportion standard error
0.05. Sample bodies were built locally from the two pinned
sources, every body hash-verified at build and round-trip,
and published as the sample dataset
(derivative-corpus-leg2-sample @
e7d23524b0145cbc9be199616e040eb79bbe20ad, same org). The
sampled job
(deriv-compiler-proof-leg2-sample-20261208) runs the
campaign tree's unmodified run_proof.py leg2 in eight
shards over the sample packet and aggregates by
sample_report.py on the Horvitz–Thompson basis.

**The sampled dispatches and the local form.** Dispatch 1
(T073022Z, brisk) died at session acquire, pin-unavailable.
The re-fire (T074307Z, keen-trail-22) died failed / launch:
pin-route-blocked on an approval outstanding for the
session's host — a card that stood unanswered while the
session was reaper-cleared dead, mooting the approval
entire. The owner then directed the measurement local
("Some documents can't you have samples locally?") and
ruled LOCAL RUN ONLY, no brisk cross-check. The local form
was convicted entire and killed by the owner (2026-12-08
~10:30 EST): four attempts (the 8-shard run_proof form and
three doc_driver starts) over ~4 hours produced ZERO
verdicts. Its four named defects: (1) it ran on the agent
VM, a 4-process pool on a 1.5-shared-CPU cell under load
20+ — venue work under the standing rule; (2) its
20-document units paid the campaign's per-call
detector-resolution cost ten times more often than the
native 200-document batch form; (3) flush+fsync per verdict
record on the filesystem where fsync is the known-denied
operation; (4) every restart resumed from an empty store,
so nothing accumulated across attempts. One pool worker
outlived the kill and exited on its own, producing nothing;
the tree verified dead entire. The owner's kill order
governs the form permanently: the measurement runs on a
venue, in the campaign's native batch shape, no per-record
fsync, and the local form never re-fires.

**The column-pruning direction and its seam.** The owner
directed (2026-12-08 ~10:41 EST): "You dont need 3.5K docs
in memory to sample; only use the required columns, payload
joins in last." The seam, established first-hand: inside
the campaign's machinery the direction cannot be staged
unmodified — census/run_proof.py:273-326 (leg2) has one
unit, the 200-doc batch; each batch reads every document's
whole body into a bodies list and proof.build_batch(bodies,
patterns) derives the postings FROM the bodies;
load_register supplies only the doc list and eras. There is
no column side inside leg2 and no stage reduces the set
before bodies are read. The formation's memory shape is
batch-bounded, not a 3,553-hold: derive streams bodies to
disk one record at a time, and leg2 holds 200 bodies plus
the batch store. The reduction that stands is the sample
draw itself — register columns only, 9,254 → sample before
any body moved. Whether a column-side pre-pass (a postings
artifact built outside the campaign tree, reducing the
register before the campaign reads a body) gets built as
its own act stands asked of the owner and unanswered; the
measurement of record proceeded without it.

**The venue re-form's fires.** T153626Z died pre-payload at
session acquire on brisk (pin-route-blocked on the host
approval its own bind attempt opened). T154156Z was born
FOREGROUND — its launcher (pid 148046) killed by a VM
restart at ~15:46Z after claiming the record, before the
launch landed; terminal failed / launch / launch_lost at
16:01:48Z, its record naming the remedy --resume. The first
resume attempt was refused by venue-run before any birth,
verbatim: "results: the manifest declares no results branch
and no program default stands for derivative-user — name
results {repo, branch} on the manifest or stand the program
default in the repos registry; the pull form is retired for
new fires" — cured by the runner seat standing the program
default (results branch results/derivative-user at 669b750c
plus the repos-registry default, verified through the real
load path). The second resume was claimed (resumed=True at
16:23:09Z) but its client was SIGTERM-killed at ~172 s with
no detached child surviving — on the resume path the client
still carries the launch through the upload leg — and the
re-claimed record then stood outside every standing settle
pass: T154156Z was closed BY HAND through the store's own
write form (records.mark_terminal) at 2026-12-08T17:23:20Z,
failed / dispatch-blocked, the class booked at the
workhorse seat as a named follow-on. The ops-route
fresh-fire attempt was refused at validation, in substance:
"the standing of branch 'results/derivative-user' could not
be verified: git ls-remote of the results home repo failed
… Host key verification failed" — the scheduler server
process's environment did not carry the git ssh wiring (and
the commissioned sched exec --timeout 1800 was rejected
client-side first: the cap is 600). The wiring cure landed
at the runner seat the same day: the fire and settle paths
carry GIT_SSH_COMMAND built from the machine's standing key
home, proven through sched exec with the ambient wiring
stripped (the bare form dies with the convicted error; the
cured leg reads origin's heads clean). The sampler stall of
the same hours — route-check reading brisk STALE on a
growing file age — was a naming seam, cured in the probe:
renewal-lineage resolution (brisk's successor name
brisk-newt-39-r1796743076) plus the orphaned liveness file's
deletion; and the route-check idle-capacity cure followed
(idle-capacity alone, with no live trees and no runs in
flight, resolves OK at any file age; idle never masks a
non-idle finding). T170751Z, the daemonized teal fire,
verified the daemonized form as the launcher class's cure
(the daemon stood in its own session, survived its
launching exec, carried the launch to the bind, wrote its
own terminal) and died failed / launch / pin-unavailable —
teal's kernel was executing lane 02's d3-pq job.

**The brisk fire.** T171819Z (born 17:18:19Z on brisk,
daemonized) launched (launch window 17:36:58Z) and computed:
DERIVE_DONE seen=3553 found=3553 missing=0, DERIVE_OK,
PROVISIONED workers=8, and ALL EIGHT shard verdicts written
venue-side (s0–s7, 42–82 KB each, the set completing
22:10:08Z). Its record's evidence froze at 21:30:20Z
because the payload never advances its checkpoint face
during the compute phase — checkpoint.json stood at
{completed_units: 0, state: running} with its mtime at
launch — so the determination sequence ran UNKNOWN (the
sweep's pass, evidence ~44 min past the bound, no product
on either collection route) → LIVE (the runner seat's
resolving read: seven standing workers advancing ≈86–94 s
CPU per 126 s, all eight verdicts written) → UNKNOWN again
on a new seam (brisk's channels completing no payload at
all: kernel execs and SSH launches timing out, a one-line
probe cell unanswered for 560 s, a PULSE-FAILING episode
open since 23:50:12Z). The owner's workaround commission
superseded the run for step 5's purposes, and the
kill-and-renew directive then FORFEITED its verdicts entire:
they died with the killed session, uncollected, and no
verdict reads from them.

**The workaround teal fire.** T011731Z (born 2026-12-09
01:17:31Z on the old teal, daemonized, bind taken) died
failed / launch at 01:28:36Z, verbatim: "runner script
upload: channel stall: upload of
runs/deriv-compiler-proof-leg2-sample-20261208-20261209T011731Z/shell_job.py
exceeded its 600s wall budget after 619s (phase: verify
probe) — the session's exec channel is stalling; the launch
failed fast instead of stacking retries". No payload ran.

**The hazel gate stop.** The hazel fire's lane read
route-check hazel-temple-76 --fresh = STALE twice, stable —
a new pulse-failing episode open since 2026-12-08T21:29:03Z,
its last pulse result 'busy' at 01:06:40Z — and stopped
under its bound (proceed on OK/BUSY only). No fire, no
record born. The positive-evidence override did NOT issue:
hazel's green payloads all predate the episode, and the
'busy' pulse inside it is the liveness machinery's own read
— the same class that read brisk 'busy' while brisk's
channel was dead; ruling hazel up on it would repeat the
brisk error in reverse.

**The fleet probe and the channel determination.** The
fleet channel probe (one trivial exec per live session)
returned NO QUALIFYING SESSION: teal STALE on a new episode
opened 01:25:20Z (inside the probe window) with its probe
unanswered at 300 s; hazel STALE, probe unanswered at 300 s
— the first direct channel evidence on hazel, and its
kernel does not answer a trivial exec either; brisk STALE,
probe unanswered, as convicted. The runner seat's
channel-class determination (per-session saturation, no
fleet cause) was SUPERSEDED by its own caveat's terms:
three of three sessions pulse-failing with channels that do
not complete a one-line payload — teal's onset abrupt,
minutes before its probe, on a channel that completed execs
and launches all evening under ordinary load — is a
FLEET-LEVEL CHANNEL CONDITION.

**The kill-and-renew.** The owner directed from main
(2026-12-08 21:04 EST): "Well, then if each are down, kill
off their sessions and renew." Execution faces: teal's and
hazel's assignments were lost server-side (~02:08–02:11Z)
before any kill could reach them — the kills moot; both
retired and superseded at 02:13:13.902Z by their
r1796782393 successors; brisk gone entire (venue-state
"gone" at 02:26:59Z) with no successor in its name — a
fourth demand is main's call. The renewed teal and hazel
stood planted (sibling-job plant fires; pushes ok) and
probe-answered (teal ~03:19Z; hazel in 11.9 s), and
olive-pilot-57 stood planted likewise (33a7eb41), carrying
lane 02's re-fires and the gold stage. One defect face from
the return: the reap-rebind records for all three standing
sessions read coverage "disarmed", each carrying the same
git_plant leg failure from the renewal hour (the tracked
plant job refused dispatch — "tracked job files diverge
from their committed state: job.json (modified)") — cured
in effect by the sibling-job plant fires, the rebind
records not rewritten; the tracked cure is the workhorse
seat's.

**The renewed-teal fire** is §8's account, incorporated by
reference: T040252Z, five upload legs completed including
the runner script in seconds, then the manifest upload's
verify-probe stall on proof-specimens.json (655 s against
the 600 s budget), terminal failed / launch 04:18:16Z, no
payload. The class-8B determinations followed: the renewed
teal NOT usable as a venue (its channel completing no read
payload within 540/540/300 s bounds thereafter;
session-level failure; re-entry on a fleet-form probe
answering again) and the renewed hazel likewise not usable
for new placement (pulse-failing since 05:03:53Z, no exec
after one early read; re-entry on a pulse ok AND a probe
answering) — with olive-pilot-57 the standing live venue on
the current faces, its channel having completed launches
all night.

**The olive fire.** T052738Z (on olive-pilot-57, the
standing live venue under the class-8B determinations):
route-check OK at fire time; the manifest upload COMPLETED
entire (all nine legs + the runner script, 9,349,846 B;
proof-specimens.json clean at 05:37:56Z — the verify-probe
seam did not convict this fire); launch confirmed
05:41:09Z. A VM reboot at ~05:55Z killed the client daemon
(one of three reboots during the watch, ~05:55Z / ~08:09Z /
~09:50Z); the record never terminaled on any readable face
— evidence frozen at the launch confirmation — and no
outputs stood on the results branch at the closing read
11:30:54Z. Disposition: SUPERSEDED-IN-FLIGHT under the
basis ruling that follows; no verdict reads from it. Olive
was then determined saturated-degraded under seven polling
tenants (episode opened 05:50:35Z); no death determination
was made on that notice.

**The subset fires — the measurement of record.** The
owner ruled direct (2026-12-09 ~06:35 EST): "Step 5, if it
can run on a shorter size, should be done, and done now."
The basis re-formed as the cap-40 subset (draw and strata
at this section's head): bodies derive from the published
sample dataset @ e7d23524 filtered to the subset keys,
hash-verified against the frozen packet manifest; the job
formed as deriv-compiler-proof-leg2-subset-20261209 in two
shard-range runs (subset-a shards 0–3, subset-b shards 4–7;
caller derivative-user; cpu-highram; timeout 28800).
Placement followed the kill-and-replace return #2 (owner
directive ~06:24 EST, relayed ~07:18 EST): olive-pilot-57
and teal-mesa-87-r1796794825 determined DOWN on the
usability bar and killed server-verified, no verdict read
from any riding run; successors minted under the same
callers — olive-pilot-57-r1796816188 (deadline 18:19:07Z)
and teal-mesa-87-r1796816187 (deadline 16:07:43Z) — both
probe-answered after the owner's grants of the two
host-approval cards; plant verification stood UNACHIEVED on
both (the olive successor's plant fires dying at the upload
leg on the verify-probe seam, the teal successor's at
bind). Hazel-temple-76-r1796794824 was the session that
validated in fact (planted, probe-answered in 11.9 s), and
the subset fires placed on it: subset-a T114544Z (launch
confirmed 11:55:25Z) and subset-b T120334Z (launch
confirmed 12:06:06Z), after subset-b's first fire T114941Z
died failed / launch / launch_lost (terminal 12:09:25Z;
birth launcher pid 406585 foreground, dead after claiming,
no launch begun, no payload — its record's --resume text
does not govern; a launch-lost relaunch is a fresh
daemonized fire, and none was owed once T120334Z stood as
the carriage).

Both original records then froze at their launch
confirmations (the payload's checkpoint seam — the campaign
never advances its checkpoint face during compute) while
hazel's liveness entered its pulse-failing episode
(12:56:09Z). The determinations posted by the compiler seat
(2026-12-09 ~13:3xZ, on its own first-hand branch read:
results tip unmoved since 12:43:53Z, no directory under
either run id): both runs UNKNOWN ON THE CHANNEL SEAM —
not progressing on any readable face, not terminal, not
convicted non-completing. The gap-closure sweep's class-8B
order followed: a posted UNKNOWN satisfies no expectation;
re-place all runs in the fleet-failover form on the first
venue that validates at fire time, the fresh fires the runs
of record, the frozen records terminalizing on their own
clock — or post the per-run bind-refusal face from an
attempted fire as the movement's record.

The re-placement attempts, entire: rounds 1–2 (twelve
attempts, six per range across teal/olive/hazel) and round
3 (the predecessor lane's detached fire cycle, 15:03–15:36Z:
subset-a teal T150351Z, olive T150747Z, hazel T151204Z;
subset-b teal T151752Z, olive T152428Z, hazel T153228Z) —
every attempt terminal failed / launch on the identical
face, pin-unavailable / pin-busy: "cannot bind for a launch
— its kernel is executing (bind probe busy), and a launch
does not adopt a busy session". (One round-2 olive attempt
died pre-birth at validation on a transient egress reset of
the results-standing leg — "git ls-remote of the results
home repo failed: Connection reset by 198.19.0.1 port
3128" — retried in the same movement, pin-busy.) The direct
fires that followed the cycle: T153930Z (hazel) and
T155219Z (teal), both pin-busy at bind; T160209Z (olive) —
its daemon (pid 183646, claim adopted 16:02:56Z, alive at
08:17 elapsed) was killed by a VM restart at ~16:10Z before
any bind outcome recorded; the record stands "starting"
with no terminal face, the launcher-death class in its
daemonized form; T161606Z (hazel, route-check BUSY — three
live trees) — the bind HELD through the launcher's retry
window (phase uploading from 16:21:31Z) and the fire died
at 16:37:04Z on the venue-side run-dir leg, verbatim: "run
dir: creating
runs/deriv-compiler-proof-leg2-subset-a-20261209-20261209T161606Z
timed out" (failed / launch; leg: run dir; no payload ran);
T164201Z (olive's new successor olive-pilot-57-r1796832891,
the fleet's first free bind probe of the day — result 'ok';
four legs up in ~90 s, 6,397,736 B cumulative) died at
16:47:30Z on the manifest group's first leg, verbatim:
"manifest upload failed: ../../../../knowns-subset.json:
channel stall: upload of knowns-subset.json exceeded its
120s wall budget after 126s (phase: verify probe)";
T164901Z (olive again) died on the identical leg at the
identical phase (131 s against the 120 s budget) — the
verify-probe seam's fourth and fifth convictions in the
leg-2 line, and its first same-leg pair; T165807Z (teal)
entered uploading at 16:59:26Z and crawled (zero legs
completed in 16 minutes) — it was stopped at this seat
when the range closed beneath it, and is recorded here as
superseded, with the watch miss owned on this amendment's
face: the fire issued at 16:58:07Z, after range a's outputs
had already landed (16:27:49Z), because the seat's branch
watch clone had been removed by the hourly trim and the
fetch that should have read the landing errored — the
attempt was redundant on that account and no payload ran
from it.

The ranges closed from the ORIGINAL fires, behind the
seam, exactly as the determinations' caveat held open:
subset-b's outputs pushed first (commit f0448c11,
15:14:45Z) and subset-a's followed (commit 77e80d85,
16:27:49Z) — both payloads had been computing on hazel's
kernel through the frozen-channel hours (the 'busy' pulses
were, in part, their own execution), and their results
pushes landed as hazel's channel recovered (route-check
hazel OK from ~15:37Z). Both runs stand VERDICT GREEN on
their own logs (faces at this section's head). The frozen
records' terminalization is the machinery's own clock; no
verdict in this measurement reads from a record face — the
logs and verdict files on the results branch are the
evidence of record, collected under the results-transport
ruling below.

**The results-transport ruling.** Program-wide (owner,
2026-12-08 ~10:52 EST): one branch in supreme-fiesta is
dedicated to output results — results/derivative-user,
stood up by the runner seat at 669b750c — venue runs push
results to that branch on origin and consumers fetch from
origin; transferring result files through the Muse VM is
RETIRED as the results route. Payload/input transfer TO
venues keeps the branch-transport form. T154156Z stands
named under the exception class (runs formed and fired
before the results-branch form collect under the form they
were fired in; the exception does not extend to a run's own
remedy — its resume was gated as a new fire for the results
declaration, and refused until the default stood). The
subset fires' outputs took the results-branch route entire:
pushed venue-side to results/derivative-user under their
run ids with result-manifest.json each, fetched from origin
at this seat, every file sha256-verified against its
manifest (the collection faces at this section's head).

**The aggregator defect and its cure.** The aggregate ran
centrally with the staged sample_report.py (sha256
7e54e2a2…, the venue-staged face) over the eight collected
verdict files. At its first end-to-end use on real verdicts
— no prior run of either sampled form ever reached
aggregation — it died at the weighted false-positive sum
with a KeyError on a (document, 'ir') pair: a document
drawn under one class's stratum (the specimen's only draw
stratum: cp|pre2001|active_ye) that fires another class's
detector is credited to
that class's cell as a drawn doc, but carries no
Horvitz–Thompson weight for that class, the weights being
keyed per (doc, stratum class). The file's own documented
estimator — "each cell is estimated from its own strata
draws" — and its own sample-side block (which already
restricts the sample counts to the cell's class×era strata
draws) both determine the correction: the weighted credited
set is the fired docs carrying the cell class's weight.
Cure, one line (sample_report.py:89): `d in drawn_docs` →
`(d, cls) in weight` in the credited comprehension; applied
at the aggregator's staged homes (both standing copies,
sha256 7e54e2a2… → 8ecb159b…) and carried in the run's
aggregation copy. The verdicts — the measurement — are
untouched; the cure binds the report leg only, to its
documented estimator. On the cured aggregator:
SAMPLE_REPORT_OK, 360 cells, drawn 1,826; the aggregate
stands committed beside this record. Diagnosis scope,
measured before the cure: 27 detectors carry fires; 1,767
fired docs, every one a drawn doc (fired-not-drawn = 0).

### Step-5 close-out state

- Gate: GREEN (by re-proof; 195 passed, run
  deriv-compiler-proof2-20261207-20261207T170657Z).
- Leg 3: COMPLETE (877 renders, fp_fires zero, bridge
  correspondence measured entire; §4).
- Leg 1: CLOSED AS LOST (run T154645Z lost with the
  local-main node; §7) — its product, the per-family
  register comparison, re-places on Colab as a fresh fire
  of a Colab-formed leg-1 job under a separate commission;
  that fire's outputs are the comparison of record.
- Leg 2: COMPLETE on the owner-ruled subset basis (this
  section) — frame 9,254; 59 strata; cap 40; seed 20261209;
  drawn 1,826; DERIVE 1826/1826/0 on both carrying runs;
  eight shard verdicts, all SHARD_EXITS 0; the aggregate
  committed beside this record
  (census/two-stage-step5-leg2.json); the per-class P/R
  report above.

Step 5 is CLOSED.
