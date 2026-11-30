# Post-2001 fixture — account

**The fixture stands built: 450 bodies** at
`store/post2001/fixture.sqlite` (sha256
`9709ae242a69adb71344c5d2306f01fbd90e06057479ecdb4a3ed2aaa5cc464a`)
with its canonical processed companion
`store/post2001/processed.sqlite` (sha256
`82bdd7456593190fb13a2280e88bad14447d3401a1c523c29e60521718c50f15`,
texts(accession, body_sha256, text_zstd) via the one
cleaning path). Gold population: 469 distinct post-2001
accessions (dash-normalized) carrying 3,037 register rows.
Kept by era: fas133 193, fas161 152, offsetting 49, asu
56. The measured size is the held population's size —
450 against the pre-2001 set's 487 — reported as measured,
not targeted.

Reconciliation against the census: held 452 = kept 450 +
excluded 2. The 2 exclusions are screened with reasons,
never silent: 0001493152-23-007850 and
0001556593-22-000008 fail the filing-marker screen over
the first 1MB of every held document — carried in the
account's excluded list as specimens, not bodies.

**Missing: 17 accessions**, listed in
`mining/post2001-fixture-account.json` and routed to lane
02's capture. The list is scoped to this fixture's named
sources (lane 13's stream body stores + the edgar fixture
store) and says exactly that. One named exception:
0001354488-13-000337 (CIK 1007019 FY2012) stands in the
missing list while lane 13's seat holds its original 10-K
(primary document jva_10k.htm) in a store outside this
fixture's sources — probed at this seat: the accession is
absent from the stream stores in both written forms. Its
route is a store transfer, not an SEC capture.

Build history, on the record: the first settled build
(kept 382) screened per accession on the first-chosen
document and excluded 70 — two defects, both cured and
re-fired. (1) Selection is per DOCUMENT with a
primary-type preference (an accession's EX-13 exhibit
head carries no filing marker while its 10-K body passes;
specimen 7084-02). (2) The marker screen searched a 6,000
-byte head; full-submission bodies carry the primary
document deep in the file (specimen 37808-20: markers at
offset 813,051 of 8.8 MB), so the screen now searches the
first 1 MB — that cure alone moved asu from 3 kept to 56.
Two MSI fires died on the same upload drop
(seg3.sqlite, connection closed) and the settled fire ran
on hp-envy. Builder: `mining/build_post2001_fixture.py`;
per-accession detail: `mining/post2001-fixture-manifest.json`
(450 entries) and the account file above.

First consumers, as commissioned: the form-(a)
benchmark's post-2001 leg and the coverage census's
post-2001 bound re-run on this fixture — both previously
stated post-2001 as body-supply-bound; the bound is now
priced on held bodies.
