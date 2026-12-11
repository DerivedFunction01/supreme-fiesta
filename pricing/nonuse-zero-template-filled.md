# Lane 11 — The zero templates, filled: all combos at anchor 2024, and the patterns they expose

Templates of record: `defs/template_definitions.py`
(NOTIONAL_SENTENCE_TEMPLATES, multi_year_time_prefixes) and
`defs/notional_definitions.py` (the amount-list rendering),
acct-cik-scout2/main/old/old2. Anchor year **2024** (prev 2023,
prev2 2022), December 31, instrument "interest rate swaps",
company "The Company", verb "held", connector "with notional
amounts totaling", nonzero values $250.0M (2024) / $180.0M (2023)
/ $120.0M (2022). Zero formats: **nil** / **zero** / **$0** — the
format is a free dimension, identical at every slot, so the grid
fills in `nil` and the format variants are stated once.

## The combo space

Dimensions: template family × date placement (date first / date
last) × year order in the time phrase (current-first /
chronological) × zero slot (first / middle / last / all) × zero
format (3). Comparative families: 2-year zero configs 3
(first, last, both), 3-year 4 (first, middle, last, all) →
(3 + 4) × 2 × 2 × 3 = **84 filled comparative forms**; single-value
1 × 2 × 3 = 6; plus the two verbal-zero families
(no_outstanding, no_prior_outstanding), which carry no zero
amount token at all. The grid below fills one canonical template
per family per slot; every other cell is that fill under a named
dimension flip.

## Filled grid

**A. Single value (summary form) — the tight geometry**
- A1 (date last): "The Company held interest rate swaps with
  notional amounts totaling **nil** at December 31, 2024."
- A2 (date first): "As of December 31, 2024, the aggregate
  notional amount of the interest rate swaps was **nil**."

**B. Comparative, 2-year, current-first, date last, respectively**
("…totaling {2024} and {2023} at December 31, 2024 and 2023, respectively")
- B1 zero first (= 2024): "…totaling **nil** and $180.0 million at
  December 31, 2024 and 2023, respectively."
- B2 zero last (= 2023): "…totaling $250.0 million and **nil** at
  December 31, 2024 and 2023, respectively."
- B3 zero both: "…totaling **nil** and **nil** at December 31,
  2024 and 2023, respectively."

**C. Comparative, 2-year, chronological, date last, respectively**
("…at December 31, 2023 and 2024, respectively" — values flip with the years)
- C1 zero first (= 2023): "…totaling **nil** and $250.0 million at
  December 31, 2023 and 2024, respectively."
- C2 zero last (= 2024): "…totaling $180.0 million and **nil** at
  December 31, 2023 and 2024, respectively."
- C3 zero both: as B3 with the year phrase flipped.

**D. Comparative, 3-year, current-first, date last, respectively**
("…totaling {2024}, {2023}, and {2022} at December 31, 2024, 2023, and 2022, respectively")
- D1 zero first (2024): "**nil**, $180.0 million, and $120.0 million…"
- D2 zero middle (2023): "$250.0 million, **nil**, and $120.0 million…"
- D3 zero last (2022): "$250.0 million, $180.0 million, and **nil**…"
- D4 zero all: "**nil**, **nil**, and **nil**…"
- Chronological flips (values and years both reverse) read as C:
  the 2024 zero moves to the last slot, the 2022 zero to the first.

**E. Date-first placements** — the same lists under a leading time
prefix: "At December 31, 2024 and 2023, respectively, the Company
held interest rate swaps totaling **nil** and $180.0 million."
Every B/C/D cell has an E twin; the list's internal order is
unchanged, but the sentence's anchors swap ends — the verb and
instrument now stand *after* the dates and *before* the values at
close range in both placements, while "respectively" moves with
the time phrase (leading in E, trailing in B–D).

**F. comparative_no_outstanding — the structural zero (no zero token)**
- "As of December 31, 2024, the Company held no outstanding
  interest rate swaps, compared with $180.0 million in the prior
  year." The current year's zero is carried by the negation +
  instrument; the only amount in the sentence is the *prior*
  year's. (The generator's own evidence fix states this outright:
  for this type the passed notional "is actually the previous
  year's notional. The current year's notional is zero.")

**G. comparative_no_prior_outstanding — the verbal zero, at the end**
- "…totaling $250.0 million at December 31, 2024, compared to
  **zero** in the previous year." / "…with an outstanding
  notional amount of $250.0 million, compared to **none** existing
  at 2023." The zero token stands after the current value,
  adjacent to the prior-year reference.

## The patterns the grid exposes

- **P1 — Year ordering (the named pattern).** Value order and
  year order are locked together by the time phrase (and by
  "respectively" where present). A zero's slot means nothing
  until the order is read: B1 and C2 are the same state (2024
  zero, book in 2023) at opposite slots; B2 and C1 are its mirror
  (new activity). Slot × order is the unit, never slot alone.
- **P2 — "Respectively" is optional.** 3 of 5 two-year and 3 of 4
  three-year prefixes carry it; the bare forms ("as of December
  31, 2024 and 2023"; "for the years ended…") bind by the time
  phrase alone. A respectively-only search misses the bare
  population; the anchor pair prices the respectively-carrying
  share.
- **P3 — Date first vs date last swaps the anchors' ends.** In
  date-last forms the tight anchor (verb + instrument) leads the
  values and "respectively" trails; in date-first forms the dates
  lead and the verb + instrument stand immediately before the
  values. Both geometries from the standing note appear *inside*
  the comparative family, not only across families.
- **P4 — Zero format is free.** nil / zero / $0 render identically
  at every slot; any slot search that fixes one format prices one
  third of the form. (Tranche 3 splits nil and zero; the $0 form
  rides the amount operand in the standing gen.zero_* probes.)
- **P5 — The middle slot is its own pattern.** Only 3-year lists
  have one: D2 is a **gap year** — zero in 2023 with a book on
  both sides (the generator's `instrument_history_has_gap`
  archetype, "a year with zero notional" mid-history). At the
  2024 anchor the class is ACTIVE with a hole; the middle zero is
  neither an exit nor an absence, and a search that reads any
  zero in the list as current-year will misprice it. Its NEAR
  signature is distinct: a zero at the *middle* distance from
  both anchors (~8–9 from "respectively": one value + one
  year-span in from the end).
- **P6 — The structural zero has no token (F).** The strongest
  current-year-zero form carries no zero amount at all: negation
  + instrument + a *nonzero prior amount in the same sentence*.
  The trap is amount-slot misattribution — reading the prior
  year's $180.0M as the current position (the error pass 2's
  probe priced). Its search form is the NU-2 family already
  fired (none/not × instrument), plus the discriminator that a
  nonzero amount stands in the same sentence scoped to the prior
  year.
- **P7 — The verbal zero carries its year tag (G).** "zero in the
  previous year" / "none existing at 2023": the zero token is
  adjacent to the prior-year reference, not to the value list's
  geometry. Pattern: zero NEAR previous/prior — an ACTIVE-side
  control population (new activity), and the cleanest slot
  signal in the grid because the year is stated at the zero
  itself.
- **P8 — All-slots zero is form (3), and it is rare by
  construction.** D4/B3 require the filer to state a comparative
  list for a class it holds in no presented year — most filers
  simply omit the class. The form-(3) population is therefore
  expected thin wherever it exists, which is a property of the
  form, not of the search.

## Search consequences (what changes in the tranches)

- P5 prices a new pair: the middle distance — `nil NEAR(9)
  respectively` and `zero NEAR(9) respectively` read the gap-year
  cell between the tranche's last-slot (10) and first-slot (20)
  spans; stated here as a tranche-4 candidate, fired on the
  standing form when the seat next authors a tranche.
- P7 prices a new pair: `zero NEAR(4) previous` (and `none
  NEAR(4) previous` in the verbal variant) — tranche-4 candidate.
- P1/P3 confirm the standing rule: orientations settle at the
  read leg from the year order and date position in the instance,
  never from the width. P2/P4/P6/P8 change no leaf — they price
  what the existing leaves' populations mean.
