# Mention x genre join — pre-2001 (executed at lane 13)

The two-artifact join over lane 02's mention run
(derivative-mention-pre2001-20261201T001658Z; mention-flags.jsonl,
2,380 records) and lane 03's genre map as built (pass 1,
mining/noise-genres-pre133.json at 7ed61444 — the file stands
absent from the current tree and was read from its commit for
this join). User := ACTIVE_YE; EXITED rows sit outside both
rates, as commissioned. Population: the 455 accession-distinct
filings covered by both artifacts and carrying gold heads (the
mention run held 476 bodies over 515 register keys; 39
accessions stand missing in the summary and price as
body-absent, never as mention-absent; 21 accessions serve two
(cik, fy) keys and key once on the accession side). Mention is
universal over held bodies for ir/fx/cp/eq (476/476 each), so
for those classes the operative contrast is genre within the
mentioned set; cr's thin battery mentions 79 and prices both
legs.

Rates — P(user | mention, genre present) vs P(user | mention,
genre absent), genre = any of the three noise genres (filing
level):
- ir: .443 (178/402) vs .286 (12/42) — delta +.157
- fx: .373 (152/408) vs .310 (13/42) — delta +.063
- cp: .550 (221/402) vs .333 (14/42) — delta +.217
- eq: .086 (35/409) vs .167 (7/42) — delta -.081
- cr: mention carries the leg entire — P(user | no mention)
  .000 over 380 gold rows (0 ACTIVE); mentioned and
  genre-present .123 (9/73); mentioned and genre-absent
  UNPRICED-thin (n=2, 0 ACTIVE).

Finding: the noise-genre burden split fails for ir, fx and cp.
Genre presence is associated with HIGHER user rates in all
three — the SFAS 107 / 130 / 133-adoption prose rides in the
statements of filers with financial-instrument complexity, not
in non-users' boilerplate, so a genre-present flag cannot price
a mention down in those classes. eq is the only class in the
expected (diluting) direction, and weakly, on a thin absent
cell. For cr the price is the mention leg itself: no pre-2001
gold ACTIVE lacks a battery mention, so the thin battery is a
clean negative screen for the era (a mention-absent pre-2001
body prices cr INACTIVE-side at the observed base), and among
the mentioned the genre split is nearly degenerate (73 of 75
mentioned gold rows are genre-present).
Caveats on the face: the genre-absent cells are thin (the same
42 filings across classes, genre being filing-level), so the
absent-side rates carry wide error; EXITED counts in the
genre-present cells (ir 11, fx 5, cp 11, eq 4, cr 0) sit outside
both rates by the commission's definition and are named here so
the alternative denominator is priced on the face.
