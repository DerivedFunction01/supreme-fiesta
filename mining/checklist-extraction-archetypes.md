# Checklist extraction — archetype axis (lane 03)

Addendum to mining/checklist-extraction-acctcik.md, per
the plan amendment at 223f37e1. Source: acct-cik old2
`generator2.py` SCENARIO_ARCHETYPES (20 entries) +
`defs/scenario_definitions.py` (the ScenarioArchetype
schema: per-class exposure ranges, (past, current)
hedging propensities per class, policy coverage
full/partial/light/none, comparative years, notional
multiplier, table preference, number formats).
**Population-evidence caveat, stated once for the whole
axis:** an archetype is a claim about a population, but
old2's archetypes carry *generation priors*, not measured
populations — no register population was ever attached
to them upstream. Their measured counterpart in this
programme is the register itself (era × class propensity
structure in the rating fragments). Every archetype
below is therefore entered as SHELVED with the same
revival condition: a measured register population
attached per archetype (the synthesizer verification
programme's per-family-per-era specimen design is the
vehicle), at which point the prior either prices or is
struck. What shelved them is uniform: the generator line
itself was shelved when the programme's direction settled
on the EFTS cascade over real filings; no archetype was
individually rejected — none is rejected-with-prejudice.

## User archetypes (propensity > 0 in at least one class)

- **Large Multinational** — exposures 3–6 in every class;
  propensities IR .9 / FX .8 / CP .6 / EQ .3; full policy,
  tables, 3 comparative years, accounting-format
  negatives, ISO currency codes. Built on it: the full
  generator evidence stack (notional, policy, tables).
  Tagger counterpart: the heavy-filer form the outlier-
  removal rule is calibrated against.
- **Financial Institution** — the extreme form: debt/FX
  exposures 4–8, IR .95 / FX .9, notional multiplier
  1e9, tables. Built on it: table builders and the
  billion-scale notional formats.
- **Domestic Industrial** — CP-led (CP .8, exposures
  3–5; IR .7; FX .2; EQ 0), partial policy. The
  commodity-heavy industrial population.
- **Tech Company** — FX .7 / EQ .6, CP exposures 0,
  full (unabbreviated) numbers, 1 comparative year.
- **Global Consumer Goods** — FX .9 / CP .8 / IR .6,
  full policy, 3 years.
- **Airline** — CP .95 (energy only) / IR .8 / FX .7,
  full policy. The fuel-hedger population.
- **Biotech/Pharma** — EQ .8 (equity exposures 3–6),
  FX .7, default currency CHF. Built on it: the
  convertible/warrant validation line (the phase
  overview's biotech edge case — derivative-liability
  and embedded-derivative mentions auto-validate
  warrants/convertibles for this population).

## Non-user and boundary archetypes (the negative space)

- **Policy Only** — real exposures (debt 2–4, FX 2–4),
  propensities all 0.0, FULL policy coverage, no tables.
  The purest nonuse-attestation specimen: everything a
  policy-only filer says, with no position behind it.
  Tagger counterpart: the POLICY/DEF-killed tier.
- **Policy Only / Light User** — light coverage,
  propensities .1–.4, generic propensity .4 the highest
  of any archetype, notional multiplier 1e3. The
  weak-signal boundary population.
- **Potential User** — exposures present, propensities
  0.0, light policy. The HYPO/POT specimen population.
- **Non-User** — propensities (0.0, **−1**): the −1 is
  the generator's explicit-nonuse marker — this
  archetype *says* it does not hedge. The NEG-tier
  specimen population, and the ancestor form of this
  programme's nonuse attestation work.

## Transition archetypes (past ≠ current propensity)

- **New Hedger** — (0.0 → .9) IR/FX, 3 comparative
  years. The entry-transition specimen.
- **Exiting Hedger** — (1.0 → 0.0) IR/FX. The exit
  specimen; tagger counterpart: TERM-tier evidence.
- **Debt-Heavy Exiter** — debt exposures 5–8, IR
  (1.0 → 0.0), FX (.5 → 0.0). The heavy exiter of the
  phase overview's assumption 4 (extensive historical
  documentation, no active positions) — the population
  the ACTIVE_YE / EXITED_YE distinction exists to price.

## Noise archetypes (exposure without any hedging)

- **Noise Only — Debt / FX / Commodity / Equity Focus**
  (four entries) and **Noise Only** (general) —
  policy coverage "none", propensities all 0.0, one
  class's exposures driven high. Built on it: the
  exposure-prose stock (defs' exposure/mitigation
  sentences) that teaches the tagger exposure ≠ use.
- **Non-Financial Noise** — all exposures 0, multiplier
  0, no accounting update permitted. The unrelated-text
  carrier (UnrelatedText in the scenario schema).

## Probe archetype

- **Simple Notional Sentence** — all ranges 0, handled
  by a dedicated function
  (generate_simple_notional_sentence_scenario) emitting
  exactly one instrument and one sentence. The minimal
  mechanism specimen: the smallest text that should
  classify. Its descendant in this programme is the
  mechanism-test discipline (smallest population that
  can falsify).

## The programme-side archetype

- **Multiregistrant / combined filer** — not an old2
  entry; it enters the ledger from this programme's own
  record: a combined 10-K speaking in the first person
  for multiple registrants. Built on it: the A5
  docform.branch flags (B1 = combined × first-person;
  B2 = first-person × position evidence), defined in
  register/FEATURES.md as context-only (never spots a
  class, never carries a verdict), derivation instrument
  mining/docform_branch_derive.py at c66d336c, population
  merge and prevalence pricing still owed (lane 13
  merges, lane 03 prices). State: adopted as a context
  stratum; population evidence pending the merge — the
  one archetype on this axis whose revival condition is
  already being executed.
