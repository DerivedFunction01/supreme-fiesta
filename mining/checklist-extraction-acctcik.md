# Checklist extraction — acct-cik full-source sweep (lane 03)

Extension of mining/checklist-extraction-lane03.md, per the
owner's full-source expansion (plan
`pricing/programme-checklist-plan-2026-12-04.md`).
Source repo: `~/workspace/acct-cik-scout2` (acct-cik).
**Sourcing note:** this tree's content failed an
execution-risk check on read; the extraction is from
plain-text reading only, no execution and no git history
was consulted — items are sourced by repo path, and
commit-level sourcing for acct-cik items awaits a cleared
route. Nothing is excluded for having been abandoned;
shelved items carry their revival condition. Era tags use
the register vocabulary (pre2001 / fas133 / fas161 /
offsetting / asu).

## The live tagger — main/database_filter (adopted upstream; this programme consumes it)

- **Compositional instrument regexes, per class** —
  intent: usage realization. State: live. Reason:
  descriptor × base × suffix composition with max-munch
  (longest-match) ordering prices the relationship
  between terms, where keyword counting collapses on
  entity names ("Commodity Futures Trading Commission"),
  compensation plans, and multi-category collisions;
  strict mentions are a subset of soft, and soft forms
  require hedging/derivative context. Era: all; the
  pre2001 tag binds — pre-SFAS 133 filings carry minimal
  disclosure, so the wide net is what keeps small early
  filers classifiable. Source: defs/{ir,fx,cp,cr,eq,gen}_
  regex.py, defs/derivatives_core.py.
- **Phase-0 prefilter: entity masking + hard exclusions**
  — intent: guard/fence. State: live. Reason: regulator
  and competitor mentions are masked to entity tokens
  before any instrument logic runs; litigation,
  regulatory boilerplate, employee-compensation and
  pension paragraphs are excluded whole — the CFTC/SEC
  mention is the standing false-positive specimen.
  Era: all (CFTC as a reporting *regulator* in every era;
  never as the filer). Source: prefilter_database.py.
- **Evidence hierarchy (four tiers)** — intent: state
  transition. State: live. Reason: year-anchored position
  evidence (AS_YEAR outstanding-at-year-end, NVY, MAT_FUT,
  FVY) is immune to all noise tags; flow evidence
  (ACT_YEAR) dies only to TERM; unanchored use claims
  (CONT_USE, NVNY, BS_LOC) die to TIME/TERM/NEG/ZERO;
  generic policy claims (ACT_GEN) die to POLICY/DEF —
  one strong sentence outweighs surrounding noise, and
  weaker tiers piggyback stronger ones. Era: fas133 and
  later (the SFAS 133 disclosure regime creates the
  year-end outstanding forms the top tier prices);
  pre2001 evidence is thinner by regime, not by filer.
  Source: prefilter_evidence.py.
- **Noise tag families** — intent: guard/fence +
  definitional burden. State: live. TIME (historical),
  HYPO (hypothetical/intent), TERM (terminated), ZERO
  (nil notional), POT (potential use), DEF
  (definitional: "Swap shall mean…"). Reason: each tag
  names the exact false-positive mechanism it kills, and
  the fluff safeguard (a paragraph whose every sentence
  is tagged AND no keyword survives is deadweight)
  prevents false inactive calls. The DEF leg's
  DEFINITION_INDICATORS (defs/refer.py) is the detector
  this programme's definitional emit ran unmodified
  (cross-ref the mining extraction, 20471f5e). Era: all.
  Source: prefilter_tagging.py, defs/refer.py, defs/hypo.py.
- **Three-gate category assignment + outlier removal** —
  intent: usage realization. State: live. Reason: strict
  anchors lock only with evidence tags; unambiguous
  evidence promotes every category in its sentence; soft
  counts resolve through local/global trackers
  (a bare "swap" inherits the anchored category); a
  soft-only category below 25% of the largest anchor
  (minimum 3) is removed — the equal-reporting rule that
  keeps a heavily-IR filer from going FX-active on one
  stray soft mention. Source: classify_users.py.
- **Table processing** — intent: usage realization.
  State: live. Reason: tabular positions are converted
  to prose sentences so the same evidence machinery
  prices them. Era: fas161 binds (FAS 161's tabular
  disclosure regime); pre-2000 filings arrive as plain-
  text tables and take the same route. Source:
  table_processor.py, defs/table_definitions.py.
- **Exclusion and context regex sets** — intent:
  guard/fence + context/stratum. State: live.
  exclusion_regex (equity compensation and kin),
  regul.py (regulatory context), acct_std.py
  (accounting-standard update prose — the standards-
  boilerplate class, densest at regime changes:
  SFAS 133 adoption pre2001/fas133, offsetting ASUs in
  their era), trading_regex (not-for-trading
  attestations), verb_core/verb_regex (the usage-verb
  stock this programme's entryverb family descends
  from), contract.py, crypto_regex (a late-era probe —
  asu era only). Source: defs/ as named.

## The old2 generator — main/old/old2 (shelved upstream; archetype source)

- **generator2.py synthetic corpus generator** —
  intent: context/stratum. State: **SHELVED** upstream;
  this programme's synthesizer work is its revival in
  new form. Reason: scenario-driven generation over
  per-class data modules (ir/fx/cp/eq hedged items,
  instruments, contexts) with named generation
  probabilities (brand-new instrument .30, history gap
  .15, cross-currency swap on foreign-currency debt .50,
  …), archetypes (defs/scenario_definitions.py
  ScenarioArchetype), notional/timeline evidence
  builders, policy and accounting-standard-update
  sentence stock, and statement-table noise builders.
  Revival condition: the program
...[truncated 3396 chars]