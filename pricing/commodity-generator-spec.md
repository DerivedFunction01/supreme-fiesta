# Commodity-name generator — specification (lane 14)

Findings first. The commodity vocabulary is generated from four
enumerable universes, never hand-listed: the hand list's boundary was
the author's recollection (17 names); the generator's boundary is its
sources, each statable as exhausted. The instrument is
`pricing/commodity_name_generator.py`; its output artifact is
`pricing/commodity-names-generated.json`, versioned by run; counts
fire at lane 02 in the standing counts form on the generated set,
ungated, and lane 13 stages survivors. First run: see the run report
section at the foot of this file.

## Sources

**A. Exchange catalogs.** The futures/options product catalogs are
closed, published lists. Captured as
`pricing/commodity-catalog-snapshot.json` (snapshot catalog-v1,
2026-12-01): the CME Group slate and product groups (CME/CBOT
agriculture, NYMEX energy, COMEX metals), the ICE Futures U.S. softs
and agriculture groups, ICE Futures Europe commodity groups, and ICE
Endex power/natural-gas groups, cross-checked against the closed
regulatory enumeration at 17 CFR Part 43 Appendix B. Product
variants, contract months, sizes, spreads and micro/mini forms
collapse to their underlying at name grain.
*Exhaustion:* the snapshot is exhausted when every product group in
the captured listings maps to at least one generated underlying or is
named a non-commodity group (interest rate, FX, equity, crypto) in
the run report. Refresh = re-capture the listings, re-derive, diff;
the diff is the snapshot's changelog.

**B. Corpus-mined nominations.** The fixture body stores
(`scratch/regbodies.sqlite`, `scratch/stream/seg1–3.sqlite`,
`store/pre2001/fixture.sqlite`) are mined for names standing in
commodity position: the 1–3 tokens immediately before a
derivative-type term (futures / forwards / swaps / options /
contracts), plus the "<type> on <name>" following form. A name is
nominated at ≥2 distinct bodies. Lane 03's mining seat remains the
nomination route for material outside these stores; its nominations
enter through this same generator's filter, never as a parallel set.
*Exhaustion:* the store set is finite and counted in the run report;
the leg is exhausted when every body in the named stores has been
mined at the stated threshold.

**C. Register specimens.** The same mining over the register's own
text — `register/knowns.csv` and every deposit's evidence — at ≥3
occurrences: every commodity named in a gold filing's own text.
*Exhaustion:* the register is a closed file set at run time; the leg
is exhausted when the whole set has been mined, and it grows only as
the register grows.

**D. Hit-return mining (owner amendment, 2026-12-01).** Lane 02's hit
stores are a mineable corpus in their own right: the stored
snippets/contexts of every query already run are mined the same way,
and fresh broad-form queries (a derivative-type term, the generic
commodity form) run for this purpose through lane 02's harvest form,
their returns mined identically. Provenance per name: the query whose
return surfaced it, the accession, the snippet. Every name this
source yields is attested in a live EFTS return — EFTS-reachable by
construction. *Exhaustion:* the stored-return leg is exhausted when
every text-bearing store has been mined; the fresh-query leg is
exhausted per query when its return set has been mined entire. The
**intersection of A and D is the highest-confidence stratum** and is
marked as such (`catalog+hit-return`) in the generated set; catalog
names hit-return mining never surfaces are still generated (catalog
exhaustion stands).
*Run1 finding:* the stored leg currently yields nothing — lane 02's
hit stores (the ~340 files under `scratch/efts-hits/` and
`store/efts/`) carry hit **metadata only** (leaf, form, cell, document
id, accession, CIKs, filer names); no store carries snippet or
context text. Source D therefore stands implemented and empty
against the present stores: it populates when the harvest retains
snippet text, or when the fresh broad-form queries run through lane
02's harvest form and their returns are mined before storage drops
the text. That routing is named in the run1 report to the
coordinator; the generator consumes either form unchanged.

**E. acct-cik register.** The supplier system's own commodity
register, re-traced by lane 03 (`mining/acct-cik-commodity-names.json`;
account `mining/acct-cik-commodity-trace.md`): acct-cik's `cp_regex`
COMMODITY_MAP — 288 entries + 2 dynamic builders (energy 18 bases,
metals 34 bases) — extracted to **372 canonical names** with
category, source and surface forms. A membership source like the
catalogs. *Exhaustion:* the register is closed by construction — it
is what the supplier's classifier carries, no more — and the
extractor's canonical count is checkable against the module import.
All 17 hand names are inside it (verified name-by-name in the trace,
surfaces included). Lane 03's attestation counts (every register name
NEAR(15) the derivative and hedging anchors, 10-K/10-Q 2001–2025)
price the register's filing reach at lane 03's seat; they stage
survivors, they do not gate generation.

## Filter (filter-v4, versioned in the generator)

- Function and generic tokens (the, of, and, designated, outstanding,
  financial, company, ...) never form names; neither do meta tokens
  (evidence, hits, zero, item, note, register, lane, ...), position
  words (written, purchased, sold, bought), calendar words, or any
  derivative-type token itself.
- A candidate carrying another risk class's head — interest, rate,
  currency, credit, equity, stock, bond, treasury, index, loan,
  mortgage, security, debt, dollar, fund, or a currency name (yen,
  zloty, peso, ...) — is refused as class-foreign: the generator
  prices the cp vocabulary only.
- Standing exclusions: bare `oil`, bare `power`, bare `gas` take no
  leaves (each runs through non-derivative industry prose at a scale
  that would price the noise); crude oil / electricity / natural gas
  composed forms carry those underlyings.
- A name from no source does not enter; every generated name carries
  its provenance (source, and per source the count or listing).
- **Generation rule:** a name generates iff a membership source
  attests it — a catalog listing (A), the acct-cik register (E), or a
  hit return (D). Mined counts (B, C) corroborate generated names; a
  mined-only candidate stands in the artifact's `nominations` array
  for lane 03's mining seat to verify against filing text, and
  composes no leaves. Lane 03's own corpus execution
  (`mining/commodity-nominations.json`, 937 bodies, 17,231 raw
  candidates) is the nomination source of record for the mined leg —
  same stores, richer provenance (specimens, accessions, era splits);
  its nomination-grade stratum is the 38 corpus candidates also in
  the acct-cik register, whose members generate via E in any case.
  The drafts that priced this rule: filter-v1 mined compressed byte
  soup (the fixture bodies are zstd-compressed) and let register
  prose generate (7,886 junk names); filter-v2 fixed the codec and
  demoted the register leg, and the corpus leg still produced 8,579
  candidates past threshold whose intersection with the register was
  headed by function vocabulary ("any", "expected", "management") —
  window mining's precision is structural, and curing it by stoplist
  would rebuild the hand list under another name. Membership-only
  generation (v3) plus the acct-cik register (v4) is the delivered
  form; the register's text is lane-authored evidence prose, and its
  meta-vocabulary is why source C nominates rather than generates.
- Corpus bodies are zstd-compressed in the fixture stores; the
  generator decompresses with the repo's own codec (zstandard), the
  same path as `mining/mine_pilot.py`.

## Composition (standing forms only)

Each generated name composes against the five derivative types
(futures, forwards, swaps, options, contracts) at NEAR(15), the
mined width the CR family priced at. Single-token names take bare
NEAR (`wheat NEAR(15) futures`); multi-word names take the flat
cascade off the head (final) token (`"natural gas" AND gas NEAR(15)
futures`) — no grouping parentheses anywhere, per the EFTS
mechanism rule. Era and persona splits are priced at transfer, not
assumed at generation. Leaf ids carry the generator's run
(`cp.gen_<name>_near_<type>`, source `commodity-generator-<run>`),
so a generated leaf never collides with a counted leaf; the intake
dedupe check applies unchanged at lane 02.

## Repeatability and the seed validation

Re-running the generator against a refreshed catalog snapshot or a
grown corpus/register/hit store yields a diff (names added, names
retired) against the previous generated artifact, printed in the run
report; the intake JSON is superseded by the generated artifact as
the set of record. The hand list's 17 names stand as the generator's
seed and first validation: any of the 17 the generator fails to
produce is a named generator gap with its cause, investigated, never
silently back-filled into the set.

## Run report — run1 (2026-12-01)

- **Generated set: 384 names, 1,910 leaves** (`pricing/commodity-
  names-generated.json`, run `run1`) — against the hand list's 17
  names / 85 leaves: a 22.6× name expansion, every name carrying its
  provenance. Composition: catalog 44 ∪ acct-cik register 372, overlap
  32; strata in the artifact: catalog 44 (each also register-carried
  or catalog-only as marked), acct-cik 340. Bare `gas` and bare `oil`
  stand in the set marked `excluded_at_composition` under the
  standing exclusion, composing no leaves (384 × 5 − 2 × 5 = 1,910);
  `power` is not a register or catalog name and does not arise.
- **Seed validation: 17/17 hand names produced, no gaps.** All 17
  generate on catalog membership (and all 17 stand in the acct-cik
  register per lane 03's trace). Two corpus-coverage facts, recorded
  not as gaps: lane 03's corpus execution does not nominate gasoline
  or coffee (neither stands in commodity position in the held gold
  corpus) — a property of the held corpus; both names generate on
  membership regardless. The hand list's "cattle" is the catalog
  underlying's filing name; the snapshot records the listed form
  (Live Cattle) in its groups.
- **Mined legs:** corpus 8,579 candidates past threshold (876 bodies,
  zstd-decoded), register-text 5,197; 12,971 mined-only candidates
  stand in the artifact as nominations, unverified, headed by
  function vocabulary — the measured basis for membership-only
  generation. Lane 03's nomination file (937 bodies, 17,231 raw
  candidates, 38-name nomination-grade stratum) is the nomination
  source of record; the two executions reconcile as the same leg over
  near-identical store sets.
- **Source D stands empty in run1:** 0 of 323 hit stores carry text
  (metadata only). It populates when lane 02's harvest retains
  snippet text, or when fresh broad-form queries run through lane
  02's harvest form and their returns are mined before storage drops
  the text; the generator consumes either form unchanged.
- **Source D probe verdict (lane 02, 2026-12-01):** the EFTS
  search-index return carries no text under the harvest's own
  request form — both broad forms return the standard envelope and
  `_source` is metadata only (no highlight, no snippet, no offsets).
  The fresh-query leg therefore cannot retain snippets from search
  returns. Disposition adopted at this seat: the snippet is cut from
  the hit documents through the standing Archives machinery (query +
  accession provenance unchanged, the generator's {snippet, leaf,
  adsh} input form unchanged); the harvest's document leg is bounded
  (broad forms × era years, hits capped per form) and priced by the
  commission at lane 02's seat. Source D populates on that delivery
  and the generator re-runs as run2.
- **Disposition:** the 1,910 leaves fire counts at lane 02 in the
  standing counts form, ungated; lane 13 stages survivors. Lane 03's
  attestation counts over the register names are in flight at lane
  03's seat and enter the staging account on landing; the CP
  substitution set of record at lane 03 re-substitutes
  deterministically on this set.
- **Draft history (disclosed):** filter-v1 (undelivered) mined
  compressed byte soup and let register prose generate — 7,886 junk
  names; filter-v2 fixed the codec and demoted the register leg —
  corpus generation still flooded; filter-v3 closed mined generation;
  filter-v4 (delivered) adds the acct-cik register as the second
  membership source.
