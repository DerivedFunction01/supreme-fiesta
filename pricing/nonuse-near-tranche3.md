# Lane 11 — NU NEAR tranche 3: the zero-slot pairs, widths from the template

Findings first. The zero search runs as NEAR, with its widths
taken from the template of record (the old generator's
`NotionalSentence.build()`; plan and slot rule at
`pricing/nonuse-zero-template-plan.md`, as corrected). A
comparative value list renders its amounts in year order — the
current year's zero is either the **first value** or the **last
value** depending on the order of the years in the instance — and
the template fixes each slot's token distance from the value
context: a word-form zero (`nil` / `zero`) is one token, an amount
runs ~2 tokens, a separator one, the descriptor + connector ~3.
A NEAR width set at a slot's distance is therefore the slot test:
tight widths select the near end of the list, the full-list width
selects the far end, and zero×zero at the adjacent-slot width
(~4) selects lists carrying two zero slots — the all-slots form
(3) among them. The `0` operand stays out of the slot pairs (it
is already counted in the `gen.zero_*` probes and floods at tight
widths); the word forms are the discriminative operands.

## The tranche (build_leaves tuple form, for lane 02's merge)

```python
# ---- NU NEAR tranche 3 (lane 11; source "lane11-near-t3")
("gen.nu_nil_notional_first", "gen", "near", "nil NEAR(5) notional", "lane11-near-t3", "evidence"),
("gen.nu_zero_notional_first", "gen", "near", "zero NEAR(5) notional", "lane11-near-t3", "evidence"),
("gen.nu_nil_notional_last", "gen", "near", "nil NEAR(12) notional", "lane11-near-t3", "evidence"),
("gen.nu_zero_notional_last", "gen", "near", "zero NEAR(12) notional", "lane11-near-t3", "evidence"),
("ir.nu_nil_swaps_first", "ir", "near", "nil NEAR(8) swaps", "lane11-near-t3", "evidence"),
("ir.nu_nil_swaps_last", "ir", "near", "nil NEAR(14) swaps", "lane11-near-t3", "evidence"),
("gen.nu_nil_nil", "gen", "near", "nil NEAR(4) nil", "lane11-near-t3", "evidence"),
("gen.nu_zero_zero", "gen", "near", "zero NEAR(4) zero", "lane11-near-t3", "evidence"),
```

8 leaves: gen 6, ir 2. Width derivation, stated so the counts can
price it: first-slot leaves sit at the descriptor distance (5
from `notional`; 8 from the instrument noun, which stands before
the descriptor); last-slot leaves at the three-value span (12
from the descriptor; 14 from the instrument noun); the zero×zero
pairs at the adjacent-slot distance (4). A width that does not
separate — first and last returning the same population — is a
yield result and is reported as such.

## What the return prices

Per leaf, against gold: the first-slot population is the
comparative-disappearance shape when the zero is the current
year's (EXITED boundary) and the new-activity shape when the
order runs the other way — the two orientations are separated at
the read leg, not assumed from the width; the all-slots pairs'
population is form (3)'s specimen set, deposited at lane 13 as
the plan routes it; the last-only population remains the slot
rule's ACTIVE-side control.

## Addendum — "respectively" is an anchor as well (owner, 2026-11-30)

The comparative template carries a second, trailing anchor:
`respectively`, standing immediately after the year list, is the
token that binds the value list to the years in order. The list is
therefore bracketed — the value context before it, `respectively`
after the years — and the slot reads from the trailing side too:
the last value sits a year-list span (~8–10 tokens: "at December
31, {year} and {year}, respectively") from the anchor, and the
first value sits that span plus the value-list span (~20) away.
Five leaves join the tranche on the same terms:

```python
("gen.nu_nil_respectively_last", "gen", "near", "nil NEAR(10) respectively", "lane11-near-t3", "evidence"),
("gen.nu_zero_respectively_last", "gen", "near", "zero NEAR(10) respectively", "lane11-near-t3", "evidence"),
("gen.nu_nil_respectively_first", "gen", "near", "nil NEAR(20) respectively", "lane11-near-t3", "evidence"),
("gen.nu_zero_respectively_first", "gen", "near", "zero NEAR(20) respectively", "lane11-near-t3", "evidence"),
("gen.nu_respectively_notional", "gen", "near", "respectively NEAR(15) notional", "lane11-near-t3", "evidence"),
```

The last leaf is the comparative population's own anchor pair —
the population the slot widths then split. Tranche total: 13
leaves.

## The two search geometries (owner, 2026-11-30)

The zero is found in one of two geometries, and the return is
read against them, not pooled:

- **Tight gap at the verb and instrument.** The single-value zero
  statement is a tight construction — the zero sits within a few
  tokens of the verb and the instrument term ("… swaps was nil").
  The tranche's first-slot leaves price this geometry: their
  widths were derived as instrument → descriptor → value, a span
  that already runs through the verb, so the tight-gap population
  is the first-slot population read at its tight end.
- **At the end, near "respectively".** The comparative-list zero
  sits at the list's end near the trailing anchor. Which end is
  the current year's depends on **date first or date last**: with
  the dates named after the values ("… $X and $Y at December 31,
  {year} and {year}, respectively") the current year's value
  stands nearest the anchor in the current-first order and
  farthest in the chronological; with the dates named first, the
  year span precedes the values and the distances invert. The
  respectively-side leaves therefore price both spans (10 and 20)
  and the orientation is settled at the read leg from the date
  position, never assumed from the width — the same rule the
  leading side carries.

## Yield — discharged in both conditions (lane 02 return, 2026-11-30)

Counts merged (master 648 leaves, lane 02 commit 62a74ea); hit
sets landed per leaf in `store/efts/derivative-efts-counts-nu11t3/`
(13 files + sha256 manifest; 502,586 hits verified against the
run's final progress record). Counts (10-K / 10-Q / EX-13):

- Slot pairs: `nil_notional_first` 66 / 90 / 0,
  `zero_notional_first` 258 / 509 / 0, `nil_notional_last` 133 /
  192 / 0, `zero_notional_last` 534 / 1,045 / 0,
  `ir.nu_nil_swaps_first` 75 / 159 / 0, `ir.nu_nil_swaps_last`
  120 / 237 / 0. The last-width population runs ~2× the
  first-width at every anchor — the widths **nest** (a NEAR(12)
  set contains its NEAR(5) subset by construction), they do not
  partition. The EFTS-leg slot signal is therefore the set
  difference (last minus first), and the slot itself is settled
  at the read leg from the spans — the smoke record's conclusion,
  now priced at corpus scale.
- Adjacent pairs: `gen.nu_nil_nil` 16,876 / 31,632 / 0;
  `gen.nu_zero_zero` 125,229 / 192,882 / 0 — far larger than the
  prose comparative population, because the adjacent-zero shape
  is also the **table** shape (rows of nil / 0 columns). The
  form-(3) specimen routing works from this landed set; the
  prose all-slots cell is expected thin inside it (pattern P8),
  and specimens deposit at lane 13 as reads surface them.
- The respectively five: `nil_respectively_last` 5,423 / 10,475
  / 0; `zero_respectively_last` 10,695 / 17,198 / 0;
  `nil_respectively_first` 6,281 / 12,826 / 0;
  `zero_respectively_first` 14,867 / 25,061 / 0;
  `respectively_notional` 10,162 / 19,124 / 0. Real populations
  at scale; the width-20 sets run 1.2–1.4× the width-10 sets —
  nested again, the difference set carrying the far-slot
  population, orientation settled at the read leg per the
  geometry note.
- EX-13 is zero on all 13 leaves, as in tranches 2 and 4.

*Retroactive anchor rule (SPEC §7, owner 2026-11-30): of this
tranche's 13 leaves, the six unanchored ones (the adjacent pairs
and the four zero/nil × respectively pairs) stand unmarked by
the correction at ea962992 — their counts are corpus measures
and their hit sets are excluded from the nonuse scoring
population. The tranche's discharge stands on its seven anchored
leaves (the notional and swaps pairs, respectively_notional).*

## Yield

Reported per tranche as lane 02's two-condition return lands
(counts by year + hit sets in `store/efts` in scoreable form).
**Tranche 3 yield stands open** with the ask fired alongside this
record.
