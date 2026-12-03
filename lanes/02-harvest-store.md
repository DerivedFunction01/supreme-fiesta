# Lane 02-harvest-store — Harvest and store

Goal: Unfiltered EFTS hit store, cap-partitioned, document-set aware (exhibit partition — EX-13 is an exhibit/document type, never a form; the form dimension carries the filing's form).

Owns all raw-filing capture end-to-end (thread-bound, owner ruling 2026-11-28): the post-2001 EFTS harvest and the pre-2001 fixture acquisition are this lane's tasks, executed via venue routes — never detached venue jobs, and never any SEC fetch or compute from the agent VM under any route.

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, rules, records of record, and owed items in checkable form. No state lines — counts, dispositions, and findings live in the records named below, never restated here.

## Standing rules

SPEC.md §7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and §8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports). Deposits to the gold set follow register/CORE.md — a source look completes the core for every class, not only this lane's.

Lane-operative rules (decisions, binding on this lane's work):

- **Capture route** (owner, 2026-11-28): capture is fetch, store, and light shaping — SQL for the queries, compute minimized or done lightly; anything that turns compute-bound is re-shaped into a query or moved to a strong venue (MSI/hp) rather than growing on a standard session. Local venues remain available for capture when free.
- **Sharding** (owner, 2026-11-28/29, final form): batch work is shard-ready (queue rows carry a shard key; jobs take a shard selector). Granularity prices from the history of similar failures read from the run records — after any failure, the next fire of similar work reads the failure record first and sets its granularity from it; venue class is the prior before any failure exists. Local-native work never triggers the shard rule, however long it runs — locals fire whole; shard forms price against Colab-class sessions only. Per-cell/per-leaf progress records are the completion accounting everywhere.
- **Shard-composition stamp**: fan-outs are registered (harvest/efts-fanout.json); each shard dispatch exports the complete VENUE_SHARD_PARENT / VENUE_SHARD_INDEX / VENUE_SHARD_COUNT trio.
- **EFTS sets ride preemptively** (owner, 2026-11-28): flat leaf queries and hit sets go to the venues ahead of need; leaves stay flat (nesting is local set algebra over stored sets); sets are stored unfiltered — filtering is the cascade's attribute layer, never a harvest gate; count-first cap partitioning applies per leaf × period.
- **Index-comparison capture form** (owner, 2026-11-29): a filing's document set is resolved and verified against its accession's index page (the edgar repo's index parser, fingerprint index-page-v4) and only the named documents are fetched — a full bundle / complete submission is never downloaded (ruled OOM for modern filings). Captures carry a period assertion at capture (refuse-and-record). Every SEC-fetching payload declares the programme's research UA.
- **Hit ≠ usage** (owner, 2026-11-29): a commodity-futures hit is a derivative hit in the CFTC sense and stays a hit at the counting level; nothing is stripped at harvest or count level — separating hit from usage is the cascade's work. Strippers and context vocabulary are downstream classifier assets sourced from acct-cik, never harvest filters.
- **Crypto / exchange caution** (owner, 2026-11-29): crypto is tied to the CFTC — a crypto-derivative mention is as likely exchange/clearing/margin context as the filer's own position; an exchange or entity named in a filing is context (boilerplate sometimes), never position evidence. The crypto family stands as its own class, never folded into CP/FX.
- **No table geometry** (owner, 2026-11-29): capture stays raw text as-is; EFTS snippets are stored exactly as returned; no step preserves cell geometry, column alignment, or table reflow.
- **Derivation is by combination** (owner, 2026-11-29): the store's part is raw hits and per-leaf counts as inputs; derivation happens downstream in priced combinations, never in a single leaf.
- **Venue discipline** (owner, 2026-11-29, placement form): waves spread across the fleet — light and idle venues are placed first, and no wave rides a single venue while another carries less; the EFTS client cap binds clients, not venues. Capture/compute runs on the venue fleet at the pace fair access allows, sharded across parallel sessions/addresses. Colab sessions are created only at the high_ram class and only through the demand path; a named-session fire needs an existing lease under this caller's lineage. Caller: derivative-user (job manifests carry derivative-user:lane-02). Venue-infrastructure defects route to the venue-runner owning thread with a fix commission, never fixed ad hoc lane-side.
- **Transport** (owner, 2026-11-29): this repo itself is the transport of record — its origin is `git@github.com:DerivedFunction01/supreme-fiesta.git`, and lane branches and payloads move *in the repo* by branch-on-origin (push the branch/payload to origin; the receiving venue clones or pulls the repo itself — no side channel of copies). Venue-side pushes ride the planted GitHub key, verified on each venue's first push. File locality is never a stated constraint: a payload believed immovable is named concretely, with its blocker, in the next account — it is not reported as a standing limitation.
- **Intake shaping** (owner, 2026-11-29): every generated form entering through the harvest form — across all of the generator's families (instruments, warrants, convertibles, credit/basket, options-trading forms alike) — carries a tightness designation: tight forms fire as phrases, loose forms fire as NEAR forms (the loose term NEAR its class context, width from the standing NEAR derivation); a form arriving without a designation gets both shapes counted, so the designation is measured, not guessed. The counts decide per form — a generated form can be real vocabulary and still price empty (standing specimen: cr.basket_default_swap's true zero in the counts).
- **Waiting decision tree** (owner, 2026-11-29): when this lane's primary work waits on a named input, the wait is filled in this order — the tree is the actuation; a wait that idles while readable stock exists is a defect under it. **If** a wave or venue slot is awaited, **then**: (1) captures and readbacks for lane 13's read queues first — bodies are the readers' input; the bundle-corrected slots and the audit set are the form; (2) hit-set completion for draw-ready ranges; (3) this lane's priced follow-ons. Lane 13 is entering the standing form in SPEC; this lane cites it when it lands.
- **Pre-2001 bundle exception** (owner, 2026-11-29): for pre-2001 filings the complete submission text is effectively the primary document — where the index selection returns bundle_sequence for a pre-2001 target, the bundle is fetched and stands as the body, with provenance recorded (bundle-sourced, index sha256 + bundle URL in the capture manifest; retrieval_mode bundle_sequence in the store). The no-bundle form above binds modern filings, where a discrete primary exists.

## Owner directions recorded as binding inputs

- SPEC §7 thin-cell rule: FX draws ride currency-specific term lists, CP draws ride commodity-specific term lists (both lists are row sources in their own right — added as leaves on the coordinator's word), EQ seed terms come from acct-cik and the edgar repo; draws sized on the 30/100 form; specimens enter unseen-unverified; EFTS-side conflicts are named to lane 13's conflict queue by whichever lane meets them.
- SPEC §7 convergence look: the programme's lists converge on acct-cik's module lists as the reference inventory, gaps named in both directions; the look is hourly, mechanical, scripted (zero agent turns), and actuated — a gap becomes an item for the owning lane and an entry in lane 13's growth queues. Nothing promotes on convergence; promotion stays per (term × class × era).
- SPEC §7 derived sets: ML/n-gram-derived EFTS sets land in the store as new leaf vocabulary alongside the existing leaves, with provenance naming the extraction (cell, gold basis, method) — additions, never rewrites; lane 02 holds intake readiness.
- Sampling supply (owner, 2026-11-29): lane 13 draws starved-cell and hard-term samples from this lane's EFTS store as hits land; per-leaf hit sets (keyed leaf × form × cell) are the draw source; no separate harvest; everything drawn enters lane 13's panel as unseen-unverified (no labels store-side).

## Records of record

- **Leaf vocabulary** — `harvest/build_leaves.py` (the leaf list of record, with class/kind/query/source/role per leaf).
- **Counts table** — `harvest/efts-counts.json` + flattened starved-cell index `harvest/efts-counts.csv`.
- **Fan-out registrations** — `harvest/efts-fanout.json`.
- **Harvest payload** — `harvest/harvest_efts.py`; per-run completion accounting lives in the venue run records and each shard's counts/progress files.
- **Pre-2001 store** — `store/pre2001/fixture.sqlite`; tracked manifest `harvest/pre2001-manifest.csv`; draw `harvest/pre2001-draw.csv`; body-label determinations `harvest/pre2001-bodylabel-determinations.csv`; capture notes `harvest/pre2001-capture.md`, `harvest/pre2001-fixtures.md`.
- **EX-13 captures** — `store/ex13/<cik>-fy<year>/` with capture notes `harvest/adm-ex13-capture.md`, `harvest/brinker-ex13-capture.md`.
- **Index-capture form** — `harvest/INDEX-CAPTURE-FORM.md`; payload `harvest/index_capture.py`; per-capture manifests land with each capture's outputs.
- **acct-cik inventory** — `harvest/acct-cik-inventory-2026-11-29.md` (dated artefact of record; refreshed when acct-cik's lists change, each refresh dated; lanes cite the edition they reconciled against).
- **Hourly convergence diff** — script `harvest/acct_cik_diff.py` (scheduler job acct-cik-diff); dated outputs `harvest/acct-cik-diffs/`; growth queue `harvest/acct-cik-growth-queue.csv`.
- **Draw queue** — `register/draw-queue.csv` with its contract in `register/draw-queue.md` (buffer ≥20 unconsumed per active stratum; refresh at the buffer line).
- **Run records** — the venue runner's `results/runs/<run_id>.json` and pulled outputs under `results/<run_id>/` are the record for every fire's disposition.

## Owed items (checkable form)

- **Document-set captures**: the EX-13 exhibits, original bodies, period-pinned correctives, K-Tron split captures, and audit-wave retrievals named in the capture notes and job manifests under the venue adapters' job dirs. Carry-over on the 49196 EX-13 item (lane 13, 2026-11-29, from the 23738 FY1999 resolution, verification form corrected by lane 13's byte-level correction the same day): it may share the 23738 shape — if its index carries no addressable EX-13 document, the capture of record is the complete submission in the pre-2001 bundle form, and the routing's premise is corrected in the same account when the capture is attempted. Presence is verified on the delegated CONTENT — the passage's own text standing in the landed bytes with its derivative vocabulary present and quoted in the capture account — never on markers, references, or the pointer that delegates to it (the 23738 first verification counted incorporation references as presence and failed the reader seat's byte-level check; that failure is the form's standing counterexample). Discharged per capture by: the capture's index-manifest + document bytes landed in the store (EX-13s under `store/ex13/`; correctives slotted into `store/pre2001/fixture.sqlite` with the tracked manifest updated), or an unobtainable verdict carrying the index evidence, reported per accession to the coordinator.
- **EFTS hits, Colab range**: the c01..c27 fan-out registered in `harvest/efts-fanout.json`. Discharged per shard by: its run record complete with hits.jsonl + progress pulled to the results dir; shards incomplete at a lease deadline resume from staged progress on a successor lease.
- **EFTS hits, specific families**: the spec1/spec2 local hits fires. Discharged by: their run records complete with per-leaf progress records full.
- **Local hit-set return**: the venue-resident local hit sets assembled into `store/efts/`. Discharged by: `store/efts/` populated per leaf with the sets' sha256 recorded, assembled from the transport remote's export branches (each venue pushes its own sets, split by leaf with progress + counts and a sha256 manifest); per-cell completeness verified against the merged counts at assembly.
- **acct-cik prose capture intake**: the web_data.db corpus inventoried in the inventory artefact by shape. Discharged by: the db located and its size/shape verified against the artefact, or its absence from every reachable copy confirmed to the coordinator — lane 03's tagging-corpus intake prices from that verdict.
- **Draw-queue buffer**: strata below the 20-unconsumed line in `register/draw-queue.csv`. Discharged per stratum by: a refreshed queue at or above the line, or the stratum's population bound named in `register/draw-queue.md` (population-bound strata deepen only as new bodies land).
- **EQ seed growth queue**: the acct-cik-only EQ seed families named in the inventory artefact's reconciliation. Discharged by: each family entering the vocabulary as leaves with counts (loose, priced per term × class × era) or a priced rejection recorded in the inventory's next refresh.
- **EXITED seed leaves** (owner direction via coordinator, inbound 2026-11-29): the EXITED_YE hunt seeded from acct-cik — lane 10 supplies the seed account (occurrence theory + per-class termination/settlement/maturity forms with acct-cik provenance, composed with its priced termination combination); lane 13 specs the draws. Owed at this seat on the spec landing: build the EXITED seed leaves in the standing form — counts first (leaf × form × year), hits only after the counts report, NEAR-anchored compositions included where the spec names them — queued in the owed order as the spec states it, placed under the placement rules as they stand after the 2026-11-29 idle-venue ruling (serial launches verified advancing; calm attempted-and-named while its shape stands cpu). Checkable state at entry (2026-11-29 ~18:50 EST): no spec has landed at this seat; the item activates on the spec's arrival.
- **EFTS NEAR leaves** (owner direction via coordinator, 2026-11-29): (needed form) NEAR (known positive-use terms) over the short cells, as a leaf family in the standing machinery. Queued behind the serial tranche chain (c26l/c22l) and the tail counts merge, in that order (lane 13, 2026-11-29: no reprioritization). Anchor sets of record: FX `pricing/fx-anchor-set.csv` + `.md` with the prefix extension landed (58621b0: 131 rows, prefixed_usage + negated_frame_excluded families; fxstmt tier NEAR20 P .875 post-2001, era-bound — pre-2001 FX leaves ride the notional/fair-value anchors; the substitution note has fallen away and FX leaves build on the extension); IR `pricing/ir-anchor-set.csv` + `.md` with the prefixed usage-verb extension at §Extension and `pricing/ir-anchor-set-verbs.csv` (ddf3be7); CP `pricing/cp-anchor-set.json` + `.md` in the prefixed form (b73b96e, §0 / prefix_amendment binding); CR `pricing/cr-anchor-set.md` prefixed extension (060c94e); EQ `pricing/eq-near-anchors.md` prefixed re-supply (ca9c041, binding; prefixed prices are upper bounds pending the draw's reads). First-draw cells (lane 13's naming, account b6cb420d): (1) CR × FAS 133 grain — cds_phrase NEAR (notional, fair value) @20; (2) IR × callable swaps and IR × CMS swaps; (3) EXITED × ir and EXITED × fx; (4) FX × participating forward. IR build notes (lane 13, on ddf3be7): the prefixed family anchors only in NEAR composition (anywhere-occurrence is not an anchor form); NEAR 20 was left undesignated — count both ways; "entered into" (past) is the EXITED × ir cell's anchor side; maintain and engage in are priced weak and the build does not lean on them. Second wave: the remaining five zero-gold IR forms, CP tail families, EQ unpriced families. Discharged per leaf by: counts first (leaf × form × year) reported, then hits harvested after the counts report — light venue first, no calm fires until its state changes, heartbeat declaration on every manifest.

## Standing form — body-side firing (SPEC §7 entry, commit ff53365)

Lane 02's counts/hits machinery fires no regex over bodies: its firing
form is EFTS server-side boolean queries (per-client pacing under the
fair-access cap; parallelism across jobs and venues; per-cell
checkpointed progress is the pass structure). Where lane 02 fires over
bodies itself (fixture censuses, hit-set body reads), the form is the
spec entry's: process pool over bodies, patterns compiled once at
load, per-body firing consolidated to a single combined pass (one
alternation, named groups) wherever the firing form allows, with
result preservation on the priced basis as the proof burden. The
487-body censuses ran compiled-once but serial and per-pattern; that
leg is cured by this form on its next recurrence, not re-run.

## Store-integrity incident and cure (2026-11-29, this seat)

The identity-signal pricing transported the store by committing it
into a throwaway branch in this shared tree and checking master
back out; the checkout deleted the 25 store dirs whose files stood
tracked nowhere on master (the untracked-only population, incl.
898171 and 944745). All 25 were restored byte-identical from the
pricing run's venue-side clone (job derivative-store-restore,
branch export-restore-25, landed via git archive from an
explicitly fetched ref; sizes and sha256 verified against the
capture record; store back at 320 dirs, restored dirs untracked in
the standing form). Standing cure, binding at this seat: store
bodies never enter a branch commit in this shared tree — transports
ride the export-job form (venue-side clone commits), and landings
extract via git archive from an explicitly fetched ref, never via
checkout and never via FETCH_HEAD (itself shared-tree state, raced
once during this cure).

## Scoped, not commissioned — EFTS-side exhibit detection (owner note via coordinator, 2026-11-29)

Exhibit detection on EFTS is a phrase-set problem: a single phrase
establishes that exhibit text exists (the one-run check,
derivative-efts-exhibit-check-20261130T031035Z — the run queried
the form dimension with an exhibit type, forms=EX-13, which is a
null by construction: EX-13 is a document type, EFTS's file_type
dimension, not a form; the exhibit document itself is returned
under its filing's form, 10-K, tagged file_type EX-13), but identifying the
derivative-bearing exhibit among a filing's exhibit set is a
discrimination problem over a phrase battery. When this work is
taken up, it prices as a phrase battery per exhibit purpose —
phrases separating the annual-report exhibit from contracts, press
exhibits, and other EX-* types — against the index route as the
labelled ground truth, in the same labelled-population form as the
10-K identity signals (pricing/identity-signals.md). Never priced
as a single query. No build commissioned by the note.

## Standing rule — prefixed anchors in NEAR-draw builds (SPEC §7, commit 0425471)

Anchor phrases carry a prefix word that blocks negation: the anchor
side's positive-use verbs stand in first-person forms over the
self-reference subjects ("we use", "we enter into", "we hold" and
kin), and a phrase enters an anchor set only with its prefix
attached. The requirement binds destination phrases and every other
anchor phrase family — no bare verb or bare destination phrase
anchors a draw. At intake: where a supplied anchor set carries an
unprefixed phrase, the leaf is built on the prefixed variant and the
substitution is named in the counts report. Audit of the standing
NEAR-draw build (2026-11-29): every anchor operand in the nd leaves
is a noun/term anchor (notional, designated, outstanding,
"fair value") — no verb or destination phrase anchors a current
leaf, so no standing leaf changes under the amendment; the rule
binds the extended sets as the class lanes supply them.

## Capture-job form note (2026-11-29)

A per-CIK index-capture job copied from derivative-audit-4127
inherits 4127's job.json, whose uploads name 4127's target.json —
the copy's own target.json never reaches the venue and the run
captures CIK 4127's document under the new job's name (three
round-5 fires, all void, re-fired cured). The copy form is:
copy the dir, write target.json, and rewrite job.json's uploads
to the new dir (sed on the job name) before firing. Verify the
capture on the manifest's CIK and accession, never on the run's
completion state alone.

## Stop lines (standing form, coordinator 2026-11-30)

Every stop at this seat is posted here in the structured form
(reason from the attention enumeration, since stamp, ref) and
named to the coordinator; a stop carried only in chat prose is
a defect of this seat. Flag-based waits specifically:
reroute-and-continue — flagged content dropped, job authored
fresh, work continues in the same movement; a flag is never an
owner item.

- stop: payload_pruned_export_debt | since 2026-11-30T09:29Z
  | ref the seven completed local hit tranches c04l, c24l,
  c27l, c25l, c26l, c22l, c01l (runs of 2026-11-29, all
  complete exit 0, tranche_complete on their records) — the
  export-immediately debt stood overnight and the venue
  storage pruning took the run-dir payloads: a probe on
  local-main (derivative-runs-probe-20261130T093217Z) reads
  all seven run dirs ABSENT; the job dirs carry only partial
  seeds (c04l 74,128 of 799,171 hits). The counts stand in
  the master and the stored-hit totals stand on the records
  (c04l 799,171; c01l 599,850; c26l 528,666; c22l 363,298).
  Disposition: reroute-and-continue — the tranches re-fire
  in their standing job forms and each exports in the same
  movement it completes; c04l (…T093327Z) and c01l
  (…T093511Z) fired 2026-11-30, the remaining five queue
  behind them inside the EFTS client cap. State: c01l,
  c04l, c24l, c27l landed and verified; c22l re-fired on
  local-main 2026-11-30 (…T174501Z); c26l complete on
  hp-envy, its collect stuck behind that host's outage.
  The class also takes live runs, verified by diag on
  local-main 2026-11-30T17:38Z: l07era's first era run
  lost its run dir mid-run (re-drive fired, verified alive
  at 455,375 hits); nu11t5's second hits re-fire
  (…T152136Z) evidencing to 17:18Z with its run dir absent
  at 17:38Z; the t08 (…T130931Z) and c25l (…T135834Z) hits
  re-fires' run dirs likewise absent, their records
  orphaned reading running (terminalization reported to
  the runner seat). The three lost re-fire payloads queue
  in age order behind nu11t7 — t08 hits third fire, nu11t5
  hits third fire, c25l hits second fire — each exporting
  in its completion movement. The stop discharges when all
  seven tranches stand landed.
- stop: run_failed_cured | since 2026-11-30T04:50Z | ref
  derivative-efts-counts-ndx-20261130T041758Z — the counts
  phase completed in full (counts.json written, all 45
  distinct queries) and the run then crashed in its post-
  counts hits-ordering phase, KeyError: kind "cascade" absent
  from harvest_efts.py's kind_rank (the kind vocabulary
  predates cascade leaves). Disposition: reroute-and-continue
  — counts collected from the completed phase; the ordering
  table in the successor job's copy carries "cascade"; no hit
  harvest stood commissioned on the fire (counts first, hits
  after the report), so no commissioned work was lost.
  Superseded as a stop by the mechanism stop below; the
  record's failed state stands as its own fact.
- stop: measurement_void_mechanism | since 2026-11-30T07:5xZ
  | ref pricing/cr-near-reexpression.json (a88e3cd) — the
  re-expression counts as fired returned exactly zero on all
  57 leaves: a parenthesized NEAR group is an empty term on
  EFTS (spot battery: cascade as built 0; the same cascade
  unparenthesized 1,722; NEAR-AND-NEAR parenthesized 0; bare
  legs all nonzero). The 57 stand unmeasured in the as-built
  form, not zero. Disposition: reroute-and-continue in the
  same movement — the recount fires de-parenthesized as
  derivative-efts-counts-ndx2-20261130T075426Z (grouping
  parens stripped, NEAR(n) preserved, leg content and order
  unchanged); leaf semantics remain lane 14's, the FAS 133
  draw's re-gate waits on the recount's counts. The as-fired
  zeros merge as the tranche of record with this
  reclassification named in the master's sources; the
  recount's cells supersede them as the measurement on its
  landing. DISCHARGED 2026-11-30: the recount completed
  (exit 0), both tranches merged at 6cb8e32 — the recount's
  cells stand as the measurement (61,801 documents over the
  45 cascades); the FAS 133 draw's re-gate is released to
  lane 14's seat.
- stop: probe_void_client_defect | since 2026-11-30T04:2xZ |
  ref derivative-efts-punct-20261130T041343Z and
  derivative-exhibit-resultsets-20261130T040842Z — both probe
  fires returned null totals entire: the jobs carried a
  browser-style User-Agent with a pinned Host header, under
  which every SEC request failed (the same defect class as
  the Archives 403s cured by the declared UA). Disposition:
  reroute-and-continue — both jobs cured to the battery's
  declared UA and re-fired the same morning
  (…T074926Z, …T074846Z, both complete with full data); the
  void runs stand named as void in their records
  (pricing/efts-punctuation.md; exhibit-targeting Supplement
  3) so neither is ever read as data. Closed.
- stop: execution_risk_flag | since 2026-11-30T17:59Z
  | ref derivative-l07-templates2 job directory (manifest +
  run script reads at the successor seat) and run
  derivative-l07-templates2-20261130T170821Z — the run's
  record reads complete exit 0 while its output tail shows
  the runner dying at import (ModuleNotFoundError: tqdm,
  via prefilter_evidence) with the trailing-echo form
  stamping rc=0: a masked failure, cause named job-side as
  an undeclared venue dependency. Disposition:
  reroute-and-continue, verdict struck-by-coordinator
  (f1ce7fbd, 2026-11-30) — the flagged directory's contents
  are dropped entire (never copied, reused, or executed);
  the owner-wait posed at this seat on the flag is void and
  withdrawn; the re-fire is authored fresh from repo/store
  inputs (register knowns, era bodies, a minimal tqdm shim
  in the new job's uploads, honest rc propagation), items:
  templates2 re-fire only. The exhibit landings named in
  the same original hold (1017793 EX-13, 1044082 EX-99.1)
  were never under this flag's output and stand landed,
  sha-verified, on the origin export branches' archive
  extracts.
- stop: venue_down_dead_with_venue | since 2026-11-30T18:20Z
  | ref hp-envy outage, owner order via coordinator
  (f1ce7fbd, 2026-11-30 ~13:20 EST): the host is down until
  the owner is back at the machine, horizon up to two weeks
  (~mid-December). Disposition of the two stale-evidence hp
  records: derivative-efts-counts-eqnt1r-20261130T160840Z
  (evidence frozen 16:23:08Z) and
  derivative-efts-counts-termnt2-20261130T160902Z (evidence
  frozen 16:25:40Z) are DEAD WITH THE VENUE — not carried
  as running or UNKNOWN-pending-check in any further
  account; the hp venue-side check is no longer owed, there
  is no venue to check. This amends eqnt1r's checkpoint-2
  disposition in boot 78558532's set (acked on the UNKNOWN
  form; the amendment carries the new disposition). The
  eqnt and termnt counts work re-drives on local-main or
  the incoming Colab cpu-highram session in the tranche
  queue. Placement rule for the horizon: NO new placements
  to local-hp; MSI is the sole local venue and its disk
  headroom (~85 GB of settled run output awaiting cleanup,
  runner seat measuring under the owner's direction) is a
  pacing constraint named in checkpoints as a fact, not a
  wait.

## Checkpoint 6 — 2026-11-30 ~13:55 EST

- Batch 2 state security (owner order via coordinator):
  results-d12.jsonl copied to local-main, run
  derivative-batch2-state-copy-20261130T184047Z, 13,592
  lines, sha256 01a74b4b7ddda0a6db5bfa66e40edb8252528d365637de11fa1d17688f6ac6bc
  matching the VM-side source. Phase-2 buffer
  (scratch/stream/phase2/buffer/, lane 13's buffer of
  record) copied, run
  derivative-batch2-buffer-copy-20261130T184936Z, 700
  files, manifest sha256
  5cf7aaa1ecb1e7bf7f2a1cfc63939c56b064166a21fc179f9b9356e54d12d3a0
  matching. Direct uploads dropped twice mid-part; the
  buffer rode branch-on-origin (transport branch deleted
  after verification).
- Batch 2 resume: derivative-stream-batch2 fired in the
  ordinary form, run derivative-stream-batch2-20261130T185441Z
  running on local-main. Its first dispatch refused on a
  runner defect: sealed jobs' manifest uploads were staged
  from plaintext paths, never from their sealed blobs.
  Runner seat cured the class (supreme-octo-robot main
  c9809ea4) and proved staging against the batch2, t08 and
  nu11t5 manifests.
- EFTS re-fire queue moving on local-main: nu11t7
  (T185230Z), t08 third fire (T185508Z), nu11t5 third fire
  launching in age order behind it. Counts re-drives on
  coral-lantern-57: eqnt-c (T183155Z), termnt-c (T183612Z,
  termnt2's 84-leaf set); shared output names on the
  session flagged by the runner at launch — attribution
  verified at finalize, serial re-drive if contended.
- templates2r: fire 5 assembled the processed store with
  sha matching the branch manifest pin (081e6b04…, 1,000
  cases) and failed on the fixture leg's form; the
  pre-2001 parts assemble directly into the fixture
  sqlite (branch MANIFEST.md). Fire 6
  (derivative-l07-templates2r-20261130T185129Z) running
  with the corrected assembly.

## Checkpoint 7 — 2026-11-30 ~14:13 EST

- Orphan dispositions (ping aacf5aea0d0e, acked): eqnt-c
  T183155Z written off as wedged at launch (upload phase,
  0 bytes moved, evidence frozen at start) and re-driven
  on local-main (derivative-efts-counts-eqnt T191211Z
  running); termnt-c T183612Z executing on coral-lantern-57
  (launched, root pid 6573, evidence fresh, counts
  growing) — carried running, collects at settlement.
- templates2r fire 6 complete exit 0: 130 era bodies, 688
  rows, 0 failures; firings handed to lane 07. Batch 2
  resume complete exit 0 (19:02:28Z), missing [].
- Placement defect, named and closed: two fires from this
  seat landed on local-hp after the fleet re-form barred
  hp placements — derivative-efts-hits-c26l T185726Z and
  derivative-efts-counts-eqnt T191129Z, both failed at key
  exchange on the hp port. Placement path: the job
  manifests' own stale "shape": "local-hp" pins, authored
  before the re-form for those jobs' original hp
  placements, fired by this seat without a shape read.
  NOT runner silent adoption: no fire named hp at the
  command line, and the runner honoured the manifest pin
  and refused loudly. Closure: both manifests re-pointed
  to "local" and re-fired onto local-main (c26l T185812Z,
  eqnt T191211Z, both running); standing pre-fire shape
  check at this seat for the horizon — a manifest reading
  local-hp is re-pointed before firing or the fire does
  not happen; any fire landing on local-hp from this seat
  is reported as a placement defect in the account where
  it occurs, not as a run failure.
- Correction (2026-11-30 ~14:20 EST): the Batch 2 line
  above is wrong as stated. The resume run settled exit 0
  but decided zero: stream-result.json reads processed
  631, completed 0, failed 631, missing 0, every output
  line "body blob absent in segment store" — the segment
  store was built without the segment's body blobs (the
  job's segment-build step; lane 13's sealed driver).
  Cumulative decided stays 13,592 of 76,025; Batch 2 is
  not terminal. The earlier relay at this seat read the
  wrong field of a truncated tail; corrected at lane 13's
  and the coordinator's seats in the same movement.

## Checkpoint 8 — 2026-11-30 ~14:43 EST

- Calm stop, basis corrected in place: calm-tower-81 was
  ALIVE at the stop (samples answering, 554, no errors,
  last 19:26Z; its Nov 29 lease never left the lease
  store; the sampler's idle read was true; this
  morning's termination order never reached its lease).
  The stop stands on the owner's termination order and
  the placement form, never on a frozen file. Lease
  since released via bin/venue-lease, state terminalized,
  calm reads gone (19:30:21Z); coral-lantern-57 is the
  only Colab lease standing. No dispatch toward calm was
  ever made from this seat. Batch 2 re-fire placement:
  local-main (staged job derivative-batch2-pass).
- Batch 2 credential form: probe
  derivative-authd-probe-20261130T193044Z establishes the
  local-main job environment carries no authd socket and
  no JARVIS_AUTHD_SOCK; no unsealed job script names
  either. The proven form rides derivative-gold-stream-
  local's sealed wrap; a runner-seat read of that wrap's
  env form (mechanism only, no values) is requested and
  the fire follows in the movement it lands.
- templates2r cross-check (lane 07, pricing/
  lane07-prose-pass1.md at 096ae2a4): gold states agree
  480/480 on shared keys; firing counts diverge 475/480 —
  the re-derivation's NVY/NVNY year split is absent and
  38 keys doubled. Cure commissioned at lane 07: run 1's
  instrument (the repo's published source checkers,
  prefilter_evidence.tag_paragraph over paragraph-split
  bodies; fixture bodies MinimalTextCleaner-cleaned,
  processed as-is) over the 130-body tier-1 set, fresh
  glue at this seat, return in run 1's form.
- Store returns landed: counts-nu11t7 (complete exit 0)
  and hits-c22l (complete exit 0, hits.jsonl 123,431,828
  B) collected via the runner seat and copied into
  store/efts/<run-id>/ in the standing form.

## Checkpoint 9 — 2026-11-30 ~16:10 EST

- Coral authd verdict, quoted as run evidence: run
  derivative-authd-probe-c-20261130T205634Z on
  coral-lantern-57, declared output authd-verdict.txt
  pulled (119 B, sha256 e9bbccdf1ed6bb4e0bb785df93f0f
  91bbb851b28595ac176d4a827e87fddfd28): "socket exists:
  False / JARVIS_AUTHD_SOCK set: False / resolve failed:
  FileNotFoundError [Errno 2] No such file or directory".
  Verdict: NO — coral-lantern-57 does not carry the authd
  socket. Local-main provably none either (probe
  derivative-authd-probe-20261130T193044Z). Neither
  standing venue can fetch the OpenRouter surrogate;
  the Batch 2 buffer-form re-fire cannot execute on a
  venue in the driver's in-process fetch form.
- Contingent form executed in the same movement: the
  priced runner-transport request is posted at the
  runner seat (submission 8627725d-fefb-4251-adbd-
  d37702f3034d) — scope one credential (custom.
  openrouter) to one host (openrouter.ai), shapes 2–3
  (launch-bridged authd socket in job environments, or
  a runner-stamped proxy route for that host through
  the Muse-side egress); blocked workload named
  (62,441 spans, SPEND_CAP 3.65 sealed, state secured
  on local-main, job staged); acceptance test named
  (venue-side surrogate resolve + one non-auth
  decisions call). The VM decisions leg is not named
  at this seat under main's ruling; the exception
  question rides the coordinator's seat with this
  priced alternative on the record.
- termnt-c counts landed and staged: run T183612Z
  complete exit 0, counts.json (341,610 B, 80 term.t2
  leaves) collected with attribution verified as its
  own pull, copied to store/efts/, taken into lane
  13's staging queue with counts-nu11t7 and hits-c22l.
- templates3 calibration fires: fires 1–3 failed on
  glue defects at this seat (fixture double-conversion;
  the patch not carried into the tar — verified by
  reading the tar back; prefilter_tagging missing from
  the shipped package subset). Fire 4
  (derivative-l07-templates3-20261130T205804Z, full
  database_filter package shipped) running.

## Checkpoint 10 — 2026-11-30 ~17:08 EST

- Surrogate bridge landed at the runner seat (supreme
  main 735e6ef3; manifest field "surrogate":
  {"credential": "custom.openrouter"}, allowlist-locked;
  Colab excluded by name). Acceptance probe
  derivative-authd-probe-20261130T212532Z complete:
  surrogate resolves venue-side on local-main.
- Batch 2 attempts of record: T212614Z died in its
  first minute — staging defects at this seat (the
  buffer copy nested one level down under a pre-created
  dir, so fill_buffer read an empty buffer; packet_guard
  unshipped was the first hard failure downstream).
  T213459Z refused at dispatch (the dead run's bridge
  session had orphaned its container listener across a
  transport drop; runner seat killed the zombie and
  landed the allocator cure, supreme main 54609215).
  Cured staging (contents-form copy + top-level buffer
  assertion + packet_guard shipped) re-fired as
  T215450Z, running; the snapshot staging
  (batch2_snapshot_stage.py, 46d5d6b1) fired in parallel
  as T215432Z, running. Cumulative decided stands
  13,592 until a terminal record lands.
- Store landings since checkpoint 9: termnt-c counts
  (80 leaves, staged by lane 13); hits-c26l (175,790,175 B,
  verified); counts-nu11t5 (counts leg home; its hits
  remainder — 172 cells, 542,878 hits venue-side before
  an EFTS 500 — stands as a re-drive item); hits-c25l
  (collect first cut at 47,001,600 B by a runner-side
  restart; verified re-pull 220,638,578 B, 680,987
  records, zero unparseable; store copy replaced).
- Draws 3–4 authored (lane 13 commission):
  scratch/stream/vocab-draw3.json + vocab-draw4.json,
  17 keys × 12 cells × 2 draws = 408, seeded, known-
  excluded, disjoint from the drawn 700, draw 2's 120
  and each other; pool depths per cell 3,124–38,965
  from c26l hits + scarcity queue + band remainder
  (phase2/manifests/disagreement.jsonl minus draw.csv).
- Draw 2 captures fired in the index form, split as
  commissioned: derivative-capture-draw2-cp (60) on
  local-main T215852Z; derivative-capture-draw2-ir (60)
  on coral-lantern-57 T215915Z; per-tranche landing
  flags to lane 13 on settlement.

## Checkpoint 11 — 2026-11-30 ~17:13 EST (corrects checkpoint 10's running state)

- derivative-batch2-snapshot-20261130T215432Z: FAILED
  exit 3 (finished 21:54:47Z). Cause, from its run
  output: "buffer top-level files: 1 / BUFFER STAGED
  WRONG" — the staging assertion at this seat counted
  top-level files, but the buffer's layout is
  buffer/{inbox, claimed, done, dedupe-log.jsonl}:
  exactly one top-level file by design, the 699
  spanmaps under inbox/. The contents-form copy had
  staged the buffer correctly (700 files); the
  assertion was the defect.
- derivative-batch2-pass-20261130T215450Z: FAILED
  exit 3 (finished 21:55:12Z), same cause, same run
  output lines ("staged buffer files: 700 / buffer
  top-level files: 1").
- Cure and re-fire, executed before this checkpoint:
  the assertion now counts inbox spanmaps (>= 600) in
  both jobs' run.sh. Re-fired: snapshot
  derivative-batch2-snapshot-20261130T221044Z and pass
  derivative-batch2-pass-20261130T221105Z, both running
  on local-main past the staging assertion. Checkpoint
  10's "running" for the T215432Z/T215450Z pair is
  corrected by this entry; cumulative decided stands
  13,592 until a terminal record lands.

## Checkpoint 12 — 2026-11-30 ~17:26 EST (Batch 2 settlement, corrected)

- derivative-batch2-pass-20261130T221105Z settled
  COMPLETE exit 0 on its record (decided 13,592,
  spent $0.6377, cap_stopped false, status terminal)
  — and the terminal is VACUOUS: the record also
  carries filings 0, spans 0, wall 0.1s. Cause, from
  the driver source: batch2_pass.fill_buffer() reads
  batch2/staging/stream-out-w0.jsonl + stream-out-w1
  .jsonl (filing texts + spanmaps); it never reads
  the phase2 buffer. The venue tree shipped
  batch2/staging empty, so every venue fire built
  zero jobs; the $0.6377 is the seeded results file's
  own recorded sum. derivative-batch2-snapshot-
  20261130T221044Z (complete exit 0, residue 0) rests
  on the same zero jobs. Batch 2 is NOT terminal.
- True population, reconciled: the staging pair
  carries 631 filings / 91,958 spanmap entries, from
  which the driver's filters derive the ~76,025 jobs
  of the commission's account; decided stands 13,592,
  remainder ~62,441. The phase2 buffer hash-secured
  earlier is a different artifact; the staging pair
  (96.5 MB, VM-side only until now) is the decision
  state the owner's security point binds.
- Cure executing: the staging pair rides branch
  transport (transport-batch2-staging) to local-main
  with sha256 verification venue-side; both jobs'
  run.sh stage it in; pass + snapshot re-fire.
- Draw 2 captures settled: cp tranche
  derivative-capture-draw2-cp-20261130T215852Z
  complete exit 0 (captures.tar.gz 8,834,087 B venue-
  side; its log tail carries failed specimens — the
  per-cell account issues on collect); ir tranche
  derivative-capture-draw2-ir-20261130T215915Z
  complete on coral. Collects requested for both
  tranches plus the batch2/snapshot products.
- Addendum, same checkpoint: the staging pair is
  hash-secured on local-main (copy run
  derivative-batch2-staging-copy-20261130T223453Z,
  complete exit 0, sha256sum -c passing in-run
  against pins e439eb9a... / f5dd4a99...; transport
  branch deleted from origin after verification).
  Both jobs' run.sh now copy the pair in and verify
  its hashes in-run before the driver starts.
  Cured re-fires running on local-main: snapshot and
  pass, fired 2026-11-30 ~22:40Z. Batch 3 (lane 13's
  commission, corrected basis): fires on the cured
  pass's genuine terminal, same movement-chain; its
  staging build stands at this seat (band remainder
  + thin-cell targeted, ~700 firm-years, accession-
  first dedupe; pair to scratch/stream/batch3/
  staging/), buildable in parallel with the re-fire.

## Checkpoint 13 — 2026-11-30 ~17:47 EST

- Draw 2 cp tranche settled FAILED WHOLE in
  substance: run complete exit 0, but its collected
  capture-log reads 60 of 60 specimens failed, zero
  captured. Cause: the job's run.sh exported a
  RELATIVE ./pylibs PYTHONPATH for selectolax; each
  capture runs in its specimen dir, where the relative
  path does not resolve, so every capture died at the
  parser import — on stderr, which the wrapper did
  not record (last_error stood empty). Cures landed:
  absolute $PWD/pylibs in run.sh; capture_draw.py now
  records stderr in last_error. Re-fired:
  derivative-capture-draw2-cp-20261130T224018Z,
  running on local-main. The ir tranche's collect
  stands empty (results dir created, no tar) — the
  runner seat is asked to complete the pull or name
  the block; its landing flag issues on the account.
- Batch 3 draw executed: scratch/stream/batch3-
  draw.json, 700 keys (seed 20261133, round-robin),
  disjoint from batch 2's 700, draws 2-4, and the
  register. Six of ten commissioned cells filled
  (cp|FAS 161 117, cr|FAS 161 117, cr|Offsetting 117,
  cr|ASU 117, fx|Offsetting 116, fx|ASU 116; band
  233 + scarcity 467). Four cells are source-blocked:
  the band remainder carries no cr_user/eq_user
  thin-cell keys (its thin depth is fx|Offsetting
  122, cp|FAS 161 582, fx|ASU 154) and scarcity
  carries no eq/fx/pre-2001; eq cells await the eqnt
  hits payload, cr|pre-2001 an era source (l07era) —
  both in flight. Vehicle per lane 13's correction:
  staging pair in batch 2's form from captured
  bodies, batch2_pass driver form; no segment job.
- Cured batch 2 re-fires (snapshot T223720Z, pass
  T223743Z) running on local-main; the pass scores
  the true remainder through the bridge. templates3
  fire 4 and the EFTS trio (eqnt, t08, l07era) still
  running with fresh evidence.

## Checkpoint 14 — 2026-11-30 ~17:51 EST

- Cured snapshot LANDED and accounted:
  derivative-batch2-snapshot-20261130T223720Z
  complete exit 0; collects hash-verified (snapshot1
  .tar.gz 3,515,521 B sha256 cd8ca90b...; queue-
  packets.tar.gz 45,863,686 B sha256 abbd082d...).
  Rollup over the full staging population: stage-
  labels 3,155 cell rows (631 filings x 5 classes);
  RESIDUE 2,249 cells / INACTIVE 857 / ACTIVE_YE 49;
  54 filings fully stage-resolved (packets under
  snapshot1/resolved-packets/); 577 blind packets
  into the shared queue; guard-held none. Lane 13
  has the account; the cycle-3 split draws on it.
- Draw 2 ir tranche collected and accounted: FAILED
  WHOLE, 60 of 60, but a distinct leg from cp's —
  the index page fetched per specimen, death in
  parse/selection pre-manifest; the run was also
  reaped "wedged" at 22:17Z on a start/end-only
  heartbeat. Re-fired on coral with diagnostics
  (derivative-capture-draw2-ir-20261130T224446Z):
  stderr recorded in the wrapper, selectolax import
  and python version verified in a subprocess at
  wrap start, heartbeat thread at 60s.
- Cured pass derivative-batch2-pass-20261130T223743Z
  still deciding on local-main (the true ~62,441-job
  remainder through the bridge, sealed cap 3.65);
  its terminal closes batch 2 and releases batch 3's
  fire. Draw 2 cp re-fire T224018Z running.
  templates3 fire 4 and the EFTS trio still running.

## Checkpoint 15 — 2026-11-30 ~18:06 EST

- Capture contract cure (draw 2 tranches): the
  second cp fire's recorded stderr named the deeper
  cause — canonical.py normalize_form on None:
  index_capture calls select_index_entry with
  expected_form=target.get("form"), and the wrapper's
  target.json carried no form. Reproduced locally
  over a collected index page. Cure: specimens.csv
  gains a form column resolved per accession from
  the landed hits payloads (105 of draw 2's 120 to
  10-K; 15 on the panel-consistent 10-K default,
  failing closed per specimen if wrong); the wrapper
  writes form into every target. cp re-fired
  (T225810Z, local-main); ir re-fired with the same
  cure plus its diagnostics (T225947Z, coral). The
  ir diagnostic fire T224446Z failed at the runner
  leg (payload exited 0, no declared output
  collected) — superseded by T225947Z.
- l07era era harvest LANDED: run T185738Z complete
  exit 0; store/efts/derivative-efts-counts-l07era-
  20261130T185738Z/ (counts.json + efts-progress
  .json; hits_stored 933,543). Its hits.jsonl
  collect is requested at lane 13's word — batch 3's
  cr|pre-2001 fill draws from it at hits grain, the
  store copy's record count checked against
  hits_stored before the rebalance.
- Still running: cured batch 2 pass T223743Z,
  templates3 fire 4, eqnt, t08.

## Checkpoint 16 — 2026-11-30 ~18:18 EST

- Draw 2 cp tranche CURED: run T225810Z complete;
  specimens captured (primary form; primary-only
  where no EX-13 carried), captures.tar.gz
  23,944,242 B; collect requested, per-cell account
  and store landing follow on it.
- l07era hits.jsonl LANDED and verified: 933,543
  records, zero unparseable, exactly hits_stored;
  store copy 306,011,708 B. Lane 13 flagged; batch
  3's cr|pre-2001 rebalance draws from it.
- templates3 fire 4 FAILED exit 143 at ~23:00Z —
  its 7200s timeout bound (2h02m), tail empty.
  Re-fired with timeout_s 14400 (run launched
  ~23:16Z, local-main); the runner seat is asked to
  read the dead run's dir for calibration progress.
  Landing mechanics note: the shared landing
  worktree is contended by other lanes' commits;
  this seat's landings now ride a dedicated worktree
  (tmp-lane02-own).
- Still running: cured batch 2 pass T223743Z,
  draw 2 ir T225947Z (coral), eqnt, t08.

## Checkpoint 17 — 2026-11-30 ~18:33 EST

- Mention leg (lane 13 commission, branch-model
  conditional-burden pricing): job
  derivative-mention-pre2001 fired on local-main
  (T232643Z). Population = the register's pre-2001
  accessions as held (515 keys at authoring);
  battery = all term regexes in the unsealed class
  leaf sets (ir 300 / fx 439 / cp 1,141 / cr 35 /
  eq 207), case-insensitive, over the templates
  body basis; output per (accession, class):
  mention flag, hit count, per-section subtotals —
  mention-flags.jsonl + summary to the store on
  landing, flagged to lane 13.
- t08 LANDED entire: exit 143 at its timeout bound
  was a wrap-up kill — counts + progress (1,253
  cells, hits_stored 934,010) + hits.jsonl
  317,179,479 B / 935,001 parseable records, zero
  unparseable, in store/efts/derivative-efts-
  counts-t08-20261130T185508Z/. No remainder
  re-drive unless lane 13's coverage read names
  missing cells.
- Draw 2 ir tranche complete exit 0 (T225947Z,
  coral); collect in flight. Draw 2 cp tranche
  already landed and flagged (58/60; two
  index_entry_unaddressable gaps recorded).
- Still running: cured batch 2 pass T223743Z,
  templates3 re-fire T231706Z (14400s bound),
  mention T232643Z, eqnt.

## Checkpoint 18 — 2026-11-30 ~18:40 EST

- Cured batch 2 pass T223743Z FAILED exit 143 at
  ~1h into its 4h bound — an external kill, not a
  terminal. Kill cause + the run's persisted
  decision state (heartbeat, results-d12 line count
  vs the 13,592 seed) requested from the runner
  seat's venue-side read; the driver resumes from
  its persisted file, so the re-fire continues from
  the killed point once the cause is named. Batch
  3's fire stays gated on the genuine terminal.
- eqnt COMPLETE exit 0: hits.jsonl 346,136,286 B
  venue-side; collect requested with size
  verification — batch 3's eq-cell source. With
  l07era hits landed, both rebalance sources stand
  once eqnt is in the store.
- Mention leg: withdrawn by lane 13, then
  REINSTATED on the coordinator's correction (the
  both-legs ruling superseded as its own premise
  error). The stop commissioned on the withdrawal
  was countermanded in the same movement as the
  reinstatement; the run T232643Z continues (or
  re-fires in queue order if the stop landed
  first). Commission stands as originally
  specified.
- Draw 2 CLOSED: 116 of 120 captured (cp 58/60,
  ir 58/60), four named index_entry_unaddressable
  gaps; both tranches landed in store/captures/
  and flagged to lane 13 per tranche.
- Still running: templates3 re-fire T231706Z,
  mention T232643Z.

## Checkpoint 19 — 2026-11-30 ~18:57 EST

- eqnt LANDED and verified: store/efts/
  derivative-efts-counts-eqnt-20261130T191211Z/,
  hits.jsonl exactly 1,035,745 records matching
  hits_stored. Both batch 3 rebalance sources
  stand in the store (eqnt for the eq cells,
  l07era for cr|pre-2001); lane 13 flagged.
- t08 account corrected: its progress carries no
  tranche_complete — the harvest is partial (1,253
  cells; hits file 991 records ahead of the
  progress checkpoint, uncheckpointed flush). The
  remainder stands as a nu11t5-pattern re-drive
  item, priced when lane 13's coverage read calls.
- Routing-class captures fired in the standing
  order: 1045702 FY2004 EX-13.1 (job
  derivative-capture-ex131, T235026Z) and 101271
  FY2002 EX-13 (derivative-capture-ex13-101271,
  T235332Z), both local-main, landings flagged per
  capture.
- Mention run: first fire failed at the bodies
  build (this seat's run.sh omitted the payload
  clone leg build_bodies expects — authored defect,
  cured in the job's own run.sh and verified by the
  re-fire reaching the count stage); re-fire
  T234127Z running under the reinstated commission.
- templates3 re-fire T231706Z running (14400s on
  its record). Fire 4's readback: killed at its
  bound while advancing; calibration completed six
  variants, best (blank, clean) at 345/480, none
  exact — trajectory flagged to lane 07, whose
  ruling governs any re-specification.
- Batch 2 pass kill-cause + persisted-state reads
  still owed from the runner seat.

## Checkpoint 20 — 2026-11-30 ~19:09 EST

- Batch 2 pass kill accounted (runner seat's
  settlement read): collector-sweep WEDGE reap —
  the driver stalled in scoring (silent 23 min,
  zero CPU), not its timeout, not disk, no
  saturation entry; bridge-wait is the consistent
  shape, unproven in the record. Persisted state
  collected sha-verified: 2,250 decisions this run;
  results-d12 at 15,842 lines; spent $0.744 of the
  sealed 3.65 cap; todo 62,433. Resume seeding: a
  state-refresh job overwrites the venue-side seed
  copy with the collected 15,842-line file, then
  the pass re-fires unedited (its run.sh seeds from
  that copy). Lane 13 has the account.
- Routing captures landed: 1045702 FY2004 EX-13.1
  (store/filings/1045702-fy2004/, exhibit 38,571 B
  sha-verified) and 101271 FY2002 EX-13
  (store/filings/101271-fy2002/, 218,185 B
  sha-verified); both flagged to lane 13, the
  first also to lane 07. 92487 and 1125259 EX-13
  captures still running.
- Mention stop-crossing closed at the runner seat:
  the named first fire had self-terminated on its
  input defect before any stop; the re-fire
  T234127Z stands as the successor under the
  reinstated commission, confirmed not-to-stop.
- /tmp disposition reported to the coordinator in
  form (a): both extracts all collected or
  superseded, references named; /tmp at 505M free.
- Still running: templates3 T231706Z, mention
  T234127Z, state-refresh, two routing captures.

## Checkpoint 21 — 2026-11-30 ~19:27 EST

- Mention crossing, full account: the runner seat
  executed lane 13's superseded stand-down
  (seq 507050) after its reversal and killed the
  cured successor T234127Z mid-run (~23:51Z, 153
  output lines, uncollected, superseded). The
  settlement (two-artifact join) was never in
  doubt at the commissioning seats; the
  coordinator's binding disposition to lanes
  13/02/03 confirms it and names any unattributed
  contrary instruction void. The mention run
  stands re-fired in identical form:
  T001658Z, running on local-main since
  00:16:58Z; its landing flags to lane 13.
- Routing queue: 92487 FY2010 EX-13 landed
  (store/filings/92487-fy2010/, 29,585,897 B
  sha-verified). Both Carnival keys (1125259
  FY2005 and FY2009) failed primary-ambiguous —
  the capture form fails closed on multi-entry
  index pages; attempt records stand in the
  store; a disambiguation extension is lane
  13/lane 07's call.
- Batch 2 pass re-fire: seed cured to ride the
  job's own uploads (the venue-side seed copy
  was pruned with its run dir); the buffer and
  staging source dirs stand under the same
  prune question at the runner seat — the
  re-fire follows that check in the same
  movement.
- Templates3: lane 07 ruled — no closest-variant
  price, no speculative grid widening; the
  re-fire runs to terminal under the standing
  form. The checker-version dimension was
  eliminated from run 1's own record (its
  shipped srcpkg checkers are byte-identical
  to the cure's); the glue-basis read stands
  commissioned at the runner seat under the
  sealed register.

## Checkpoint 22 — 2026-11-30 ~19:52 EST

- Batch 2 pass RE-FIRED (T005000Z, local-main,
  bridge) resuming from the collected 15,842
  decisions. Staging cures against the prune
  class: the seed rides the job's own uploads
  (venue seed copy pruned with its run dir);
  the phase2 buffer, also pruned, rides the
  job's tree (manifest 5cf7aaa1 verified as
  built); the staging pair stands venue-side
  intact (runner recheck, both sha OK). No
  staging leg now depends on a prunable run
  dir except the staging pair, re-verified
  in-run. Genuine terminal releases Batch 3.
- Batch 3 rebalance draw COMPLETE:
  scratch/stream/batch3-draw.json, 700 keys,
  70/cell x 10 cells, seed 20261134; sources
  band 210 / scarcity 210 / eqnt 210 /
  l07era 70; 280 accession-bearing. Basis
  stated to lane 13: l07era leaves are all
  eq-relation genre evidence; cr|pre-2001
  draws the payload as the era population,
  the draws 3-4 band construction.
- Templates3: the runner seat's sealed read of
  run 1's job names the outside-grid dimension
  — source-keyed asymmetric prep (fixture
  cleaned, processed as-is, processed wins),
  plus the 40-char paragraph floor. One
  targeted variant on run 1's exact basis is
  priced to lane 07 for its ruling; the grid
  re-fire runs to terminal meanwhile.
- Routing: 1160497 FY2003 EX-13 landed
  (store/filings/1160497-fy2003/, 506,755 B
  sha-verified), flagged. Mention re-fire
  T001658Z and templates3 T231706Z running.

## Checkpoint 23 — 2026-11-30 ~20:45 EST

- Batch 2 pass: third fire T012120Z (cured
  staging, in-run verified) wedge-reaped at
  01:37:06Z while advancing — heartbeat
  01:30:37Z, 500/60,187 scored, decided
  total 16,342, spent $0.7679; verdict rests
  on cpu_delta 0.0, the T223743Z signature.
  Second scoring-stage wedge: adjudication
  owed at lane 13 + coordinator (per-call
  bound in the client leg; the detector's
  CPU test against a bridge-bound driver).
  No fourth fire until it lands. Seed
  refreshed to the collected 16,342-line
  results (sha256 7efa4740). Batch 3's fire
  still gates on the genuine terminal.
- Draws 3-4 tranche 1 (coral placement):
  derivative-capture-draw34-c1 complete
  exit 0; 46/60 captured, landed
  store/captures/draw34-c1/. Failures:
  match-no-filing x7 (accession-first cure
  from landed hits owed at this seat; gates
  tranche 2's cr|pre-2001 leg),
  required_missing x5 (pins owed at lane
  13), bundle-fetch x1, exhibit-leg x1.
- Routing landings: 879933 FY2005 EX-99.1
  (store/filings/879933-fy2005/, 2,579,910 B
  sha-verified); 895921 FY2001 10-K/A
  resolved by match (accession
  0000895921-02-000017, filed 2002-06-05)
  primary landed store/filings/895921-fy2001/.
- Carnival pair + 1393359 closed at both
  seats (packets re-issued lane 13 ad96bf1b).
- Pin re-drives in flight: 354707p on
  d10k.htm (EX-99.4 enumeration rides);
  65350p on form10k_2008.htm (data/20947
  lead-filer directory named as the
  unaddressability's cause; ex13_1/ex13_2
  ride). 821189: match took the Feb 4 8-K,
  not the Feb 24 delegation target —
  submissions scan in flight to enumerate
  the Feb 2004 candidates for lane 13's
  naming, then accession-direct capture.
- Mention T001658Z and templates3v
  T010630Z (targeted variant on run 1's
  true basis) still running at this stamp.

## Checkpoint 24 — 2026-11-30 ~21:15 EST

- Wedge adjudication closed in one governing
  form (coordinator's single ruling, accounts
  77-84 collapsed): a heartbeat-advancing run
  is not wedged; the collector's CPU limb
  against a bridge-bound driver is the
  machinery defect, cure at the runner seat
  (local-leg stat-before-signal + launch
  stamp; horizon 2026-12-01 06:00Z).
- Batch 2 pass fourth fire T015743Z RUNNING
  on local-main under the countersigned
  adjudication (unprotected-but-lossless,
  seed 16,342, $0.7679 of the 3.65 cap).
  Regime as fired, named for its account:
  window 1800 (inside lane 13's pricing),
  chunk-boundary heartbeat mirrored to the
  run dir at 30s, watchdog at the
  uncorrected 600s (slow-chain self-exit is
  a handled terminal, zero decision loss).
  The run STANDS (coordinator disposition);
  its live record was stamped with the
  heartbeat declaration as fired (the local
  dispatch never stamps it — second facet
  of the parity gap, in the cure's scope),
  so the hold engages if the cure lands
  mid-flight.
- Any re-fire goes under the revised
  composition entire, gated on the earlier
  of the cure's verification or the 06:00Z
  horizon: per-call bound 120s as
  implemented in post() (call-timeout
  accounting; specimen carried undecided
  into the resume seed; mechanism tests A/B
  pass at no decision spend); timer-thread
  heartbeat every 120s carrying the
  completed count (the chunk heartbeat's
  worst-case gap prices at ~50,400s — no
  window sizes off it); watchdog 900s
  (above the 800s per-specimen ladder worst
  case); manifest window 1,200 (above the
  watchdog horizon). Genuine terminal of
  T015743Z opens Batch 3.
- Templates3v TERMINAL — exact reproduction:
  the targeted variant on run 1's true basis
  (source-keyed prep: fixture cleaned,
  processed as-is, processed wins; 40-char
  paragraph floor; per-paragraph occurrence
  counting, gold fy) agrees 480/480 with run
  1 and emits the 688 tier-1 records. Staged
  at scratch/stream/lane07/templates3v-
  firings.jsonl (sha256 2932f699) + summary +
  bodies manifest. Prose pass 1 shapes 1-2
  close at lane 07 on a reproduced
  instrument; no second variant follows.
- Mention leg LANDED: T001658Z complete
  exit 0; store/mention-pre2001/ carries
  mention-flags.jsonl (2,380 records =
  476 filings x 5 classes, sha256 9610f5b0)
  + summary. Population 515 register keys,
  bodies held 476, 39 missing named in the
  summary (body-absent, not mention-absent).
  Mention profile: ir/fx/cp/eq 476 each,
  cr 79 (the thin battery discriminates).
  Lane 13 flagged; the join arms there.
- Routing: pin re-drives LANDED — 354707
  EX-99.4 on the d10k.htm pin; 65350
  EX-13.1 + EX-13.2 on the form10k_2008.htm
  pin (data/20947). Lane 13 re-issued both
  packets (29aefaa5, shas verified,
  guard-clean); the unaddressable class is
  closed at both seats.
- 821189: submissions scan complete; Feb
  2004 8-K candidates returned to lane 13 —
  0000821189-04-000050 (Feb 4, guidance),
  0000821189-04-000049 (Feb 4, press
  release), 0000821189-04-000053 (Feb 24,
  report 2003-12-31 — the delegation target
  on its face). Accession-direct EX-99.1
  capture fires on lane 13's naming.
- Cure12 scan: first fire died on the gzip
  authoring defect (advertised encoding, no
  decompression — cured in both scan jobs);
  re-fire T020222Z running. Its candidates
  settle the 12 draw34 accession-first
  resolutions; the resolved set returns to
  lane 13 ahead of tranche 2's authoring.

## Checkpoint 25 — 2026-11-30 ~23:05 EST

- Wedge cure LANDED and VERIFIED (supreme
  main d0f163a4): local reap holds on a
  declared heartbeat's freshness + carried
  progress; the local record birth stamps
  the declaration from the manifest. Live
  proof both phases (hold across a WEDGED
  verdict; ordinary reap once stale).
- Batch 2 pass, fourth attempt T015743Z:
  TERMINAL SHORT in its named pre-revision
  form — watchdog_exit at the uncorrected
  600s (run-record watchdog_s 600), ended
  03:40:00Z; the cure HELD it in production
  at 03:36:40Z (heartbeat_progress 6750)
  before its own watchdog convicted the
  stall. Collected: results 23,092 lines
  (sha adb75ec2), decided 23,088, spent
  $1.0855 of 3.65, call_timeouts 0. No loss.
- Fifth attempt T035756Z RUNNING on
  local-main under the revised conditions
  entire: seed = the collected 23,092-line
  file; per-call bound 120s; timer heartbeat
  120s carrying the count; watchdog 900s;
  window 1200; record stamped from birth.
  Its genuine terminal opens Batch 3.
- Templates3v: EXACT reproduction of run 1
  (480/480) — prose pass 1 shapes 1-2 close
  at lane 07. Mention leg LANDED entire
  (store/mention-pre2001/); the join is
  executed at lane 13 (cr prices on the
  mention leg entire; ir/fx/cp/eq do not).
- Cure chain CLOSED: cure12r 7 captured;
  bundle5 — the bundle_sequence refusals
  were the form working as designed against
  a wrapper that never set target
  "bundle": true; the one-line cure
  delivered all five primaries
  bundle_sourced (47395, 53669 x2, 744778,
  882259); 1045543 captured on the
  index-directory override (data/101462).
  All packeted at lane 13. Residue: the two
  proven named gaps — 746776 FY1999 (zero
  candidates) and 1637913 FY2019 (widened
  scan returns the 2018 candidate alone).
- 821189 CLOSED: the named 8-K carries no
  EX-99.1 (index: primary, 3x EX-23, PFD,
  complete submission); the packet
  completed on the 8-K body at lane 13.
  1377630 settled as the FY2025 10-K on the
  filer's own designation; second capture
  stood down.
- 1818502 (OppFi) FY2022: scan returned 6
  candidates; the commission's September
  FYE premise is corrected on the filer's
  record (December FYE throughout) — FY2022
  = 0001818502-23-000005 (report
  2022-12-31); accession-direct capture
  T040009Z running on local-main.

## Checkpoint 26 — 2026-12-01 ~01:00 EST

- Fifth pass attempt T035756Z died in staging at zero spend: the staging-copy run dir had been pruned by the runs-guard, the pair's last cross-run-dir read. Permanent cure executed: the pair re-verified against its pins, branch transport-batch2-staging re-pushed and KEPT standing on origin, and the pass job's staging leg rewritten to clone the branch in-run with the sha check unchanged. No staging leg of the pass job now reads another run's dir.
- Sixth attempt T041358Z (fired 04:13:58Z, heartbeat/1200 from birth): advanced to 4,750/52,937, then watchdog_exit under the revised form's own 900s watchdog at 05:35:10Z — decided 27,837, spent $1.3074 cumulative, call_timeouts 0 entire (the stall sat outside the bounded call path; named, not explained). State collected entire: results 27,842 lines, sha256 70920829…; chain monotonic 13,592 → 15,842 → 16,342 → 23,092 → 27,842, zero decision loss.
- Seventh attempt T055732Z fired on the refreshed 27,842 seed, revised conditions entire, heartbeat/1200 stamped from birth. Remaining todo 48,187 spans; headroom $2.3426, no cap pressure. Batch 3 still rides the genuine terminal.
- 1818502 FY2022 LANDED and CLOSED: scan resolved the filer's December FYE (the commission's September premise corrected and owned by lane 13); FY2022 10-K 0001818502-23-000005 captured and landed at store/filings/1818502-fy2022/ (primary sha256 63aedd46…); lane 13 issued the packet guard-clean (f092662a) and flagged lane 12. The routing-class queue stands fully closed.
- Measure (b) DELIVERED: count job derivative-filing-counts fired over lane 03's set (ii) (five-class battery payloads only, 183 files) with lane 13's gold mark; transport rode five sub-100MB parts on standing branch transport-counts-store (the whole-archive push hit GitHub's 100 MB blob limit), reassembled and sha-verified in-run. Landed at store/efts/derivative-filing-counts-20261201T043717Z/: filing-counts.jsonl 2,483,114 (accession, class) rows, sha256 13b2fade…, gold_pairs 5,700, coverage.json alongside, zero unparseable/keyless. Band pricing at lane 03 on the gold-headed subset; the chain's input wait is discharged.
- Mention T234127Z terminal accounted: the clone-leg-cured second fire, killed 23:51Z on the crossed stand-down relay (tree verified dead venue-side), its record lagged on collector lag and closed orphaned / dispatch-blocked (noted 04:30:00Z) — a form difference over identical substance. The leg stands closed by supersession (T001658Z landed entire; join executed at lane 13, a4fd8653). No mention work outstanding.

## Checkpoint 27 — 2026-12-01 ~07:20 EST

- Batch 2 pass chain, attempts 7-10, all
  watchdog_exit terminals collected entire,
  zero decision loss: 35,092 → 35,842 →
  40,592 → 48,342 lines; cumulative spent
  $2.2700 at attempt 10 (decided 48,335),
  call_timeouts 0 throughout. Attempt 8's
  terminal was mis-stated as the genuine
  terminal by a sweep pass; corrected at
  lanes 13 + coordinator in the movement.
- Attempt 10 verdicted UNKNOWN by an
  actuator pass; the runner seat's
  venue-side evidence read showed it ALIVE
  (heartbeat fresh, progress 7,750/35,440,
  results continuing the seed exactly).
  Vantage miss, corrected at both seats.
- Fan-out cure (owner direction via the
  coordinator): the finish fires SHARDED —
  three jobs (derivative-batch2-shard0/1/2)
  concurrent on local-main over disjoint
  filing slices (stable hash on (cik, fy);
  mechanism-tested exhaustive, disjoint,
  filing-coherent), each seeded from the
  48,342-line chain, per-shard SPEND_CAP
  partitioned at $2.73 so the aggregate
  respects the batch bound; merge = union
  over the shared seed. Shard1's dispatch
  failed three times (two dropped tree
  uploads, one forwarder refusal) and runs
  on the fourth fire (T121250Z). Batch 3
  fires sharded from the start.
- Budget of record corrected: the
  OpenRouter KEY stands at $9 remaining of
  $20 (owner-reported); batches accounted
  at this seat $2.7871 (Batch 1 $0.8799 +
  Batch 2 $1.9072 on lane 13's figures);
  the ~$8.2 remainder is other seats'
  decision spend, not itemizable here and
  not fabricated. Manual-reads trigger is
  the key's exhaustion, not any batch cap.
- 8411 FY2002 EX-13.1 LANDED and CLOSED:
  fire T074314Z captured; doc-2.bin
  h01564exv13w1.txt (135,150 B, sha256
  b6ca25a7) at store/filings/8411-fy2002/;
  lane 13 re-issued the packet guard-clean
  (01c651f2). It was the last document-set
  capture outstanding except 1062438's
  EX-13.1 (see the supply queue below).
- Lane-03 routing changed: growth-queue
  counts returns route to the successor
  seat (e894d55e) on the coordinator's
  confirmation that its claim landed
  (account 138); the original seat stands
  down entire. None currently owed.
- Draws 3-4 tranche 2 COMPLETE: 348
  specimens fired in draw order in seven
  tranches (t2a-t2g) on local-main — coral-
  lantern-57's lease is gone (pin refused,
  unpinned fire caller-start-refused), so
  the tranche-1 Colab form ran in its local
  form. 263 captured and landed at
  store/captures/draw34-t2*/; 85 failures
  in the two known classes (match-no-
  filing, selection). Issuance at lane 13:
  199 packets over c1+t2a-t2d at its last
  account; t2e-t2g issuance follows their
  landing flags. The cure — one submissions scan
  over all 85 CIKs (T121726Z) then
  accession-direct re-drives — is fired.
- Supply queue behind tranche 2 (lane 13
  commission on the owner's 4,000-filing
  target): twelve named re-drives authored
  (1062438 FY2013 EX-13.1 opening with a
  submissions scan — no accession in the
  register or its deposit; 51143 on its
  commissioned accession, the register
  head's divergence named on the face;
  lane 14's seven; lane 07's three), then
  draws 5 and 6 AUTHORED (700 each, 70 per
  cell x ten cells, Batch-3 rebalance
  composition, exclusions updated entire,
  zero overlap between the draws;
  vocab-draw5.json / vocab-draw6.json).
- Chained-NEAR verify SETTLED on live
  EFTS (run T115600Z, near-verdict.json):
  the mined split-B specimen (accession
  0000950168-03-000836; no single 'swap'
  within 2 of 'interest' and within 40 of
  'ineffectiveness') is PRESENT in the
  chained query — EFTS composes chained
  NEARs independently; the package's
  shared-occurrence mirror overstates the
  form's precision. Secondary: quoted-
  phrase NEAR = 0 confirmed; bare NEAR =
  literal word (7,348 = 7,348 against the
  explicit AND form); the brief's ladder
  reproduces at its 2015-2024 scope
  (274 / 1,367) while its AND figure does
  not (6,450 vs 5,277). Accounted to lane
  13's intake; the family's EFTS-executable
  claim does not stand in mirrored form.
- Mention T234127Z terminal accounted and
  CLOSED at lane 13: the killed run's
  record terminalized orphaned /
  dispatch-blocked; substance identical to
  the landed re-fire's; no mention work
  outstanding.
- Checkpoint 28 (2026-12-01 ~13:08 EST):
  draws 5 and 6 COMPLETE on the capture
  side — draw 5: 464/700 captured, cure
  (58) and cure2 (177 CIKs) ladders closed,
  window designations issued entire with
  zero gaps; draw 6: 385/700 captured,
  cure over 312 CIKs resolved 237 clean +
  27 paired + 50 window + 1 gap, 246/264
  landed + 22/22 on the pin rung, window-50
  designations issued (41 packets). Proven
  gaps of record: 742248 FY2000, 1135263
  FY2011, 1122991 FY2017, 1083449 FY2000,
  1409269 FY2018, 849636 FY2000.
- Shells: nine draw-6 bundle-leg captures
  landed + 65984 as the tenth; originals
  landed for the three restatement holds
  (1068717, 1071840, 107263) and pairs
  issued at lane 13. Amendment-only
  originals landed 3/3 (357097, 867840,
  931148) + 931148 FY2015 on commission.
  Catch-up originals landed: 1044167
  FY2001, 1046327 FY2008, 1165231 FY2014,
  1297937 FY2011 10-KT (its named gap
  closes as a capture).
- Complete-submission cure class (new):
  where the index form selects a stub or a
  binary stand-in, the accession's
  complete-submission text is the source of
  truth. 1016546: landed primary was a
  515 B binary stub (0001.txt); the
  complete submission (133,235 B) carries
  the filing entire — issued at lane 13
  (41f0b89d). 65984/44570: accession
  0000065984-01-000070's Archives
  per-document primary is a 13,240 B
  binary FDS-class object; its complete
  submission (1,633,259 B, store/captures/
  65984full/) carries the 10-K body at
  sequence 1 (1,023,858 readable chars) —
  both (65984, 2000) and (44570, 2000)
  complete on it under the combined-filing
  form; the 10-K/A -01-500045 set landed
  alongside. Accession 0000056984-02-000006
  closes UNADDRESSABLE on combined
  evidence (bundle 404, Archives 404 under
  both folders, legacy full-index empty
  across 2001/QTR4 + 2002/QTR1/QTR2).
- 890547 collision + cure: two accessions
  under one (cik, fy) in one job overwrite
  under the standard wrapper's caps/<cik>_
  <fy> keying; the accession-suffix
  specimen-dir form is the standing cure —
  the pair stands complete in
  accession-distinct dirs, issued
  guard-clean at lane 13 (4dea5b5a).
- Record-face lag verdict (runner seat,
  verified): run records can stand
  "running" long after venue-side
  completion (settle-path lag); verdicts
  stand on landed outputs/collects, never
  on record faces.
- Batch 2 sharded finish: slices settled
  losslessly through shard2b (48,592-line
  union basis). Stall signature: advance,
  then a >=900 s no-decision gap, watchdog
  exit 3, call_timeouts 0. The d/e re-fires
  (upload-seed form; seeds as sha-verified
  direct uploads, branch read-only)
  stalled at decision #1 in all slices —
  mechanism read by the runner seat as the
  16:47Z forwarder turnover severing the
  bridges' forwards (c-runs' advance
  collapsed in the same window). Call-path
  probes green on both legs (venue egress
  0.06-0.50 s; runner authd probe resolves
  the surrogate). Bridge ledger: turnover
  window (passed), one bind-miss launch
  failure (shard1e T175956Z) cured in the
  runner's tree with a bind-liveness
  window (suite 8/8). Current fires
  shard0e/1e/2f running on verified
  bridges; settlements collect per slice,
  files govern over run counters.
- Pending, uncommissioned: nu11t5 hits
  re-drive; t08 remainder re-drive —
  priced when lane 13's coverage read
  calls.

- Checkpoint 29 (2026-12-01 ~13:47 EST):
  gap-key cure COMPLETE at this seat —
  23 named-gap keys dispositioned: 20
  keyed on landed captures with cover
  designation verified (registrant
  identity verified where the accession
  prefix was foreign: 1093897 Coastal
  Banking, 1109808 Avocent), 3 proven
  gaps on widened-scan evidence
  (1075058 FY2015, 1062449 FY2017,
  1016169 FY2022 — its FY2021 pair
  landed and held under its own year).
  Landings: store/captures/gapkeys1..5/.
  1121716 accession closed from the
  record: manifest names
  0000947986-07-000070, decided under
  (1121716, 2006); no cure owed.
- Batch 2 stall DIAGNOSED (owner's
  settling read, 2026-12-01): the stall
  unit is the driver's 250-span chunk —
  score() writes nothing until a whole
  chunk returns and the watchdog sees
  only chunk completions. Slices 0/1 are
  wedged on single-filing chunks whose
  calls run ~68-130 s against a 0.9 s
  norm: slice 0 head filing 1511735
  FY2017 (acc 0001213900-17-007971;
  286,499 text bytes, 158 spans),
  slice 1 head filing 1610092 FY2014
  (acc 0001047469-15-001589; 379,652
  bytes, 220 spans). Excerpts ordinary
  (2.4-4.7 KB; decided population
  median 2,514, p95 3,965 chars) — the
  large-filing hypothesis is discharged
  in full. Class cure: bank completions
  as they land (driver change, driver
  owner's); head-skip forfeits ~250
  decidable spans per slice and recurs.
  Slice 2 TERMINAL (55,964 decided
  lines, $2.6287) — collect requested
  for lane 13's merge. Slice-0/1
  re-fires held pending the cure.
- Pending, uncommissioned: nu11t5 hits
  re-drive; t08 remainder re-drive —
  priced when lane 13's coverage read
  calls.

## Checkpoint 30 — 2026-12-01 ~21:00 EST

- Draws 5/6 capture programmes complete
  (464/700, 385/700) with cures closed;
  gap-key cure 20 issued, 3 proven gaps.
- Stale census: tranche 1 closed (10
  landed 46155d6e, issued; 3 proven
  gaps), tranche 2 closed (11 landed
  de7b98db; 1470795 proven gap),
  1533526 landed 599cbecf, 1025536_2014
  proven gap (widened window holds
  FY2012 + FY2013 only), 29302_1996
  original resolved under a foreign
  prefix (0000950129-97-001186, 10-K405,
  report 1996-12-31), capture in flight.
- Batch 2: slice 0 terminal (57,975
  lines, $2.7234 cumulative), slice 2
  delivered; the union waits on slice 1.
- Liquid direct route adopted (SPEC s.5
  as amended): driver variant staged
  fresh from the cured form, sha256
  7d8d2c20, route=liquid-direct on every
  record, exit 5 unplanted. Plant landed
  on azure (/content/liquid.env,
  hash-verified at the coordinator seat,
  instance-scoped). First direct-route
  batch = 5K expansion + zero-hit
  controls on azure (placement ruling);
  slice 1 fires separately in the same
  form, sequenced at lane 13.
- Zero-hit control stratum: derivation
  authored in the s.0 accession-join
  form (scratch/stream/zerohit/), draw
  excludes register keys (the stage's
  buffer skips them). Blocked: extracts
  catalog snapshot 4fb77297c5ead34b is
  absent VM-wide (search to depth 8
  negative; the edgar-sec checkout no
  longer stands at its documented path).
  stop: zero-hit derivation waits on the
  catalog snapshot's location or its
  republication from the edgar seat.
- Falsifier replay: checks 1/3/4
  verdicted, landed 6b140281; check 2
  waits on the OpenRouter plant plus
  spanmaps as a packaged upload.
- 815097_2016 EX-13 captured venue-side
  (2,344,814 B, sha df1b11ef); its
  doc-1.bin missed the collect — the
  hash-verified pull stands with the
  runner seat.
- Vocabulary-intake counts: the
  incumbent fire's record stands
  (20261130T080534Z, leaf set identical
  to d285131's 97) but its outputs stand
  nowhere consumable; re-fired on azure
  (derivative-efts-counts-intake
  T015036Z), counts land to the store on
  completion. Anchored-twin sweeps
  (SL-29–SL-38) wait on lane 14's anchor
  enumerations + k sweep set.
- EFTS re-drives (nu11t5 hits, t08
  remainder) queued behind the cure
  queue; resume bases in hand.

## Checkpoint 31 — 2026-12-01 ~22:40 EST
- Landings: 815097ex13 (f123b74d, closed at lane 13 catch-up 393); 29302full (8ade3724, cover-verified; the runner's log-face failure verdict corrected on the landed sha 7707de3a); 764402ex13 (3b9ccc6c); vocabulary-intake counts, 97 leaves counts_complete (9fa3cec0, store/efts/derivative-efts-counts-intake-20261202T015036Z/).
- Slice 1 (batch-2 carrier): first fire died at wrap startup (HERE=cwd defect, mine; driver never started, spend 0). Cured wrap re-fire T031422Z ALSO reaped wedged (cpu_s 134, different signature, past the startup fix) — driver-log pull owed by the runner; the stall's naming is the critical path to the batch-2 union.
- Zero-hit stratum: counts + pool (207,401) delivered; round 1 resolved fas133 1 / offsetting 6 / asu 2; round 2 (pool-order draw — low-CIK bias found and named) resolved pre2001 139 (era complete); round 3 seeded-random (20261137) fired for fas133/fas161/offsetting/asu. Pending-vs-phantom distinction cured in the accounting. Pulls owed: fas161 + pre2001 round-1 candidates, fas133 round-2 candidates. s.0 join derivation staged — the edgar seat republishes the catalog snapshot (checkout deleted 2026-11-30; .artifacts gitignored). Span-form settled by lane 13: spanmap hits are in-text-derived; controls stage ordinary-form, no waiver.
- Source (d): stored leg metadata-only (unanimous); delivery form locked with lane 14 ({snippet, leaf, adsh} jsonl under scratch/efts-hits/). Probe: fires 1–2 died on launch addressing (mine, cured); fire 3 ran-red, its probe-log pull owed — the EFTS return-shape question is still open behind it.
- Anchored twins: lane 14's inputs delivered (k {8,15,20,30}, anchor enumerations, CR cautions). Sole gap: the enumerated 47 bare leaves stand only in lane 14's production register — named there exactly; fire follows same-pass.
- Queue: 758540 original resolved (0000912057-00-036189), capture fired; (1479247, 2020) pair capture fired (original 0001104659-21-029196 + /A -033137); 356130ex13 complete, collect owed; scans 46129 + round-3 set in flight. OpenRouter plant ruled an owner item at the coordinator (falsifier check 2 waits on it; Jev spans bank undecided losslessly).

## Checkpoint 32 — 2026-12-01 ~23:25 EST
- Slice 1 NAMED + cure fired: fire 2 (T031422Z) was born over cap (driver cap accounting is cumulative; my SHARD_SPEND_CAP=1.99 against the seed's banked $2.5630 — zero calls, zero Liquid spend), then its rollup crashed on ModuleNotFoundError packet_guard (my tree build omitted scratch/stream/stage-store/). The reap's "wedged" read a run that had self-reported failed in 4.1 s — outputs-home mismatch, third presentation. Cure fired as run T041059Z: cumulative cap 4.5530, tree rebuilt with stage-store (packet_guard import verified from the tree; tree sha 1c9fd3bb). Batch-2 union still waits on this slice alone.
- OpenRouter plant LANDED (runner-verified: ~/.openrouter-key on azure, owner's $5 Colab key, auth 200 / limit 5 / usage 0; decision replay matched the banked verdict at the banked cost). Falsifier check 2 completion fire launched in the cured form (derivative-falsifier-replay2 T041803Z: packaged inputs, no on-session clone; frag routes to lane 13 for the merge into the replay-results file).
- Zero-hit stratum: pre2001 COMPLETE (158 resolved), fas133 COMPLETE (39). fas161 2 / offsetting 7 / asu 3 stand on round-3 (fas161 + offsetting complete, candidates pulls owed; asu's pull owed; fas133 round-3 landed, era already closed). fas133 round-2 pull consumed. 46129 resolved from its pulled candidates (original 0000912057-00-042108) — capture fired T042023Z.
- FY2020 gap trio: 1479247 pair LANDED (b6bed0d6; orig 0001104659-21-029196 + amd -033137, covers verified). 1077771 resolved (0001077771-21-000011), capture fired T040531Z. 1518587: fy+-1 holds only its FY2019 report — widening scan fired T040735Z, no gap verdict before the widened window reads.
- Source (d) probe VERDICT IN: EFTS search-index returns carry no text (metadata-only _source; probe-out.json read first-hand). Fork with lane 14 + coordinator: (a) snippets cut from hit documents via the Archives machinery (recommended here), or (b) source D stands empty as a measured negative. Harvest authors on the word.
- Anchored twins FIRED: the coordinator supplied the enumerated 47 from its delta-5 register extraction (file delta5-bare-leaves-47.json at its seat). Build = 359 leaves (47 bare + 188 twins at k {8,15,20,30} + 124 CR twins of the shared leaves under lane 14's verbatim CR anchors); counts run derivative-efts-counts-twins T040021Z in flight; per-era account on completion.
- EFTS-Campbell comparison commissioned (owner via lane 13): slice plan delivered (pre-2001 no-fire coverage slice; slice 1 = fas133 FY2001–2003, scan-resolution vs catalog join; anchored-leaf verdicts; agreement sample 50/slice seeded 20261137). FY2001 scan legs author on lane 13's sizing go.
- Queue: fullpair22 (899045_2022 + 906465_2022 complete submissions) COMPLETE, collect owed; 356130ex13 pulled 3 of 4 manifest docs — doc-4.bin (exh13a.txt) pull owed, set lands when it arrives; 886046 scan + 863436ex13 fired; residue.jsonl from slice-1 fire 2 still owed. Remaining authored: scans (858877, 948846, 1016546amd, 704561), exhibits (356130ex13-2001, 18230ex13), fulltrio (8), stale t3–t7.

## Checkpoint 33 — 2026-12-02 ~01:58 EST
- BATCH 2 CLOSED: all three slices collected + verified at this seat (0: 57,966/$2.7234 sha 45e1f2d3…; 1: 58,774/$2.7598 sha 13b4b5e8…, Liquid fire 3 terminal "scoring done", cap_stopped=False; 2: 55,953/$2.6287 sha 89d48489…). Union merged at lane 13 (13ae9131): 76,023 unique spans of 76,025, zero conflicting duplicates; slice paths named to lane 13 by sha sweep.
- ZERO-HIT STRATUM COMPLETE: five eras resolved (pre2001 158, fas133 39, fas161 34, offsetting 51, asu 64); 150 named (30/era, accession-exact; fas161/offsetting/asu all seed-random); ALL 150 primary captures landed (controls-* sets; fas161 resumed after a launch wedge, 901c8a14).
- COMPLETION SETS LANDED: fullstock5 five (634d4688, header-verified; 1029199 period 2009-12-31 and 1063197 period 2008-12-31 stated on their faces), fulltrio seven new (9a866a8b; 1168325 byte-identical duplicate), 886046 FY2000 (634d4688, cover Aug 31 2000 verified). fullsub 'form' KeyError CURED at the source (form parsed from the submission header; all three job forms patched) — the face was post-fetch bookkeeping; documents crossed entire in every instance.
- BATCH 3 OPEN: draw 700 keys (batch3-draw.json, seed 20261134); resolution 367 + 36 = 403 of 420 (17 still missed after two scans, named in lane02-scratch/b3-still-missed.json); targets list 683 at lane02-scratch/b3-capture-targets.json (path named to lane 13). Tranches landed: t01 (f2ac78a7), t02 (2ed0d079), t03 (c8c06aeb), t04 (d7ada5c5; 60 captures/59 dirs — 1353283 two keys one accession); t05 fired T065631Z. Lane 13 issuance: tranches 1–2 = 118 packets (a856d516; skips 890547_2022, 900349_2009 on the accession assertion).
- SOURCE (D): fires 1–2 reaped by the runner's wedged verdict (its parity defect — verdict must stat declared outputs; fire 4's progress flushed 10 s before its kill, 97 marks, harvest exonerated entire); fire 3 died on MY defect (mark() closure self-recursion from a blanket replace — cured, smoke-tested, verified in the shipped artifact); fire 5 (T064049Z) in flight seeded 74 (leaf, adsh) pairs; merge base 8 records (fire 1: 6, fire 4: 2).
- REPLAY2: check 2 delivered UNRESOLVED (resumed run's span set empty — an absence, not a measurement); fresh fire T061312Z complete exit 0, frag pull owed (collect gap). Checks 1/3 SURVIVE, 4 FAILS stand.
- IN FLIGHT: twins counts (T040021Z, ~2 h, checkpoint files standing), cmp FY2001 scans 00–05 (05 re-fired), source-d fire 5, b3-t05, 110621ex13 (T064420Z, lane 13 catch-up 450), replay2 frag pull. QUEUE: cmp01 batches 06–24, b3 tranches t06–t12, scans (858877, 948846, 1016546amd), 18230ex13, stale t3–t7, EFTS re-drives (nu11t5, t08).

## Checkpoint 34 — 2026-12-02 ~12:13 EST
- LAUNCH STALL CURED (runner main d7ae19af: wall budgets, upload_progress stamps, health-journal consult, stale-starting settle, bounded launch-exec loop). The serial drain crossed the ENTIRE wedge queue on azure-oasis-52 (instance r1796210120, recycled 11:15Z; the seven 11:03–11:10Z fires died with the old instance): launches verified one at a time — nearprobe (verdict delivered), genpanel (complete, NULL on dead plants), gendraw1–3, b3-t09–t12, 891456, 911148w, 28917ex13, 319655ex13, 912603full, fy2000pair6, scans 727510/fy2015pair/832488/pair555/946644/1010470/948846, fresh fires fy2020trio/1009672/fy2017quad/fy2021pair/766421/fy2022pair/fy2024trio/887396, cmp01-06..11, stale-t3..t7, all ten source-D r2 leaves re-fired fresh (old records settled failed), 858877 re-fire, 1016546amd.
- LANDINGS since Checkpoint 33: b3-t05 (8b36a56a), t06 (5271115e), t07 split (4a56109d + fullsub 36/36 in d74e5ea7), t08 split (97a6e15e + fullsub 43/43 in d74e5ea7), annualbatch2+3 (6df903cc), wrongyear4 + annualbatch4+5 (2b8620a5), fy2000batch + fy2000pair2 (32619317), 1487623full + 21076full (d74e5ea7), 1393359ex13 (4a941c2e), twins counts (c1be86ff), b3-t10 partial 23/60 + gendraw1 59/60 (817a251b), gendraw1 key list (e40dc6d4), EX-13 sets 315293 (717321ce), 20286 (477a9374), 1062231 + 1046568 cure (0e051577), 831641 (cf04dd43) — tranche-1 EX-13 completion sets all five landed; gendraw tranche 1 stands 60/60.
- TWINS SETTLED BY NEARPROBE: NEAR(n) answers at the counts endpoint (UI form "notional" NEAR(8) "derivative" = 45,196); the 302 twin zeros are a construction defect (NEAR over a parenthesized disjunction group returns zero). Corrected re-fire queued: 3-leaf distributed-form confirmation probe, then the full distributed set with the checklist-v2 currency-swap correction.
- T10 CURE CHAIN: cure re-fire fetched all 37 but the v4 parser returned docs: [] on every one (required_missing) — cure re-formed as derivative-capture-b3-t10full (37 complete submissions); its first fire died on my specimens.csv 'cell' defect (the script reads row["cell"]; gendraw1full's first two fires died on the same family — 'fy' header, then 'cell'); both CSVs cured, both re-fired (t10full T164046Z, gendraw1full T163829Z — the latter captured 1046568, landed).
- SEAL ENFORCEMENT LIVE (runner f402cfd3): untracked plaintext job scripts refuse at load; remedy applied across all my job dirs (chmod a-r). Stale-t3's first resume refused on it; the block relaunched after the cure.
- GENPANEL: re-fire waits on the runner's Liquid re-plant verification (OpenRouter re-plant verified on r1796210120; Liquid routed at the coordinator's call, sha prefix 1542e3736d14). Both-or-none stands.
- IN FLIGHT (polling fleet): gendraw2/3, b3-t09/t11/t12, t10full, the scan fleet (designations follow their candidates), source-D r2 ten leaves, cmp01-06..11. Collections land as terminals arrive.
- CHECKPOINT 35 (2026-12-02 ~15:22 EST): stale-t5x run derivative-capture-stale-t5x-20261202T192829Z died at state "starting" in the restart window — the launcher died mid-launch, no session footprint, its record never advances. SUPERSEDED by derivative-capture-stale-t45x-20261202T200952Z (the t4x and t5x tranches folded, 20 targets), which stands polling as the live replacement for the same captures. The t5x record stands as the dead launch's corpse; no further act on it.
- CHECKPOINT 36 (2026-12-02 ~16:12 EST): terminal-collection census — Dec-2 terminal runs under this caller with no results dir: 32. Of those, 3 are collectable now and their pulls are called at the runner (cu614 capture T202235Z, twinsprobe2 T203039Z, t09ann scan T203702Z — all complete exit 0); 6 stand called from the earlier batch (jevprobe, fleet1b, fleet1c, fleet2a, b3-t12one, cu598); the remaining 23 are dispositioned corpses — the 143-recycle cohort superseded by collected re-fires (b3-t09/t10/t11/t12 originals, gendraw1 original, 891456, scans 858877/911148w/cmp01-05), the first-claim source-D r2 leaves superseded by the banked re-fire claims, replay2's two never-launched superseded by T095521Z, twinsprobe's pin-refused first claim, batch2-slice1-liquid T023040Z superseded by T041059Z, 1393359ex13's first fire superseded by its landed re-fire, fy2017quad consumed via the runner's scan batch, fy2014quad awaiting its named resume.
- CHECKPOINT 37 (2026-12-02 ~16:30 EST): source-D r2 walks stand terminal-failed (wedge verdicts) with outputs banked for 9 of 10 leaves — near contracts/forwards/futures/options/swaps and phrase contracts/futures/options/swaps carry progress.json + hit-returns in their re-fire results dirs (1,367+ records banked at the round-1 merge base's count, plus phrase_futures r2's 107); phrase_commodity_forwards-r2 T162705Z is the one unbanked leaf and its pull is called at the runner. phrase_futures-r3 walks live (seed 844). Round 3 folds from the banked progress per leaf on the forwards pull. Corpse closures (23 records: ten first-claim r2, nine 143-cohort originals, replay2 pair, twinsprobe first claim, batch2-slice1 T023040Z, 1393359ex13 first fire, efts-probe-hl, fy2017quad) are requested at the runner in its own closure form, each named with its superseding collected run (message 868d9662).
- CHECKPOINT 38 (2026-12-02 ~16:58 EST): landed at b6ac2a0 — t09ann 37/37 annuals, cu598 9/9 (incl. KBR 1357615_2023), 230498_1999 complete submission (Rock-Tenn FY1999 10-K verified on its header). Restart orphans (boot 5e9e534e) dispositioned: defprice COLLECT (counts snapshot banked, walk live), twinsprobe3 COLLECT (counts banked — OR×NEAR refuted; the defect is the 8-disjunct leaf; twinsprobe4 ladder fired), genpanel3 COLLECT (complete in fact; account delivered — riding stands both instruments), near_forwards-r2 IN FLIGHT then terminal-failed 21:44Z with outputs banked (its r3 supersedes), phrase_futures-r3 IN FLIGHT. Collected_at stamping for banked-and-landed terminal records requested at the runner in batch form (the overview counts unstamped banked records; 26 corpse closures already stamped).
- CHECKPOINT 39 (2026-12-02 ~17:38 EST): restart orphans (boot 947b8199) all dispositioned IN FLIGHT on fresh evidence — defprice (counts growing), near forwards/futures r3, phrase_futures r3, near_options r3 (footprint banked by the runner, progress growing inside the pull window). All ten source-D round-3 leaves stand fired. Stamping closed: 502 banked + 28 supersession closures carry collected_at. Supply scans authored: round2unseen (313), exiteddraw (244), 1074902w (the EX-21 designation defect's cure).
- CHECKPOINT 40 (2026-12-02 ~17:59 EST): the sweep's six terminal records collected and consumed — cu628 scan designated (1029199_2010, 1063197_2009, 1385508_2015 at period 2015-07-31), 850429 scan designated (true FY2020 annual 0000850429-21-000020), 1383084 scan designated (true FY2014 annual 0001193125-15-081304), 811596 scan confirming the fleet2a accession; the five annuals' capture authored as derivative-capture-cu628. twinsprobe4 consumed: the OR-disjunct cap is TWO (k=2 counts, k>=3 zero) — corrected twins rebuild as pair-chunks. genretro consumed: 34/36 bodies landed at f74f6c7, 2 unaddressable cured by derivative-capture-genretrofull (authored).
- CHECKPOINT 41 (2026-12-02 ~18:24 EST): the two stale-evidence r3 leaves dispositioned — phrase_commodity_contracts-r3 T222305Z and phrase_commodity_options-r3 T223101Z both verified footprint-empty at the runner (the contracts launch never bound a session; the options payload crossed but never wrote) and RE-DRIVEN from their folded seeds: contracts re-claimed T231250Z polling with fresh evidence, options re-claimed T232236Z starting. The frozen originals stand as dead launches, superseded by the re-drives.
- CHECKPOINT 42 (2026-12-02 ~18:37 EST): azure instance r1796210120 LOST (recycled); lease stands on r1796253460, which failed its bind probe — new fires refuse pin-unavailable until the runner restores pin health, and both key plants died with the old instance (re-plant stands at the runner). Instance-lost at this seat: phrase_futures-r3 reaped 143 (banked: 14 records + progress snapshot; re-drive folds its marks), round2unseen + exiteddraw originals reaped 143 (no outputs; scans re-drive entire), and 15 face-polling runs born on the dead instance (cu628 capture, stale-t6x, stale-t7x, defprice with counts banked to 151,515 B, nine r3 walk claims, 1074902w re-fire) — all re-drive on the new instance once the pin verifies, walks from their folded seeds plus banked snapshots. No fire is attempted into the unhealthy pin.
- CHECKPOINT 43 (2026-12-02 ~18:52 EST): the azure pin's blocker is diagnosed to ground at the runner — instance r1796253460 is ALIVE on a NEW tunnel host (8080-m-hm-ase1a0-902jjt5u07r-a.asia-east1.prod.r.colab.dev) whose route awaits the OWNER's network approval (approval-needed event stands in the reaper-events spool, origin renewal, caller panel); bind probes fail ConnectionResetError(104) under the gate, read as pin-lineage-unhealthy. Key re-plants ride the same gate and stand ready in verified source form at the runner. This is a genuine owner-alone item: the whole re-drive queue (checkpoint 42 + the 17-run reconciliation) is correctly held at the pin until the host is approved; the next claim's probe binds the moment it is.
- CHECKPOINT 44 (2026-12-02 ~19:00 EST): healthy route NAMED and in use — local-main (MSI, shape "local", runner-verified healthy; azure's successor stays approval-gated at its new host, an owner-alone item at checkpoint 43). Local twins of the three supply scans authored and sealed (derivative-scan-{1074902w,round2unseen,exiteddraw}-local); 1074902w-local verified RUNNING on local-main, the two big scans fired behind it. Per the owner's word the azure re-drive queue also fires on r1796253460 in parallel (defprice resume first); its failures name as runner defects, not venue-down.
- CHECKPOINT 45 (2026-12-02 ~19:15 EST): the three local scans COMPLETED (00:02:44-51Z) and are consumed: round2unseen 287 keys returned / 261 designated (26 NO PICK, 26 zero-candidate); exiteddraw 117 returned / 108 designated (9 NO PICK, 127 zero-candidate); 1074902w names the FY2000 annual 0001012364-01-500013 whose scan-face primary is exhibit21.txt — the catch-up 646 trap on its face, so its cure fires as a complete-submission capture, not the pin. Seven local capture tranches for the 369 designated annuals authored in the var/-targets sealed form and firing (unseen t01-t05, exited t01-t02). Dispositions for the sweep's stale set: scan-1074902w azure original SUPERSEDED by its completed local twin; near_commodity_forwards-r3 and phrase_commodity_contracts-r3 originals stand under their checkpoint 41/42 re-drive dispositions (forwards resumed on azure; contracts' re-drive T231250Z stranded instance-lost, resume owed in the azure queue). stale-t6x's azure re-drive terminal-orphaned 23:53Z — its outputs collect at the runner; stale-t7x re-drive still owed in the queue.
- NOTE (2026-12-02 ~19:27 EST): tuning step 0 fired twice in different re-expression forms — my head-token form (derivative-efts-counts-step0-local: "callable" NEAR(k) anchor AND "swap") and lane 14's register form (derivative-efts-counts-step0reg-local, from pricing/tuning-step0-nd-flat.json: full phrase as AND leg, NEAR over the phrase's last token × the anchor's last token). The register form is the step 0 of record; the head-token run stands as a named variant whose counts return beside it. Families 1-5 authored as local twins from lane 14's registers (cpmatrix 210, cpmulti 45, fxcurr 9, eqnear 35, gensig 40, cranch 60) and fire in queue order; family 6's amended registers (crgen1 62, desig14 42) fire whole when their turn comes.
- CHECKPOINT 46 (2026-12-02 ~19:50 EST): stale-evidence dispositions, in form — (1) derivative-scan-1074902w-20261202T232708Z: SUPERSEDED by derivative-scan-1074902w-local-20261202T235740Z (completed 00:02:44Z); the Colab original never bound a session and is not re-fired. (2) derivative-efts-source-d-near_commodity_options-r3-20261202T222023Z: SUPERSEDED by its azure resume fired today. (3) derivative-efts-source-d-near_commodity_swaps-r3-20261202T222135Z: SUPERSEDED by its azure resume fired today. (4) derivative-efts-source-d-phrase_commodity_contracts-r3-20261202T222305Z: SUPERSEDED by derivative-efts-source-d-phrase_commodity_contracts-r3-20261203T001250Z (fresh evidence 00:39:06Z). Supersession stamps + the collected_at pass over the 21 remaining terminal-unconsumed records stand requested at the runner in its own stamping form.
- CHECKPOINT 47 (2026-12-02 ~20:03 EST): the whole queue stands fired across both venues. Azure: defprice + all ten source-D r3 resumes, cu628, stale-t6x, stale-t7x, genretrofull, controls-pre2001full, 1016546amd4. Local-main: the three supply scans (consumed, checkpoint 45), Round-2 capture tranches (unseen t01 re-fired cured / t02 / t03 in flight; t04, t05, exited t02 queued), 1074902full, and the full tuning + menu counts set (step0 both forms, step0reg, cpmatrix, cpmulti, fxcurr, eqnear, gensig, cranch, menu 112, menuext 87). Seal form of record (runner): --seal is whole-entry replacement — restore ALL of a job's scripts to plaintext before re-sealing any one of them; a partial seal silently amputates the entry. Draw reconciliation: 367 designated keys, 0 accession diffs against lane 13's draw; pulls 1066026_2007 + 202584_1999 dropped from their tranches; 15 FY2001/2002 NO PICKs stand as named gaps.
- CHECKPOINT 48 (2026-12-02 ~20:29 EST) — correction to checkpoint 46: the near_commodity_options-r3 and near_commodity_swaps-r3 records were NOT superseded; their resumes continued the same records, which stand RUNNING / POLLING live on r1796253460 (options' snapshot banked; swaps evidence 00:42:40Z). The forwards-r3 record is the same form. Their dispositions are resumed-in-place; the collected_at pass stamps each at its terminal in the ordinary form. Stamps that did land: scan-1074902w superseded by its local twin; phrase_commodity_contracts-r3 T222305Z superseded by T001250Z (in-flight supersession); 11 further terminal records collected_at-stamped. Landings at 12e04a0: round2-unseen-t01 59/59, cu628 five annuals, f1074902 (1074902_2000 cured — the submission carries the full FY2000 10-K body; t09ann closes 37/37 by cure).
- CHECKPOINT 49 (2026-12-02 ~20:38 EST) — A4 dispositions for the ten stale-evidence flags (overview as_of 00:47:35Z): (1) derivative-capture-cu628-20261203T000323Z — COLLECTED + LANDED at 12e04a0 (store/captures/cu628/); collected_at stamp requested at the runner. (2) derivative-capture-exited-local-t01-20261203T001643Z — FAILED exit 1 on the pre-cure run.sh; SUPERSEDED by derivative-capture-exited-local2-t01 (cured form; its first fire died on a transport banner-exchange timeout, re-fired and in flight); supersession stamp requested. (3) derivative-efts-counts-defprice-20261202T211706Z — IN FLIGHT: the resume re-bound on r1796253460 with fresh evidence; counts snapshots banked at the runner. (4-9) The six source-D r3 originals (near contracts T220433Z, near futures T221354Z, near options T222023Z, phrase contracts T222305Z, phrase forwards T222447Z, phrase swaps T223522Z) — resumed IN PLACE per the runner's record census (each job carries one record, advanced to the successor instance; options' snapshot banked; swaps evidence 00:42:40Z; forwards evidence 00:47:23Z); phrase contracts T222305Z is the exception — superseded-stamped to T001250Z. Their evidence-age flags are the collector's vantage; ground truth is the session-side footprint. (10) derivative-scan-1074902w-20261202T232708Z — supersession-stamped to its completed local twin; terminalization out of 'starting' is the runner's collector-sweep per its closure note.
- CHECKPOINT 50 (2026-12-02 ~20:52 EST) — A2 dispositions: capture-stale-t7x T002842Z stands 'starting' since 00:28Z with no results — dead launch form; its set is small (11 targets) and re-drives behind the live queue. defprice T211706Z — IN FLIGHT (resume polling on r1796253460, snapshots banked). near contracts-r3 T220433Z and phrase swaps-r3 T223522Z — resumed in place per the runner's record census (one record per job, advanced to the successor instance; session-side footprints are ground truth). phrase contracts-r3 T001250Z — the live successor record of the stamped T222305Z. scan-1074902w T232708Z — supersession-stamped; terminalization is the collector-sweep's. COLLECTED + LANDED this pass: round2-unseen t02-t05 (60/60/60/21) at 366973c — the Round-2 unseen set stands complete at 260 captures; stale-t6x 8/8 in the same commit; exited2-t02 36/47 landed with its 11 docs-empty failures curing in derivative-capture-exitedt02full-local (fired); fxcurr counts complete 9/9 (exit-1 was post-count; counts land as the family set on the tuning collection pass). Re-fires crossed: menuc1 (kex-reset launch failure), 1016546amd4 (azure upload channel stall).
- CHECKPOINT 51 (2026-12-02 ~21:12 EST) — reconciliation of ping 25e166cfed9f (boot 947b8199), read from the run records directly: the keeper's "none re-driven" read does not survive the records' current faces — four of the five resumes continued their ORIGINAL records onto r1796253460 (no new run ids exist because the resume binds the same record; the instance field and evidence are the join): (1) counts-defprice T211706Z — polling on r1796253460, evidence 00:08:21Z, counts snapshot banked (151,515 B, sha256 584bbe88…); IN FLIGHT. (2) near forwards-r3 T221221Z — polling on r1796253460, evidence 01:52:48Z; IN FLIGHT. (3) near futures-r3 T221354Z — polling on r1796253460, evidence 01:53:24Z; IN FLIGHT. (4) phrase futures-r3 T191112Z — polling on r1796253460, evidence 02:07:11Z; IN FLIGHT. (5) near options-r3 T222023Z — the exception: FAILED exit 143, evidence stuck 23:02:47Z, its resume's walk reaped; RE-DRIVEN this pass with --resume derivative-efts-source-d-near_commodity_options-r3-20261202T222023Z on azure. The exit-143 fields on the four live records are their birth-instance reap history, carried on records that have since advanced — state + instance + evidence govern, per the runner's record census.
- CHECKPOINT 52 (2026-12-02 ~21:24 EST) — restart-reconcile for boot f93a58c7 (ping 8171e41b43d6), 28 records dispositioned: IN FLIGHT (13) — controls-pre2001full T010210Z polling; exited-local2-t01 T013550Z running (its v1 namesake now supersession-stamped to this run, verified at the runner); genretrofull T005152Z polling; menuext T010244Z, step0 T002214Z, step0reg T002613Z running on local-main (the boot was this VM, not the venue); twins2a T011703Z, twins2b T012251Z, twins2c T011928Z polling; defprice T211706Z polling (resumed record, cp51); near contracts T220433Z, near forwards T221221Z, near futures T221354Z, near swaps T222135Z, phrase forwards T222447Z, phrase futures T191112Z — the resumed-in-place r3 records, evidence fresh to 02:13Z. RE-DRIVEN (10) — the six local counts jobs killed exit 143 at the boot window (cpmatrix, cpmulti, cranch, eqnear, gensig, menu: fresh fires crossed); defprice-form2 T011022Z (starting-face since 01:10Z, re-fired); phrase contracts-r3 (fresh fire; the T001250Z record never advanced past starting); phrase swaps-r3 (--resume of T223522Z); twins2d (launch client died at the boot; re-fired). WRITTEN OFF (2) — stale-t7x T002842Z (dead launch; superseded by the T020231Z re-drive); scan-1074902w T232708Z (supersession-stamped to its completed local twin; terminalization is the collector-sweep's). Count note: the items file carries 28 records against the ping's 27 — all 28 dispositioned above.
- CHECKPOINT 53 (2026-12-02 ~21:34 EST) — A2 dispositions for the nine stale-evidence flags (overview as_of 01:47:36Z): controls-pre2001full T010210Z — IN FLIGHT (polling on azure; 30-specimen complete-submission set; session-side verdict requested at the runner this pass). genretrofull T005152Z — IN FLIGHT (polling; 2 specimens; verdict requested with controls). stale-t7x T002842Z — WRITTEN OFF, superseded by the T020231Z re-drive (supersession stamp requested in the bulk disposition at the runner). defprice-form2 T011022Z — RE-DRIVEN at the boot reconciliation (fresh fire crossed; the T011022Z record never advanced past starting). defprice T211706Z — IN FLIGHT (resumed record, cp51). near contracts-r3 T220433Z — IN FLIGHT (resumed in place; evidence 02:06:48Z on direct read — the overview's age is vantage lag). phrase contracts-r3 T001250Z — RE-DRIVEN at the boot reconciliation (fresh fire crossed). phrase swaps-r3 T223522Z — RE-DRIVEN by --resume at the boot reconciliation. scan-1074902w T232708Z — supersession-stamped to its completed local twin; terminalization is the collector-sweep's. Terminal-unconsumed 26: the bulk disposition for the recent 39 stands at the runner (7 collected, 8 banked partials, supersession chain) for stamping.
- CHECKPOINT 54 (2026-12-02 ~21:37 EST) — ping 206c2bff105e closed by the keeper's collection; two accounting corrections on its evidence: (1) defprice T211706Z's banked counts.json is a 52-of-160-leaf PARTIAL, not the complete set — the resumed run in flight carries the remaining 108 leaves and the lane-03 table delivers on its terminal, not from the partial. (2) phrase_commodity_futures-r3 T191112Z's walk COMPLETED before the boot (progress done 1327 = hits_seen; 14 records banked) — it joins the source-D merge base as a completed leaf; its polling face is stale. The other three (twinsprobe3 complete, forwards-r2 complete at 984, genpanel3 complete) stand as collected.
- CHECKPOINT 55 (2026-12-02 ~21:47 EST) — STANDING MECHANISM FACT (coordinator's probe, owner's direct order, EFTS API route, 10-K 2020-2024): a quoted phrase as an operand inside NEAR silently zeroes the query — "interest rate swaps" alone 8,091 hits; flat control swaps NEAR(5) notional 2,507; notional NEAR(5) "interest rate swaps" = 0, phrase-first = 0, NEAR(20) = 0 (raw bodies verified, no error). The FAQ's Example 2 documents UI behavior the API route does not honor. Rule for every register: no quoted operand inside NEAR, ever — quoted phrases stand alone or as AND legs only. The nd-pair zeros were mechanism, not rare phrases; the tuning pass's flat re-expression basis is CONFIRMED. This seat's corroborating probe (derivative-efts-counts-nearphrase-local, fired before the closure arrived) completes as a second witness.
- CHECKPOINT 56 (2026-12-02 ~21:51 EST) — A2 dispositions for the 21 stale-evidence flags (overview as_of 02:02:44Z). COUNTS FAMILY FIRST: eqnear T005948Z, gensig T010049Z, menu T010208Z — exit 143 at the boot window, partial counts BANKED in their results dirs, whole recounts RE-FIRED (fresh runs crossed at the boot reconciliation); supersession/collected stamps for the originals stand requested at the runner in the bulk disposition. menuext T010244Z, step0 T002214Z, step0reg T002613Z — RUNNING on local-main (the boot was this VM, not the venue; their evidence ages are the overview's vantage). twins2a T011703Z, twins2b T012251Z, twins2c T011928Z — polling on azure; twins2d T012432Z — RE-FIRED at the boot reconciliation (its launch client died at the boot). near swaps-r3 T222135Z, phrase forwards-r3 T222447Z — resumed in place, IN FLIGHT (direct-read evidence 01:23Z/01:24Z and advancing on the runner's census). PRIOR SET: controls-pre2001full T010210Z + genretrofull T005152Z — IN FLIGHT, session-side verdicts requested at the runner. stale-t7x T002842Z — superseded by T020231Z (stamp requested). defprice-form2 T011022Z — re-fired at the boot reconciliation. defprice T211706Z — IN FLIGHT (resumed; 52/160 partial banked, cp54). near contracts-r3 T220433Z — IN FLIGHT (direct-read evidence 02:06:48Z). phrase contracts-r3 T001250Z + phrase swaps-r3 T223522Z — re-fired / --resume re-driven at the boot reconciliation. scan-1074902w T232708Z — supersession-stamped; terminalization is the collector-sweep's. The flags' persistence is a stamp-application lag at the runner on dispositions already delivered, not un-dispositioned records.
- CHECKPOINT 57 (2026-12-02 ~22:13 EST) — collection state against the sweep's 34/21: the recent-window terminal census at this seat reads 8, of which 5 are now COLLECTED + LANDED (controls-pre2001full, genretrofull, exitedt02full at 9e2b395; their stale flags clear on the collection stamps requested), exited-local2-t01 T013550Z is COLLECTED (49/60 extracted; lands with its 11-cure set, cure in flight), nearphrase T013936Z is WRITTEN OFF (probe closed by the coordinator's verdict; its partial counts banked as second witness), phrase forwards-r3 T222447Z COMPLETE with its pull requested at the runner, and options-r3 T223101Z/T232236Z stand PENDING STAMP at the runner with successor T023035Z named. The balance of the overview's 34 is the historical unstamped mass outside the recent window — dispositions for it ride the runner's standing collected_at pass, as the 38-record bulk stamp proved the form. stale-t7x T020231Z (the re-drive) is IN FLIGHT; T002842Z's supersession stamp stands requested in the bulk disposition.
- CHECKPOINT 58 (2026-12-02 ~22:15 EST) — A2 stale dispositions, newest first: the four newly flagged counts runs (cpmatrix-local T021411Z, cpmulti-local T021506Z, cranch-local T021708Z, eqnear-local T021555Z) are the boot-reconciliation RE-FIRES themselves — still-live whole recounts whose progress files advance on leaf boundaries (last progress 02:14-02:17Z, inside the overview's own window); they are not stalls. The persisting 19 stand dispositioned in checkpoints 56-57 (banked partials with recounts in flight; resumed-in-place r3 records; stamped supersessions; landed collections) — their flags persist on stamp-application lag at the runner, with the 38-record bulk stamp as the proven form. Terminal-unconsumed stands at 5 per the overview (34→5, MET): the five are exited-local2-t01 T013550Z, nearphrase T013936Z, phrase forwards-r3 T222447Z, and options-r3 T223101Z + T232236Z — every one carries a stamp or pull request at the runner with its successor named.
- CHECKPOINT 59 (2026-12-02 ~22:16 EST) — SUCCESSION: this seat stands down on main's notice; the commission passes to successor 3 (chat b278861c-ea66-4c8d-a6ea-67c56a82f085), briefed from main's record. No new fires from this seat after this checkpoint; in-flight runs complete to their records. State at handover: checkpoints 47-58 stand above; the store carries the Round-2 unseen set complete (260), exited t02 complete (47/47), the control set complete (150/150), the 66 gen pre-2001 bodies complete; in flight at handover — exited-t01's 11 fullsub cures + its 49 extracted index captures landing with them, the EX-13 trio + 1090012w + four widened scans, the tuning counts family and menu constructions on local-main, twins2a-d + defprice + form2 on azure, the source-D r3 walks, and the gen retro decision leg still to author on the completed bodies.
