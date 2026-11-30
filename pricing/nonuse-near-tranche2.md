# Lane 11 — NU NEAR tranche 2: the zero/nil and immaterial pairs

Findings first. Both families are in this lane's scope and both
were left out of tranche 1 on a read-side judgment that the
stage-scoring doctrine overrides. ZERO is named in the lane's
commission, and its read-side price stands as **R-B3 v2**: a
filer-stated zero is not INACTIVE evidence — ZERO does not join the
non-use forms. Immaterial stands under **R-D7** (amount size never
decides: "not material" prices an existing amount) and lane 03's
source-check guard (acct-cik's IMMATERIAL_REGEXES price a
held-but-trivial position, never non-use, and stay out of any
non-use cascade). Tranche 1 excluded both families because, as
spotters, they are disproven. But the tranche programme's purpose
is the decision model's response over the hit population — the
same basis on which tranche 1 carried NU-1's denial pairs despite
NU-1X's loose price — and a disproven spotter is not a disproven
feature. This tranche therefore tests the two families' NEAR pairs
with their read-side verdicts attached as the named expectation
the stage's response is measured against. The guard is untouched:
nothing here enters a non-use cascade; these are scoring-population
leaves, role evidence for the stage leg only.

What already stands counted, and is not re-asked: the
`gen.zero_*` tag-template probes pair none/nil/0 with "fair value"
and `notional` only. The outstanding and instrument-noun pairings —
the forms' actual anchors in filing text — are uncounted, as are
all immaterial pairings (no immaterial leaf exists in the set).

## The tranche (build_leaves tuple form, for lane 02's merge)

```python
# ---- NU NEAR tranche 2 (lane 11; source "lane11-near-t2")
("gen.nu_zero_outstanding", "gen", "near", "0 NEAR(10) outstanding", "lane11-near-t2", "evidence"),
("gen.nu_nil_outstanding", "gen", "near", "nil NEAR(10) outstanding", "lane11-near-t2", "evidence"),
("ir.nu_zero_swaps", "ir", "near", "0 NEAR(10) swaps", "lane11-near-t2", "evidence"),
("ir.nu_nil_swaps", "ir", "near", "nil NEAR(10) swaps", "lane11-near-t2", "evidence"),
("gen.nu_nil_derivatives", "gen", "near", "nil NEAR(10) derivatives", "lane11-near-t2", "evidence"),
("gen.nu_immaterial_derivatives", "gen", "near", "immaterial NEAR(10) derivatives", "lane11-near-t2", "evidence"),
("ir.nu_immaterial_swaps", "ir", "near", "immaterial NEAR(10) swaps", "lane11-near-t2", "evidence"),
("gen.nu_material_outstanding", "gen", "near", "material NEAR(10) outstanding", "lane11-near-t2", "evidence"),
("gen.nu_not_material", "gen", "near", "not NEAR(6) material", "lane11-near-t2", "evidence"),
```

9 leaves: gen 6, ir 3. The `0` operand is precedented in the
standing set (`gen.zero_fv_0`); its expressibility at the new
pairings is priced by the count pass like every operand in the
programme.

## The zero statement's three forms (owner, 2026-11-30 — all respectively included)

A filer-stated zero surfaces in exactly three forms, and the
family's scope covers each: **(1) one value** — a single stated
zero figure (pass 2's Z-A amount-slot form); **(2) a list** — zeros
carried across a table's line items (pass 2's Z-B form); **(3) a
year comparison** — the class's row zeroed across the period
columns a table presents. Pass 2 rejected forms (1) and (2) at
sentence/line scope (R-B3 v2) and named form (3) as the one shape
it did not reject: a zero/dash for the class across **all** period
columns would be genuine zero evidence, and no specimen in the
held bodies carried it cleanly, so it stood untested. The stage
scoring of this tranche's zero/nil hit sets therefore splits by
form — one value / list / year comparison — rather than pricing
the population pooled: forms (1)–(2) carry the R-B3 v2 expectation
below, and form (3) is scored as its own cell, the unrejected shape
finally priced. A current-column zero beside a nonzero prior-year
column is not form (3) — it is the comparative-disappearance shape
pass 3 priced on the EXITED boundary (S3), and scores there.

## Named expectations (the read-side verdicts the stage response is measured against)

- **Zero/nil pairs (R-B3 v2):** the population is expected to price
  held-but-stated-zero — filings stating a zero balance over a book
  that exists — so a stage response reading these spans as INACTIVE
  evidence would contradict the register's priced verdict and is
  the result to watch for; a null or ACTIVE-leaning response
  confirms the read-side price at EFTS scope.
- **Immaterial/material pairs (R-D7):** the population prices an
  existing amount ("did not have material outstanding positions"
  is the specimen shape — an amount statement, corrected at entry
  in the 17797 FY2000 cp cell). Expected ACTIVE-leaning or null;
  an INACTIVE-leaning response would re-open the amount-as-absence
  defect the rule closed.

## Yield — counts condition (lane 02 return, 2026-11-30)

Counts merged into the master (617 leaves, lane 02 commit
effe84a); the hits phase died in the EFTS HTTP 500 window
(~12:29Z) and is re-fired (…T131032Z) — the hits condition
stands open on that terminal record. Counts (10-K / 10-Q /
EX-13):

- `gen.nu_zero_outstanding` 34,666 / 63,138 / 0 — the `0`
  operand fires massively, ~11× the nil population at the same
  anchor.
- `gen.nu_nil_outstanding` 3,184 / 6,397 / 0.
- `ir.nu_zero_swaps` 963 / 2,144 / 0; `ir.nu_nil_swaps` 89 / 187
  / 0 — the same ~11× ratio at the swaps anchor: the numeric
  zero form dominates the word form wherever both are leafed.
- `gen.nu_nil_derivatives` 134 / 221 / 0 — thin.
- Immaterial family: `gen.nu_immaterial_derivatives` 1,188 /
  1,992 / 0; `ir.nu_immaterial_swaps` 437 / 834 / 0 — real,
  modest populations, scored under the R-D7 expectation when
  the hit sets land.
- `gen.nu_material_outstanding` 19,291 / 27,660 / 0 — the
  material × outstanding population is large (the ACTIVE-side
  frame, as priced).
- `gen.nu_not_material` 248,877 / 250,000 / 0 — floods as
  priced; the 10-Q cell sits at the battery's 250,000 cap and
  reads as a floor, not a count. Expressible, unseparating at
  this width: its separation is entirely the read leg's.
- The EX-13 column is zero on every leaf: these populations are
  10-K/10-Q phenomena inside the battery's form scope.

*Retroactive anchor rule (SPEC §7, owner 2026-11-30): of this
tranche's 9 leaves, the four unanchored ones
(`gen.nu_zero_outstanding`, `gen.nu_nil_outstanding`,
`gen.nu_material_outstanding`, `gen.nu_not_material`) stand
unmarked by the correction at ea962992 — their counts above are
corpus measures and their hit sets are excluded from the nonuse
scoring population. The tranche's anchored leaves (the
instrument pairs, the immaterial × instrument pairs,
`gen.nu_nil_derivatives`) stand as counted.*

## Yield

Reported per tranche as lane 02's two-condition return lands
(counts by year + hit sets in `store/efts` in scoreable form), then
the stage's scored readings against the expectations above.
**Tranche 2 yield stands open** with the ask fired alongside this
record.
