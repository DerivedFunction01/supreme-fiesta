"""Fan-in gate diagnostic: protection_side grounding and the
seed-27 corroboration specimen on the merged tree.

Part A: E1's protection pin range (CR/FAS161 seeds 3000-3023)
plus a wide range (0-199): which specimens ground protection_side,
and which protection-family records render over CR legs.
Part B: test_composer's seed-27 CP specimen (corroborations,
positions, renders), plus a scan of seeds 0-59 for a CP specimen
carrying exactly one CP corroboration with evt-novated-early
rendered.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from generator2 import generate
from generator2.contracts import (
    EraId,
    Exposure,
    Persona,
    PositionState,
    Request,
    RequiredFact,
    RiskClass,
)


def _probe_persona(era, year):
    return Persona(
        name="Measurement Co",
        ticker="MSR",
        archetype_id="measurement",
        industry_family="measurement",
        fiscal_year=year,
        era=era,
        exposures=tuple(
            Exposure(RiskClass(c), "measurement")
            for c in ("ir", "fx", "cp", "cr", "eq")
        ),
        subject_form="we",
    )


def _active(cls, era, year, seed):
    return generate.generate(
        Request(
            era=era,
            persona=_probe_persona(era, year),
            requirements=(RequiredFact(cls, target_state=PositionState.ACTIVE_YE),),
        ),
        seed,
    )


def part_a():
    pin_sides = set()
    wide_sides = Counter()
    wide_specimens_with_side = 0
    prot_records = Counter()
    for seed in list(range(3000, 3024)) + list(range(0, 200)):
        spec = _active(RiskClass.CR, EraId.FAS161, 2010, seed)
        sides = {p.protection_side for p in spec.state.positions if p.protection_side}
        if 3000 <= seed < 3024:
            pin_sides |= sides
        else:
            if sides:
                wide_specimens_with_side += 1
            wide_sides.update(sides)
        for r in spec.renders:
            key = r.record_key
            if "/protection:" in key or ":cr_prot" in key or "protection" in key:
                prot_records[key] += 1
    print("A pin-range (3000-3023) sides:", sorted(pin_sides))
    print("A wide-range (0-199) specimens with a side:", wide_specimens_with_side, "/200")
    grounding = []
    for seed in range(0, 200):
        spec = _active(RiskClass.CR, EraId.FAS161, 2010, seed)
        if any(p.protection_side for p in spec.state.positions):
            grounding.append(seed)
    print("A wide-range grounding seeds:", grounding)
    print("A wide-range sides:", dict(wide_sides))
    print("A protection-keyed renders:", dict(prot_records))


def part_b():
    def req():
        return Request(era=EraId.FAS161, persona="manufacturer", classes=(RiskClass.CP,))

    spec = generate.generate(req(), 27)
    print("B seed27 corroborations:", [(c.risk_class.value) for c in spec.state.corroborations])
    print("B seed27 positions:", [(p.risk_class.value, p.instrument) for p in spec.state.positions])
    print("B seed27 renders:", [r.record_key for r in spec.renders])
    hits = []
    for seed in range(60):
        s = generate.generate(req(), seed)
        keys = [r.record_key for r in s.renders]
        corr = [c.risk_class.value for c in s.state.corroborations]
        if corr == ["cp"] and any("evt-novated-early" in k for k in keys):
            hits.append(seed)
    print("B seeds 0-59 with corr==[cp] and evt-novated-early rendered:", hits)
    for seed in hits[:2]:
        s = generate.generate(req(), seed)
        print(
            f"B seed{seed} positions:",
            [(p.risk_class.value, p.instrument) for p in s.state.positions],
        )


if __name__ == "__main__":
    part_a()
    part_b()
    print(json.dumps({"done": True}))
