# Step 7 landing record — generator2 greenfield rebuild onto finalized

## Verdict

The landing union is formed and gated. The gate is **RED on the
scanner leg**: 203 findings in six guard classes the finalized
lineage carries and the greenfield lineage's scanner set does not,
every finding in the landed `generator2/`. The landed build itself
works in its new home — its suite passes entire under the union
(224 passed, both attempts). The full check's pytest leg was never
reached in either attempt (the scanner leg gates it), so the
finalized suite's verdict under the union is not established by
this gate. No cure is attempted in the landing formation: the
findings are build work on the landed modules or dispositions on
the finalized side, both outside formation scope. Their
disposition is the coordinator's call.

## Formation

- Finalized base, verified by ls-remote at formation:
  `4dc2d8691a8c9cdc2b89266d732a58d2c0f1f8f0`.
- Greenfield input: branch `gen2/greenfield` tip `e414a4942`;
  gated merge tree `e325cd71c` (gate run
  `deriv-gen2-poolfanin-20261207-20261207T185326Z`, green).
- Union formation commit `675cfbbd0` on local branch
  `gen2/landing-union`: `derivative_user/apps/generator2` (82
  files, the disowned revival build) removed entire; the
  greenfield rebuild's `generator2/` (215 files) carried at top
  level, byte-identical to the greenfield tip's directory (the
  staged diff against the tip is empty). Nothing outside the two
  directories changes in the formation commit.
- Placement basis: the rebuild is self-contained — its only
  non-stdlib imports are the `generator2` package itself and
  pytest in its suite — and the finalized tree carries no
  reference to the old directory outside it (no import, no test,
  no registry entry), so the replacement breaks no standing
  import. The rebuild's absolute `generator2.` imports fix its
  home at top level.
- This record opens `census/` on the finalized lineage: the
  finalized tree presents no records home, and `census/` is the
  greenfield branch's records home, where the records this
  landing cites (panels, register, fan-in) stand.
- Nothing is pushed; `finalized` is unmoved. The coordinator
  lands the gated union on the program cadence.

## The full gate

- Job `deriv-gen2-landing-20261207`, run
  `deriv-gen2-landing-20261207-20261207T191001Z` (msi-hx18,
  ran-red, exit 1). Staged tree verified from the run's gate
  output: `TREE_SHA 675cfbbd0bac930dd6a25e879d773689d0c34f08`.
- Legs: ruff format and lint over the full form's paths green
  (the check reaches the scanner leg only past them);
  `FULL_EXIT 1`, `REPROOF_FULL_EXIT 1` — the scanner leg, red
  identically on both attempts; `GEN2_EXIT 0`,
  `REPROOF_GEN2_EXIT 0` — `generator2/tests/` 224 passed on both
  attempts under the union's own pytest configuration.
- The gate's two legs beyond the brief's full form: the full
  form's own test selection is `tests/` only, so the landed
  suite rode its own leg (`pytest generator2/tests/`) — the
  landing's claim that the rebuild works in its new home rests
  on it.
- Watch items: `test_census_identical_across_reopen` and
  `test_bakeoff_measures_three_forms` were **not reached** — the
  scanner leg exits the full check before its pytest leg in both
  attempts. Their observed-once flakiness shape neither
  confirmed nor cleared by this gate.
- Finding census (venue figure governs; a local run of the same
  scanner set over the union worktree reads 204, the delta being
  one `infra-paths` hit on the worktree's own `.git`, an artifact
  of the local formation with no counterpart in the staged tree):
  - prose-length: 168 — module docstrings over 4 lines, def
    docstrings over 3, comment blocks over 3, test files tighter;
    all in `generator2/`.
  - uncompiled-regex: 20 — inline regex calls in composer,
    engine, table_engine, templates, validate, and two tests.
  - path-discipline: 11 — slash-literals in path construction
    (composer, derive, sections, table_engine, templates,
    validate).
  - folder-density: 2 — `generator2/` carries 26 files against
    the folder cap; `generator2/tests/` carries 21.
  - file-length: 1 — `generator2/composer.py` at 1,181 lines
    against the file-length cap.
  - living-dates: 1 — an ISO date literal at
    `generator2/tests/test_names.py:3`.
- Every other scanner in the finalized set reads 0 over the
  union, including one-home over the landed build's helpers and
  live-specifics over its data. The denylist-literals
  UNPROVISIONED note stands as the standing owed act, not a
  finding.

## Prose-guard verification

The landed `generator2/` does **not** pass the finalized prose
guard without exemptions, and no exemption reaches it: the
guard's `EXEMPT` table is empty (pinned empty by the guard's own
test), and the only generator2-scoped exemption entries standing
in the tree are the structure scanners' sanctioned entries for
the **old** paths — `folder_density` on
`derivative_user/apps/generator2` and
`derivative_user/apps/generator2/tests`, `length` on
`derivative_user/apps/generator2/atoms.py` — which name a
directory this landing removes and do not reach the new
top-level `generator2/`. The landed build therefore stands
entirely unaided under the prose guard in the union and fails
it: 168 findings, all in `generator2/`, verified two ways (the
gate's scanner leg over the staged tree; the guard's own
`scan()` over the union worktree). Removing the dead sanctioned
entries is the finalized seat's companion act, not this
landing's; the same act owns two stale prose surfaces the
formation leaves untouched outside `generator2/`: the
`derivative_user/apps/__init__.py` docstring homing generator2
in apps, and the README mention.

## Panels (step 7, from census/step7-panels.md on the greenfield branch)

- Corruption: CLEAN — zero damage over 50,791 data strings,
  2,513 corpus texts, 12,492 probe renders; the two pattern
  hits classified false positives and named.
- Nonsense: at its step-6 standing — N1–N5 zero on the harness's
  standards; N6 exactly its 2 named-remainder hits; collapsed 0;
  pre2001 designation 0; tail-true 30/36, the same six.
- Prose form: GREEN — `validate_all` 0 findings; literal flow
  26,307/26,307 block units traced; substitution probe over
  12,492 renders with 0 unexplained invariance. This is the
  template-prose instrument; it is not the finalized code
  docstring guard read above.
- Panels' enumerated remainders the landing inherits: the N6
  foundations item (2 instances, unpriced); 41 context-bound
  records the panel corpus did not draw (neither convicted nor
  cleared); the step-6 tail residues; interest rate spread
  excluded by the step-1 ruling.

## G-17 standing

The draw mechanism is cured (the DrawDeck) and the grown stock
is what this landing carries: templates loader population
880 → 1,120 (the fan-in reconciliation closes at the loader's
+240; all-kinds data additions 316). Re-measurement on the
named basis (step-6 protocol, growth-II stock, 900 specimens,
12,021 sentences): exact 0.2926 / masked 0.3541 against the
≤0.010 bar — **not met**; the ≤2-documents clause also not met
(732 exact / 871 masked sentences in >2 documents, worst 45).
Residue: per-record capacity-versus-emissions (35–110 emissions
against capacities of 10–40 in the few-axis frame families) and
the treasury-lock settlement family's thin attestation (1
fixture hit; variants rest on the mined-templates frames).
Carried as a named gap, not a landing blocker, under the
owner's ruling that the cure was the stock growth this landing
carries.

## F-1 cure

Three records unrenderable in any context (unpinned
pronouncement slot) pinned to sfas-133 at greenfield commit
`9592c6e9b`; gate run
`deriv-gen2-f1-20261207-20261207T162754Z` green, 308 passed.
The cure is inside the landed directory and stands in the
union unchanged.

## Open gaps the landing closes none of

From `census/carried-functionality-register.md` as it stands on
the greenfield tip — every row GAP, unchecked:

- R-4e — EQ risk-context depth (thinnest class context stock,
  3 records): hedged-item adjacency forms for EQ. 2h.
- R-5a — income-tax note surroundings genre. 3h.
- R-5b — debt-note surroundings cluster incl. maturity
  schedules. 4h.
- R-5c — liquidity and capital resources MD&A prose. 3h.
- R-5d — guarantees + commitments/contingencies build-out. 3h.
- R-5e — restructuring / impairment / goodwill surroundings.
  3h.
- R-5f — document-substance surroundings cluster (leases,
  segments, related party, subsequent events, VIE, treasury).
  4h.
- R-5g — natural/operational hedge prose for FX/CP contexts.
  2h.
- O-2 — multi-year forms: comparative templates, history
  paragraphs, notional history across years (V-13 rides it).
  8h.
- O-17 — ownership context genre. 2h.
- O-25 — persona format preferences as archetype fields. 3h.
- V-4 — de minimis specimen form in shared/stance stock. 2h.
- V-10 — contextual aliasing: the `may_alias` inventory flag
  stands loaded and unconsumed by the engine. 6h.
- V-16 — docsets: named composite shapes over the carried
  general docset surface. 4h.
- V-30 — table-kind breadth: fx_leg_schedule, swap_detail,
  production_share, asset_liability_fv unrealized as kinds. 5h.

Step-6 priced remainders, as the step-6 records name them:
G-6 build part 3h; F19 stance stock 3h; G-8, G-9, G-14, G-19
residues 2h each; G-5, G-7, G-10 residues 1h each; G-12
tagging-only 1h; the N6 glue-proof item (unpriced); the §10 Q5
paradigm-lexeme foundations act (one act over the
adopt/evaluate/apply carriers, assess/measure/recognize
deferred into it); F1 `effective_window` dual relation (spec
§4.3, data standing).

## Closing account — cure, re-formation, re-gate, port-back

The red gate above was cured, not exempted: no finding was
answered by an exemption. The cure formed in the landing-union
worktree under the finalized scanner set, in six legs —
prose-length 168 → 0 (docstrings and comment blocks shortened
inside the caps), uncompiled-regex 20 → 0 (every `re.*` call
rides a module-level compiled constant), path-discipline
11 → 0 (slash literals to the tree's path form), file-length
1 → 0 (`composer.py` split 1,181 → 771 lines; `docset.py` and
`fills.py` carry the split), folder-density 2 → 0 (the nine
stock loaders to `stock/`, the five surfaces to `surfaces/`,
six tests mirrored; the app root 28 → 14 files), living-dates
1 → 0. Placement was re-formed first, on the finalized seat's
ruling adopted by the coordinator: the directory stands at
`derivative_user/apps/generator2`, the home the finalized
lineage's machinery is keyed to — the formation section above
records the superseded top-level placement.

The cure gate (job `deriv-gen2-landingcure-20261207`, run
`…T202434Z`, tree `8ba8e593c`) read GEN2 GREEN entire — all
scanners 0, the landed suite passed — and FULL RED on both
attempts in `tests/foundation/test_edgar_pkg.py` only (5 then
2 failures, a race's signature). The identical job form over
the pristine finalized base `4dc2d8691` read the identical red
(run `…T202643Z`): a pre-existing defect of the base's own
`derivative_user/foundation/bootstrap.py` — extraction through
a shared staging dir with no concurrency guard, raced by five
parallel workers. Attribution was not taken as a landing path;
the landing held. The watch items from the first gate
(`test_census_identical_across_reopen`,
`test_bakeoff_measures_three_forms`) passed in every attempt
on both trees.

The finalized seat cured the race at its origin and landed it
on finalized: `4dc2d8691` → `6519b72a7` (each caller extracts
into its own mkdtemp staging and publishes by one atomic
rename; a new test hammers a cold extraction from 8 threads).
The union re-formed onto the cured tip: the ten union commits
rebased with no conflicts, re-formed tip
`994285f3f2ab126d9628e6a356b6f603a50fee9a`; the whole-tree diff
against the cure tip is exactly the two foundation files, and
the rebuild at `derivative_user/apps/generator2` is
byte-identical to the cure tip's directory.

The re-gate's road to a verdict: the local-formed job
`deriv-gen2-landingregate-20261207`, sealed against
`994285f3f`, met two lease-adoption refusals on the local
route (its target's transport does not answer), and the local
hosts then stood down for the week — the fire re-placed on
Colab. The venue seat's dispatch of the local-shaped job onto
keen-trail-22 was refused on its shape: the dispatch reported
no job manifest at `pipeline/venue/adapters/colab/jobs/
deriv-gen2-landingregate-20261207/job.json` (the path as
reported carries the dispatching machine's absolute home
prefix; it is restated here repo-relative, the refusal's
substance entire) (run `deriv-gen2-landingregate-20261207-
20261207T214329Z`, claiming, no launch). The re-form
commission followed at this seat: job
`deriv-gen2-landingregate-colab-20261207`, the gate of record's
legs entire in the Colab form (shell_job harness, job-dir
uploads; the Colab tree carries no seal convention — its form
of the rule is that an untracked job script may not stand
readable, cured by `chmod a-r` after the first dispatch
refused on exactly that ground). The tree tarball reproduced
byte-identical to the local formation's (sha256
`b480ef731d…`, 1,430,450 bytes, pax comment `994285f3f`).

Fire 1 (run `deriv-gen2-landingregate-colab-20261207-
20261207T215211Z`) died on a defect of the re-formed script,
not of the tree: the runner passes the out dir as a relative
name, and the script's `$WORK` paths re-rooted inside the
staged tree after its `cd`, so the check scanned the gate's
own scratch (GEN2 red on 2 scanner findings, FULL on 4, all of
that class; gate.md landed nested and was never pulled). The
staged-tree assertion had passed venue-side and provisioning
stood proven. Cure: the out dir is absolutized before any
`cd`, stated on the script's face. Fire 2, on the cured form,
is the verdict:

- Run `deriv-gen2-landingregate-colab-20261207-
  20261207T215902Z`, keen-trail-22 (cpu-highram), caller
  derivative-user, state complete, outcome ran-green.
- Staged tree verified from the run record and the pulled
  gate.md: `TREE_SHA 994285f3f2ab126d9628e6a356b6f603a50fee9a`.
- GEN2 leg: exit 0, no re-proof — format and lint clean, every
  scanner 0, **224 passed**.
- FULL leg (`check.py --all`): exit 0, no re-proof — format
  and lint clean, every scanner 0, **142 passed** (141 standing
  + the base cure's new pin; the cured foundation surface is
  green under 8 parallel workers).
- The denylist-literals UNPROVISIONED note stands as the
  standing owed act, not a finding.

Port-back: on green entire, the union's
`derivative_user/apps/generator2` contents were carried back
entire onto `gen2/greenfield`'s top-level `generator2/` home,
byte-identical (recursive diff empty), committed on
`gen2/greenfield` as `9a6c867ce`. No import form is
placement-bound: the package's absolute `generator2.` imports
resolve from either home, and both placements stand
gate-proven (the union gate here; the greenfield gates over
the same contents' lineage). Nothing is pushed; the gated
union tip for the coordinator's landing is the record-amended
tip of `gen2/landing-union` carrying this account.
