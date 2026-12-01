# Span containment — account (lane 13 verify measure (a))

Findings first. **The external claim does not reproduce in
this form: the ALL_CONTAINED bucket is empty.** On the batch
span population (422 filings carrying located spans; 356
priced on their packets, 66 without a body), every filing
whose class battery fires at all fires on both sides of its
span boundary — NOT_CONTAINED in every populated era × class
cell — or, rarely, only outside (OUTSIDE_ONLY, small and
INACTIVE-heavy). A span-restricted read therefore loses
mention mass from essentially every user filing; containment
is not a filing property on this population.

## Form

Span supply: the batch payload cache (18,511 payloads);
intervals located by token-subsequence search of each span
excerpt against the filing's body (14,815 of 15,149 excerpts
located, 97.8%). Bodies are the filings' packets — the text
the spans were cut from — tokenized whole (356 filings);
fixture stores as fallback under per-store caches (0 filings
needed them; 66 filings have no packet and no store body and
stand unpriced). Mentions: the class's battery operand
occurrences (`harvest/build_leaves.py`). Gold heads: the
register key (cik, fiscal_year, class), last row in file
order. Buckets per era × class in `span-containment.json`;
EXITED_YE filings carry outside-both rates only, per the
commission.

## Cells of record (P(user) within bucket)

pre-2001: ir NOT_CONTAINED 77A/120O P .391, OUTSIDE_ONLY
1A/1O; fx 73A/125O P .369; cp 95A/101O P .485 — the strongest
user share, still mixed-side; eq 20A/180O P .100.
fas133: ir 32A/46O P .410; fx 24A/52O P .316; cp 13A/67O
P .163; eq 4A/75O P .051 with OUTSIDE_ONLY 1A/7O.
fas161 / offsetting / asu cells are small and read the same
way (asu NOT_CONTAINED only, P ≤ .286). NO_MENTIONS filings
carry no battery mass by construction and are counted in the
data file per cell.

## Pass-1 defect, named

The first run's output was void and its readback branch
deleted: one body-text cache shared across the two fixture
stores cached the first store's misses and poisoned the
second store's lookups (1,694 of 1,727 keys bodiless), and
the population's bodies in any case sit in the packets, not
the fixture stores. The cured run above is the measure of
record.
