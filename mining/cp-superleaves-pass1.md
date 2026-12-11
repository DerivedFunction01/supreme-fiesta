# CP super-leaves — pass 1 (external candidate item 2)

Findings first. The hypothesis is confirmed as a support fact and
refuted as a cure. Eleven of lane 06's 16 specifics sit below the
combination leg's support floor on the derivation half of both
A-cp and B-cp — they cannot enter an apriori combination at all —
so support starvation is real. Grouping manufactures derivable
support (energy reaches 21–23 derivation firings), but the grouped
features do not price: toward ACTIVE the energy super-leaf adds
exactly one marginal survivor, in combination with `gen.designated`
(.875/8), and its other combinations price .778, just under the
cut; toward INACTIVE every super-leaf fails (energy .412, metals
.167, ag .000 on B-cp's pricing half). CP's combination failure is
not a support failure — the super-leaves price like the prose they
aggregate. This is the fourth instrument family to fail on CP,
after direction-pairing, the guards leg, and the form-(a)
benchmark.

Instrument: `mining/cp_superleaves.py` — per-specific support
census in the A-cp/B-cp firing matrices, then the 182 leaf firings
extended with the 16 specific firings and 3 super-leaf firings
(OR over group members) through the harness's own apriori +
depth-≤4 tree forms at identical constants. Groups, from
`pricing/cp-anchor-set.md` §1's 16 specifics: energy = crude oil,
natural gas, heating oil, gasoline, electricity, coal, propane;
metals = gold, silver, copper, aluminum; ag = corn, wheat,
soybeans, cattle, coffee. Run of record
`derivative-mining-superleaves-20261130T022324Z` on hp-envy,
exit 0, wall 44 s. Data: `mining/cp-superleaves.json`.

## Census (derivation-half firings; combination floor = 3)

At floor: crude oil 6, natural gas 16, copper 6, electricity 9,
coal 3 (A-cp). Below floor on both bases: heating oil, gasoline,
gold, silver, aluminum, corn, wheat, soybeans, cattle, coffee,
propane. Group support (derivation): energy 21 (A-cp) / 23 (B-cp);
metals 6 / 3; ag 2 / 2 — the ag super-leaf itself stays below the
floor on the derivation half and cannot be derived at all; its
pricing-half firings (5) have no derivation side.

## Prices

Standalone, pricing half: A-cp — super:energy .579/19 (fails),
super:metals 1.0/3 (survives at specimen scale), super:ag .800/5
(survives exactly at the cut). B-cp — all fail toward INACTIVE
(.412 / .167 / .000). Individual specifics surviving standalone on
A-cp: copper 1.0/3, wheat 1.0/4 — specimen scale, and wheat is a
specific the census shows below the combination floor, i.e. it
prices alone and cannot combine.

Extended combinations, A-cp: 15 specific/super-touching rules
emitted, 5 survive — every one rides `cp.near_deriv_comm`. Three
carry `spec:natural gas` at .857/7 (natural gas is the one specific
with real support: 16 derivation firings); two carry super:energy —
`cp.near_deriv_comm + gen.designated + super:energy` at .875/8 and
`cp.near_deriv_comm + eq.stock_options + super:energy` at .857/7.
The super-leaf's remaining energy combinations price .778, under
the cut: it contributes inside combinations, not on its own mass,
and adds nothing the natural-gas specific does not already carry.
B-cp: the 3 emitted touching rules are cross-class noise at 1
firing, precision .000. Extended tree paths touching a specific or
super feature: none survive on either basis.

## Disposition

The census half of the hypothesis stands and is worth keeping: any
future CP combination work should read support from the census, not
assume it. The super-leaf cure does not survive its prices and is
not adopted into the cascade space from this seat; the one
designated-combination survivor is recorded in the JSON for lane 06
and lane 13 to weigh. The grouping is lane 06's own, confirmed by
lane 06 after the run: the partition is exact over the 16 (7 energy
+ 4 metals + 5 ag), electricity sits in energy as an energy
deliverable, and no regrouping is owed.
