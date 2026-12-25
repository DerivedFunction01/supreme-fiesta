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

from production.efts_pure_rules import RULES_BY_CLASS
from production.efts_pure_scorer import (
    ENear,
    EPhrase,
    EToken,
)
from production.unpinned_fy_registry import (
    UnpinnedFyEntry,
    admission_for,
    entry_for,
    entry_problems,
)

FY_TOKENS = frozenset({"{fy}", "{fy_m1}", "{fy_p1}"})

# Frozen v179 21-rule doc baseline (loose_query_n10k_exhaustion_gate)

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


def registry_admission(rule) -> UnpinnedFyEntry | None:
    """The validated registry entry admitting this rule's unpinned
    form (11.R11), or None: pinned, unregistered, or unpriced.
    The face compiler records admissions from this helper."""
    if has_fy_pin(rule.pos):
        return None
    return admission_for(rule.rule_id)


def rule_violations(rule) -> list[tuple[str, str]]:
    """Per-rule hygiene convictions for one rule, as (class, reason)
    pairs; the face compiler consumes this. UNPINNED_FY reads the
    pricing registry (11.R11); every other conviction is unconditional."""
    rc = rule.risk_class
    rid = rule.rule_id
    out: list[tuple[str, str]] = []
    if not has_fy_pin(rule.pos):
        entry = entry_for(rid)
        if entry is None:
            out.append(("UNPINNED_FY", f"{rc}:{rid} lacks {{fy}} pin"))
        elif entry_problems(entry):
            out.append(
                (
                    "UNPINNED_FY",
                    f"{rc}:{rid} lacks {{fy}} pin; registry entry carries "
                    f"no valid pricing ({'; '.join(entry_problems(entry))})",
                )
            )
    if not has_strict_core(rule.pos):
        out.append(("CORELESS_RULE", f"{rc}:{rid} lacks strict derivative core in pos"))
    if is_unordered_bow(rule.pos):
        out.append(
            (
                "UNORDERED_BOW",
                f"{rc}:{rid} uses >=3 bare ETokens with zero EPhrase/ENear",
            )
        )
    if (
        rule.min_hits == 1
        and len(rule.neg) == 0
        and len(getattr(rule, "local_neg", ())) == 0
    ):
        out.append(
            (
                "MH1_NQ0",
                f"{rc}:{rid} has min_hits=1 and zero neg/local_neg exclusions",
            )
        )
    if has_ep_before_en(rule):
        out.append(
            (
                "EP_BEFORE_EN",
                f"{rc}:{rid} has EPhrase before ENear with min_hits={rule.min_hits}",
            )
        )
    for slot_name, qs in (
        ("pos", (rule.pos,)),
        ("neg", rule.neg),
        ("local_neg", getattr(rule, "local_neg", ())),
    ):
        for q in qs:
            brand_hits = _query_firm_brand_hits(q)
            if brand_hits:
                out.append(
                    (
                        "FIRM_BRAND",
                        f"{rc}:{rid} ({slot_name}) contains firm/brand "
                        f"token(s): {brand_hits}",
                    )
                )
            for leg in q.legs:
                if isinstance(leg, EPhrase) and len(leg.text.split()) > 3:
                    if slot_name == "pos":
                        out.append(
                            (
                                "POS_GT3",
                                f"{rid} has >3-word pos EPhrase: {leg.text!r}",
                            )
                        )
                    else:
                        out.append(
                            (
                                "LONG_PHRASE",
                                f"{rid} has >3-word {slot_name} EPhrase: {leg.text!r}",
                            )
                        )
            for item in q.or_series:
                if len(item.split()) > 3:
                    out.append(
                        (
                            "OR_SERIES_GT3",
                            f"{rid} has >3-word or_series: {item!r}",
                        )
                    )
    return out


def main() -> None:
    errors: list[str] = []

    doc_count = 0
    unpinned_count = 0
    uncertified_gt3 = 0
    coreless_count = 0
    bow_count = 0
    mh1_nq0_count = 0
    ep_before_en_count = 0
    firm_brand_count = 0

    for rules in RULES_BY_CLASS.values():
        for r in rules:
            doc_count += 1
            for cls, reason in rule_violations(r):
                errors.append(f"[{cls}] {reason}")
                if cls == "UNPINNED_FY":
                    unpinned_count += 1
                elif cls == "CORELESS_RULE":
                    coreless_count += 1
                elif cls == "UNORDERED_BOW":
                    bow_count += 1
                elif cls == "MH1_NQ0":
                    mh1_nq0_count += 1
                elif cls == "EP_BEFORE_EN":
                    ep_before_en_count += 1
                elif cls == "FIRM_BRAND":
                    firm_brand_count += 1
                elif cls in ("POS_GT3", "LONG_PHRASE", "OR_SERIES_GT3"):
                    uncertified_gt3 += 1

    if doc_count > 25:
        errors.append(f"[DOC_CAP] Surviving doc-scoped rules = {doc_count} > 25")

    print("=== Extended Static Hygiene Gate ===")
    print(f"  doc_rules_count       : {doc_count} (cap <= 25)")
    print(f"  unpinned_fy_rules     : {unpinned_count}")
    print(f"  coreless_rules        : {coreless_count}")
    print(f"  unordered_bow_rules   : {bow_count}")
    print(f"  mh1_nq0_rules         : {mh1_nq0_count}")
    print(f"  ep_before_en_rules    : {ep_before_en_count}")
    print(f"  firm_brand_rules      : {firm_brand_count}")
    print(f"  uncertified_gt3_words : {uncertified_gt3}")
    if errors:
        print(f"\nFAIL ({len(errors)} violations):")
        for err in errors[:30]:
            print(f"  {err}")
        sys.exit(1)
    print("PASS: All Extended Static Hygiene Gates satisfied (0 violations).")


if __name__ == "__main__":
    main()
