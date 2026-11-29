"""EFTS leaf list for the lane-02 harvest — authored data with provenance.

Leaves are flat EFTS queries (TERM surface forms OR'd at lemma level,
one PHRASE per leaf, NEAR with exactly two operands). Derivation:
  battery-core  — acct-cik core BASE x SUFFIX instrument lemmas
                  (battery/core.json), entering loose per SPEC S6.
  worked-shape  — QUERY-TREE-PLAN.md worked shapes (IR tree, anchors).
  structures    — battery/structures.md NEAR probe families.
  pass1-ir/cp/cr/eq — the lanes' priced build-ready sets (pricing/*-pass1.md).
  disambiguation — DISAMBIGUATION-PLAN.md anchors / bin reference shape.

Run on the venue as the harvest job's first step; emits leaves.json
beside the harvester. Also runnable anywhere — it is pure data.
"""
import json
from pathlib import Path

# (id, class, kind, query, source)
L = [
    # ---- general subject + anchor leaves (worked-shape / disambiguation)
    ("gen.derivative", "gen", "term", "derivative OR derivatives", "worked-shape"),
    ("gen.hedging", "gen", "term", "hedging", "worked-shape"),
    ("gen.hedge", "gen", "term", "hedge OR hedges", "worked-shape"),
    ("gen.forward", "gen", "term", "forward OR forwards", "battery-core"),
    ("gen.futures", "gen", "term", "future OR futures", "battery-core"),
    ("gen.option", "gen", "term", "option OR options", "battery-core"),
    ("gen.deriv_instruments", "gen", "phrase", '"derivative instruments"', "worked-shape"),
    ("gen.deriv_contracts", "gen", "phrase", '"derivative contracts"', "worked-shape"),
    ("gen.deriv_fin_instruments", "gen", "phrase", '"derivative financial instruments"', "worked-shape"),
    ("gen.hedge_accounting", "gen", "phrase", '"hedge accounting"', "disambiguation"),
    ("gen.derivatives_and_hedging", "gen", "phrase", '"derivatives and hedging"', "disambiguation"),
    ("gen.risk_management", "gen", "phrase", '"risk management"', "disambiguation"),
    ("gen.notional", "gen", "term", "notional", "disambiguation"),
    ("gen.fair_value", "gen", "phrase", '"fair value"', "disambiguation"),
    ("gen.designated", "gen", "term", "designated", "disambiguation"),
    ("gen.outstanding", "gen", "term", "outstanding", "disambiguation"),
    ("gen.counterparty", "gen", "term", "counterparty OR counterparties", "disambiguation"),
    ("gen.oci", "gen", "phrase", '"other comprehensive income"', "disambiguation"),
    # ---- IR (worked shape + pass 1 build-ready set)
    ("ir.swap", "ir", "term", "swap OR swaps", "worked-shape"),
    ("ir.cap", "ir", "term", "cap OR caps", "worked-shape"),
    ("ir.floor", "ir", "term", "floor OR floors", "worked-shape"),
    ("ir.collar", "ir", "term", "collar OR collars", "worked-shape"),
    ("ir.swaption", "ir", "term", "swaption OR swaptions", "worked-shape"),
    ("ir.interest_rate", "ir", "phrase", '"interest rate"', "pass1-ir"),
    ("ir.irs", "ir", "phrase", '"interest rate swap"', "pass1-ir"),
    ("ir.irs_pl", "ir", "phrase", '"interest rate swaps"', "pass1-ir"),
    ("ir.ircap", "ir", "phrase", '"interest rate cap"', "battery-core"),
    ("ir.irfloor", "ir", "phrase", '"interest rate floor"', "battery-core"),
    ("ir.ircollar", "ir", "phrase", '"interest rate collar"', "pass1-ir"),
    ("ir.swap_agreement", "ir", "phrase", '"swap agreement"', "pass1-ir"),
    ("ir.swap_agreements", "ir", "phrase", '"swap agreements"', "pass1-ir"),
    ("ir.treasury_lock", "ir", "phrase", '"treasury lock"', "pass1-ir"),
    ("ir.forward_starting", "ir", "phrase", '"forward starting swap"', "pass1-ir"),
    ("ir.ir_futures", "ir", "phrase", '"interest rate futures"', "pass1-ir"),
    ("ir.ir_contracts", "ir", "phrase", '"interest rate contracts"', "pass1-ir"),
    ("ir.basis_swap", "ir", "phrase", '"basis swap"', "battery-core"),
    ("ir.fra", "ir", "phrase", '"forward rate agreement"', "battery-core"),
    ("ir.near_ir_swap", "ir", "near", '"interest rate" NEAR(6) swap', "pass1-ir"),
    ("ir.near_swap_notional", "ir", "near", "swap NEAR(20) notional", "structures"),
    ("ir.near_swap_designated", "ir", "near", "swap NEAR(20) designated", "structures"),
    ("ir.near_swap_outstanding", "ir", "near", "swap NEAR(20) outstanding", "structures"),
    ("ir.near_swap_fv", "ir", "near", 'swap NEAR(20) "fair value"', "structures"),
    # ---- FX (battery named forms + worked shapes)
    ("fx.foreign_exchange", "fx", "phrase", '"foreign exchange"', "battery-core"),
    ("fx.foreign_currency", "fx", "phrase", '"foreign currency"', "battery-core"),
    ("fx.currency", "fx", "term", "currency OR currencies", "battery-core"),
    ("fx.currency_swap", "fx", "phrase", '"currency swap"', "battery-core"),
    ("fx.currency_swaps", "fx", "phrase", '"currency swaps"', "battery-core"),
    ("fx.cross_currency", "fx", "phrase", '"cross currency swap"', "battery-core"),
    ("fx.fx_contract", "fx", "phrase", '"foreign exchange contract"', "battery-core"),
    ("fx.fx_contracts", "fx", "phrase", '"foreign exchange contracts"', "battery-core"),
    ("fx.fx_forward", "fx", "phrase", '"foreign exchange forward"', "battery-core"),
    ("fx.fx_forwards", "fx", "phrase", '"foreign exchange forwards"', "battery-core"),
    ("fx.currency_forward", "fx", "phrase", '"currency forward"', "battery-core"),
    ("fx.currency_option", "fx", "phrase", '"currency option"', "battery-core"),
    ("fx.ndf", "fx", "phrase", '"non-deliverable forward"', "battery-core"),
    ("fx.near_currency_swap", "fx", "near", "currency NEAR(15) swap", "structures"),
    ("fx.near_currency_forward", "fx", "near", "currency NEAR(15) forward", "structures"),
    ("fx.near_currency_contract", "fx", "near", "currency NEAR(15) contract", "structures"),
    ("fx.near_fx_notional", "fx", "near", '"foreign exchange" NEAR(20) notional', "structures"),
    # ---- CP (pass 1: anchor NEARs carry the class; phrases precise)
    ("cp.commodity", "cp", "term", "commodity OR commodities", "pass1-cp"),
    ("cp.commodity_contract", "cp", "phrase", '"commodity contract"', "pass1-cp"),
    ("cp.commodity_contracts", "cp", "phrase", '"commodity contracts"', "pass1-cp"),
    ("cp.commodity_derivative", "cp", "phrase", '"commodity derivative"', "pass1-cp"),
    ("cp.commodity_derivatives", "cp", "phrase", '"commodity derivatives"', "pass1-cp"),
    ("cp.commodity_futures", "cp", "phrase", '"commodity futures"', "pass1-cp"),
    ("cp.commodity_swap", "cp", "phrase", '"commodity swap"', "battery-core"),
    ("cp.commodity_swaps", "cp", "phrase", '"commodity swaps"', "battery-core"),
    ("cp.commodity_price_risk", "cp", "phrase", '"commodity price risk"', "pass1-cp"),
    ("cp.natural_gas", "cp", "phrase", '"natural gas"', "battery-core"),
    ("cp.near_comm_designated", "cp", "near", "commodity NEAR(20) designated", "pass1-cp"),
    ("cp.near_comm_notional", "cp", "near", "commodity NEAR(20) notional", "pass1-cp"),
    ("cp.near_comm_fv", "cp", "near", 'commodity NEAR(20) "fair value"', "pass1-cp"),
    ("cp.near_deriv_comm", "cp", "near", "derivative NEAR(15) commodity", "pass1-cp"),
    ("cp.near_comm_contract", "cp", "near", "commodity NEAR(10) contract", "pass1-cp"),
    # ---- CR (pass 1 candidate build-ready set)
    ("cr.cds", "cr", "phrase", '"credit default swap"', "pass1-cr"),
    ("cr.cds_pl", "cr", "phrase", '"credit default swaps"', "pass1-cr"),
    ("cr.credit_default", "cr", "phrase", '"credit default"', "pass1-cr"),
    ("cr.cds_acronym", "cr", "term", "cds", "pass1-cr"),
    ("cr.credit_linked", "cr", "phrase", '"credit-linked note"', "pass1-cr"),
    ("cr.credit_linked_pl", "cr", "phrase", '"credit-linked notes"', "pass1-cr"),
    ("cr.cds_index", "cr", "phrase", '"credit default swap index"', "battery-core"),
    ("cr.near_credit_swap", "cr", "near", "credit NEAR(15) swap", "structures"),
    ("cr.near_cds_notional", "cr", "near", '"credit default swap" NEAR(15) notional', "structures"),
    # ---- EQ (pass 1: contracts only, per the warrants/convertibles boundary)
    ("eq.equity_swap", "eq", "phrase", '"equity swap"', "pass1-eq"),
    ("eq.equity_forward", "eq", "phrase", '"equity forward"', "pass1-eq"),
    ("eq.equity_derivative", "eq", "phrase", '"equity derivative"', "pass1-eq"),
    ("eq.equity_derivatives", "eq", "phrase", '"equity derivatives"', "pass1-eq"),
    ("eq.total_return_swap", "eq", "phrase", '"total return swap"', "pass1-eq"),
    ("eq.near_equity_swap", "eq", "near", "equity NEAR(15) swap", "structures"),
    ("eq.near_equity_forward", "eq", "near", "equity NEAR(15) forward", "structures"),
    ("eq.near_equity_contract", "eq", "near", "equity NEAR(15) contract", "structures"),
]

LEAVES = [
    {"id": i, "class": c, "kind": k, "query": q, "source": s}
    for (i, c, k, q, s) in L
]

if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "leaves.json"
    out.write_text(json.dumps(LEAVES, indent=1))
    print(f"{len(LEAVES)} leaves -> {out}")
