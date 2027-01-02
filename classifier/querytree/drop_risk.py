"""DROP RISK: per-family drop-risk sampling and adjudication summary
apparatus for Step 3. Placements take effect in the Option C view
only after blind adjudication against the published hit population.
Standing floors: 30 per family, expanding toward 100 when equivocal."""

from ..boilerplate import BOILERPLATE_CLASSES
from .store import sha

INITIAL_FLOOR = 30
MAX_FLOOR = 100
DEFAULT_EQUIVOCAL_BAND = (0.05, 0.25)
DEFAULT_MAX_DROP_RATE = 0.05
POPULATION_BLOCKER = "training build hit population not published"


def _row_key(seed, family, row):
    return sha(f"{seed}:{family}:{row.get('doc')}:{row.get('sentence_idx')}")


def deterministic_sample(rows, family, size=INITIAL_FLOOR, seed="drop-risk"):
    """Draw a deterministic sample of rows tagged with `family`."""
    matched = [r for r in rows if family in (r.get("boilerplate") or ())]
    ordered = sorted(matched, key=lambda r: _row_key(seed, family, r))
    drawn = ordered[:size]
    return {
        "family": family,
        "available": len(matched),
        "requested": size,
        "drawn": drawn,
        "shortfall": max(0, size - len(matched)),
    }


def needs_expansion(adjudicated_rows, initial_floor=INITIAL_FLOOR,
                    max_floor=MAX_FLOOR,
                    equivocal_band=DEFAULT_EQUIVOCAL_BAND):
    """Whether a first draw sits in the equivocal drop-rate band and
    should expand toward MAX_FLOOR."""
    n = len(adjudicated_rows)
    if n < initial_floor or n >= max_floor:
        return False
    drops = sum(1 for r in adjudicated_rows if r.get("substantive"))
    rate = drops / n
    lo, hi = equivocal_band
    return lo <= rate <= hi


def summarize_family(family, available, adjudicated_rows,
                     initial_floor=INITIAL_FLOOR,
                     max_drop_rate=DEFAULT_MAX_DROP_RATE,
                     equivocal_band=DEFAULT_EQUIVOCAL_BAND):
    """Summarize blind adjudication for one family and report the
    placement verdict without mutating any Option C view."""
    n = len(adjudicated_rows)
    drops = sum(1 for r in adjudicated_rows if r.get("substantive"))
    rate = drops / n if n else None
    expand = needs_expansion(
        adjudicated_rows,
        initial_floor=initial_floor,
        equivocal_band=equivocal_band,
    )
    if n < initial_floor:
        placement = "unmeasured-below-floor"
    elif expand:
        placement = "expand-sample"
    elif rate is not None and rate <= max_drop_rate:
        placement = "pre-tree"
    else:
        placement = "in-tree"
    return {
        "family": family,
        "available": available,
        "adjudicated": n,
        "drops": drops,
        "drop_rate": rate,
        "needs_expansion": expand,
        "placement": placement,
    }


def sample_population(rows, families=None, size=INITIAL_FLOOR,
                      seed="drop-risk"):
    """Draw per-family samples over a hit population. Returns a
    blocked state when the published hit population is absent."""
    rows = list(rows)
    if not rows:
        return {
            "state": "blocked-no-population",
            "blocker": POPULATION_BLOCKER,
            "families": {},
        }
    target = list(families) if families is not None else sorted(
        BOILERPLATE_CLASSES)
    samples = {
        fam: deterministic_sample(rows, fam, size=size, seed=seed)
        for fam in target
    }
    return {
        "state": "sampled",
        "population_rows": len(rows),
        "families": samples,
    }
