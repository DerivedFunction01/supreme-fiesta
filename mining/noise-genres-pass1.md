# Pre-133 noise genre detectors — pass 1 (BRANCH-MODEL-SPEC §4)

Run `derivative-mining-noise133-20261130T230802Z` on local-main,
exit 0, instrument wall 26.9 s. Instrument
`mining/noise_genres_pre133.py`; data
`mining/noise-genres-pre133.json` (form inventory + the
per-filing genre map). Population: the held pre-2001 fixture
bodies — 464 store accessions read, 76 accession-exact in
gold. Detection is per filing body, keyed by accession; a
sentence matching a form marks the form and its genre.

## Findings

1. **Genre prevalence over the 464 held bodies**: SFAS 107
   fair-value boilerplate in 374 bodies (.806) — the genre is
   near-universal, as §4 states ("nearly every filing's
   fair-value footnote"); SFAS 130 comprehensive-income
   discussion in 265 (.571); SFAS 133 adoption prose in 133
   (.287).
2. **The carrying forms are the prose forms, not the standard
   citations.** Inside sfas107_fv: carrying_vs_fair 308 bodies,
   fv_of_instruments 242, category_naming 177 — the explicit
   SFAS 107 citation fires in only 4. Inside sfas133_adoption:
   the 133 standard-id and adoption frame carry 76–77 bodies,
   the effective-date sentence 35, the recently-issued header
   phrase 29. Inside sfas130_ci: the comprehensive-income
   phrase itself carries 265, the OCI frame 174, the citation
   41. A citation-only detector would miss the genres almost
   entire.
3. **The adoption window shows on schedule** in the
   gold-joined filings (FY1996–2000): sfas133_adoption bodies
   by fiscal year 1 / 2 / 3 / 9 / 7 — the genre arrives with
   the 1998–2001 window the spec names. sfas130_ci appears
   from FY1997 (10 bodies) ahead of its FY1998 effective date,
   early discussion under the loose forms; the split prices
   it, the inventory only reports it.
4. **Basis presence (the 76 gold-joined filings)**: filings
   with any ACTIVE_YE row (53): 107 in 49, 130 in 32, 133
   adoption in 18. INACTIVE-only filings (23): 107 in 15, 130
   in 16, 133 adoption in 4. These are presence counts on the
   map's face; the conditional rates — P(user | mention,
   genre present) against P(user | mention, genre absent),
   per class — are lane 13's pricing over this map joined
   with their mention leg, not this pass's numbers.

## Form inventory

| form | genre | bodies | sentences |
|---|---|---:|---:|
| f107.std_id | sfas107_fv | 4 | 7 |
| f107.fv_of_instruments | sfas107_fv | 242 | 437 |
| f107.category_naming | sfas107_fv | 177 | 350 |
| f107.carrying_vs_fair | sfas107_fv | 308 | 804 |
| f133.std_id | sfas133_adoption | 76 | 345 |
| f133.recently_issued | sfas133_adoption | 29 | 44 |
| f133.adoption_frame | sfas133_adoption | 77 | 173 |
| f133.effective_date | sfas133_adoption | 35 | 54 |
| f130.std_id | sfas130_ci | 41 | 98 |
| f130.ci_phrase | sfas130_ci | 265 | 1902 |
| f130.oci_frame | sfas130_ci | 174 | 940 |

Forms are seeded loose from acct-cik's standards taxonomy
(`defs/acct_std.py`: the register_standard ID forms for
107/130/133, the adoption-verb fragments, the recently-issued
construction) plus the era's prose as held; each form's
source is named in the data file. Everything enters loose
(R8); promotion is lane 13's split, not this inventory.

## Bounds and record

- The map's population is the fixture's held bodies; the
  register frame's 496 pre-2001 firm-year keys join at lane
  13 over their mention output and this map, accession-keyed
  as commissioned. 388 held bodies are not in gold — the map
  carries them with empty gold rows (their genre presence is
  corpus fact, usable for the router's later populations).
- Supersession record: a coordinator ruling briefly put the
  mention leg inside this run; the ruling was superseded at
  the coordinator's seat with its premise error named there,
  and the map of record is this pass — the commissioned
  build, genre presence only (genres, form hits, cik/fy,
  gold rows per accession). The extended build (master
  f8b3384) is reverted; the extended run's output is not the
  map of record wherever it lands. The mention leg runs as
  lane 13's commission at lane 02.
- Detectors are routers under construction (R2): nothing is
  adopted into the battery, and no usage verdict rests on a
  genre detection.
