# Vocabulary intake specification — locks and named commodities (lane 14)

Findings first. The thin cells are a vocabulary gap, not a
universe gap (owner ruling via lane 13, 2026-11-30): whole
instrument-name families have never been looked for in EFTS.
Measured against the battery (`harvest/leaves.json`), the gap
is narrower than the family's whole name in both cases, and
this specification covers only the unlooked forms:

- **Locks**: the battery already counts the treasury forms
  (`ir.treasury_lock(s)`, `ir.treasury_rate_lock(s)`, phrase).
  Never looked for: the plain rate-lock phrases, the
  lock-agreement phrases, the interest-rate-lock phrases and
  the interest-rate lock commitment phrases (the mortgage
  banking IRLC form), and every lock destination composition.
- **Named commodities**: the battery already counts 16
  named-commodity phrase leaves (`cp.com_*`: crude oil,
  natural gas, heating oil, gasoline, gold, silver, copper,
  aluminum, corn, wheat, soybeans, cattle, coffee,
  electricity, coal, propane). Never looked for: those names
  composed with the derivative types — the name × type NEAR
  matrix the ruling names.

The machine-readable set is `pricing/vocabulary-intake.json`:
**97 leaves** (12 ir, 85 cp), in the standing forms — phrase
leaves as phrases, NEAR legs bare-operand only, cascades
written flat with no grouping parentheses (both EFTS
mechanisms routed around by construction). Counts first at
lane 02, hits after; the draws follow in the commission's
scarcity order.

## Family 1 — locks (ir), 12 leaves

Eight phrase leaves: "rate lock(s)", "lock agreement(s)",
"interest rate lock(s)", "interest rate lock commitment(s)".
Four destination cascades in the re-expression's R1 form
(instrument phrase as AND leg, destination as a bare-token
NEAR leg off the lock token at width 20, the fair-value phrase
carried as its own AND leg): the notional and fair-value
compositions over the "interest rate lock" and "rate lock"
anchors.

## Family 2 — named commodities × derivative types (cp), 85 leaves

The matrix is 17 names × 5 derivative types (futures,
forwards, swaps, options, contracts) at NEAR(15) — the mined
width the CR family priced at. Single-token names (the
battery's 13 single-token `cp.com_*` names, plus cotton) take
bare NEAR directly: `wheat NEAR(15) futures`. The three
multi-word names take the flat cascade (phrase AND leg,
bare NEAR leg off the name's head token): `"natural gas" AND
gas NEAR(15) futures`. Cotton enters on the register's own
specimens (the 852952 FY2000 cotton futures/forwards/options
book read in the residue stock), ahead of lane 03's
nominations. Named exclusions: bare `oil` and bare `power`
take no leaves — both tokens run through non-derivative
industry prose (oil-and-gas operations; power as capacity and
utility language) at a scale that would price the noise, not
the family; the crude-oil and electricity forms carry those
underlyings in composed form.

## Intake discipline

Lane 03's prose mining nominates further instrument names
into this same intake as they surface: a nomination lands as
an amendment to `pricing/vocabulary-intake.json` in these
forms (phrase leaf for the name; bare NEAR or flat cascade
against the type set), never as a parallel set, and counts on
the next fire. A name that duplicates a counted leaf is
refused at intake — the treasury locks and the `cp.com_*`
phrases are the standing examples of the check.
