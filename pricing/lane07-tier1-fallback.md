# Lane 07 — QUERY-TREE-PLAN tiered fallback pass, prose eras

Finding first: **no tier-1 price exists for either prose era.** The held
tier-1 pass (`pricing/tier1-pass-data.json`, 1,260 scored records) covers
only asu2017-12, fas161 and offsetting. The Campbell boolean — active
sometime in the year vs not — has never been priced pre-2001 or in
FY2001–2008, so the fallback the plan provides for (an era ships tier 1
where tier 2 cannot be priced at the bar) currently rests on no price in
the two eras where year-end anchoring is hardest. This record specifies
the pricing run; the pass discharges on its return, with the data file in
the held pass's own records form.

## Decision the price feeds

Per era × class, on one population (the era gold heads): where the
anchored tier-2 read (ACTIVE_YE) prices below the bar and the tier-1
boolean prices at the bar, that era × class ships tier 1 only
(QUERY-TREE-PLAN: "If Tier 2 cannot be priced at the bar in an era, that
era ships Tier 1 only"). The comparison is valid only with both tiers
priced on the same heads, so the run returns both outcomes per record —
the held records form already carries the shape: cik, fiscal_year, class,
era, gold state, tier1, table_any, prose.

## Run specified (to lane 02, venue/store side)

- Evaluate the adopted tree's tier-1 over the era hit sets for gold heads
  FY1996–2008, riding the era-grid machinery already staged for this
  lane's NEAR tranche-1 counts (era stock sits outside the standing grid).
- Return: records in `pricing/tier1-pass-data.json`'s exact form, era
  buckets named `pre2001` (FY<2001) and `fas133` (FY2001–2008), plus the
  tally keyed era|class|form and the population line (heads in eras,
  scored, not held, unresolved excluded) in the held pass's form.
- Coverage named in the return: held-body / held-hit-set coverage per era,
  as the prose corpus census priced it (76 pre-2001 + 54 fas133 gold
  bodies held of 405 + 197 accessions) — the price states its population,
  it does not silently generalize past it.

## What register-side work already establishes

- The gold bases the price reads against: `pricing/lane07-era-census.md`
  (per era × class state counts at the register of record; the register
  has grown since — the run's join is against the current register).
- The named suspect stands: pre-2001 anchoring is the weak side (prose
  pass 1's dated-position templates are occurrence-priced only, and their
  per-filing price rides the same lane-02 return cycle). If the tier-1
  price lands at bar pre-2001 while anchoring does not, pre-2001 ships
  tier 1 on this pass's price — that is the fallback working as planned,
  not a concession.
- Nothing ships on this record alone: the fallback ships only on the
  run's price, never silently (owed item, lane file).
