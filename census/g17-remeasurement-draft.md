# G-17 re-measurement record — DRAFT

Status: DRAFT, prepared by the close-out lane. Two verdicts are
outstanding and this record does not stand until both land: (1) the
venue gate verdict on the cured tree `e26efc73a` — fire 4 of the
gate job (run `deriv-gen2-g17-20261207-20261207T154703Z`) stood
unsettled on its record face at preparation time (state `running`,
`last_evidence_at` identical to `started_at`, no outputs collected;
the runner's `--poll` verb returned the same face), so no verdict
is characterized here; (2) the venue measurement faces in §5,
which wait on the first fire of `deriv-gen2-g17-measure-20261207`
(sealed, never fired; the seat authorizes that fire separately).
No register check-off is made by this record; §6 is the draft
disposition text for the register home named there.

Population of record: the step-6 re-measurement
(`census/step6-remeasurement.md`, Recurrence section): native
panel 900 specimens, 12,718 sentences, 6,085 distinct; exact
recurrence 0.522, masked 0.648, worst sentence in 187 documents,
850 sentences in more than two documents; the bar (≤0.010) not
met, the residue named there as a panel draw-diversity mechanism
act, stock breadth spent.

## 1. The mechanism, as named from the code

Verified first-hand at the cured tree's parent (`5613f9def`
behavior) and at the cure commits:

- `generate_panel` (`generator2/generate.py`) draws the panel by
  cycling the panel record's draw definitions — the
  `recurrence-panel` record in `generator2/data/intents/
  batches.json` carries 3 draws — and drawing each draw's
  archetype under the derived seed from the 4 standing archetypes
  (`airline`, `regional_bank`, `oil_producer`, `manufacturer`):
  12 request configurations for a 900-draw panel.
- Every frame and table selection drew independently **with
  replacement**: `rng.choice` on the draw path in
  `sections.render_leg`, `sections.render_scope_records`,
  `sections.render_family_records` (through the standing choice
  in `sections._deal_or_choice`), and `composer._maybe_table`
  (`rng.choice(pool)`).
- The only random streams were per-specimen derived streams
  (`derived_seed = seed + i`; the `cls_rng` / `ctx_rng` streams
  seeded from the specimen seed). No panel-level or
  cross-specimen memory existed anywhere in the draw: nothing in
  the mechanism knew what the panel had already drawn.

## 2. The cure

`sections.DrawDeck` (commit `e2a4b6c1f`; format cure `e26efc73a`):
deals each selection pool without replacement until the pool
exhausts, then reshuffles with no immediate repeat of the
last-dealt frame. One deck is built per panel in `generate_panel`
(seeded `panel-diversity:{panel_id}:{seed}`) and threaded through
`composer.assemble` into the sections render functions and
`_maybe_table`. Single-specimen generation (`generate()`,
deck=None) is byte-untouched in behavior — the deck is
panel-scoped state only.

## 3. Local evidence (the mechanism lane's, as reported)

- The deck's unit tests pass: equal deal counts over whole
  cycles; no consecutive repeat for pools of two or more.
- Dealt balance verified on the panel: fas161 FX context counts
  differ by at most 1 over 100 specimens.
- Panel determinism under its seed verified.
- Local panel recurrence: 0.509 → 0.510 — no material movement,
  as the floor proof in §4 predicts.

## 4. The capacity floor proof

Source: the G-17 mechanism lane's capacity computation over the
standing stock, reported to the seat with its evidence read; the
figures stand as computed there.

Method: count only the records whose slot structure provably
bounds their distinct-sentence capacity, with generous bounds at
every step — amounts/state/derived/list slots granted unbounded,
all other records granted infinite capacity and excluded from the
count. Against the standing panel's demand, even that generous
counting forces at least **1,442 duplicate sentence instances**:
a recurrence floor of **0.1145**, against the bar's allowance of
~126 duplicates (≤0.010 over the panel's ~12,600 sentences).

The ≤2-documents clause fails independently of the floor:
`fx/context:fx_ctx_translation_operations` carries at most 10
distinct sentence variants by its slot structure and is emitted
362–374 times in the panel.

The residue is data-side: fixed-frame attested prose in small
demanded pools — context families of 3–13 records per
class × era, and the 7-record shared designation family drawing
~2,200 renders per panel. The demand against those pools, not
the draw, sets the floor.

## 5. Venue measurement faces — NOT YET MEASURED

The step-6 protocol's venue faces — coverage, the nonsense
classes, and the protocol's recurrence number on the venue
harness — stand **not yet measured** for the cured tree. They
wait on the first fire of `deriv-gen2-g17-measure-20261207`
(sealed, never fired), which the seat authorizes separately.
Nothing in §§3–4 is a substitute for those faces; §4 is a bound,
not a measurement.

## 6. Draft register disposition (G-17)

For the G-17 row in the step-6 register
(`census/step6-coverage-measurement.md`, re-priced there at 6h as
the recurrence mechanism act):

The mechanism act is complete: the draw's own concentration is
cured by the DrawDeck (commit `e2a4b6c1f`), and the mechanism is
exonerated as the binding constraint — the capacity floor proof
(§4) bounds every draw preserving the panel's standing demand
at recurrence ≥0.1145, an order of magnitude above the ≤0.010
bar. **No draw mechanism preserving the panel's standing demand
reaches the bar; the residue is data-side demand concentration
on small fixed-frame pools.** The paths past the floor — the
panel's demand shape, growth of the small pools' attested stock,
or the bar's own terms — are program decisions above this lane
and are not taken here. The row does not check off: it re-homes
as a data-side demand item under whichever path the program
takes, with the venue measurement faces (§5) and the gate
verdict on the cured tree recorded when they land.
