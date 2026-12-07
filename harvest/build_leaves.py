"""EFTS leaf list for the lane-02 harvest — authored data with provenance.

Leaves are flat EFTS queries (TERM surface forms OR'd at lemma level,
one PHRASE per leaf, NEAR with exactly two operands). Built from
lane 03's mined query shapes (mining/query-shapes.md, commit 523ec46)
over the priced pass reports and the battery:

- Hyphenated surface forms are carried as written in the corpus
  (zero-cost, forward-starting, non-deliverable): unhyphenated phrase
  forms fire in 0 docs for zero-cost; both forms are harvested where
  the mining says the hyphenated carries.
- Verbs are NOT leaves (mined verdict: diffuse at NEAR widths); they
  enter the cascade as tense gates. Exceptions, marked leaf-shaped
  by the mining: the phrase `entered into`, and the generator
  phrases `pay fixed` / `receive fixed`.
- Anchor TERM/PHRASE leaves (role=anchor) exist for local set
  algebra (anchor-in-filing attributes over the store), not as
  evidence. Context phrases (role=context) are class-risk / section
  signatures. EQ issuer-instrument leaves (role=issuer) feed the
  eq.issuer payload, never EQ keeps. Contamination leaves
  (role=contamination) price the exclusion layer.

Run on the venue as the harvest job's first step; emits leaves.json
beside the harvester. Also runnable anywhere — it is pure data.

ONE SOURCE OF TRUTH: this file. leaves.json is a generated artifact —
regenerate it by running this file (python3 build_leaves.py); never
hand-edit or append to leaves.json. The __main__ write stands at the
end of this file, after every append block, so the script path and
the import path emit the same LEAVES.
"""
import json
from pathlib import Path

# (id, class, kind, query, source, role)
L = [
    # ---- general subject leaves (mined)
    ("gen.derivative", "gen", "term", "derivative OR derivatives", "worked-shape", "evidence"),
    ("gen.hedging", "gen", "term", "hedging", "worked-shape", "evidence"),
    ("gen.hedge", "gen", "term", "hedge OR hedges", "worked-shape", "evidence"),
    ("gen.forward", "gen", "term", "forward OR forwards", "battery-core", "evidence"),
    ("gen.futures", "gen", "term", "future OR futures", "battery-core", "evidence"),
    ("gen.option", "gen", "term", "option OR options", "battery-core", "evidence"),
    ("gen.deriv_instruments", "gen", "phrase", '"derivative instruments"', "mined", "evidence"),
    ("gen.deriv_contracts", "gen", "phrase", '"derivative contracts"', "mined", "evidence"),
    ("gen.deriv_fin_instruments", "gen", "phrase", '"derivative financial instruments"', "mined", "evidence"),
    ("gen.hedging_instruments", "gen", "phrase", '"hedging instruments"', "mined", "evidence"),
    ("gen.designated_hedging_instr", "gen", "phrase", '"designated as hedging instruments"', "mined", "evidence"),
    ("gen.not_designated_hedging_instr", "gen", "phrase", '"not designated as hedging instruments"', "mined", "evidence"),
    ("gen.cash_flow_hedges", "gen", "phrase", '"cash flow hedges"', "mined", "evidence"),
    ("gen.cash_flow_hedge", "gen", "phrase", '"cash flow hedge"', "mined", "evidence"),
    ("gen.deriv_liabilities", "gen", "phrase", '"derivative liabilities"', "mined", "evidence"),
    ("gen.deriv_assets", "gen", "phrase", '"derivative assets"', "mined", "evidence"),
    ("gen.hedge_accounting", "gen", "phrase", '"hedge accounting"', "disambiguation", "evidence"),
    ("gen.derivatives_and_hedging", "gen", "phrase", '"derivatives and hedging"', "disambiguation", "evidence"),
    ("gen.entered_into", "gen", "phrase", '"entered into"', "verb", "evidence"),
    ("gen.risk_management", "gen", "phrase", '"risk management"', "mined", "context"),
    # ---- anchors (role=anchor: set-algebra attributes, not evidence)
    ("gen.notional", "gen", "term", "notional", "disambiguation", "anchor"),
    ("gen.fair_value", "gen", "phrase", '"fair value"', "disambiguation", "anchor"),
    ("gen.designated", "gen", "term", "designated", "disambiguation", "anchor"),
    ("gen.outstanding", "gen", "term", "outstanding", "disambiguation", "anchor"),
    ("gen.counterparty", "gen", "term", "counterparty OR counterparties", "disambiguation", "anchor"),
    ("gen.oci", "gen", "phrase", '"other comprehensive income"', "disambiguation", "anchor"),
    # ---- ZERO probes (tag-template; operand expressibility priced by the count pass)
    ("gen.zero_fv_none", "gen", "near", 'none NEAR(10) "fair value"', "tag-template", "evidence"),
    ("gen.zero_fv_nil", "gen", "near", 'nil NEAR(10) "fair value"', "tag-template", "evidence"),
    ("gen.zero_fv_0", "gen", "near", '0 NEAR(10) "fair value"', "tag-template", "evidence"),
    ("gen.zero_not_none", "gen", "near", 'none NEAR(10) notional', "tag-template", "evidence"),
    ("gen.zero_not_nil", "gen", "near", 'nil NEAR(10) notional', "tag-template", "evidence"),
    ("gen.zero_not_0", "gen", "near", '0 NEAR(10) notional', "tag-template", "evidence"),
    # ---- IR
    ("ir.swap", "ir", "term", "swap OR swaps", "worked-shape", "evidence"),
    ("ir.cap", "ir", "term", "cap OR caps", "worked-shape", "evidence"),
    ("ir.floor", "ir", "term", "floor OR floors", "worked-shape", "evidence"),
    ("ir.collar", "ir", "term", "collar OR collars", "worked-shape", "evidence"),
    ("ir.swaption", "ir", "term", "swaption OR swaptions", "worked-shape", "evidence"),
    ("ir.interest_rate", "ir", "phrase", '"interest rate"', "glue", "context"),
    ("ir.irs", "ir", "phrase", '"interest rate swap"', "mined", "evidence"),
    ("ir.irs_pl", "ir", "phrase", '"interest rate swaps"', "mined", "evidence"),
    ("ir.ircap", "ir", "phrase", '"interest rate cap"', "mined", "evidence"),
    ("ir.ircaps", "ir", "phrase", '"interest rate caps"', "mined", "evidence"),
    ("ir.irfloor", "ir", "phrase", '"interest rate floor"', "mined", "evidence"),
    ("ir.irfloors", "ir", "phrase", '"interest rate floors"', "mined", "evidence"),
    ("ir.ircollar", "ir", "phrase", '"interest rate collar"', "mined", "evidence"),
    ("ir.ircollars", "ir", "phrase", '"interest rate collars"', "mined", "evidence"),
    ("ir.swap_agreement", "ir", "phrase", '"swap agreement"', "pass1-ir", "evidence"),
    ("ir.swap_agreements", "ir", "phrase", '"swap agreements"', "mined", "evidence"),
    ("ir.irs_agreements", "ir", "phrase", '"interest rate swap agreements"', "mined", "evidence"),
    ("ir.treasury_lock", "ir", "phrase", '"treasury lock"', "mined", "evidence"),
    ("ir.treasury_locks", "ir", "phrase", '"treasury locks"', "mined", "evidence"),
    ("ir.treasury_rate_lock", "ir", "phrase", '"treasury rate lock"', "tree-pass-treasury-locks", "battery"),
    ("ir.treasury_rate_locks", "ir", "phrase", '"treasury rate locks"', "tree-pass-treasury-locks", "battery"),
    ("ir.forward_starting", "ir", "phrase", '"forward starting swap"', "generator", "evidence"),
    ("ir.forward_starting_hyph", "ir", "phrase", '"forward-starting swap"', "mined", "evidence"),
    ("ir.ir_futures", "ir", "phrase", '"interest rate futures"', "pass1-ir", "evidence"),
    ("ir.ir_contracts", "ir", "phrase", '"interest rate contracts"', "pass1-ir", "evidence"),
    ("ir.basis_swap", "ir", "phrase", '"basis swap"', "battery-core", "evidence"),
    ("ir.fra", "ir", "phrase", '"forward rate agreement"', "battery-core", "evidence"),
    ("ir.pay_fixed", "ir", "phrase", '"pay fixed"', "generator", "evidence"),
    ("ir.receive_fixed", "ir", "phrase", '"receive fixed"', "generator", "evidence"),
    ("ir.near_ir_swap", "ir", "near", '"interest rate" NEAR(6) swap', "mined", "evidence"),
    ("ir.near_swap_notional", "ir", "near", "swap NEAR(20) notional", "mined", "evidence"),
    ("ir.near_swap_designated", "ir", "near", "swap NEAR(20) designated", "mined", "evidence"),
    ("ir.near_swap_outstanding", "ir", "near", "swap NEAR(20) outstanding", "mined", "evidence"),
    ("ir.near_swap_fv", "ir", "near", 'swap NEAR(20) "fair value"', "mined", "evidence"),
    # ---- FX
    ("fx.foreign_exchange", "fx", "phrase", '"foreign exchange"', "battery-core", "context"),
    ("fx.foreign_currency", "fx", "phrase", '"foreign currency"', "glue", "context"),
    ("fx.currency", "fx", "term", "currency OR currencies", "glue", "context"),
    ("fx.currency_swap", "fx", "phrase", '"currency swap"', "battery-core", "evidence"),
    ("fx.currency_swaps", "fx", "phrase", '"currency swaps"', "mined", "evidence"),
    ("fx.cross_currency", "fx", "phrase", '"cross currency swap"', "battery-core", "evidence"),
    ("fx.fx_contract", "fx", "phrase", '"foreign exchange contract"', "battery-core", "evidence"),
    ("fx.fx_contracts", "fx", "phrase", '"foreign exchange contracts"', "mined", "evidence"),
    ("fx.fx_forward", "fx", "phrase", '"foreign exchange forward"', "battery-core", "evidence"),
    ("fx.fx_forwards", "fx", "phrase", '"foreign exchange forwards"', "battery-core", "evidence"),
    ("fx.currency_forward", "fx", "phrase", '"currency forward"', "battery-core", "evidence"),
    ("fx.currency_option", "fx", "phrase", '"currency option"', "battery-core", "evidence"),
    ("fx.fcf_contracts", "fx", "phrase", '"foreign currency forward contracts"', "mined", "evidence"),
    ("fx.fce_contracts", "fx", "phrase", '"foreign currency exchange contracts"', "mined", "evidence"),
    ("fx.forward_currency_exchange", "fx", "phrase", '"forward currency exchange contracts"', "mined", "evidence"),
    ("fx.fc_derivatives", "fx", "phrase", '"foreign currency derivatives"', "mined", "evidence"),
    ("fx.fc_hedge_contracts", "fx", "phrase", '"foreign currency hedge contracts"', "mined", "evidence"),
    ("fx.ndf", "fx", "phrase", '"non-deliverable forward"', "battery-core", "evidence"),
    ("fx.fc_risk", "fx", "phrase", '"foreign currency risk"', "generator", "context"),
    ("fx.exchange_rate_risk", "fx", "phrase", '"exchange rate risk"', "generator", "context"),
    ("fx.near_currency_swap", "fx", "near", "currency NEAR(15) swap", "structures", "evidence"),
    ("fx.near_currency_forward", "fx", "near", "currency NEAR(15) forward", "structures", "evidence"),
    ("fx.near_currency_contract", "fx", "near", "currency NEAR(15) contract", "structures", "evidence"),
    ("fx.near_fx_notional", "fx", "near", '"foreign exchange" NEAR(20) notional', "structures", "evidence"),
    # ---- CP
    ("cp.commodity", "cp", "term", "commodity OR commodities", "glue", "context"),
    ("cp.commodity_contract", "cp", "phrase", '"commodity contract"', "pass1-cp", "evidence"),
    ("cp.commodity_contracts", "cp", "phrase", '"commodity contracts"', "mined", "evidence"),
    ("cp.commodity_derivative", "cp", "phrase", '"commodity derivative"', "pass1-cp", "evidence"),
    ("cp.commodity_derivatives", "cp", "phrase", '"commodity derivatives"', "mined", "evidence"),
    ("cp.commodity_futures", "cp", "phrase", '"commodity futures"', "mined", "evidence"),
    ("cp.commodity_swap", "cp", "phrase", '"commodity swap"', "battery-core", "evidence"),
    ("cp.commodity_swaps", "cp", "phrase", '"commodity swaps"', "mined", "evidence"),
    ("cp.commodity_forwards", "cp", "phrase", '"commodity forwards"', "mined", "evidence"),
    ("cp.zero_cost_collar_hyph", "cp", "phrase", '"zero-cost collar"', "mined", "evidence"),
    ("cp.zero_cost_collars_hyph", "cp", "phrase", '"zero-cost collars"', "mined", "evidence"),
    ("cp.zero_cost_collar", "cp", "phrase", '"zero cost collar"', "mined", "evidence"),
    ("cp.commodity_price_risk", "cp", "phrase", '"commodity price risk"', "generator", "context"),
    ("cp.near_comm_designated", "cp", "near", "commodity NEAR(20) designated", "mined", "evidence"),
    ("cp.near_comm_notional", "cp", "near", "commodity NEAR(20) notional", "mined", "evidence"),
    ("cp.near_comm_fv", "cp", "near", 'commodity NEAR(20) "fair value"', "mined", "evidence"),
    ("cp.near_deriv_comm", "cp", "near", "derivative NEAR(15) commodity", "mined", "evidence"),
    ("cp.near_comm_contract", "cp", "near", "commodity NEAR(10) contract", "mined", "evidence"),
    # ---- other-class specimen families (deposited by CP pass 1 / mining)
    ("gen.forward_freight", "gen", "phrase", '"forward freight agreements"', "mined", "other"),
    ("gen.weather_derivatives", "gen", "phrase", '"weather derivatives"', "mined", "other"),
    # ---- CR
    ("cr.cds", "cr", "phrase", '"credit default swap"', "mined", "evidence"),
    ("cr.cds_pl", "cr", "phrase", '"credit default swaps"', "mined", "evidence"),
    ("cr.credit_default", "cr", "phrase", '"credit default"', "mined", "evidence"),
    ("cr.credit_derivatives", "cr", "phrase", '"credit derivatives"', "mined", "evidence"),
    ("cr.cds_acronym", "cr", "term", "cds", "pass1-cr", "evidence"),
    ("cr.basket_default_swap", "cr", "phrase", '"basket default swap"', "old", "evidence"),
    ("cr.protection_contract", "cr", "phrase", '"protection contract"', "old", "evidence"),
    ("cr.credit_linked", "cr", "phrase", '"credit-linked note"', "pass1-cr", "evidence"),
    ("cr.credit_linked_pl", "cr", "phrase", '"credit-linked notes"', "mined", "evidence"),
    ("cr.credit_linked_unhyph", "cr", "phrase", '"credit linked notes"', "mined", "evidence"),
    ("cr.cds_index", "cr", "phrase", '"credit default swap index"', "battery-core", "evidence"),
    ("cr.credit_risk", "cr", "phrase", '"credit risk"', "generator", "context"),
    ("cr.near_credit_swap", "cr", "near", "credit NEAR(15) swap", "structures", "evidence"),
    ("cr.near_cds_notional", "cr", "near", '"credit default swap" NEAR(15) notional', "mined", "evidence"),
    ("cr.near_cds_prot_sold", "cr", "near", '"credit default swap" NEAR(15) "protection sold"', "mined", "evidence"),
    ("cr.near_cds_prot_bought", "cr", "near", '"credit default swap" NEAR(15) "protection bought"', "mined", "evidence"),
    ("cr.near_ref_entity", "cr", "near", '"reference entity" NEAR(15) credit', "mined", "evidence"),
    ("cr.near_ref_obligation", "cr", "near", '"reference obligation" NEAR(15) credit', "mined", "evidence"),
    # ---- EQ (contracts only; issuer instruments are role=issuer)
    ("eq.equity_swap", "eq", "phrase", '"equity swap"', "mined", "evidence"),
    ("eq.equity_swaps", "eq", "phrase", '"equity swaps"', "mined", "evidence"),
    ("eq.equity_forward", "eq", "phrase", '"equity forward"', "mined", "evidence"),
    ("eq.equity_forwards", "eq", "phrase", '"equity forwards"', "mined", "evidence"),
    ("eq.equity_derivative", "eq", "phrase", '"equity derivative"', "mined", "evidence"),
    ("eq.equity_derivatives", "eq", "phrase", '"equity derivatives"', "mined", "evidence"),
    ("eq.total_return_swap", "eq", "phrase", '"total return swap"', "mined", "evidence"),
    ("eq.total_return_swaps", "eq", "phrase", '"total return swaps"', "mined", "evidence"),
    ("eq.warrant_liability", "eq", "phrase", '"warrant liability"', "mined", "issuer"),
    ("eq.warrant_liabilities", "eq", "phrase", '"warrant liabilities"', "mined", "issuer"),
    ("eq.warrants_outstanding", "eq", "phrase", '"warrants outstanding"', "mined", "issuer"),
    ("eq.equity_price_risk", "eq", "phrase", '"equity price risk"', "generator", "context"),
    ("eq.near_equity_swap", "eq", "near", "equity NEAR(15) swap", "structures", "evidence"),
    ("eq.near_equity_forward", "eq", "near", "equity NEAR(15) forward", "structures", "evidence"),
    ("eq.near_equity_contract", "eq", "near", "equity NEAR(15) contract", "structures", "evidence"),
    ("eq.near_warrant_deriv", "eq", "near", "warrant NEAR(20) derivative", "mined", "issuer"),
    # ---- lane-13 sampling ask (2026-11-29): hard-form families with no
    # dedicated leaves in the original 146; counts-first on the same grid.
    # AOCI / reclassification rows (residue signature surface forms)
    ("gen.accum_oci", "gen", "phrase", '"accumulated other comprehensive income"', "lane13-ask", "evidence"),
    ("gen.reclass_out_of_aoci", "gen", "phrase", '"reclassifications out of accumulated other comprehensive income"', "lane13-ask", "evidence"),
    ("gen.reclassed_out_of_aoci", "gen", "phrase", '"reclassified out of accumulated other comprehensive income"', "lane13-ask", "evidence"),
    ("gen.amounts_reclassed_aoci", "gen", "phrase", '"amounts reclassified out of accumulated other comprehensive income"', "lane13-ask", "evidence"),
    ("gen.reclass_adjustment", "gen", "phrase", '"reclassification adjustment"', "lane13-ask", "evidence"),
    ("gen.reclass_adjustments", "gen", "phrase", '"reclassification adjustments"', "lane13-ask", "evidence"),
    ("gen.near_reclass_aoci", "gen", "near", 'reclassification NEAR(20) "accumulated other comprehensive income"', "lane13-ask", "evidence"),
    # participation forms (CR family; two gold specimens)
    ("cr.risk_participation", "cr", "phrase", '"risk participation"', "lane13-ask", "evidence"),
    ("cr.risk_participations", "cr", "phrase", '"risk participations"', "lane13-ask", "evidence"),
    ("cr.swap_participation", "cr", "phrase", '"swap participation"', "lane13-ask", "evidence"),
    ("cr.swap_participations", "cr", "phrase", '"swap participations"', "lane13-ask", "evidence"),
    ("cr.near_participation_swap", "cr", "near", "participation NEAR(20) swap", "lane13-ask", "evidence"),
    # dedesignation language
    ("gen.dedesignated", "gen", "term", "dedesignated", "lane13-ask", "evidence"),
    ("gen.dedesignation", "gen", "term", "dedesignation", "lane13-ask", "evidence"),
    ("gen.discontinued_hedge_acct", "gen", "phrase", '"discontinued hedge accounting"', "lane13-ask", "evidence"),
    ("gen.no_longer_designated", "gen", "phrase", '"no longer designated"', "lane13-ask", "evidence"),
    ("gen.near_dedesig_hedge", "gen", "near", "dedesignated NEAR(20) hedge", "lane13-ask", "evidence"),
    # ---- crypto family (lane13-ask addition, 2026-11-29): its own class,
    # never folded into CP (physical-commodity complex) or FX; vocabulary
    # from the battery's crypto.json (core terms + strict context forms).
    # Ticker forms (BTC/ETH) are not leaves: EFTS token search on tickers
    # is unreliable; the named forms carry the draw.
    ("crypto.bitcoin", "crypto", "term", "bitcoin OR bitcoins", "lane13-ask", "evidence"),
    ("crypto.ethereum", "crypto", "term", "ethereum", "lane13-ask", "evidence"),
    ("crypto.crypto_term", "crypto", "term", "crypto", "lane13-ask", "evidence"),
    ("crypto.cryptocurrency", "crypto", "term", "cryptocurrency OR cryptocurrencies", "lane13-ask", "evidence"),
    ("crypto.bitcoin_futures", "crypto", "phrase", '"bitcoin futures"', "lane13-ask", "evidence"),
    ("crypto.bitcoin_future", "crypto", "phrase", '"bitcoin future"', "lane13-ask", "evidence"),
    ("crypto.crypto_derivatives", "crypto", "phrase", '"crypto derivatives"', "lane13-ask", "evidence"),
    ("crypto.cryptocurrency_derivatives", "crypto", "phrase", '"cryptocurrency derivatives"', "lane13-ask", "evidence"),
    ("crypto.digital_assets", "crypto", "phrase", '"digital assets"', "lane13-ask", "evidence"),
    ("crypto.digital_asset", "crypto", "phrase", '"digital asset"', "lane13-ask", "evidence"),
    ("crypto.stablecoin", "crypto", "term", "stablecoin OR stablecoins", "lane13-ask", "evidence"),
    ("crypto.virtual_currency", "crypto", "phrase", '"virtual currency"', "lane13-ask", "evidence"),
    ("crypto.digital_currency", "crypto", "phrase", '"digital currency"', "lane13-ask", "evidence"),
    ("crypto.near_crypto_deriv", "crypto", "near", "crypto NEAR(20) derivative", "lane13-ask", "evidence"),
    ("crypto.near_bitcoin_futures", "crypto", "near", "bitcoin NEAR(10) futures", "lane13-ask", "evidence"),
    ("crypto.blockchain", "crypto", "term", "blockchain", "lane13-ask", "context"),
    ("crypto.distributed_ledger", "crypto", "phrase", '"distributed ledger"', "lane13-ask", "context"),
    ("crypto.smart_contracts", "crypto", "phrase", '"smart contracts"', "lane13-ask", "context"),
    ("crypto.digital_tokens", "crypto", "phrase", '"digital tokens"', "lane13-ask", "context"),
    # ---- contamination (never evidence; prices the exclusion layer)
    ("eq.stock_options", "eq", "phrase", '"stock options"', "mined", "contamination"),
    ("eq.option_pricing_model", "eq", "phrase", '"option pricing model"', "mined", "contamination"),
    ("eq.black_scholes", "eq", "phrase", '"black scholes"', "tag-template", "contamination"),
    ("eq.monte_carlo", "eq", "phrase", '"monte carlo"', "mined", "contamination"),
    # ---- battery-gap adoptions (lane 14 adoption pricing, 2026-12-05:
    # 860 candidates priced against lane 13's gold frame; ADOPT at
    # P(ACTIVE_YE|hit) >= .90 on >= 3 ACTIVE_YE hits; fragments at
    # pricing/battery-gap-*-pricing-20261205). Queries carry the
    # mining token-space form as priced (amt0000 = the amount-token
    # class); NEAR at the pricing window of 10 tokens. The four
    # HOLD-AS-STRATUM candidates do not enter. ir.and_when_deemed is
    # thin on its face (6 hits, all ACTIVE_YE) — its source carries
    # the flag. ir.rate_swaps_amt is TOKEN-SPACE-ONLY (disposition,
    # lane 02 universe-counts census, 2026-12-05): amt0000 is a
    # mining normalization token with no EFTS-expressible form and
    # no register convention — the leaf prices and evaluates in
    # token space (the local leg) but is NOT EFTS-fireable as
    # entered and does not count in the fireable population until
    # an expressible re-form is priced on gold; its source carries
    # the mark.
    ("ir.rate_swaps_amt", "ir", "phrase", '"rate swaps amt0000"', "battery-gap-tokenonly", "evidence"),
    ("ir.rate_swaps_are", "ir", "phrase", '"rate swaps are"', "battery-gap", "evidence"),
    ("ir.the_swaps", "ir", "phrase", '"the swaps"', "battery-gap", "evidence"),
    ("ir.cash_near_swaps", "ir", "near", "cash NEAR(10) swaps", "battery-gap", "evidence"),
    ("ir.and_when_deemed", "ir", "phrase", '"and when deemed"', "battery-gap-thin", "evidence"),
    ("fx.currencies_near_forward", "fx", "near", "currencies NEAR(10) forward", "battery-gap", "evidence"),
    ("eq.high_net_worth", "eq", "phrase", '"high-net-worth"', "battery-gap", "evidence"),
    ("eq.observable_near_warrants", "eq", "near", "observable NEAR(10) warrants", "battery-gap", "evidence"),
    ("eq.annuity_business", "eq", "phrase", '"annuity business"', "battery-gap", "evidence"),
    ("eq.level_premium", "eq", "phrase", '"level premium"', "battery-gap", "evidence"),
    ("eq.decrease_near_warrant", "eq", "near", "decrease NEAR(10) warrant", "battery-gap", "evidence"),
    # ---- v3.5 adoptions (lane 13 v35 pricing on the register live
    # frame, snapshot 6a187ef4: 51,344 events, 8,588 decided; census
    # ADOPT 2 / HOLD 16 / REJECT 13 over the 31 kept _v35 leaves;
    # record at scratch/lane13-v35-pricing). Ids carried verbatim
    # from the pricing record — they are the join key to the fired
    # hitsets. Both leaves carry the AND-of-phrases form exactly as
    # priced and fired; kind "and" names that form (the battery's
    # first AND-form entries). The ir leaf enters as positive class
    # evidence (precision .8545 non-inactive / .8050 ACTIVE-only on
    # 323 fired keys, recall .1175). The eq leaf's price is a
    # negative stratum — P(INACTIVE) .8007 on 2,132 fired keys for
    # the ASC 718 stock-compensation signature — so it enters in
    # the scope-out/context role its price supports, never as eq
    # class evidence.
    ("v35_chk_ir_rate_lock_commit_v35", "ir", "and", '"interest rate" AND "rate lock" AND "commitments"', "v35-pricing", "evidence"),
    ("v35_chk_eq_scopeout_asc718_v35", "eq", "and", '"stock options" AND "718" AND "compensation"', "v35-pricing", "context"),
]

LEAVES = [
    {"id": i, "class": c, "kind": k, "query": q, "source": s, "role": r}
    for (i, c, k, q, s, r) in L
]

# SPEC S7 specific families (owner direction 2026-11-29): currency-specific
# and commodity-specific term lists - row sources in their own right for the
# thin-cell draws. Phrase leaves per named currency / commodity.
for _cur, _cid in [("euro", "euro"), ("Japanese yen", "japanese_yen"),
                   ("pound sterling", "pound_sterling"),
                   ("Canadian dollar", "canadian_dollar"),
                   ("Australian dollar", "australian_dollar"),
                   ("Swiss franc", "swiss_franc"), ("Mexican peso", "mexican_peso"),
                   ("Chinese yuan", "chinese_yuan"), ("renminbi", "renminbi"),
                   ("Brazilian real", "brazilian_real"), ("Korean won", "korean_won"),
                   ("Indian rupee", "indian_rupee")]:
    LEAVES.append({"id": f"fx.cur_{_cid}", "class": "fx", "kind": "phrase",
                   "query": f'"{_cur}"', "source": "spec7-specific", "role": "evidence"})
for _com, _cid in [("crude oil", "crude_oil"), ("natural gas", "natural_gas"),
                   ("heating oil", "heating_oil"), ("gasoline", "gasoline"),
                   ("gold", "gold"), ("silver", "silver"), ("copper", "copper"),
                   ("aluminum", "aluminum"), ("corn", "corn"), ("wheat", "wheat"),
                   ("soybeans", "soybeans"), ("cattle", "cattle"),
                   ("coffee", "coffee"), ("electricity", "electricity"),
                   ("coal", "coal"), ("propane", "propane")]:
    LEAVES.append({"id": f"cp.com_{_cid}", "class": "cp", "kind": "phrase",
                   "query": f'"{_com}"', "source": "spec7-specific", "role": "evidence"})

# EQ growth-queue family (coordinator clearance 2026-11-29, on lane 15's
# pass-2 forms in pricing/eq_pass2.py): the eight acct-cik growth families
# at hit-set scale for the EQ collision census. One leaf per EFTS surface:
# plural-optional phrase forms pair singular/plural (the battery's own
# convention - EFTS phrase search does not fold plurals); window/NEAR
# forms carry anchor-token approximations, named per leaf in its role.
_GQ = [
    ("eq.gq_conv_option_liab", "phrase", '"conversion option liability"', "conv_option_liability: conv_option_liab"),
    ("eq.gq_conv_option_liabs", "phrase", '"conversion option liabilities"', "conv_option_liability: conv_option_liab (plural)"),
    ("eq.gq_conv_option_any", "phrase", '"conversion option"', "conv_option_liability: conv_option_any"),
    ("eq.gq_conv_option_anys", "phrase", '"conversion options"', "conv_option_liability: conv_option_any (plural)"),
    ("eq.gq_bifurcated_conv_option", "phrase", '"bifurcated conversion option"', "bifurcated_conversion: bifurcated_conv_option"),
    ("eq.gq_bifurcated_conv_options", "phrase", '"bifurcated conversion options"', "bifurcated_conversion: bifurcated_conv_option (plural)"),
    ("eq.gq_bifurcated_conv_deriv", "near", "bifurcated NEAR(15) conversion", "bifurcated_conversion: bifurcated_conv_deriv (window form as NEAR(15) approximation)"),
    ("eq.gq_embedded_conv", "phrase", '"embedded conversion option"', "bifurcated_conversion: embedded_conv"),
    ("eq.gq_embedded_convs", "phrase", '"embedded conversion options"', "bifurcated_conversion: embedded_conv (plural)"),
    ("eq.gq_no_bifurcation", "phrase", '"no bifurcation"', "bifurcated_conversion: no_bifurcation (negative window form as phrase approximation)"),
    ("eq.gq_call_warrant", "phrase", '"call warrant"', "call_put_warrants: call_warrant"),
    ("eq.gq_call_warrants", "phrase", '"call warrants"', "call_put_warrants: call_warrant (plural)"),
    ("eq.gq_put_warrant", "phrase", '"put warrant"', "call_put_warrants: put_warrant"),
    ("eq.gq_put_warrants", "phrase", '"put warrants"', "call_put_warrants: put_warrant (plural)"),
    ("eq.gq_call_spread", "phrase", '"call spread"', "call_spreads: call_spread"),
    ("eq.gq_call_spreads", "phrase", '"call spreads"', "call_spreads: call_spread (plural)"),
    ("eq.gq_capped_call", "phrase", '"capped call"', "capped_calls: capped_call"),
    ("eq.gq_capped_calls", "phrase", '"capped calls"', "capped_calls: capped_call (plural)"),
    ("eq.gq_asr", "phrase", '"accelerated share repurchase"', "asr: asr"),
    ("eq.gq_asrs", "phrase", '"accelerated share repurchases"', "asr: asr (plural)"),
    ("eq.gq_asr_completed", "phrase", '"completed accelerated share repurchase"', "asr: asr_completed (window form as phrase approximation)"),
    ("eq.gq_margin_loan", "phrase", '"margin loan"', "margin_loans: margin_loan"),
    ("eq.gq_margin_loans", "phrase", '"margin loans"', "margin_loans: margin_loan (plural)"),
    ("eq.gq_index_bare", "phrase", '"stock index"', "market_index: index_bare (generic arm only - the named-index arms are not one EFTS phrase)"),
    ("eq.gq_index_instrument_opt", "phrase", '"index options"', "market_index: index_instrument (options arm)"),
    ("eq.gq_index_instrument_fut", "phrase", '"index futures"', "market_index: index_instrument (futures arm)"),
    ("eq.gq_margin_loan_near_deriv", "near", "margin NEAR(20) derivative", "margin_loans: margin_loan_near_deriv (anchor-token approximation of the pass-2 NEAR pair)"),
    ("eq.gq_warrant_near_held", "near", "warrant NEAR(20) held", "call_put_warrants: warrant_near_held (anchor-token approximation)"),
    ("eq.gq_index_near_deriv", "near", "index NEAR(20) derivative", "market_index: index_near_deriv (anchor-token approximation)"),
    ("eq.gq_asr_near_outstanding", "near", "accelerated NEAR(20) outstanding", "asr: asr_near_outstanding (anchor-token approximation)"),
]
for _id, _kind, _q, _role in _GQ:
    LEAVES.append({"id": _id, "class": "eq", "kind": _kind, "query": _q,
                   "source": "lane15-eq-queue", "role": _role})

# NEAR companions for the loose-designated growth-queue forms (owner form
# direction 2026-11-29): tight forms fire as phrases; loose forms also
# fire as NEAR (term NEAR class context, standing width 15) and the
# counts price both shapes, so the designation is measured, not guessed.
# Loose designations follow lane 15's pass-2 pricing (bare/issuer-side/
# context forms). The two window-approximation forms (no_bifurcation,
# asr_completed) carry no companion - a second approximation would muddy
# their basis; stated in the census account.
_GQN = [
    ("eq.gq_conv_option_any_near", "conversion NEAR(15) option", "conv_option_liability: conv_option_any NEAR companion (loose)"),
    ("eq.gq_call_warrant_near", "call NEAR(15) warrant", "call_put_warrants: call_warrant NEAR companion (loose)"),
    ("eq.gq_put_warrant_near", "put NEAR(15) warrant", "call_put_warrants: put_warrant NEAR companion (loose)"),
    ("eq.gq_margin_loan_near", "margin NEAR(15) loan", "margin_loans: margin_loan NEAR companion (loose)"),
    ("eq.gq_index_bare_near", "stock NEAR(15) index", "market_index: index_bare NEAR companion (loose)"),
    ("eq.gq_asr_near", "accelerated NEAR(15) repurchase", "asr: asr NEAR companion (loose)"),
]
for _id, _q, _role in _GQN:
    LEAVES.append({"id": _id, "class": "eq", "kind": "near", "query": _q,
                   "source": "lane15-eq-queue", "role": _role})

# PnL/AOCI statement-location family (G2) - commissioned on its decision-
# tree pass (owner direction 2026-11-29; pass record in
# harvest/pool-account-2026-11-29.md). Signature form: acct-cik
# prefilter_evidence's BS_LOC_REGEX composition - FINANCIAL_OUTCOME_VERBS
# within 5 words of a BALANCE_SHEET_LOCATION. EFTS surfaces: the five
# outcome verbs x the three location head tokens (earnings / income /
# equity) as NEAR(8) leaves (the source window is verb + <=5 words +
# location), plus the tight AOCI / location phrase forms. The two
# classification verbs (classified as, component of) are excluded -
# classification, not outcome; named here.
_PNL_VERBS = ["recognized", "recorded", "reflected", "reported", "included"]
_PNL_LOCS = ["earnings", "income", "equity"]
for _v in _PNL_VERBS:
    for _l in _PNL_LOCS:
        LEAVES.append({"id": f"gen.sig_{_v}_{_l}", "class": "gen", "kind": "near",
                       "query": f"{_v} NEAR(8) {_l}", "source": "tree-pass-pnl-aoci",
                       "role": f"statement-location signature: {_v} NEAR(8) {_l} (BS_LOC_REGEX composition)"})
for _id, _q, _role in [
    ("gen.aoci_accum_income", '"accumulated other comprehensive income"', "AOCI phrase form (tight)"),
    ("gen.aoci_accum_loss", '"accumulated other comprehensive loss"', "AOCI phrase form (tight)"),
    ("gen.sig_comprehensive_income", '"comprehensive income"', "statement-location term (PnL/AOCI family)"),
    ("gen.sig_statement_operations", '"statement of operations"', "statement-location term (PnL/AOCI family)"),
]:
    LEAVES.append({"id": _id, "class": "gen", "kind": "phrase", "query": _q,
                   "source": "tree-pass-pnl-aoci", "role": _role})

# Exotic-options mechanism check (owner, 2026-11-29): do the mechanism
# forms appear in EFTS at all - counts first, appearance account per form
# x era, true zeros stated. Intake shaping: tight forms as phrases, loose
# forms also as NEAR with class context (option). The commodity-option
# specifics (ag / metals) join on lane 06's list when it lands.
_EXOTIC = [
    ("gen.x_strike_price", "phrase", '"strike price"', "strike mechanism (tight)"),
    ("gen.x_strike_prices", "phrase", '"strike prices"', "strike mechanism (tight, plural)"),
    ("gen.x_strike_near", "near", "strike NEAR(10) option", "strike mechanism NEAR companion (loose, class context option)"),
    ("gen.x_barrier_option", "phrase", '"barrier option"', "barrier structure (tight)"),
    ("gen.x_barrier_options", "phrase", '"barrier options"', "barrier structure (tight, plural)"),
    ("gen.x_barrier_near", "near", "barrier NEAR(10) option", "barrier structure NEAR companion (loose)"),
    ("gen.x_knockin_option", "phrase", '"knock-in option"', "barrier structure family: knock-in"),
    ("gen.x_knockout_option", "phrase", '"knock-out option"', "barrier structure family: knock-out"),
    ("gen.x_asian_option", "phrase", '"Asian option"', "Asian structure (tight)"),
    ("gen.x_asian_options", "phrase", '"Asian options"', "Asian structure (tight, plural)"),
    ("gen.x_asian_near", "near", "asian NEAR(10) option", "Asian structure NEAR companion (loose)"),
    ("gen.x_lookback_option", "phrase", '"lookback option"', "lookback structure (tight)"),
    ("gen.x_lookback_options", "phrase", '"lookback options"', "lookback structure (tight, plural)"),
    ("gen.x_lookback_near", "near", "lookback NEAR(10) option", "lookback structure NEAR companion (loose)"),
    ("gen.x_binary_option", "phrase", '"binary option"', "digital/binary structure"),
    ("gen.x_binary_options", "phrase", '"binary options"', "digital/binary structure (plural)"),
    ("gen.x_digital_option", "phrase", '"digital option"', "digital/binary structure"),
    ("gen.x_digital_options", "phrase", '"digital options"', "digital/binary structure (plural)"),
]
for _id, _kind, _q, _role in _EXOTIC:
    LEAVES.append({"id": _id, "class": "gen", "kind": _kind, "query": _q,
                   "source": "owner-exotic-check", "role": _role})

# Instrument-saturation tail (owner direction 2026-11-29): counts first,
# appearance account per form x era, true zeros stated. Built from the
# generator space - the 8 undrawn pool terms first (special / trading /
# core prefixed forms + the activities suffix expanded), then the named
# tail specimens. Tight forms as phrases, loose forms with NEAR
# companions per the intake rule. Treasury locks already stand counted
# (ir.treasury_lock / ir.treasury_locks) - their exposure check rides
# this fire by citation, not re-count.
_TAIL = [
    ("gen.tail_special_futures", "gen", "phrase", '"special futures"', "generator pool term (undrawn): special futures"),
    ("gen.tail_special_futures_near", "gen", "near", "special NEAR(10) futures", "special futures NEAR companion (loose)"),
    ("gen.tail_special_other", "gen", "phrase", '"special other"', "generator pool term (undrawn): special other"),
    ("gen.tail_special_other_near", "gen", "near", "special NEAR(10) other", "special other NEAR companion (loose)"),
    ("gen.tail_special_swap", "gen", "phrase", '"special swap"', "generator pool term (undrawn): special swap"),
    ("gen.tail_special_swap_near", "gen", "near", "special NEAR(10) swap", "special swap NEAR companion (loose)"),
    ("gen.tail_special_spread", "gen", "phrase", '"special spread"', "generator pool term (undrawn): special spread"),
    ("gen.tail_special_spread_near", "gen", "near", "special NEAR(10) spread", "special spread NEAR companion (loose)"),
    ("gen.tail_trading_collar", "gen", "phrase", '"trading collar"', "generator pool term (undrawn): trading collar"),
    ("gen.tail_trading_collar_near", "gen", "near", "trading NEAR(10) collar", "trading collar NEAR companion (loose)"),
    ("gen.tail_trading_option", "gen", "phrase", '"trading option"', "generator pool term (undrawn): trading option"),
    ("gen.tail_trading_option_near", "gen", "near", "trading NEAR(10) option", "trading option NEAR companion (loose)"),
    ("gen.tail_core_option", "gen", "phrase", '"core option"', "generator pool term (undrawn): core option"),
    ("gen.tail_core_option_near", "gen", "near", "core NEAR(10) option", "core option NEAR companion (loose)"),
    ("gen.tail_derivative_activities", "gen", "phrase", '"derivative activities"', "activities suffix, expanded: derivative activities"),
    ("gen.tail_futures_activities", "gen", "phrase", '"futures activities"', "activities suffix, expanded: futures activities"),
    ("gen.tail_swap_activities", "gen", "phrase", '"swap activities"', "activities suffix, expanded: swap activities"),
    ("ir.tail_basis_swap", "ir", "phrase", '"basis swap"', "tail specimen: basis swap"),
    ("ir.tail_basis_swaps", "ir", "phrase", '"basis swaps"', "tail specimen: basis swap (plural)"),
    ("fx.tail_participating_forward", "fx", "phrase", '"participating forward"', "tail specimen: participating forward"),
    ("fx.tail_participating_forwards", "fx", "phrase", '"participating forwards"', "tail specimen: participating forward (plural)"),
    ("gen.tail_costless_collar", "gen", "phrase", '"costless collar"', "tail specimen: costless collar"),
    ("gen.tail_costless_collars", "gen", "phrase", '"costless collars"', "tail specimen: costless collar (plural)"),
    ("gen.tail_contract_for_difference", "gen", "phrase", '"contract for difference"', "tail specimen: CfD"),
    ("gen.tail_contracts_for_difference", "gen", "phrase", '"contracts for difference"', "tail specimen: CfD (plural)"),
    ("gen.tail_cfd_term", "gen", "term", "CFD", "tail specimen: CfD acronym (loose - collisions priced by the count)"),
    ("gen.tail_spot_deferred_forward", "gen", "phrase", '"spot deferred forward"', "tail specimen: spot deferred forward"),
    ("gen.tail_deferred_near_forward", "gen", "near", "deferred NEAR(10) forward", "spot deferred forward NEAR companion (loose)"),
    ("ir.tail_swaption", "ir", "term", "swaption", "tail specimen: swaption"),
    ("ir.tail_swaptions", "ir", "term", "swaptions", "tail specimen: swaption (plural)"),
    ("ir.tail_forward_starting_swap", "ir", "phrase", '"forward-starting swap"', "tail specimen: forward-starting swap"),
    ("ir.tail_forward_starting_swap_nh", "ir", "phrase", '"forward starting swap"', "tail specimen: forward-starting swap (unhyphenated)"),
    ("ir.tail_amortizing_swap", "ir", "phrase", '"amortizing swap"', "tail specimen: amortizing swap"),
    ("ir.tail_amortizing_swaps", "ir", "phrase", '"amortizing swaps"', "tail specimen: amortizing swap (plural)"),
]
for _id, _cls, _kind, _q, _role in _TAIL:
    LEAVES.append({"id": _id, "class": _cls, "kind": _kind, "query": _q,
                   "source": "owner-tail-search", "role": _role})

# SPEC S7 NEAR-draw family (lane 13 commission, commit 2c43015; counts first).
# CR x FAS 133: cds_phrase NEAR lane 14's priced anchors (notional / fair
# value, width 20 priced in pricing/cr-anchor-set.md). IR callable / CMS
# and FX participating forward: anchor sets unlanded - anchor side counted
# on the register's priced forms (notional / fair value) with the
# substitution named; widths unpriced for these forms, so both standing
# widths (20 and 8) are counted. EXITED x ir/fx: the generator's three
# activity phrases NEAR the same substituted anchors, both widths.
LEAVES += [
    {"id": "cr.nd_cds_near_notional", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "cr.nd_cds_pl_near_notional", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "cr.nd_cds_near_fv", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "cr.nd_cds_pl_near_fv", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "ir.nd_callable_swap", "class": "ir", "kind": "phrase", "query": "\"callable swap\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "ir.nd_callable_swaps", "class": "ir", "kind": "phrase", "query": "\"callable swaps\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "ir.nd_cms_swap", "class": "ir", "kind": "phrase", "query": "\"cms swap\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "ir.nd_cms_swaps", "class": "ir", "kind": "phrase", "query": "\"cms swaps\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "ir.nd_cm_swap", "class": "ir", "kind": "phrase", "query": "\"constant maturity swap\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "ir.nd_cm_swaps", "class": "ir", "kind": "phrase", "query": "\"constant maturity swaps\"", "source": "spec7-near-draw", "role": "evidence"},
]
LEAVES += [
    {"id": "gen.nd_deriv_act_near20_notional", "class": "gen", "kind": "near", "query": "\"derivative activities\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_deriv_act_near8_notional", "class": "gen", "kind": "near", "query": "\"derivative activities\" NEAR(8) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_deriv_act_near20_fv", "class": "gen", "kind": "near", "query": "\"derivative activities\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_deriv_act_near8_fv", "class": "gen", "kind": "near", "query": "\"derivative activities\" NEAR(8) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_futures_act_near20_notional", "class": "gen", "kind": "near", "query": "\"futures activities\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_futures_act_near8_notional", "class": "gen", "kind": "near", "query": "\"futures activities\" NEAR(8) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_futures_act_near20_fv", "class": "gen", "kind": "near", "query": "\"futures activities\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_futures_act_near8_fv", "class": "gen", "kind": "near", "query": "\"futures activities\" NEAR(8) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_swap_act_near20_notional", "class": "gen", "kind": "near", "query": "\"swap activities\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_swap_act_near8_notional", "class": "gen", "kind": "near", "query": "\"swap activities\" NEAR(8) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_swap_act_near20_fv", "class": "gen", "kind": "near", "query": "\"swap activities\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "gen.nd_swap_act_near8_fv", "class": "gen", "kind": "near", "query": "\"swap activities\" NEAR(8) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwd_near20_notional", "class": "fx", "kind": "near", "query": "\"participating forward\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwd_near8_notional", "class": "fx", "kind": "near", "query": "\"participating forward\" NEAR(8) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwd_near20_fv", "class": "fx", "kind": "near", "query": "\"participating forward\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwd_near8_fv", "class": "fx", "kind": "near", "query": "\"participating forward\" NEAR(8) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwds_near20_notional", "class": "fx", "kind": "near", "query": "\"participating forwards\" NEAR(20) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwds_near8_notional", "class": "fx", "kind": "near", "query": "\"participating forwards\" NEAR(8) notional", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwds_near20_fv", "class": "fx", "kind": "near", "query": "\"participating forwards\" NEAR(20) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
    {"id": "fx.nd_partfwds_near8_fv", "class": "fx", "kind": "near", "query": "\"participating forwards\" NEAR(8) \"fair value\"", "source": "spec7-near-draw", "role": "evidence"},
]

# IR NEAR-draw compositions on lane 04's priced anchor set
# (pricing/ir-anchor-set.md, commit 2ab9ed9): anchors notional /
# designated / fair value / outstanding at NEAR-20 (headline) and
# NEAR-35 (priced sensitivity); the instrument operand is replaced by
# the quoted target phrase. Designated is post-2001 - the EFTS grid
# (2001-2025) sits inside that bound by construction. EXITED x ir
# rides the plain-swap set whole: the NEAR-20 compositions are the
# existing ir.near_swap_* leaves (counted); the NEAR-35 set is new.
LEAVES += [
    {"id": "ir.nd_callable_near20_notional", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(20) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near35_notional", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(35) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near20_designated", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(20) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near35_designated", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(35) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near20_fv", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(20) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near35_fv", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(35) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near20_outstanding", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(20) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callable_near35_outstanding", "class": "ir", "kind": "near", "query": "\"callable swap\" NEAR(35) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near20_notional", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(20) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near35_notional", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(35) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near20_designated", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(20) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near35_designated", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(35) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near20_fv", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(20) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near35_fv", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(35) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near20_outstanding", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(20) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_callables_near35_outstanding", "class": "ir", "kind": "near", "query": "\"callable swaps\" NEAR(35) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near20_notional", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(20) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near35_notional", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(35) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near20_designated", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(20) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near35_designated", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(35) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near20_fv", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(20) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near35_fv", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(35) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near20_outstanding", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(20) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cm_near35_outstanding", "class": "ir", "kind": "near", "query": "\"constant maturity swap\" NEAR(35) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near20_notional", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(20) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near35_notional", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(35) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near20_designated", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(20) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near35_designated", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(35) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near20_fv", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(20) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near35_fv", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(35) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near20_outstanding", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(20) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_cms_near35_outstanding", "class": "ir", "kind": "near", "query": "\"constant maturity swaps\" NEAR(35) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_swap_near35_notional", "class": "ir", "kind": "near", "query": "swap NEAR(35) notional", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_swap_near35_designated", "class": "ir", "kind": "near", "query": "swap NEAR(35) designated", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_swap_near35_fv", "class": "ir", "kind": "near", "query": "swap NEAR(35) \"fair value\"", "source": "spec7-near-draw-ir", "role": "evidence"},
    {"id": "ir.nd_swap_near35_outstanding", "class": "ir", "kind": "near", "query": "swap NEAR(35) outstanding", "source": "spec7-near-draw-ir", "role": "evidence"},
]

# CR prefixed usage-verb anchor family (lane 14's extension of
# pricing/cr-anchor-set.md under SPEC S7 0425471): cds_phrase NEAR the
# attested prefixed forms - subjects we / the Company, verbs enter
# into / purchase / use / hold / sell in their attested forms. The
# family carries no priced width; both CR-priced widths (20, the FAS
# 133 cell's anchor width, and 30, the participation width) counted.
LEAVES += [
    {"id": "cr.ndv_cds_company_enters_into_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company enters into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_enters_into_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company enters into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_purchases_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company purchases\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_purchases_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company purchases\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_we_purchase_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"we purchase\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_we_purchase_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"we purchase\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_uses_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company uses\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_uses_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company uses\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_entered_into_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_entered_into_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_has_entered_into_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company has entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_has_entered_into_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company has entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_holds_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company holds\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_holds_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company holds\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_purchased_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_purchased_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_has_purchased_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company has purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_has_purchased_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company has purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_sells_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company sells\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_sells_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company sells\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_sold_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_sold_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_has_sold_20", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(20) \"the Company has sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_company_has_sold_30", "class": "cr", "kind": "near", "query": "\"credit default swap\" NEAR(30) \"the Company has sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_enters_into_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company enters into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_enters_into_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company enters into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_purchases_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company purchases\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_purchases_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company purchases\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_we_purchase_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"we purchase\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_we_purchase_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"we purchase\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_uses_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company uses\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_uses_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company uses\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_entered_into_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_entered_into_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_has_entered_into_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company has entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_has_entered_into_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company has entered into\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_holds_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company holds\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_holds_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company holds\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_purchased_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_purchased_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_has_purchased_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company has purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_has_purchased_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company has purchased\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_sells_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company sells\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_sells_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company sells\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_sold_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_sold_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_has_sold_20", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(20) \"the Company has sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
    {"id": "cr.ndv_cds_pl_company_has_sold_30", "class": "cr", "kind": "near", "query": "\"credit default swaps\" NEAR(30) \"the Company has sold\"", "source": "spec7-near-draw-cr-verbs", "role": "evidence"},
]

# ---- NU NEAR tranche 1 (lane 11; source "lane11-near-t1";
# record pricing/nonuse-near-tranche1.md, 3ab8a2a) — absence-side
# NEAR pairs: a denial/absence token NEAR an instrument token.
LEAVES += [
    {"id": "gen.nu_none_outstanding", "class": "gen", "kind": "near", "query": "none NEAR(10) outstanding", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "ir.nu_none_swaps", "class": "ir", "kind": "near", "query": "none NEAR(10) swaps", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "fx.nu_none_forwards", "class": "fx", "kind": "near", "query": "none NEAR(10) forwards", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "cp.nu_none_futures", "class": "cp", "kind": "near", "query": "none NEAR(10) futures", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_none_contracts", "class": "gen", "kind": "near", "query": "none NEAR(10) contracts", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_not_derivatives", "class": "gen", "kind": "near", "query": "not NEAR(10) derivatives", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "ir.nu_not_swaps", "class": "ir", "kind": "near", "query": "not NEAR(10) swaps", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "fx.nu_not_forwards", "class": "fx", "kind": "near", "query": "not NEAR(10) forwards", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_never_derivatives", "class": "gen", "kind": "near", "query": "never NEAR(10) derivatives", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_invest_derivatives", "class": "gen", "kind": "near", "query": "invest NEAR(8) derivatives", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_invest_hedging", "class": "gen", "kind": "near", "query": "invest NEAR(8) hedging", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_hedging_activities", "class": "gen", "kind": "near", "query": "hedging NEAR(6) activities", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "fx.nu_date_used", "class": "fx", "kind": "near", "query": "date NEAR(6) used", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "fx.nu_date_entered", "class": "fx", "kind": "near", "query": "date NEAR(8) entered", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "cr.nu_participations_swaps", "class": "cr", "kind": "near", "query": "participations NEAR(10) swaps", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "cr.nu_cdx_index", "class": "cr", "kind": "near", "query": "cdx NEAR(10) index", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "cr.nu_cmbx_index", "class": "cr", "kind": "near", "query": "cmbx NEAR(10) index", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_deferred_gains", "class": "gen", "kind": "near", "query": "deferred NEAR(10) gains", "source": "lane11-near-t1", "role": "evidence"},
    {"id": "gen.nu_deferred_hedging", "class": "gen", "kind": "near", "query": "deferred NEAR(10) hedging", "source": "lane11-near-t1", "role": "evidence"},
]

# ---- NU NEAR tranche 2 (lane 11; source "lane11-near-t2";
# record pricing/nonuse-near-tranche2.md, c191b6b + 07ccf17) — the
# zero/nil x outstanding pairings and the immaterial family.
LEAVES += [
    {"id": "gen.nu_zero_outstanding", "class": "gen", "kind": "near", "query": "0 NEAR(10) outstanding", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "gen.nu_nil_outstanding", "class": "gen", "kind": "near", "query": "nil NEAR(10) outstanding", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "ir.nu_zero_swaps", "class": "ir", "kind": "near", "query": "0 NEAR(10) swaps", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "ir.nu_nil_swaps", "class": "ir", "kind": "near", "query": "nil NEAR(10) swaps", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "gen.nu_nil_derivatives", "class": "gen", "kind": "near", "query": "nil NEAR(10) derivatives", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "gen.nu_immaterial_derivatives", "class": "gen", "kind": "near", "query": "immaterial NEAR(10) derivatives", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "ir.nu_immaterial_swaps", "class": "ir", "kind": "near", "query": "immaterial NEAR(10) swaps", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "gen.nu_material_outstanding", "class": "gen", "kind": "near", "query": "material NEAR(10) outstanding", "source": "lane11-near-t2", "role": "evidence"},
    {"id": "gen.nu_not_material", "class": "gen", "kind": "near", "query": "not NEAR(6) material", "source": "lane11-near-t2", "role": "evidence"},
]


# ---- NU NEAR tranche 3 (lane 11; source "lane11-near-t3";
# record pricing/nonuse-near-tranche3.md, e91cf0c) — the zero-slot
# pairs and the respectively forms.
LEAVES += [
    {"id": "gen.nu_nil_notional_first", "class": "gen", "kind": "near", "query": "nil NEAR(5) notional", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_zero_notional_first", "class": "gen", "kind": "near", "query": "zero NEAR(5) notional", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_nil_notional_last", "class": "gen", "kind": "near", "query": "nil NEAR(12) notional", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_zero_notional_last", "class": "gen", "kind": "near", "query": "zero NEAR(12) notional", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "ir.nu_nil_swaps_first", "class": "ir", "kind": "near", "query": "nil NEAR(8) swaps", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "ir.nu_nil_swaps_last", "class": "ir", "kind": "near", "query": "nil NEAR(14) swaps", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_nil_nil", "class": "gen", "kind": "near", "query": "nil NEAR(4) nil", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_zero_zero", "class": "gen", "kind": "near", "query": "zero NEAR(4) zero", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_nil_respectively_last", "class": "gen", "kind": "near", "query": "nil NEAR(10) respectively", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_zero_respectively_last", "class": "gen", "kind": "near", "query": "zero NEAR(10) respectively", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_nil_respectively_first", "class": "gen", "kind": "near", "query": "nil NEAR(20) respectively", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_zero_respectively_first", "class": "gen", "kind": "near", "query": "zero NEAR(20) respectively", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_respectively_notional", "class": "gen", "kind": "near", "query": "respectively NEAR(15) notional", "source": "lane11-near-t3", "role": "evidence"},
    {"id": "gen.nu_no_outstanding", "class": "gen", "kind": "near", "query": "no NEAR(6) outstanding", "source": "lane11-near-t4", "role": "evidence"},
    {"id": "gen.nu_zero_previous", "class": "gen", "kind": "near", "query": "zero NEAR(4) previous", "source": "lane11-near-t4", "role": "evidence"},
    {"id": "gen.nu_not_significant", "class": "gen", "kind": "near", "query": "not NEAR(4) significant", "source": "lane11-near-t5", "role": "evidence"},
    {"id": "gen.nu_significant_outstanding", "class": "gen", "kind": "near", "query": "significant NEAR(10) outstanding", "source": "lane11-near-t5", "role": "evidence"},
]

# Withdrawn as standalone nonuse evidence leaves (owner ruling; record
# pricing/nonuse-near-smoke.md at ea962992, via lane 11): a NEAR pair with no
# derivative or hedging operand cannot find derivative usage or non-usage.
# Their merged counts stand as corpus measures; their hit sets do not enter
# the nonuse scoring population (stage-side composition only, at lane 13).
# Do not re-fire these as family leaves in later batteries.
WITHDRAWN_NONUSE = {
    "gen.zero_fv_none", "gen.zero_fv_nil", "gen.zero_fv_0",
    "fx.nu_date_used", "fx.nu_date_entered", "gen.nu_deferred_gains",
    "gen.nu_zero_outstanding", "gen.nu_nil_outstanding",
    "gen.nu_material_outstanding", "gen.nu_not_material",
    "gen.nu_nil_nil", "gen.nu_zero_zero",
    "gen.nu_nil_respectively_last", "gen.nu_zero_respectively_last",
    "gen.nu_nil_respectively_first", "gen.nu_zero_respectively_first",
    "gen.nu_zero_previous",
    "gen.nu_not_significant", "gen.nu_significant_outstanding",
    "gen.tail_special_other", "gen.tail_special_other_near",
}
# Composition leg only, not a standalone population (same ruling):
COMPOSITION_ONLY_NONUSE = {"gen.nu_no_outstanding", "gen.nu_none_outstanding", "gen.nu_none_contracts"}

# Unanchored component legs under the owner's anchor rule (SPEC section 7,
# retroactive form, 2026-11-30): these leaves carry no derivative or
# hedging anchor and measure nothing standalone; they live only as
# component legs of anchored compositions (the disambiguation attribute
# legs, the prefixed phrases' verb leg, the crypto mention vocabularies
# under the crypto price's ruling). Their counts stand as corpus
# measures. Audit of record: lane 02's full-list audit against lane 11's
# census (pricing/nonuse-near-smoke.md), 478 leaves.
UNANCHORED_COMPOSITION = {
    "gen.entered_into", "gen.fair_value", "gen.counterparty",
    "gen.oci", "gen.outstanding",
    "crypto.blockchain", "crypto.distributed_ledger", "crypto.digital_tokens",
}

if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "leaves.json"
    out.write_text(json.dumps(LEAVES, indent=1))
    print(f"{len(LEAVES)} leaves -> {out}")
