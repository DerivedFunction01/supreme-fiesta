"""Domain-semantic guard scanning actual query ASTs (r.pos.legs / or_series) and rule IDs.
Every rule is checked unconditionally; the MH1 standard's one stated
exception is a clause of this check (mh1_exception below), never a
side-table registry (CHECKLIST 11.R10).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    REPO = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    REPO = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from production.efts_pure_rules import RULES_BY_CLASS

COMMODITY_NOUNS = {
    "rubbr",
    "rubber",
    "lith",
    "lithium",
    "cocoa",
    "ironr",
    "iron",
    "ore",
    "coff",
    "coffee",
    "urea",
    "ammon",
    "ammonia",
    "wheat",
    "lng",
    "coblt",
    "cobalt",
    "barly",
    "barley",
    "oats",
    "canla",
    "canola",
    "palmo",
    "palm",
    "timbr",
    "timber",
    "bauxt",
    "bauxite",
    "alumn",
    "alumina",
    "mangn",
    "manganese",
    "tungst",
    "tungsten",
    "uranm",
    "uranium",
    "graph",
    "graphite",
    "silcn",
    "silicon",
    "methnl",
    "methanol",
    "ethyl",
    "ethylene",
    "propl",
    "propylene",
    "benzn",
    "benzene",
    "styrn",
    "styrene",
    "resin",
    "cattl",
    "cattle",
    "hogs",
    "dairy",
    "milk",
    "frght",
    "freight",
    "bunkr",
    "bunker",
    "chart",
    "charter",
    "lumbr",
    "lumber",
    "pulp",
    "prop",
    "propane",
    "jetfl",
    "jet",
    "fuel",
    "emiss",
    "emissions",
    "corn",
    "soy",
    "soybean",
    "alum",
    "aluminum",
    "copper",
    "gold",
    "silver",
    "nickel",
    "zinc",
    "steel",
    "coal",
    "tar",
    "asphl",
    "asphalt",
    "bitum",
    "bitumen",
    "coke",
    "petck",
    "biods",
    "ethnl",
    "smelt",
    "smelter",
    "beef",
    "pork",
    "buttr",
    "butter",
    "chees",
    "cheese",
    "whey",
    "biogs",
    "biogas",
    "bioms",
    "biomass",
    "geoth",
    "geothermal",
    "wind",
    "solar",
    "hydro",
    "hurrc",
    "hurricane",
    "temp",
    "temperature",
    "rainf",
    "wethr",
    "indm",
    "indium",
    "basel",
    "baseload",
    "congs",
    "congestion",
    "nodal",
    "zonal",
    "ppa",
    "rec",
    "rin",
    "takpy",
    "take",
    "tolln",
    "offtk",
    "peakg",
    "crssp",
    "crksp",
    "spksp",
    "drksp",
    "soya",
    "rapes",
    "sunfl",
    "sorgh",
    "rice",
    "orang",
    "potsh",
    "phosp",
    "soda",
    "chlor",
    "caust",
    "titan",
    "vanad",
    "molyb",
    "chrom",
    "magns",
    "antim",
    "bismt",
    "gallm",
    "rhodm",
    "iridm",
}
CROSS_EQ_TOKENS = {"eqswp", "acsh", "cbhdg", "capcl", "wrtrn", "antidilutive"}
CROSS_CR_TOKENS = {"knin", "knout", "lng", "smelt"}

# Frozen legacy v401 allowlist (pre-existing rules before AST-wide enforcement)


def mh1_exception(key: str) -> str | None:
    """The MH1 standard's one stated exception, carried in this
    check's own text (its one home; Gate 10 consumes it here):
    the user-approved v615 narrow exception, reason returned."""
    if key == "MH1:fx:fx_v615_rmbs_aud_curr_swap":
        return (
            "User-approved v615 narrow exception: verified genuine "
            "cross-currency swap disclosure in 2003-2006 Australian "
            "RMBS trusts (15 FX FNs / 0 TNs across 13 CIKs), "
            "occurring once per filing; SHARED_NEG_01 kills 0."
        )
    return None


def _extract_ast_tokens(rule) -> set[str]:
    toks = set(rule.rule_id.lower().split("_"))
    for s in rule.pos.or_series or ():
        toks.update(s.lower().split())
    for leg in rule.pos.legs or ():
        for attr in ("token", "text", "left", "right"):
            val = getattr(leg, attr, None)
            if isinstance(val, str):
                toks.update(val.lower().split())
    return toks


def main() -> int:
    violations = []
    for rc in ("ir", "fx", "cp", "cr", "eq"):
        for r in RULES_BY_CLASS[rc]:
            rid = r.rule_id
            toks = _extract_ast_tokens(r)
            m_ver = re.search(r"_v(\d+)", rid)
            is_post_v358 = bool(m_ver and int(m_ver.group(1)) > 358)
            if r.min_hits < 2:
                key = f"MH1:{rc}:{rid}"
                if mh1_exception(key) is not None:
                    pass
                elif is_post_v358:
                    violations.append(f"POST_V358_{key}")
                else:
                    violations.append(key)
            if rc in ("ir", "fx", "cr", "eq") and (toks & COMMODITY_NOUNS):
                key = f"CROSS_COMM:{rc}:{rid}"
                violations.append(f"{key}:{sorted(toks & COMMODITY_NOUNS)}")
            if rc in ("cp", "fx", "ir", "cr") and (toks & CROSS_EQ_TOKENS):
                key = f"CROSS_EQ:{rc}:{rid}"
                violations.append(f"{key}:{sorted(toks & CROSS_EQ_TOKENS)}")
            if rc == "cr" and (toks & CROSS_CR_TOKENS):
                key = f"CROSS_CR:{rc}:{rid}"
                violations.append(f"{key}:{sorted(toks & CROSS_CR_TOKENS)}")
    print(f"Domain-Semantic Guard (AST-wide): {len(violations)} violations")
    for v in violations:
        print("  VIOLATION:", v)
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
