# CR instrument-form supply — for lane 13's satisfaction account (lane 14)

Joinable supply at instrument-form grain, from this lane's CR
passes. Basis: the pass-2 venue run of record
(`derivative-cr-pass2-20261129-20261129T121928Z`, local-main,
exit 0), script `pricing/cr_pass2.py`, results
`pricing/cr-pass2-results.json`, over the 222-accession CR
register basis (13 ACTIVE_YE / 200 INACTIVE / 9 UNRESOLVED,
accession-keyed). Counts are gold specimens (ACTIVE_YE filings
whose body carries the form) and INACTIVE fires on the same
basis. Post-basis read additions are named separately, with
their entry status. Form families are this lane's pass
groupings; leaf names are the results file's.

## Gold specimens per form

| form family | gold specimens | INACTIVE fires | first priced / surfaced |
|---|---|---|---|
| credit derivatives (phrase leaf) | 9 | 0 | pass 1 (battery form); the class's workhorse — pre-133 5, FAS 161 2, offsetting 1, ASU 1 |
| credit protection (phrase) | 6 | 0 | pass 2 profile — a post-2008 form on this basis (FAS 161 2, offsetting 2, ASU 2; pre-133 0) |
| participations — family form `P_general` | 5 | 0 | **pass 2** — the class's first recall price; FAS 161 2, offsetting 1, ASU 2; no pre-133 or FAS 133 specimen |
| participations — RPA phrase | 3 | 0 | pass 2 (offsetting 1, ASU 2) |
| participations — participation NEAR30 credit protection | 4 | 0 | pass 2 — the family's cleanest conjunction |
| participations — participation NEAR30 swap | 4 | 0 | pass 2 |
| participations — swap participation (phrase) | 1 | 0 | pass 2 (FAS 161) |
| participations — swap guarantee (phrase) | 1 | 0 | pass 2 (WSFS FY2010 — the guarantee form outside every NEAR window; the family's decisive disjunct) |
| CDS phrase ("credit default swap") | 3 | 2 | pass 1; era-split priced pass 2 |
| credit default (bare phrase) | 3 | 3 | pass 1 |
| CDS NEAR20 notional / fair-value anchors | 2 / 2 | 0 / 0 | pass 2 combination pricing |
| credit-linked note | 3 | 0 | pass 2 profile (pre-133 2, offsetting 1) |
| protection role (phrase) | 2 | 0 | pass 2 |
| credit event (phrase) | 2 | 1 | pass 2 |
| first to default | 1 | 0 | pass 2 (FAS 161) — thinnest live basket form |
| CDX (named index) | 1 | 1 | pass 2 |
| iTraxx (named index) | 1 | 0 | pass 2 |
| CMBX (named index) | 1 | 1 | pass 2 (ASU — Annaly FY2020; the INACTIVE fire is the offsetting-era stated-practice specimen) |
| reference entity | 1 | 0 | pass 2 (FAS 161) |
| total return swap (cr-space form) | 1 | 2 | pass 2 (ASU) |
| CDS acronym | 1 | 3 | pass 1 — era-split: its pre-133 fires are 0 gold / 3 INACTIVE (stripper candidate there, never a carrier) |
| guarantee NEAR20 recourse | 2 | 9 | pass 2 — priced and rejected as a carrier (named here so the rejection is in the supply, not only the report) |

Context tokens are not forms and carry no price: bare
participation (13 gold / 171 INACTIVE), guarantee (13 / 161),
recourse (6 / 69) — listed so no later account mistakes token
reach for form coverage.

## Novelty yield per round

- **Pass 1** brought the head: credit derivatives as the
  workhorse leaf (its 5 pre-133 specimens remain the era's
  only adjudicated CR price), the CDS phrase forms, and the
  acronym's era split.
- **Pass 2** surfaced one whole family late — participations
  (5 specimens, 0/200, the class's first recall price) — and
  the specimen tail: credit-linked note (3), first to
  default (1), the named indices at one specimen each (CDX,
  iTraxx, CMBX), reference entity (1). The novelty is the
  tail entire; the head added nothing.
- **Rounds 1a/1c (blind reads)** added one CR specimen from
  this seat: Allstate 899051 FY2003, CDS agreements tabled
  ($48M notional, written protection) — deposited in round
  1c, entry in lane 13's queue at this writing. It is a
  FAS 133-era specimen: see the starved-cell note below.
  Every other CR cell in this seat's 84 round-1a/1c reads
  resolved INACTIVE.

## The FAS 133 ACTIVE cell at form grain

On the pass-2 basis the cell is empty at the filing level —
the basis carries **zero** FAS 133 ACTIVE_YE filings (38
INACTIVE), so every form's era split reads 0 there by
construction, not by form failure. The era's vocabulary is
live on the INACTIVE side (participation token fires on 31
of 38, guarantee 28, credit-risk phrase 26, recourse 15,
swap token 17): the forms exist in the era's text; what the
era lacks on this basis is an adjudicated user. The first
specimen has since arrived through the residue channel, not
the hunt: Allstate FY2003 (above), CDS agreements form,
deposited and awaiting entry. When it enters, the cell's
form grain is: CDS agreements 1, all other forms 0 — the
hunt's draws price the rest as they convert.

## Zero-gold generator forms in the cr space

- **Basket default (swap)**: 0 gold, 0 INACTIVE fires — a
  true zero on the register basis; generated ≠ firing, the
  standing reminder. **Unrepresented.**
- **Credit index (generic phrase)**: 0 gold, 1 INACTIVE
  fire — the generic form carries nothing; the named
  indices above carry the family's specimens instead.
- **CDS NEAR20 outstanding**: 0 / 0 — the outstanding
  anchor never fires in either direction on this basis;
  the notional and fair-value anchors carry the CDS
  conjunction instead.
- **CMBX NEAR20 protection / protection-role**: 0 / 0 —
  the priced forms are order-fixed (protection before the
  index) while filings write sold/selling protection; the
  reversed-order shapes are pass 3's named forms, unpriced
  until then. **Unrepresented as generated.**
- **The credit_basket generator bodies** (lane 03's
  derivation list, input 10 joint list): the enumerated
  cross-product bodies beyond the leaves priced above —
  the "based" crossings and the basket-linked instrument
  crossings among them — carry no gold specimen on this
  basis and no price yet; pass 3 prices the joint list per
  era. **Unrepresented as generated.**
- **Credit-linked noun set beyond the note** (debt / loans
  / borrowings / bonds / senior notes / debentures):
  ungenerated by lane 03's pools and unpriced by this
  lane's passes; the note crossing carries the family's 3
  specimens. Zero gold named for the other crossings.
- **Convergence-side forms with no gold on this basis**:
  reference obligations (the broader noun form; the
  reference-entity leaf carries 1), recovery rates, credit
  slope / curve / tranche forms — inventory-side forms
  from the first convergence look, no priced leaf, no gold
  specimen named.

**Reconciliation line (standing form):** comparison set of
record re-checked (`defs/cr_regex.py` primary, battery
`cr.json`; lane 02's dated inventory
`harvest/acct-cik-inventory-2026-11-29.md`). List event
since the first look: the input-10 joint list with lane 03
(entered in `lanes/14-cr-cascade.md`, 2026-11-29) — the
credit_basket bodies and this lane's cr-composite additions
now carry source marks for pass 3. Gaps found: none beyond
those the zero-gold section names.
