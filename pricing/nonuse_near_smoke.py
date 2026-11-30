"""Lane 11 - NEAR smoke test: candidate leaves vs filled templates + known negatives.

Local evidence-string-scale test (the lane's standing form). NEAR(n)
semantics as the leaves define them: two operand occurrences with at
most n intervening tokens. Tokenizer: lowercase, hyphens split,
tokens are [a-z0-9$%.]+ runs.

Corpus: POS = filled templates from pricing/nonuse-zero-template-filled.md
(anchor 2024), each tagged with the population it belongs to;
NEG-HARD = lexical impostors that must not fire the slot leaves;
NEG-POP = real specimens that fire correctly and are priced out
downstream (verdict-level negatives, not match-level).
"""
import json, re
from pathlib import Path

TOK = re.compile(r"[a-z0-9$%.]+")

def tokens(text):
    raw = TOK.findall(text.lower().replace("-", " "))
    return [t.strip(".") for t in raw if t.strip(".")]

def near(text, a, b, n):
    t = tokens(text)
    pa = [i for i, x in enumerate(t) if x == a]
    pb = [i for i, x in enumerate(t) if x == b]
    for i in pa:
        for j in pb:
            if a == b and i == j:
                continue
            if abs(i - j) - 1 <= n:
                return True
    return False

LEAVES = [
    # tranche 1
    ("gen.nu_none_outstanding", "none", "outstanding", 10), ("ir.nu_none_swaps", "none", "swaps", 10),
    ("fx.nu_none_forwards", "none", "forwards", 10), ("cp.nu_none_futures", "none", "futures", 10),
    ("gen.nu_none_contracts", "none", "contracts", 10), ("gen.nu_not_derivatives", "not", "derivatives", 10),
    ("ir.nu_not_swaps", "not", "swaps", 10), ("fx.nu_not_forwards", "not", "forwards", 10),
    ("gen.nu_never_derivatives", "never", "derivatives", 10), ("gen.nu_invest_derivatives", "invest", "derivatives", 8),
    ("gen.nu_invest_hedging", "invest", "hedging", 8), ("gen.nu_hedging_activities", "hedging", "activities", 6),
    ("fx.nu_date_used", "date", "used", 6), ("fx.nu_date_entered", "date", "entered", 8),
    ("cr.nu_participations_swaps", "participations", "swaps", 10), ("cr.nu_cdx_index", "cdx", "index", 10),
    ("cr.nu_cmbx_index", "cmbx", "index", 10), ("gen.nu_deferred_gains", "deferred", "gains", 10),
    ("gen.nu_deferred_hedging", "deferred", "hedging", 10),
    # tranche 2
    ("gen.nu_zero_outstanding", "0", "outstanding", 10), ("gen.nu_nil_outstanding", "nil", "outstanding", 10),
    ("ir.nu_zero_swaps", "0", "swaps", 10), ("ir.nu_nil_swaps", "nil", "swaps", 10),
    ("gen.nu_nil_derivatives", "nil", "derivatives", 10), ("gen.nu_immaterial_derivatives", "immaterial", "derivatives", 10),
    ("ir.nu_immaterial_swaps", "immaterial", "swaps", 10), ("gen.nu_material_outstanding", "material", "outstanding", 10),
    ("gen.nu_not_material", "not", "material", 6),
    # tranche 3 + addendum
    ("gen.nu_nil_notional_first", "nil", "notional", 5), ("gen.nu_zero_notional_first", "zero", "notional", 5),
    ("gen.nu_nil_notional_last", "nil", "notional", 12), ("gen.nu_zero_notional_last", "zero", "notional", 12),
    ("ir.nu_nil_swaps_first", "nil", "swaps", 8), ("ir.nu_nil_swaps_last", "nil", "swaps", 14),
    ("gen.nu_nil_nil", "nil", "nil", 4), ("gen.nu_zero_zero", "zero", "zero", 4),
    ("gen.nu_nil_respectively_last", "nil", "respectively", 10), ("gen.nu_zero_respectively_last", "zero", "respectively", 10),
    ("gen.nu_nil_respectively_first", "nil", "respectively", 20), ("gen.nu_zero_respectively_first", "zero", "respectively", 20),
    ("gen.nu_respectively_notional", "respectively", "notional", 15),
    # P5 / P7 candidates from the filled-template patterns
    ("gen.cand_nil_respectively_mid", "nil", "respectively", 9), ("gen.cand_zero_respectively_mid", "zero", "respectively", 9),
    ("gen.cand_zero_previous", "zero", "previous", 4), ("gen.cand_none_previous", "none", "previous", 4),
]

V24, V23, V22 = "$250.0 million", "$180.0 million", "$120.0 million"
TAIL = "at December 31, 2024 and 2023, respectively"
TAIL3 = "at December 31, 2024, 2023, and 2022, respectively"
TAILC = "at December 31, 2023 and 2024, respectively"

def comp(vals, tail, inst="interest rate swaps"):
    return f"The Company held {inst} with notional amounts totaling {vals} {tail}."

POS = [
    ("A1 single tight, nil", f"The Company held interest rate swaps with notional amounts totaling nil {TAIL.split(' and 2023')[0]}.", "tight"),
    ("A2 single date-first, nil", "As of December 31, 2024, the aggregate notional amount of the interest rate swaps was nil.", "tight"),
    ("B1 2yr CF zero-first(2024)", comp(f"nil and {V23}", TAIL), "first"),
    ("B2 2yr CF zero-last(2023)", comp(f"{V24} and nil", TAIL), "last"),
    ("B3 2yr CF zero-both", comp("nil and nil", TAIL), "all"),
    ("C1 2yr chron zero-first(2023)", comp(f"nil and {V24}", TAILC), "first-chron"),
    ("C2 2yr chron zero-last(2024)", comp(f"{V23} and nil", TAILC), "last-chron"),
    ("D1 3yr CF zero-first(2024)", comp(f"nil, {V23}, and {V22}", TAIL3), "first"),
    ("D2 3yr CF zero-middle(2023 gap)", comp(f"{V24}, nil, and {V22}", TAIL3), "middle"),
    ("D3 3yr CF zero-last(2022)", comp(f"{V24}, {V23}, and nil", TAIL3), "last"),
    ("D4 3yr CF zero-all", comp("nil, nil, and nil", TAIL3), "all"),
    ("E1 date-first B1 twin", "At December 31, 2024 and 2023, respectively, the Company held interest rate swaps with notional amounts totaling nil and $180.0 million.", "first-df"),
    ("F no_outstanding structural", "As of December 31, 2024, the Company held no outstanding interest rate swaps, compared with $180.0 million in the prior year.", "structural"),
    ("G1 verbal zero prev", "The Company held interest rate swaps with notional amounts totaling $250.0 million at December 31, 2024, compared to zero in the previous year.", "verbal-prev"),
    ("G2 verbal none prev", "The Company initiated the use of interest rate swaps in 2024, with an outstanding notional amount of $250.0 million, compared to none existing at 2023.", "verbal-prev"),
    ("B1-zero format", comp(f"zero and {V23}", TAIL), "first"),
    ("B1-amount format", comp(f"$0 and {V23}", TAIL), "first-amt"),
    ("B2 fx phrasing", comp(f"{V24} and nil", TAIL, "foreign exchange forwards"), "last-fx"),
    ("B1 fx phrasing", comp("nil and " + V23, TAIL, "foreign exchange forwards"), "first-fx"),
    ("B1 cp phrasing", comp("nil and " + V23, TAIL, "commodity futures contracts"), "first-cp"),
    ("B1 cr phrasing", comp("nil and " + V23, TAIL, "credit default swaps"), "first-cr"),
    ("B1 bare swaps", comp("nil and " + V23, TAIL, "swaps"), "first-bare"),
]

NEG_HARD = [
    ("zero-cost collar", "The Company entered into a zero-cost collar with a notional amount of $50.0 million at December 31, 2024."),
    ("zero-coupon notes", "The zero-coupon notes had an aggregate principal amount of $300.0 million outstanding at December 31, 2024."),
    ("non-zero carrying", "The derivative contracts were recorded at a non-zero carrying amount at December 31, 2024."),
    ("LIBOR below zero (rate level)", "If LIBOR falls below zero percent, the interest rate swaps would require payment by the Company."),
    ("hypothetical would-be zero", "The collateral required would have been zero if the downgrade had occurred during 2011."),
    ("future zero at expiration", "The call options will have a fair value of zero at expiration in 2005."),
    ("zero expected dividend", "The options were valued using a zero expected dividend yield and an expected life of five years."),
    ("nonzero comparative control", comp(f"{V24} and {V23}", TAIL)),
    ("no-amount no-instruments denial", "The Company did not hold any derivative instruments at December 31, 2024."),
]

NEG_POP = [
    ("margin-settled zero (1258602)", "The derivative contracts are recorded with a fair value of zero because they are settled daily through margin accounts."),
    ("sub-position zero (1581760)", "The fair value of the derivative liability was zero at year-end 2024; the Company held interest rate swaps with notional amounts totaling $250.0 million."),
    ("net-investment denial (790051)", "The Company does not invest in derivatives for trading purposes; it held foreign exchange forwards with notional amounts totaling $250.0 million at December 31, 2004."),
    ("purpose-scoped denial (Cooper)", "The Company does not enter into speculative derivative transactions; it held commodity futures contracts with notional amounts totaling $180.0 million."),
]

def run(corpus):
    out = {}
    for name, text, *pop in corpus:
        fired = [lid for lid, a, b, n in LEAVES if near(text, a, b, n)]
        out[name] = {"pop": pop[0] if pop else None, "fired": fired}
    return out

result = {"pos": run(POS), "neg_hard": run(NEG_HARD), "neg_pop": run(NEG_POP)}
Path("pricing/nonuse-near-smoke-data.json").write_text(json.dumps(result, indent=1))
for sec in ("pos", "neg_hard", "neg_pop"):
    print(f"== {sec}")
    for k, v in result[sec].items():
        print(f"  {k}: {v['fired']}")
