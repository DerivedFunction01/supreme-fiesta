# Prose corpus pass + mining legs — account (settled)

**Coverage, accession-exact: 246 of 889 gold accessions have
held bodies in the corpus (27.7%).** Bodies by source: 170
from the processed store, 76 from the raw pre-2001 fixture
store. Per era (bodies / gold accessions): pre2001 76/405,
fas133 54/197, fas161 40/161, offsetting 36/57, asu 40/69.
Missing: 643 accessions, named in
`mining/prose-coverage.json` (pre2001 329, fas133 143,
fas161 121, asu 29, offsetting 21) — routed to lane 02's
capture route. **Correction (lane 13, 2026-11-30): one of
the 643 is already held** — 1007019 FY2012 stands in the
missing list under an empty accession; the store carries
its original 10-K under accession 0001354488-13-000337
and the key stands read in the register. Coverage counts
it held from here: **247 of 889**, missing 642.

**Re-price on the corpus-completion tranche's landing
(lane 13 → lane 02, closed 2026-11-30): coverage 884 of
889.** The 642 fired rows carried 637 distinct (cik, fy)
keys — 5 rows were repeat keys — and all 637 stand held,
sha-verified at lane 02. The 5 keys still missing are the
duplicate-row keys' other side: each such key carries two
accessions in the register, a read side (held) and an
UNRESOLVED side (the same-year amendment/other filing),
and the UNRESOLVED side's body is the one not held:
712534 FY2010 acc 000071253412000056 (read side
-11-000012); 940944 FY2001 acc 0000940944-01-500072 (the
dashed written form of the read accession
000094094401500072 — one accession in two forms, standing
missing as an accession-keyed row); 49196 FY2005 acc
000095015206001400 (read side -35-06-001652); 1051627
FY2007 acc 000110465908034786 (read side -47-08-002766);
1327978 FY2007 acc 000110465908057994 (read side
-47-08-003564). Corpus: 12.3M tokens, vocabulary 50,328,
sha256 e7b7cf1e…; tokenization is the normalized +
light-inflection form of record.

**Correction to this seat's earlier gap account** (receipt
e6a31033): the claim that pre-2001 gold bodies were held
"for effectively the whole gold slice" conflated the
fixture store's 487 documents with gold coverage. The 487
are the fixture population; the accession-exact join prices
gold coverage at 76 of 405 pre-2001 accessions. The corpus
pass's join is the number of record.

**Mining legs** (`mining/prose-legs.json`, run
derivative-mining-proselegs-20261130T094405Z, rc=0, wall
296 s): gap enumeration inside fired NEAR windows, suffix
counting, per era × class pricing on the joined panel —
3,173 survivor candidates across 41 of 50 bases. The
survivor mass is B-side heavy, as the coverage census
priced (asu/B-cp 409, pre2001/B-cr 197, offsetting/B-cr
177); A-side survivors concentrate in ir (27–48 per era)
and pre-2001 (A-fx 140, A-cp 196). Nine bases emit zero
survivors (asu/A-cp, fas133/A-cp/A-cr/A-eq, fas161/A-cp/
A-cr/A-eq, offsetting/A-cr/A-eq) — the discovery cycle's
accounting check judges each against its degeneracy form;
a zero on a non-degenerate basis is a defect there, not a
quiet pass here.

**Starved-cell nominations**: the leg nominates 25 filings
for the cr cells (the all-era and asu sets coincide);
asu/cp, fas133/cr and fas161/eq nominate zero — no held
non-gold prose carries two or more surviving candidates of
those classes at strength. Nominations are draw candidates
under the selection-stratum discipline; blind reads decide.

The discovery cycle consumes this output as its generation
stock alongside the settled smoke's survivors; its first
(d) tranche is counted at lane 02 and staged at lane 13.
