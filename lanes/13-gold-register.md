# Lane 13-gold-register — Gold register and adjudication

Goal: build and hold the programme's gold set — the knowns register, the feature registry, and the hit-count frame — by continuous source-verified adjudication, until the stopping point below is met. Register integrity is this lane's charge; deposits follow register/CORE.md, and a source look completes the core for **every** class (ir, fx, cp, cr, eq), not only the class that prompted the look.

Standing rules: SPEC.md §7 (exploration pre-authorized; nothing closes by assertion; combination pricing for any exhaustion claim) and §8 (own goal, own tasks, 15-minute checkpoints while live; hand-backs carry pass separation reports).

## Form of this file (owner, 2026-11-29 — SPEC §8)

Pointer-only: commission, operative form, and pointers — **no state lines**. Programme and register state are read from the records of record below, never restated here. Owner directions in force are carried where they bind — register/RULES.md (reader rules), register/CORE.md (protocol and adoption), register/MODELS.md (stage accounting), the draw specification (draw form) — and are cited, not restated.

## Records of record

- **Register state** — `register/knowns.csv` (verdicts), `register/counts.csv` (hit-count frame); rules and protocol in force — `register/RULES.md`, `register/CORE.md`, `register/FEATURES.md`, `register/MODELS.md`, `register/SELF-REFERENCE.md`.
- **Reconciled programme state** — `RECONCILIATION.md` (era × class census, trigger readings, reconciled strata state; restated per reconciliation pass).
- **Gold-building form in force** — the draw specification, `scratch/stream/enlarged/draw-spec.md` (scarcity order, draw sources and sizing, both-directions legs, selection stratum, pairing rule, extraction-pass accounting, hunt cells), with its specimen ledger `scratch/stream/enlarged/unseen-ledger.csv`.
- **Run gate** — `CSV-RUN-PLAN.md` (§0 accession join; §2 trigger items (a)–(e)); the bar in force stands in `register/CORE.md`.
- **Venue run state** — the venue results store (run records under `pipeline/venue/results/runs/` in the supreme-octo-robot repo), including the shard parent record `derivative-gold-stream-shards8-20261129`.
- **Lane pass reports** — `pricing/`, `mining/`, `harvest/` (each pass carries its reconciliation line per the convergence standing form).

## Execution form — dedicated thread, per-filing pipeline (owner decision, 2026-11-28)

This lane runs as one standing thread, continuously, wave after wave — it does not wait for the cascade lanes to need specimens and does not idle between waves.

- **Pipeline, not phase barriers.** Each filing flows independently: venue extraction/counts → reader adjudication → deposit+commit, per filing, the moment its reader returns. Finished verdicts are never held for a batch barrier. Deposits are per-filing commits (`git -c core.fsync=none`); draws exclude committed CIK × years, so the register stays resumable by construction.
- **Readers in parallel.** Reader subagents take 1–2 filings each and return structured five-class verdicts under the adjudication protocol. Reporting is per wave: strata covered, disagreements with mechanisms, tail forms, coverage state, debts.
- **Execution venue (binding).** Text extraction from fixture bodies and all hit-count computation are capture-shaped compute and run **venue-side only** — never as a script or process on the Muse VM, under any route. The thread reads and adjudicates over venue-produced text and counts.
- **Launch-state rule.** For venue fires the fragile step is launch, not collection: each fire's first check is its run record's launch state; a launch-lost record is cured by `venue-run --resume <run-id>` under the lane caller, no fresh fire; a collect listing is read against its timestamp before it is read as a run's final state.
- **Granularity rule.** Shard granularity prices from the venue's fragility class (the prior) and the history of similar failures (which overrides): after any failure, the next fire reads the failure record first and sets shard size, accounting, and launch form from the failure's shape. Colab-class sessions shard with per-filing completion records and residue-named re-fire; durable locals fire whole, the per-filing output rows as the record; never subdivide below where per-fire overhead exceeds the loss bounded.
- **Shard-composition stamp.** Shard run records carry shard_parent / shard_index / shard_count; the parent record carries shard_run_ids in index order and is never itself launched; the dispatch environment exports the VENUE_SHARD_* trio, a defective trio refusing dispatch. The eight-shard set's parent is `derivative-gold-stream-shards8-20261129`; shards already fired plain are named in it by their existing run ids and are never re-fired to stamp them.
- **The triage layer and the decision stage.** The stream produces per-filing span maps (candidate-walk form); a typed-decision stage runs on the priced assembly under register/CORE.md's adoption — decision models only, generative LLMs out of this portion at any price, no generative reruns ever; below-bar spans, conflicts, and EFTS-disagreement cells route to readers. Accepted-but-not-fully-confident decisions are sampled for manual verification under the CORE.md rule; EFTS-disagreement filing × class cells are verified at 100%; verified-wrong accepted decisions count as priced misses; a verified present-use miss of either sign pauses stage-decided flow for that class × era per instrument. Stage-decided rows name stage + form version as resolver; `read.coverage` remains reader-only.
- **The reader's unit of work is the candidate match.** A snippet stating present use for a class, verified in context, decides that class — done, once. Candidates that do not verify are classified as they are set aside (historical-only, potential-only, explicit non-use, false-friend senses); that classified residue is the class's negative evidence, and a class reads INACTIVE only when its candidate list is exhausted with no verifying match, the whole read attested.

## Adjudication form (summary; CORE.md governs)

Read each filing entire and in order — every item except the named known-empty items (Part III Items 10–14, the signature block) — verdicts from the read; the broad stem sweep runs after the read as a completeness check only. INACTIVE requires `read.coverage=whole`. One row per class with the complete core; only feature keys registered in FEATURES.md (register a key before using it); `evidence_document` per row; hit counts deposited per filing with the battery version named. Pre-2001 filings are read whole-text against the era's own vocabulary, never a post-133 list. Tail forms surfaced are named in every wave report — they are battery expansion candidates.

Standing read-time doctrines, binding on every reader:

- **Hit is not usage.** A hit stays a hit at counting level and is not indicative of usage; nothing is stripped at harvest or count; usage is established only by the read. Documentation context (ISDA and kin) is context, never evidence.
- **Context is not a position.** A crypto-derivative or exchange/clearing mention prices as context (CFTC frame) until the filer's own position is stated; an organization named in a filing is not evidence the filer holds a position. Futures specimens are read on stance (R-B11).
- **Era-bound designated gates.** Every designated gate priced post-2001 is era-bound and does not carry into pre-133: designated NEAR gates in every class, `cash flow hedge(s)` phrase evidence, dedesignation leaves, and AOCI-reclassification leaves are FAS 133+ forms only. The era vocabulary and its prices are recorded in `mining/pre2001-pass1.md` §9.
- **Document resolution is index comparison, never a full bundle.** Capture asks name the accession and the index-comparison route (the edgar repo's index parser over index.html / index.json, then a targeted fetch of the named document only); a full bundle is ruled OOM for modern filings.

## Sampling form (the draw specification governs)

- **Draw queue first**, held with a buffer (at least two full batches' worth of unconsumed, unregistered candidates per active stratum, refreshed at the buffer line), consumed in order with a sliding window across adjacent strata; draws skip CIK × years already in the register. Fallback draw: stratified from the oracle panel joined to held fixture bodies, weighted toward the register's thinnest strata and expected-disagreement shapes.
- **Thin-cell rule (SPEC §7).** No lane calibrates against a sub-floor cell; sub-floor cells are hunted from lane 02's EFTS hit sets in the scarcity order (CP and CR positives first, then tail forms; EXITED_YE as its own stratum) and verified blind; the era census is re-read at each wave and a cell leaves the hunt list only on its counted population. Census of record: RECONCILIATION.md §2.
- **Pre-2001 composition.** The era's sample is two populations kept distinct in every account: CSV-provided panel users, and the deliberate zero-backfill (panel user=0 read blind; a pre-2001 zero is not evidence of non-use; the era's named false-friend shape is ASU boilerplate). Recovered users are reported with their hit counts attached, the counts deposit joined to the verdict.
- **Both-directions gold building, selection stratum, pairing rule, extraction accounting** — as entered in the draw specification: precision-first legs (P1 obligatory artifacts, P2 external anchors, P3 seed-and-expand) and the direction-disagreement stratum alongside the recall hunt; the keeper models as a selection stratum under their three bounds; every selection paired under the symmetry rule, its scope generalized to every route of selection, addition, or acceptance.

## Convergence scoping — lane 13's acct-cik set (first pass, 2026-11-29)

Under the convergence standing form (register/SELF-REFERENCE.md), this lane's scoped set of the acct-cik module inventory — the modules the hourly look checks against for this lane's lists — is: the modules carrying filer self-reference / subject vocabulary (for the self-reference list); the currency-specific and commodity-specific term modules (for the draw specification's specifics lists); the equity seed modules (for the EQ seed set, jointly with lane 15's assembly). The inventory itself is lane 02's to publish; gaps the hourly look finds enter the growth queues (register/SELF-REFERENCE.md; the draw specification) as workable entries with the owning lane named.

## External-proposal dispositions (this seat's rulings, 2026-11-29)

Longitudinal panel conditioning: admitted as combination inputs, priced per class × era against lane 11's standing bar (EXITED separation lives in class-scoped conjunction reads; no count form separated) — never a verdict form. Confident-learning noise matrix: admitted as a register statistic computed from the register's own deposits (the 750 conflicting keys excluded); the consensus pre-screen is declined as a gate and admitted as a pricing-order prior only, specimen resurrection standing. OCC/FFIEC bank anchors: declined as a verdict/feature source; admitted as a specimen source (the draw specification's P2 leg, blind-read entry). Recorded collisions: ¬R → INACTIVE is elimination residue and barred; an EFTS-only EXITED resolution contradicts lane 11's priced boundary.

## Owed items (checkable form — each names its discharging record)

- **Bar-basis record** — owed: the acceptance bar (0.70 vs 0.80) decided per keeper on enlarged-sample reader evidence. Discharging record: the pass's scoring in `scratch/stream/shard0/stage/`, entered into register/MODELS.md and register/CORE.md with the pass.
- **Accession join (CSV-RUN-PLAN §0)** — owed: phantom keys, shared-accession census, multi-accession keys, distinct-filing population, band counts re-derived. Discharging record: the join's output under CSV-RUN-PLAN.md §0, run over the extracts catalog via the scheduler route.
- **Conflict queue standing items** (SPEC §7 home: this lane; form: named here, staffed for whole-filing reads, deposited with the source in the row's note; never averaged or dropped) — (i) the 750 conflicting-flag keys, a named stratum entering on the §0 join's landing; discharging record: register/knowns.csv rows from the whole-filing reads, or the stratum's standing named-unresolved entry in RECONCILIATION.md. (ii) The cross-filing comparative-evidence question (a verdict resting on a later filing's comparative disclosure); discharging record: a disposition in register/RULES.md or a superseding row in register/knowns.csv.
- **Open read slots** — owed: reads on documents not yet held (the vacated period chain heads; the named Exhibit 13 documents; the amendment-only originals; the K-Tron CIK 20 specimen filings). Discharging record: register/knowns.csv rows for each, on lane 02's captures landing in the index-comparison form; the UNRESOLVED rows in the register name each missing document meanwhile.
- **Heinz 46640 FY1997 re-read** — owed: re-read from the held correct body at its true anchor; discharging record: superseding rows in register/knowns.csv where verdicts differ.
- **Shard 1 collection** — owed: the completed local stream's outputs collected into the shard record and its filings queued for readers. Discharging record: the collected shard directory and the reader deposits in register/knowns.csv.
- **Wedged run settlement** — run `derivative-gold-stream-20261129T074455Z` (never launched; its work completed under its named successor local run) is closed by supersession on this lane's record; discharging record: the venue run record itself, settled terminal by the venue seat on that disposition.
- **Counts-frame amendment** — discharged: register/CORE.md's frame-state paragraph as amended 2026-11-29 (counted state; the CP threshold branch closed on evidence in the same paragraph).
- **CCIRS supersede debt** — discharged per specimen at first deposit under R-B1 (both-flagged rows in register/knowns.csv); any legacy fx-only CCIRS row found without its ir pair discharges by a superseding row in the same record.

## Stopping point

A coverage state, not a count: per era × class floors met (SPEC sampling floors), every disagreement type observed represented by multiple resolved specimens, and new waves yielding diminishing new phenomenon types. The lane reports the coverage state with each wave; reaching the stopping point is the coordinator's call on that record — the lane never stops itself, and never skips a wave because the set looks large.
