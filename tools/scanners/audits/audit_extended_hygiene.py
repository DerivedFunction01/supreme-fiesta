"""Extended Static Hygiene Gates for production/efts_pure_rules.py (Hardened v225+)."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    _REPO_ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    _REPO_ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import production.efts_pure_rules as rules_mod
from production.efts_pure_rules import RULES_BY_CLASS
from production.efts_pure_scorer import ENear, EPhrase, EToken

FY_TOKENS = frozenset({"{fy}", "{fy_m1}", "{fy_p1}"})

# Frozen v179 21-rule doc baseline (loose_query_n10k_exhaustion_gate)
FROZEN_V179_DOC_RULES = frozenset(
    {
        "ir_ir_swaps_maturities_n8",
        "ir_c_irss_mil_fy8",
        "ir_c_irs_fix_n8",
        "ir_e_ir_swps_hed_fy8",
        "ir_v142_ir_movements_fwd",
        "fx_currency_option_hedges_n8",
        "fx_c_ffc_dec_n8",
        "fx_v123_caps_notional",
        "fx_v126_fx_fwd_mat_fy",
        "fx_v129_fe_fwds_fy8",
        "cp_o_commodity_fair_n8",
        "cp_c_cp_swaps_n8",
        "cp_v123_comm_swap_fair_fy8",
        "cr_p_cp_notamt_fy",
        "eq_index_futures_derivative_n8",
        "eq_g_equity_der_millio",
        "eq_c_eqc_hed_n8",
        "eq_v123_warr_deriv_fy8",
        "eq_v125_warr_liab_meas_fy",
        "eq_v125_lvl_warr_fv_fy",
        "eq_v133_emb_warr_3_fy",
    }
)

STRICT_CORE_TOKENS = frozenset(
    {
        "swap",
        "swaps",
        "swaption",
        "swaptions",
        "forward",
        "forwards",
        "future",
        "futures",
        "option",
        "options",
        "collar",
        "collars",
        "cap",
        "caps",
        "floor",
        "floors",
        "derivative",
        "derivatives",
        "warrant",
        "warrants",
        "hedge",
        "hedges",
        "hedged",
        "hedging",
        "cds",
        "trs",
        "irlc",
        "asr",
        "cva",
        "dva",
        "bifurcated",
        "embedded",
        "notional",
        "straddle",
        "strangle",
        "earnout",
        "earnouts",
        "coinsurance",
        "rpa",
        "fx",
        "lock",
        "locks",
        "put",
        "puts",
        "call",
        "calls",
        "convertible",
        "participation",
    }
)

TEMPLATE_PROOF_PREFIX_WORDS = frozenset(
    {"not", "no", "did", "have", "has", "nor", "never", "neither"}
)

# Standing rule: a firm's brand name must NEVER appear in any rule or query.
FIRM_BRAND_DENYLIST = frozenset(
    {
        "goldman",
        "sachs",
        "jpmorgan",
        "citigroup",
        "citibank",
        "barclays",
        "ubs",
        "hsbc",
        "bofa",
        "merrill",
        "blackrock",
        "blackstone",
        "berkshire",
        "hathaway",
        "microsoft",
        "alphabet",
        "google",
        "amazon",
        "facebook",
        "nvidia",
        "tesla",
        "netflix",
        "salesforce",
        "qualcomm",
        "broadcom",
        "cisco",
        "ibm",
        "adobe",
        "paypal",
        "mastercard",
        "walmart",
        "costco",
        "disney",
        "comcast",
        "verizon",
        "exxon",
        "exxonmobil",
        "chevron",
        "conocophillips",
        "schlumberger",
        "halliburton",
        "boeing",
        "lockheed",
        "raytheon",
        "northrop",
        "honeywell",
        "caterpillar",
        "pfizer",
        "merck",
        "abbvie",
        "amgen",
        "gilead",
        "moderna",
        "novartis",
        "roche",
        "sanofi",
        "astrazeneca",
        "glaxosmithkline",
        "gsk",
        "unitedhealth",
        "cigna",
        "humana",
        "aetna",
        "centene",
        "starbucks",
        "mcdonalds",
        "chipotle",
        "nike",
        "adidas",
        "pepsico",
        "mondelez",
        "deloitte",
        "pwc",
        "pricewaterhousecoopers",
        "kpmg",
        "accenture",
        "mckinsey",
        "bloomberg",
        "reuters",
        "factset",
        "moodys",
        "fitch",
        "mellon",
        "bny",
        "schwab",
        "vanguard",
        "invesco",
        "metlife",
        "aflac",
        "allstate",
        "chubb",
        "aig",
        "geico",
        "enron",
        "worldcom",
        "lehman",
        "wachovia",
        "carlyle",
        "brookfield",
        "prologis",
        "equinix",
        "citadel",
        "palantir",
        "snowflake",
        "datadog",
        "crowdstrike",
        "airbnb",
        "uber",
        "lyft",
        "doordash",
        "robinhood",
        "coinbase",
        "shopify",
        "spotify",
        "roblox",
        "pinterest",
        "servicenow",
        "workday",
        "intuit",
        "fedex",
        "jetblue",
        "marriott",
        "hilton",
        "hyatt",
        "draftkings",
        "fanduel",
    }
)

FIRM_BRAND_PHRASES = (
    "wells fargo",
    "bank of america",
    "morgan stanley",
    "credit suisse",
    "deutsche bank",
    "eli lilly",
    "bristol myers",
    "procter gamble",
    "coca cola",
    "kraft heinz",
    "ernst young",
    "grant thornton",
    "bear stearns",
    "las vegas sands",
    "royal caribbean",
    "t rowe",
)


def _query_firm_brand_hits(query) -> list[str]:
    words: set[str] = set()
    phrases: list[str] = []
    for leg in query.legs:
        if isinstance(leg, EToken) and leg.token not in FY_TOKENS:
            w = leg.token.lower()
            words.update(w.replace("-", " ").split())
            phrases.append(w)
        elif isinstance(leg, EPhrase):
            p = leg.text.lower()
            words.update(p.replace("-", " ").split())
            phrases.append(p)
        elif isinstance(leg, ENear):
            if leg.left not in FY_TOKENS:
                w = leg.left.lower()
                words.update(w.replace("-", " ").split())
                phrases.append(w)
            if leg.right not in FY_TOKENS:
                w = leg.right.lower()
                words.update(w.replace("-", " ").split())
                phrases.append(w)
            if leg.left not in FY_TOKENS and leg.right not in FY_TOKENS:
                phrases.append(f"{leg.left.lower()} {leg.right.lower()}")
    for item in query.or_series:
        p = item.lower()
        words.update(p.replace("-", " ").split())
        phrases.append(p)
    hits = sorted(words & FIRM_BRAND_DENYLIST)
    joined = " | ".join(phrases)
    for bp in FIRM_BRAND_PHRASES:
        if bp in joined:
            hits.append(bp)
    return hits


def has_fy_pin(query) -> bool:
    for leg in query.legs:
        if isinstance(leg, EToken) and leg.token in FY_TOKENS:
            return True
        if isinstance(leg, ENear) and (leg.left in FY_TOKENS or leg.right in FY_TOKENS):
            return True
    return False


def has_strict_core(query) -> bool:
    words: set[str] = set()
    for leg in query.legs:
        if isinstance(leg, EToken) and leg.token not in FY_TOKENS:
            words.update(leg.token.lower().replace("-", " ").split())
        elif isinstance(leg, EPhrase):
            words.update(leg.text.lower().replace("-", " ").split())
        elif isinstance(leg, ENear):
            if leg.left not in FY_TOKENS:
                words.update(leg.left.lower().replace("-", " ").split())
            if leg.right not in FY_TOKENS:
                words.update(leg.right.lower().replace("-", " ").split())
    for item in query.or_series:
        words.update(item.lower().replace("-", " ").split())
    return bool(words & STRICT_CORE_TOKENS)


def is_unordered_bow(query) -> bool:
    has_phrase = any(isinstance(l, EPhrase) for l in query.legs)
    has_near = any(isinstance(l, ENear) for l in query.legs)
    return not has_phrase and not has_near


def has_ep_before_en(rule) -> bool:
    if rule.min_hits <= 1:
        return False
    seen_ep = False
    for leg in rule.pos.legs:
        if isinstance(leg, EPhrase):
            seen_ep = True
        elif (
            isinstance(leg, ENear)
            and leg.left not in FY_TOKENS
            and leg.right not in FY_TOKENS
        ):
            if seen_ep:
                return True
    return False


def main() -> None:
    errors: list[str] = []
    long_exc = getattr(rules_mod, "LONG_PHRASE_EXCEPTIONS", None)
    just_loose = getattr(rules_mod, "JUSTIFIED_LOOSE_PHRASES", None)
    if long_exc is not None and len(long_exc) == 0:
        errors.append(
            "[VACUOUS_REGISTRY] LONG_PHRASE_EXCEPTIONS is empty (remove per §10.10)"
        )
    if just_loose is not None and len(just_loose) == 0:
        errors.append(
            "[VACUOUS_REGISTRY] JUSTIFIED_LOOSE_PHRASES is empty (remove per §10.10)"
        )
    long_exc = long_exc or {}
    just_loose = just_loose or {}

    rules_by_id = {}
    for rc, rules in RULES_BY_CLASS.items():
        for r in rules:
            rules_by_id[r.rule_id] = r

    doc_count = 0
    unpinned_count = 0
    uncertified_gt3 = 0
    unregistered_doc = 0
    coreless_count = 0
    bow_count = 0
    sent_pos_bare_fy = 0
    mh1_nq0_count = 0
    ep_before_en_count = 0
    firm_brand_count = 0

    for rc, rules in RULES_BY_CLASS.items():
        for r in rules:
            if r.scope == "doc":
                doc_count += 1
                unregistered_doc += 1
                errors.append(
                    f"[DOC_SCOPE_BANNED] {rc}:{r.rule_id} uses scope='doc' (banned per §10.10)"
                )

            if r.scope in (
                "sent_pos",
                "sent_fy2",
                "sent_fy5",
                "doc",
            ) and not has_fy_pin(r.pos):
                unpinned_count += 1
                errors.append(
                    f"[UNPINNED_FY] {rc}:{r.rule_id} ({r.scope}) lacks {{fy}} pin"
                )

            if r.scope == "sent_pos":
                has_near_fy = any(
                    isinstance(l, ENear)
                    and (l.left in FY_TOKENS or l.right in FY_TOKENS)
                    for l in r.pos.legs
                )
                if not has_near_fy:
                    sent_pos_bare_fy += 1
                    errors.append(
                        f"[SENT_POS_BARE_FY] {rc}:{r.rule_id} sent_pos lacks ENear(..., '{{fy}}', <=8)"
                    )

            if not has_strict_core(r.pos):
                coreless_count += 1
                errors.append(
                    f"[CORELESS_RULE] {rc}:{r.rule_id} lacks strict derivative core in pos"
                )

            if is_unordered_bow(r.pos):
                bow_count += 1
                errors.append(
                    f"[UNORDERED_BOW] {rc}:{r.rule_id} uses >=3 bare ETokens with zero EPhrase/ENear"
                )

            if (
                r.min_hits == 1
                and len(r.neg) == 0
                and len(r.sent_neg) == 0
                and len(getattr(r, "local_neg", ())) == 0
            ):
                mh1_nq0_count += 1
                errors.append(
                    f"[MH1_NQ0] {rc}:{r.rule_id} has min_hits=1 and zero neg/sent_neg/local_neg exclusions"
                )

            if has_ep_before_en(r):
                ep_before_en_count += 1
                errors.append(
                    f"[EP_BEFORE_EN] {rc}:{r.rule_id} has EPhrase before ENear with min_hits={r.min_hits}"
                )

            for slot_name, qs in (
                ("pos", (r.pos,)),
                ("neg", r.neg),
                ("sent_neg", r.sent_neg),
                ("local_neg", getattr(r, "local_neg", ())),
            ):
                for q in qs:
                    brand_hits = _query_firm_brand_hits(q)
                    if brand_hits:
                        firm_brand_count += 1
                        errors.append(
                            f"[FIRM_BRAND] {rc}:{r.rule_id} ({slot_name}) contains firm/brand token(s): {brand_hits}"
                        )
                    for leg in q.legs:
                        if isinstance(leg, EPhrase) and len(leg.text.split()) > 3:
                            key = (r.rule_id, leg.text)
                            if slot_name == "pos":
                                uncertified_gt3 += 1
                                errors.append(
                                    f"[POS_GT3] {r.rule_id} has >3-word pos EPhrase: {leg.text!r}"
                                )
                            elif key not in long_exc:
                                uncertified_gt3 += 1
                                errors.append(
                                    f"[LONG_PHRASE] ({r.rule_id}, {leg.text!r}) missing in LONG_PHRASE_EXCEPTIONS"
                                )
                            else:
                                e = long_exc[key]
                                if (
                                    not e.get("firm_overfit_check")
                                    or not e.get("non_cartesian_proof")
                                    or not e.get("explicit_reason")
                                ):
                                    uncertified_gt3 += 1
                                    errors.append(
                                        f"[LONG_PHRASE] ({r.rule_id}, {leg.text!r}) incomplete metadata"
                                    )
                    for item in q.or_series:
                        if len(item.split()) > 3:
                            uncertified_gt3 += 1
                            errors.append(
                                f"[OR_SERIES_GT3] {r.rule_id} has >3-word or_series: {item!r}"
                            )

    # Full-registry JUSTIFIED_LOOSE_PHRASES validation
    for key, entry in just_loose.items():
        if not isinstance(key, str):
            errors.append(
                f"[JLP_TUPLE_KEY] JUSTIFIED_LOOSE_PHRASES contains non-str key {key!r}"
            )
            continue
        if not isinstance(entry, dict):
            errors.append(f"[JLP_SCHEMA] {key} entry is not a dict")
            continue
        for req in (
            "rule_id",
            "loose_phrase",
            "non_cartesian_proof",
            "explicit_reason",
            "dev_delta_f1",
            "oos_delta_f1",
        ):
            if req not in entry:
                errors.append(f"[JLP_MISSING_FIELD] {key} missing {req}")
        if key not in rules_by_id:
            errors.append(f"[JLP_STALE_RULE] {key} absent from RULES_BY_CLASS")
        elif rules_by_id[key].scope != "doc":
            errors.append(
                f"[JLP_NON_DOC] {key} has scope={rules_by_id[key].scope!r}, expected 'doc'"
            )

    # Full-registry LONG_PHRASE_EXCEPTIONS staleness & proof validation
    for key, entry in long_exc.items():
        if not isinstance(key, tuple) or len(key) != 2:
            errors.append(f"[LPE_BAD_KEY] {key!r}")
            continue
        rid, phrase = key
        if rid not in rules_by_id:
            errors.append(f"[LPE_STALE_RULE] {rid} absent from RULES_BY_CLASS")
        proof = str(entry.get("non_cartesian_proof", ""))
        words = set(phrase.lower().split())
        if (
            (words & TEMPLATE_PROOF_PREFIX_WORDS)
            and (words & STRICT_CORE_TOKENS)
            and "template" in proof.lower()
        ):
            errors.append(
                f"[LPE_TEMPLATE_PROOF] ({rid}, {phrase!r}) uses template-copied proof"
            )

    if doc_count > 25:
        errors.append(f"[DOC_CAP] Surviving doc-scoped rules = {doc_count} > 25")
    if len(just_loose) > 25:
        errors.append(
            f"[JLP_CAP] len(JUSTIFIED_LOOSE_PHRASES) = {len(just_loose)} > 25"
        )

    print("=== Extended Static Hygiene Gate ===")
    print(f"  doc_rules_count       : {doc_count} (cap <= 25)")
    print(f"  unpinned_fy_rules     : {unpinned_count}")
    print(f"  sent_pos_bare_fy      : {sent_pos_bare_fy}")
    print(f"  coreless_rules        : {coreless_count}")
    print(f"  unordered_bow_rules   : {bow_count}")
    print(f"  mh1_nq0_rules         : {mh1_nq0_count}")
    print(f"  ep_before_en_rules    : {ep_before_en_count}")
    print(f"  firm_brand_rules      : {firm_brand_count}")
    print(f"  uncertified_gt3_words : {uncertified_gt3}")
    print(f"  unregistered_doc_rules: {unregistered_doc}")
    print(
        f"  vacuous_registries    : {sum(1 for e in errors if e.startswith('[VACUOUS_REGISTRY]'))}"
    )
    if errors:
        print(f"\nFAIL ({len(errors)} violations):")
        for err in errors[:30]:
            print(f"  {err}")
        sys.exit(1)
    print("PASS: All Extended Static Hygiene Gates satisfied (0 violations).")


if __name__ == "__main__":
    main()
