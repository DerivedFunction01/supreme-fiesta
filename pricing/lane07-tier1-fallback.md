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

## Priced (run returned 2026-11-30; data: pricing/lane07-tier1-fallback-data.json; pricer: pricing/lane07_tier1_price.py)

The run executed `pricing/tier1_score.py` unmodified in logic (the staged
table_vocab_score copy's era grid set to pre2001 = FY1996–2000, fas133 =
FY2001–2008 — the commission's era parameter), over a store built in-job
from the two corpus sqlites, sha-verified. Population of record: heads in
eras 4,470; scored 475 records (95 filings × 5 classes); not held 3,914;
unresolved excluded 81. Held bodies 130 over the run's 915 era accessions
(76 pre-2001 + 54 fas133). Gold USER_ANY = ACTIVE_YE ∪ EXITED_YE;
NOT_ACTIVE = INACTIVE. Bar: precision and recall both ≥ .90.

Tier-1 (table ∪ prose union) price per era × class — P / R (USER gold,
false fires on NOT_ACTIVE):

- pre2001 ir: .885 / .920 (25, 3) — near-bar: one false fire short on precision.
- pre2001 fx: 1.000 / 1.000 (24, 0) — AT BAR.
- pre2001 cp: .806 / .781 (32, 6) — below bar both sides.
- pre2001 cr: .417 / 1.000 (5, 7) — recall whole on a thin cell, precision fails.
- pre2001 eq: .692 / .900 (10, 4) — below bar on precision.
- fas133 ir: .900 / 1.000 (18, 2) — AT BAR.
- fas133 fx: .800 / .923 (13, 3) — below bar on precision.
- fas133 cp: 1.000 / .600 (5, 0) — below bar on recall (thin cell).
- fas133 cr: — / — (0 USER gold, 10 false fires) — no USER gold in the
  scored population; every fire is false. Unpriceable on recall, failing
  on precision.
- fas133 eq: .222 / .400 (5, 7) — far below bar.

Leg structure: in fas133 the table leg fires zero in every class (the
era's held bodies are processed texts carrying no table form the scorer
reads) — tier 1 in fas133 is the prose leg alone. In pre2001 the table leg
is a high-precision sliver inside the union (P 1.0 in ir/fx/eq at R
.08/.04/.40); the prose leg carries the union's price in both eras.

## Fallback decisions (per era × class)

- **pre2001 fx: SHIPS TIER 1.** Tier 1 prices at bar (1.000/1.000) on this
  population.
- **fas133 ir: SHIPS TIER 1.** Tier 1 prices at bar (.900/1.000), on the
  prose leg alone.
- **pre2001 ir: does not ship on this price** — .885 precision is below
  bar; named near-bar, the cell stays with tier-2/tier-3 work. A single
  false fire separates it from the bar; no rounding carries it over.
- **All other cells: the fallback ships nothing.** Tier 1 is below bar in
  pre2001 cp/cr/eq and fas133 fx/cp/eq; fas133 cr carries no USER gold in
  the scored population, so no fallback exists to price there — the cell
  stays with the hunt and the capture route, not with a tier.
