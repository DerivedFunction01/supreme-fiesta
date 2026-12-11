# EFTS document-grain probe — verdict (lane 02)

Commission: coordinator 2026-11-29 (owner's question) — does
EFTS care whether a hit is in the primary or an exhibit; is
EX-13 a counting problem or only a reading problem? Runs of
record on local-main: `derivative-efts-grain-20261130T025228Z`
(round 1) and `derivative-efts-grain-20261130T025347Z`
(round 2), both exit 0; full per-query JSON in the round-2
run's directory (`grain-results.json`).

## Design

Specimens: three delegating filings whose primaries are stubs
and whose exhibits are held at this seat — 1069533 FY2009
(EX-13 of 0001193125-09-253667), 91419 FY2009 (EX-13 of
0000950123-09-017972), 39092 FY2010 (EX-13.1 of
0000950123-10-061549). Primaries captured fresh for phrase
verification (146–245 KB stubs). Per specimen: two 6-word
phrases occurring **only** in the exhibit (verified against the
primary's text), each queried (a) under `forms=10-K`, (b) under
`forms=EX-13`, (u) unfiltered — all CIK-pinned — plus (c) one
primary-only phrase under `forms=10-K` as the positive control.
Query form: `GET efts.sec.gov/LATEST/search-index?q="<phrase>"
&ciks=<padded>[&forms=<form>]`. Round 1's extraction carried
HTML entities and filename tokens into two specimens' phrases
(their zeroes are void and are not evidence); round 2 decoded
entities, excluded filename/header grams, and read the returned
hits' own `_source` — the decisive instrument.

## Results (round 2, uniform across all three specimens)

- **(a) Exhibit-only phrase under forms=10-K: specimen hit on
  6 of 6 phrases.** Where the returned page lists the specimen's
  own hit, its `_source` is the **exhibit document itself** —
  e.g. id `0000950123-10-061549:h73755exv13w1.htm`, **form
  "10-K", file_type "EX-13.1"**; id
  `0001193125-09-253667:dex13.htm`, **form "10-K", file_type
  "EX-13"**.
- **(b) The same phrases under forms=EX-13: total 0 on 6 of 6.**
  That query puts an exhibit type in the form dimension — a null
  by construction. EX-13 is a document type (the file_type
  dimension), not a form; no exhibit of a 10-K filing can answer
  to it.
- **(u) Unfiltered: hits**, with the same tagging — `form`
  carries the filing's form, `file_type` the document's own
  type.
- **(c) Primary-only phrases under forms=10-K: specimen hits**
  (totals 26, 20, 1) — the positive controls pass.

## Verdict

**The EFTS forms filter is filing-grained.** EFTS indexes
documents individually but tags each with its filing's form;
the `forms` filter matches the filing form, not the document's
type. Consequences, in the commission's terms:

1. **EX-13 is a counting problem, not only a reading problem.**
   10-K (and 10-Q) counts and hits include exhibit-only text
   wherever the exhibit is the sole carrier — the contamination
   is real, in exactly the overlap census's population form
   (sole-carrier sentences returning under the primary's form).
2. **No forms= query retrieves exhibits of 10-K filings as
   exhibits.** `forms=EX-13` puts a document type in the form
   dimension and returns only the thin population of documents
   whose *filing* form the index records under that string; the
   counts' EX-13 cells measure that standalone population,
   while the exhibit text of ordinary filings already sits
   inside the 10-K / 10-Q cells, tagged file_type EX-13. The
   three-set partition double-counts nothing, but its EX-13
   label does not mean exhibit text.
3. **The hit store can separate the grains after the fact:**
   hits carry document ids naming the exhibit file, so an
   exhibit-borne subset is derivable per hit — the register
   (lane 13) decides whether any counted population carries an
   exhibit-contamination caveat, and lane 09's span construction
   over delegating primaries is affected exactly as routed: a
   10-K hit may be exhibit-borne, and its document id is what
   distinguishes it.
