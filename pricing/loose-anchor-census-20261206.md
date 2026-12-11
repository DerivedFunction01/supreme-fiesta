# Loose-anchor census — lane 14, 2026-12-06

Findings first. **25 standing leaves match the loose-anchor class across the three named shapes; shape (a) is empty.** No leaf in the battery of record carries a bare year token (yr0000 or a 19xx/20xx literal) in any operand of any query form — the token scan ran over all 489 queries. Shape (b), a value leg against a generic core with no instrument-specific or prose-bearing leg, holds 12 leaves; shape (c), two generic derivative cores chained with no instrument-specific or prose-bearing leg, holds 13 (one of them borderline). Dispositions under the stated rule (under 20 hits demote for no support; FP share at or above .50 demote; .25–.50 fence; below .25 re-express anchored): **demote 10, fence 9, re-express anchored 6.** The class's worst leaf is cr.near_credit_swap (FP share .823 — "credit" NEAR "swap" fires overwhelmingly in INACTIVE credit prose). The two convicted specimens price as measured in the IR census and split: ir.near_ir_swap FP .288, fence; ir.near_swap_fv FP .234, re-express anchored. Machine account: loose-anchor-census-20261206.json.

## Method

Shapes applied mechanically over every leaf query of the battery of record (a199e73a8 harvest/leaves.json, 489 leaves): operands split at each NEAR operator (chained queries pairwise), each operand reduced to its token set. Generic derivative cores: swap(s), rate(s), interest, derivative(s), hedge family, forward(s), future(s), option(s), contract(s), agreement(s), plus the class words currency/currencies, commodity, credit, equity, crypto where they stand as a leg — a class word names no instrument. A leg is instrument-specific when it names an instrument or a specific underlying (credit default swap, participating forward, callable swap, warrant, bitcoin), and prose-bearing when it carries a state, quantity or valuation-context word beyond the value form itself (notional, designated, outstanding, protection sold/bought, reference entity). Excluded on those grounds, and named here so the boundary is auditable: all NEAR leaves with a notional/designated/outstanding leg (the ir/fx/cp/cr nd grids), the cr.ndv verb-phrase grid (prose-bearing issuer-verb legs), gen.x_* (strike/barrier/asian/lookback are option-style descriptors), gen.tail_* (special/trading/core/deferred are prose adjectives), eq.gq_* (each carries an instrument or prose leg), gen.near_dedesig_hedge (dedesignated is a prose-bearing state leg), and the nonuse families entire (gen.nu_*, ir.nu_*, fx.nu_*, cp.nu_* — absence markers, a different class with its own census history). Prices: each leaf fired in mining token space over the token cache of record (7,128 keys) and split against the gold frame (lane 13 extract 2026-12-04-1633) — class leaves against their own class cells; gen and crypto leaves have no gold class and are priced against any-class ACTIVE_YE, with the per-class split in the JSON.

## Shape (b) — value leg against a generic core

| leaf | query | hits | ACTIVE | EXITED | INACTIVE | FP share | disposition |
|---|---|---|---|---|---|---|---|
| ir.near_swap_fv | swap NEAR(20) "fair value" | 1,127 | 863 | 69 | 195 | .234 | re-express anchored |
| ir.nd_swap_near35_fv | swap NEAR(35) "fair value" | 1,343 | 1,008 | 81 | 254 | .249 | re-express anchored |
| cp.near_comm_fv | commodity NEAR(20) "fair value" | 669 | 514 | 19 | 136 | .232 | re-express anchored |
| gen.nd_deriv_act_near20_fv | "derivative activities" NEAR(20) "fair value" | 50 | 49 any-class | — | — | .020 | re-express anchored |
| gen.nd_deriv_act_near8_fv | "derivative activities" NEAR(8) "fair value" | 29 | 28 any-class | — | — | .034 | re-express anchored |
| gen.nd_futures_act_near20_fv | "futures activities" NEAR(20) "fair value" | 0 | 0 | — | — | — | demote |
| gen.nd_futures_act_near8_fv | "futures activities" NEAR(8) "fair value" | 0 | 0 | — | — | — | demote |
| gen.nd_swap_act_near20_fv | "swap activities" NEAR(20) "fair value" | 0 | 0 | — | — | — | demote |
| gen.nd_swap_act_near8_fv | "swap activities" NEAR(8) "fair value" | 0 | 0 | — | — | — | demote |

The re-expression for the three class leaves is the form the battery already holds: the value leg is replaced by a prose-bearing leg (the notional/designated/outstanding NEAR forms over the same head), which the IR census showed carry the same coverage at lower FP mass; the value form itself retires as a standalone leaf. The gen "derivative activities" pair is the class's surprise: priced against any-class ACTIVE_YE it is nearly clean (.020/.034) — the phrase is a disclosure-context marker, not an instrument claim — and its re-expression is to stand as a context leaf, never as class evidence. The futures/swap activities variants never fire and demote on no support.

Sub-class B-zero — a zero/none anchor against the value leg, no instrument leg at all (nonuse family by construction, carried here because the value leg is their only content leg): gen.zero_fv_0 (873 hits, FP .463 any-class) fence; gen.zero_fv_none (137, .307) fence; gen.zero_fv_nil (69, .377) fence. The fence for a zero form means it can never stand as nonuse evidence alone — it fires inside ACTIVE filings at these rates (the absence/non-use conflation in its value form).

## Shape (c) — two generic cores, no instrument or prose leg

| leaf | query | hits | ACTIVE | EXITED | INACTIVE | FP share | disposition |
|---|---|---|---|---|---|---|---|
| ir.near_ir_swap | "interest rate" NEAR(6) swap | 1,764 | 1,256 | 112 | 396 | .288 | fence |
| fx.near_currency_forward | currency NEAR(15) forward | 1,717 | 1,076 | 71 | 570 | .373 | fence |
| cp.near_deriv_comm | derivative NEAR(15) commodity | 961 | 572 | 35 | 354 | .405 | fence |
| fx.near_currency_swap | currency NEAR(15) swap | 720 | 513 | 22 | 185 | .287 | fence |
| fx.near_currency_contract | currency NEAR(15) contract | 686 | 477 | 26 | 183 | .305 | fence |
| cp.near_comm_contract | commodity NEAR(20) contract | 384 | 275 | 9 | 100 | .284 | fence |
| fx.currencies_near_forward | currencies NEAR(10) forward | 432 | 338 | 13 | 81 | .218 | re-express anchored |
| cr.near_credit_swap | credit NEAR(15) swap | 864 | 153 | 9 | 702 | .823 | demote |
| eq.near_equity_contract | equity NEAR(15) contract | 613 | 170 | 23 | 420 | .723 | demote |
| eq.near_equity_forward | equity NEAR(15) forward | 508 | 155 | 16 | 337 | .695 | demote |
| eq.near_equity_swap | equity NEAR(15) swap | 300 | 111 | 9 | 180 | .630 | demote |
| crypto.near_crypto_deriv | crypto NEAR(20) derivative | 13 | 7 any-class | — | — | .462 | demote |
| cr.near_participation_swap (borderline) | participation NEAR(20) swap | 25 | 13 | 0 | 12 | .480 | fence |

Readings. The fence disposition for the surviving shape-(c) leaves means the leaf counts only with an instrument-specific or prose-bearing co-leg in the same filing — as a conjunction component, not as standalone evidence; the IR census's union result (every fenced IR leaf's anchor misses are caught by other leaves) is what makes fencing costless on coverage. The eq class-word family demotes entire: "equity" NEAR a core fires mostly in compensation and equity-plan prose. cr.near_credit_swap demotes on the strongest FP mass in the census. crypto.near_crypto_deriv demotes on support (13 hits, under the census floor), its FP share (.462, fence-grade at scale) noted on the face. cr.near_participation_swap is the named borderline: "participation" is a credit-instrument noun, so the leaf arguably carries an instrument leg and stands outside the class; it is carried inside with the reading stated, priced, and fenced either way.

## Shape (a) — bare year anchor

Empty on the battery of record. The scan covered every query form (term, phrase, NEAR, chained NEAR) for yr0000 and for bare 19xx/20xx literals; the only year-shaped tokens in the battery are the amt0000/yr0000 normalizations inside phrase leaves (e.g. ir.rate_swaps_amt, priced in Commission 1 at .939 and standing adopted), which are value-quantified phrases, not year anchors. The validator rule for the class is still worth landing mechanically — the class is empty because the battery was mined in normalized token space, not because the shape is impossible in authored leaves.

## For the Item 4 fold and the validator

The class is closed by this measurement: 25 leaves, each named, priced and dispositioned above. The mechanical form for the compiler seat's validator, stated once: refuse a NEAR leaf at authoring time when (i) any operand is a bare year token, (ii) one operand is a value form (value / fair value) and the other carries no instrument-specific or prose-bearing token, or (iii) both operands reduce to generic cores and class words only. The B-zero sub-class adds: a zero/none operand against a value form is a nonuse marker and can never be entered as positive evidence.

## Width annex (coordinator width census, folded 2026-12-06)

The battery's 230 NEAR leaves are all pure single hops — zero chained, zero with AND/OR/NOT structure — with 138 at width 15 or more. Each disposition above names its cure form here. The rule as applied: a **chain lowering** cures a leaf whose defect is the distance of a genuine relation; an **anchored rewrite** cures a leaf whose defect is a leg's content at tight width; a **fence** is a role restriction and is neither — for shape (c) the FP mechanism is the generic legs firing in prose, and narrowing the window leaves both legs generic (the demoted shape-(c) leaves are majority-FP already at width 15), so width is not the operative axis for that shape.

| leaf | width | disposition | cure form |
|---|---|---|---|
| ir.near_swap_fv | 20 | re-express anchored | chain lowering of the anchored rewrite — the prose-bearing target forms are themselves width-20 single hops; the lowered chain walking the valuation clause is the cure of record |
| ir.nd_swap_near35_fv | 35 | re-express anchored | chain lowering of the anchored rewrite — widest leaf in the census; a width-35 single hop survives in neither step |
| cp.near_comm_fv | 20 | re-express anchored | chain lowering of the anchored rewrite (to the notional/designated commodity forms) |
| gen.nd_deriv_act_near20_fv | 20 | re-express anchored | anchored rewrite — a role change to context leaf; once it is a context marker the hop is not an evidence hop and lowering does not apply |
| gen.nd_deriv_act_near8_fv | 8 | re-express anchored | anchored rewrite (role change); already in the tight band |
| gen.nd_futures_act_near8/20_fv, gen.nd_swap_act_near8/20_fv | 8 / 20 | demote | no cure — zero hits, demotion terminal, width moot |
| gen.zero_fv_0 / _nil / _none | 10 | fence | neither — role restriction at tight width; no re-expression proposed |
| ir.near_ir_swap | 6 | fence | neither — the tightest NEAR in the census; no width to lower, the fence is the whole cure |
| fx.near_currency_forward / _swap / _contract | 15 | fence | neither — generic legs are the mechanism, not the distance |
| fx.currencies_near_forward | 10 | re-express anchored | anchored rewrite — currencies re-expressed to a named currency or FX-instrument leg, at tight width |
| cp.near_deriv_comm | 15 | fence | neither — generic legs are the mechanism |
| cp.near_comm_contract | 10 | fence | neither — tight band, fence is the cure |
| cr.near_participation_swap | 20 | fence | neither — the borderline instrument reading is resolved by the fence, not by distance |
| cr.near_credit_swap | 15 | demote | no cure — FP .823 at width 15; the legs fire in INACTIVE credit prose at any width |
| eq.near_equity_contract / _forward / _swap | 15 | demote | no cure — FP .630–.723 at width 15; terminal |
| crypto.near_crypto_deriv | 20 | demote | no cure — demoted on support; terminal |

## Kind annex — proximal-pair vs list-bridge (owner's form, folded 2026-12-06; corrects the width annex)

Kind measured per wide leaf (width 15 or more) from the minimal token gap between the matched operands across the leaf's hits. **The three shape-(b) value leaves are list-bridges, and their cure form is corrected here from chain lowering to the owner's set-conjunction form**: AND over named sets — the instrument set carries the class anchor, grammar hops bind the shared instrument list to the class, proximity stays tight within each list, and the cross-list relation is carried by set conjunction. The measurement is what convicts the earlier form: ir.nd_swap_near35_fv spans more than 15 tokens on 22.3% of its hits, ir.near_swap_fv on 7.4%, cp.near_comm_fv on 9.3% — the span exists to cross intervening list items between the instrument list and the fair-value list, and a width reduction or a token-path chain is a mis-cure for that kind. Their dispositions stand (re-express anchored); the re-expression's form is the set conjunction.

| leaf | width | median gap | share ≤8 | share >15 | kind | effect on disposition |
|---|---|---|---|---|---|---|
| ir.near_swap_fv | 20 | 4 | .724 | .074 | list-bridge | cure form corrected to set conjunction |
| ir.nd_swap_near35_fv | 35 | 5 | .608 | .223 | list-bridge | cure form corrected to set conjunction |
| cp.near_comm_fv | 20 | 5 | .685 | .093 | list-bridge | cure form corrected to set conjunction |
| gen.nd_deriv_act_near20_fv | 20 | 6 | .620 | .100 | list-bridge | none — the disposition is a role change to context leaf, which carries no cross-list evidence claim |
| gen.nd_futures_act_near20_fv | 20 | — | — | — | unmeasurable | none — zero hits, demotion stands |
| gen.nd_swap_act_near20_fv | 20 | — | — | — | unmeasurable | none — zero hits, demotion stands |
| fx.near_currency_forward | 15 | 0 | .911 | .000 | proximal-pair | none — fence stands; no width cure was proposed |
| fx.near_currency_swap | 15 | 2 | .819 | .000 | proximal-pair | none — fence stands |
| fx.near_currency_contract | 15 | 5 | .694 | .000 | proximal-pair | none — fence stands |
| cp.near_deriv_comm | 15 | 1 | .841 | .000 | proximal-pair | none — fence stands |
| cr.near_participation_swap | 20 | 4 | .600 | .280 | list-bridge-leaning | none — its disposition is a fence, not a width reduction; kind recorded for the fold (thin base, 25 hits) |
| cr.near_credit_swap | 15 | 5 | .698 | .000 | proximal-pair | none — demotion stands; its FP mass is tight prose co-occurrence |
| eq.near_equity_contract | 15 | 7 | .595 | .000 | proximal-pair | none — demotion stands |
| eq.near_equity_forward | 15 | 6 | .624 | .000 | proximal-pair | none — demotion stands |
| eq.near_equity_swap | 15 | 6 | .653 | .000 | proximal-pair | none — demotion stands |
| crypto.near_crypto_deriv | 20 | 9 | .462 | .154 | mixed, unresolved at n=13 | none — demoted on support |

No other disposition in the census was a width reduction of a list-bridge: the fenced shape-(c) leaves measure as proximal pairs whose cure was never a width change, and the demotions are terminal. The narrow leaves (width under 15) are outside the split's scope by the owner's framing — the wide population is where the two kinds divide.
