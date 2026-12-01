# Hit-count bands — account (lane 13 verify measure (b))

Findings first. **The distinct-leaf count screens at its
two ends and nowhere else.** On modern-era gold pairs
(fas161 + offsetting + asu by the counts' era; supports
ir 49, fx 80, cp 61, cr 79, eq 89 — specimen-grade in
several cells):

- **k = 1 is a near-perfect negative screen in every
  class**: P(ACTIVE_YE | exactly one distinct leaf fired)
  = 0.0 in ir (0/9), fx (0/20), cp (0/19), cr (0/56),
  eq (0/5) — 109 filings, zero users. A lone leaf firing
  is a mention-context event, and it prices BELOW the
  k = 0 band (no battery hits at all: P .130 ir, .136 fx,
  .066 cp, .018 cr, .101 eq).
- **k ≥ 9 is a strong positive screen**: ir .889 (8/9),
  fx 1.000 (16/16), cp 1.000 (5/5), cr .750 (3/4),
  eq .700 (7/10).
- The middle bands are class-shaped noise at these
  supports (ir rises early on tiny cells; fx is 0 through
  k = 7 and jumps at 9+; eq is flat .05–.20 until 9+).
  No monotone dose-response is claimed.

Bands are screen/routing evidence only, never filing
evidence, per the commission. Data: `band-pricing.json`
(bands k = 1..8 and 9+, fine bands 1 / 2–4 / 5–8 / 9–20 /
21+, and the k = 0 band, per class).

## The year cross-check (446 of 511)

The counts rows' `file_year` is the FILING year, not the
fiscal year: 446 of the 511 gold rows seen mismatch the
register's fiscal year, and every sampled mismatch is
exactly +1 (counts year = register fy + 1), the signature
of 10-Ks filed in the calendar year after their fiscal
year ends. Consequences, named rather than silently
preferred: era membership in the band table is by the
counts' filing-year era, so filings near an era boundary
carry the +1 shift (a register-fy-2008 filing filed in
2009 prices as fas161); the k = 0 band, which has no
counts row to carry an era, is counted on the register's
own era. The two era bases differ only at boundaries and
the direction of the shift is uniform; no band's end
finding turns on it (the k = 1 zero holds in every class
under either basis at these supports).

## Population note

Of 5,700 gold pairs, 511 carry a counts row at all (any
era): the counts population names filings some leaf fired
on, and the k = 0 band above is the complement within the
modern gold population (n 536–575 per class). The counts
store's 2,483,114 rows price the screen; they do not
extend the gold population.
