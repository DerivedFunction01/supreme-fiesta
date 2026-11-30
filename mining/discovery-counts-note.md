# Discovery cycle 1 — counts spec note (lane 03 -> lane 02)

Pair: `mining/discovery-leaves.json` (this note's companion,
100 leaves) — count in the file's leaf order.

Construction rules: phrase leaves are the cycle's staged
survivors (ranking / PMI / prose gap+suffix legs over the gold
basis, survival at the standing bar: held-out precision >= .80,
>= 3 pricing-half firings), query = the quoted phrase itself.
NEAR variants are mechanical: a staged single-token term x the
class's instrument anchors x the counted widths {6, 10, 15,
20}, bare tokens only, staged where the pair co-occurs within
the width in the gold corpus at support >= 3 docs. Counting
order: phrase leaves first (candidate-file order), then NEAR
variants by corpus support descending.

Relaxations from the leaves' intent, named: (1) PMI pairs were
priced at co-occurrence width 5 in the deriving leg; as counted
leaves they ride the nearest counted width, NEAR(6) — a
one-token widening, stated here per the interface. (2) The
counts pair is capped at 100 leaves this cycle
(27523 NEAR variants remain staged at lane 13 only and
ride the next cycle's pair). (3) Equivalence pairs on the
candidates were computed on the full corpus panel (cycle
form), not on a held-out half; the survival price each
candidate carries is the deriving leg's held-out price.

Source strings carry the (d) provenance naming the deriving
pass, per leaf. Role is "evidence" throughout.
