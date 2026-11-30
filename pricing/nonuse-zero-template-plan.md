# Lane 11 — The zero template, found; and the plan to search for the zero value

Findings first. The template is in the old generator:
`acct-cik-scout2/main/old/old2/defs/notional_definitions.py`,
`NotionalSentence.build()`, fed by `generator2.py`'s archetype
parameter `zero_notional_format ∈ {nil, zero, amount}`. A
comparative sentence renders its values as one ordered list,
**current year first**: three-year
`"{current}, {prev}, and {prev2}"`, two-year
`"{current} and {prev}"`. A zero therefore sits in exactly the
positions the owner named — it is either the **first value** in
the template (the current year's zero, values after it) or the
**last value** (the earliest year's zero), or it fills every slot.
`_format_single_notional` (`defs/function_definitions.py`) renders
a zero amount as the word `nil`, the word `zero`, or the amount
form ($0 / 0-scaled) per the archetype. The generator's sentence
types name the cases outright: `comparative_no_outstanding`
(current zero, prior value held), `comparative_no_prior_outstanding`
(current value, prior zero), `comparative` (the general form).

## Provenance of the template basis (owner, 2026-11-30)

The generator is the owner's own knowledge of filings, mirrored
as templates and augmented with synonyms — it is not a synthetic
invention, which is why its geometries price real prose. Two
standing notes ride with it: **currency swaps are fx** (the
instrument slot's class for the currency-swap phrasings is fx;
an ir grounding for such a contract is the R-B1 construction
question, never the phrasing's own class), and the generator
stands as the programme's EFTS-inspiration source — any lane
needing an EFTS form's basis can work from it, as this lane's
tranches did.

## The slot rule (what each position prices)

- **First value zero, later values nonzero** — the book existed
  and the current year is zero: the comparative-disappearance
  shape, pass 3's S3 population on the EXITED boundary, now with
  its prose form named. Not form (3).
- **Every value zero** — the class zeroed across all period
  columns the sentence presents: form (3), the year-comparison
  genuine-zero candidate pass 2 left untested for want of a
  specimen.
- **Last value zero only** — no prior outstanding, activity since:
  an ACTIVE-side shape by construction, and the plan's control —
  if this population does not come back ~all ACTIVE against gold,
  the slot reading is wrong and the pass says so.

## The search plan (corrected, owner 2026-11-30)

The search is a NEAR search, not a body parse. The first statement
of this plan — that EFTS cannot express a value's position — was
wrong: NEAR has the correct proximity, taken from the template
itself. The template fixes the token distance between the value
context and each slot (a word-form zero is one token; an amount
runs ~2 tokens; a separator is one; the descriptor + connector
run ~3), so a NEAR width chosen at a slot's distance *is* the
slot test. And the zero's end depends on the order of the years
in the template instance — current-first in the generator's
rendering, chronological (current-last) in the prose comparative
form — so the pairs run in both orientations: a tight width at
the first slot's distance and the full-list width at the last
slot's, with zero×zero pairs at the adjacent-slot width for the
all-slots form. The leaves are tranche 3
(`pricing/nonuse-near-tranche3.md`), fired to lane 02 in the
standing two-condition form; the widths are hypotheses the counts
price, like every width in the programme. The body-side pass
below survives only as the verification leg — specimens the NEAR
return surfaces are read and priced against gold in pass 2's
venue form, its probe script extended with the slot parser:

1. **Population**: the held bodies (regbodies 222 + `store/filings`),
   one venue run on a light venue; no VM compute.
2. **Matcher**: a sentence (or table row) carrying a class
   instrument term and a comparative amount list — two or three
   amount tokens joined in the template's order (`, ` … `, and `;
   ` and `) — each amount classified zero-form (`nil`, `zero`,
   $0 / 0-numeric, dash, `none`) or nonzero. A lone zero amount in
   a class sentence records as form (1), whose verdict already
   stands (R-B3 v2); it is counted for the split, not re-priced.
3. **Classification**: by zero slot — first-only / all-slots /
   last-only — per risk class, exactly the cells above.
4. **Pricing**: each cell priced against register gold heads
   (state distribution per class × slot), the last-only cell read
   first as the control on the slot rule itself.
5. **Specimens**: every all-slots-zero (form 3) hit is deposited
   as a specimen for lane 13 — the population tranche 2's stage
   split prices in its form-(3) cell, and the specimen set pass 2
   named and lacked.

Yield and prices append to this record when the run lands; the
pass is a priced follow-on under the lane's waiting tree, fired
when the seat next works step 3 or on the coordinator's word.
