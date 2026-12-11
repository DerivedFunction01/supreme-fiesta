# A5 docform-branch prevalence pricing (lane 03, 2026-12-04)

Priced on lane 02's delivered derivation (azure shard entire,
cured instrument at lane-03/a5-cure @ a2a09f67): merged output
`mining/docform-branch.jsonl` (1,874 rows) + `mining/docform-
missing.json` (5,301 decided accessions, no banked body).

## Findings

- Coverage: 1,874 of 7,175 decided accessions derived (26.1%).
  The 5,301 missing are a banked-body gap, not an instrument
  gap; every prevalence below is prevalence **in the banked
  stock**, and the banked stock skews early (captures), so no
  figure here extrapolates to the missing stock without a
  missingness assumption. None is made.
- Branch prevalence among the 1,874 derived rows:
  none 1,145 (61.1%) · B2 705 (37.6%) · B1 8 (0.43%) ·
  B1+B2 16 (0.85%). Any-B1: 24 rows (1.28%). Any-B2: 721
  (38.5%).
- **B1 is era-bound**: all 24 any-B1 rows sit in fiscal years
  1996–2000 (1996: 8, 1997: 2, 1998: 3, 1999: 5, 2000: 6);
  zero B1 in any derived row from fy2001 on. B1's register
  value is confined to the pre-2001 stratum.
- **B2 is era-flat**: present in every era 1993–2025 at
  roughly a quarter to two-fifths of each year's derived
  rows, no trend break. B2 is the live branch of the pair.

## Priced consequence

- docform.branch earns its register place through B2
  (38.5% of banked decided stock, all eras) — the field is
  worth populating register-wide as lane 13 merges it.
- B1 is priced as a **pre-2001 stratum marker**, not a
  general branch: downstream consumers should read any-B1
  as an era signal (fy≤2000 filing practice), and no
  instrument or model budget should be spent chasing B1
  prevalence in the modern stock — its measured modern
  prevalence is zero in 1,874 rows.
- The binding uncertainty is the 5,301-accession body gap,
  not branch semantics: closing it is a capture/banking
  programme (lane 02's store), and this pricing should be
  re-taken on the enlarged banked stock when the local
  shard's agreement leg and further captures land.
