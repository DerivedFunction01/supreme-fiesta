# Lane 04 — IR cascade, pass 4: the tiered cascade on the coordinator's Tier-2 pick

Findings first. Data: `pricing/ir-pass4-data.json` (89,390 B,
sha256 5025c291…4e56c4f), produced by `pricing/ir_pass4.py`
(forms pass 1's, imported from pass 3) on venue run
deriv-ir-pass4-20261130T010737Z (local-main, exit 0, 246 s) over
the 1,000-doc fixture population, plus lane 02's pre-2001 store
(487 cases over 464 unique accessions, found on the venue as
fixture-pre2001.sqlite) for the era leg. Bases: panel join 196;
register join at run time 170 fixture docs (56 ACTIVE / 101
INACTIVE / 4 EXITED / 9 UNRESOLVED) from a register edition of
3,914 rows / 698 ir keys — enlarged past pass 3's 150-doc join by
register growth, not by any form change.

## 1. The tiered cascade, priced as picked

The coordinator's pick (2026-11-29) is the gate of record:
precision tier = C ∧ ≥2 anchors w35; recall tier beneath = C ∧
any-anchor w20; carrier C as the recall floor.

| tier | docs | panel P / R | register A fired | I fired | E fired |
|---|---|---|---|---|---|
| precision | 231 | .9859 / .814 | 48/56 | 8/101 | 3/4 |
| recall (alone) | 254 | .9733 / .849 | 50/56 | 10/101 | 3/4 |
| cascade cum. (+ recall) | 255 | .9733 / .849 | 50/56 | 10/101 | 3/4 |
| floor = C | 297 | .8953 / .895 | 53/56 | 16/101 | 3/4 |

Highest-tier composition (register truth): precision holds 48
ACTIVE, 8 INACTIVE, 3 EXITED; the recall tier adds 2 ACTIVE and
2 INACTIVE above it; the floor adds 3 ACTIVE and 6 INACTIVE; 3
ACTIVE sit silent below the carrier entirely (the pass-2/3 named
misses' successors on this basis). The cascade's shape is as the
pick intended: the precision tier carries the bulk of ACTIVE at
one panel false positive, and each widening buys ACTIVE at a
priced INACTIVE cost (2, then 6).

## 2. Decision-stage separation of the carrier's INACTIVE fires

The tiers do **not** separate the carrier's register-INACTIVE
fires away — that is this pass's central negative result, priced
against the picked tiers. Of the 16 INACTIVE docs the carrier
fires, **8 reach the precision tier** (they carry ≥2 anchors at
w35), 2 sit at recall-only, 6 at floor-only. The precision gate's
register cost is exactly those 8, named (per-doc anchor profiles
in the data file): 1047469 FY2003, 891014 FY2007, 946275 FY2010,
1064728 FY2011, 1193125 FY2012, 106640 FY2017, 46080 FY2019,
1138118 FY2021. The known shapes recur among them — 1138118
FY2021 is pass 3's AOCI-reclassification residue row; 355811
FY2019 (also AOCI residue) sits at floor-only. Separation of
these fires is therefore not a gate problem: the docs genuinely
carry the anchor language, and their INACTIVE truth lives in the
residue/policy shapes the decision stage reads (AOCI
reclassification, subset designation, policy statement) — the
standing R-D2 family. The decision stage's workload on the ir
side is these 16 docs, tier-tagged in the data file, with the 8
precision-tier names as its first order.

## 3. "Rate swaps" as a combination input — priced, no marginal

Lane 03's KMeans candidate (bare phrase "rate swaps") is
contained in the carrier in both directions on this population:
C ∧ rs = rs alone (293 docs, panel .893/.872), and C ∨ rs = C
exactly. Against the tiers it tracks them at −2 docs (rs ∧
any-anchor20: 252 vs the recall tier's 254; rs ∧ ≥2-anchors35:
229 vs 231). It adds no doc the carrier misses and removes none
the carrier catches: as a combination input its marginal is
zero, and it is not adopted into the cascade. (Its shared
held-out pricing in lane 03's pass-2 harness may price it
differently on other classes' populations; on ir's it is a
carrier synonym.)

## 4. The pre-2001 tree (designated excluded)

Priced on lane 02's pre-2001 store (panel join 60 users over the
era docs; register join 29 ACTIVE / 45 INACTIVE / 2 EXITED):

| form | docs | panel P / R | reg I fired |
|---|---|---|---|
| C alone | 219 | .646 / .850 | 7/45 |
| C ∧ notional w20 | 155 | .735 / .600 | 2/45 |
| C ∧ any-anchor-xd w20 | 182 | .712 / .783 | 2/45 |
| C ∧ any-anchor-xd w35 | 196 | .714 / .833 | 4/45 |
| C ∧ ≥2-anchors-xd w35 | 159 | .673 / .583 | 2/45 |
| C ∧ designated w20 (excluded; for the record) | 24 | .750 / .150 | 0/45 |

Three era findings. (a) The carrier itself is weaker in-era
(.646 precision — the era's carrier language is broader), so an
era gate is needed where the post-2001 cascade rides the carrier
as floor. (b) The post-2001 precision form does **not** transfer:
≥2 anchors at w35 is the era's *worst* gated point (.673), while
the single-anchor forms carry the era — notional w20 cuts
register INACTIVE fires 7→2 at R .600, and any-anchor-xd w35
holds R .833 at .714 with 27/29 ACTIVE. (c) Designated's
collapse is confirmed on this lane's own pricing (recall .150),
validating its exclusion. Per-FY splits are in the data file;
the worst carrier year is FY2000 (P .409, 13 fp), and the
notional gate is fp-free in FY1996 and FY1997. The era tree of
record from this pricing: C ∧ any-anchor-xd w35 as the era's
recall form, C ∧ notional w20 as its precision-leaning form —
both priced, neither yet adopted by a pick; the pick is the
coordinator's, and this pass's pricing is its basis.

## 5. Convergence reconciliation line

Register edition checked at run time: 3,914 rows / 698 ir keys
(pass 3 ran on a 150-doc fixture join; this pass joins 170 — the
delta is register growth from the day's reads, including this
lane's two deposits). Counts basis: lane 02's nd2 corrected
battery in flight at pass time; no count in this pass depends on
it. Acct-cik inventory of record: 2026-11-29; this lane's
relevant set unchanged (the 13 modules named in the lane file).
Gaps at this lane's seat: none — the pre-2001 store was located
on the venue and the era leg ran; no stop lines stand at this
seat.
