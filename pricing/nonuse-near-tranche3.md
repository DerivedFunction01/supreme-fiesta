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

## Yield

Reported per tranche as lane 02's two-condition return lands
(counts by year + hit sets in `store/efts` in scoreable form).
**Tranche 3 yield stands open** with the ask fired alongside this
record.
