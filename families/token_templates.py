"""The templates family's token-window form (master-side extension).

families/templates.py is the span form: patterns with a named
'value' group matched over windows of consecutive spans. The
programme's priced passes work the same construction in token
form — a token stream, a position index, phrase occurrence by
contiguous token subsequence, and windowed co-occurrence — and
eleven of them carried byte-identical private copies of the
shared core. That core lives here, once: the tokenizer, the cp
token sets the passes share verbatim, and phrase_positions.

The per-pass material does NOT move: PHRASES and NEARS tables
differ across pass generations (priced data, of record per
pass), and the near/qualifying helpers evolved per generation
(any_near has four forms across passes 2-11; near_fire exists
only in pass 1). Those stay in their passes as their own
priced semantics.

Vendoring note: families/ is vendored from finalized at
2dc623eb; this module is the master-side extension the cutover
adds (Phase B, templates family) and is carried back to
finalized at the tree merge.
"""

from __future__ import annotations

import re
from bisect import bisect_left

TOKEN_RE = re.compile(r"[a-z][a-z0-9'’.-]*")

CP_COMMODITY = {
    "commodity", "commodities", "natural", "crude", "oil", "gasoline",
    "diesel", "heating", "propane", "butane", "ethane", "ethanol",
    "electricity", "power", "coal", "corn", "soybean", "soybeans",
    "wheat", "copper", "aluminum", "aluminium", "gold", "silver",
    "steel", "rubber", "fuel", "fuels", "energy", "lng", "lpg",
    "kerosene", "petroleum", "distillates",
}

CP_INSTRUMENT = {
    "swap", "swaps", "futures", "forward", "forwards", "collar",
    "collars", "cap", "caps", "floor", "floors",
}


def phrase_positions(tokens, pos, phrase):
    out = []
    n = len(phrase)
    for i in pos.get(phrase[0], ()):
        if tuple(tokens[i:i + n]) == phrase:
            out.append(i)
    return out


def near_fire(pos_a, pos_b, w):
    """Windowed co-occurrence: any a within w tokens of any b."""
    for a in pos_a:
        j = bisect_left(pos_b, a - w)
        if j < len(pos_b) and pos_b[j] <= a + w:
            return True
    return False
