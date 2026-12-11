"""Step-6 coverage measurement harness (lane tooling — census/).

Measures the greenfield generator2 build against the step-1 bars
register (census/generator2-redo-census.md §3) over the production
path only (generator2.generate / generate_panel and the specimen
surfaces). A coverage cell counts only when a generation run
produces it with its StateRecord proving the cell's state.

Run (staging root contains generator2/, census/coverage_census.py,
register/knowns.csv):

    python3 step6_coverage_harness.py \
        --knowns register/knowns.csv \
        --census-script census/coverage_census.py \
        --out step6-results.json --log step6-log.md

Deterministic: every draw derives from BASE_SEED by fixed offsets.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from generator2 import composer, contexts, falsepos, standards  # noqa: E402
from generator2.contracts import (  # noqa: E402
    EraId,
    Exposure,
    Persona,
    PositionState,
    Request,
    RequiredFact,
    RiskClass,
)
from generator2.cooccurrence import CooccurrenceSpec, LegExpr, NearPair  # noqa: E402
from generator2.generate import generate, generate_panel  # noqa: E402
from generator2.records import Refusal  # noqa: E402

BASE_SEED = 20261206
ERAS = ("pre2001", "fas133", "fas161", "offsetting_asu")
CLASSES = ("ir", "fx", "cp", "cr", "eq")
ERA_YEAR = {"pre2001": 1995, "fas133": 2005, "fas161": 2011, "offsetting_asu": 2018}

CORPUS: list[dict] = []  # every specimen produced, tagged by source


def keep(specimen, source: str) -> None:
    CORPUS.append(
        {
            "source": source,
            "seed": specimen.seed,
            "era": specimen.state.era.value,
            "text": specimen.text,
            "state": specimen.state,
            "renders": specimen.renders,
            "persona_name": specimen.persona.name,
            "ticker": specimen.persona.ticker,
        }
    )


def probe_persona(era: str, classes=CLASSES) -> Persona:
    return Persona(
        name="Measurement Co",
        ticker="MSR",
        archetype_id="measurement",
        industry_family="measurement",
        fiscal_year=ERA_YEAR[era],
        era=EraId(era),
        exposures=tuple(
            Exposure(risk_class=RiskClass(c), shape="measurement") for c in classes
        ),
        subject_form="we",
    )


def gen_fact(fact: RequiredFact, era: str, seed: int, source: str):
    """One requirements-first generation. Returns (specimen, error)."""
    req = Request(era=EraId(era), persona=probe_persona(era), requirements=(fact,))
    try:
        spec = generate(req, seed)
    except Exception as exc:  # refusals are measurement outcomes
        return None, f"{type(exc).__name__}: {exc}"
    keep(spec, source)
    return spec, None


def gen_persona_first(era: str, classes, seed: int, source: str, pattern=None):
    req = Request(
        era=EraId(era), persona=probe_persona(era, classes), classes=tuple(
            RiskClass(c) for c in classes
        ),
    )
    try:
        if pattern is not None:
            spec = composer.render_pattern_specimen(pattern, req, seed)
        else:
            spec = generate(req, seed)
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"
    keep(spec, source)
    return spec, None


def record_of(bundle, key: str):
    return bundle.templates.get(key)


def render_records(spec) -> list[tuple[str, object]]:
    bundle = composer.bundle()
    return [(r.record_key, bundle.templates.get(r.record_key)) for r in spec.renders]


# ---------------------------------------------------------------- census leg


def run_census(knowns: Path, census_script: Path) -> dict:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "register").mkdir()
        (root / "census").mkdir()
        (root / "register" / "knowns.csv").write_bytes(knowns.read_bytes())
        (root / "census" / "coverage_census.py").write_bytes(
            census_script.read_bytes()
        )
        out = subprocess.run(
            [sys.executable, "census/coverage_census.py"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        )
    return json.loads(out.stdout)


def cells_with(census: dict, pred) -> set[tuple[str, str]]:
    found = set()
    for key, counters in census["cells"].items():
        cls, era = key.split("|")
        if pred(counters):
            found.add((cls.lower(), era))
    return found


# ---------------------------------------------------------------- basis


def build_basis(census: dict) -> list[dict]:
    """The re-derived cell matrix: (family, class, era, evidence).

    Mechanical attestation from the fresh census wherever the census
    carries the family's signal; the standing record's stated scopes
    (census/generator2-coverage.md §3) where it does not.
    """
    cells: list[dict] = []

    def add(family, cls, era, evidence, sub=None):
        cells.append(
            {"family": family, "class": cls, "era": era,
             "evidence": evidence, "sub": sub}
        )

    active = cells_with(census, lambda v: v.get("state:ACTIVE_YE", 0) > 0)
    exited = cells_with(census, lambda v: v.get("state:EXITED_YE", 0) > 0)
    inactive = cells_with(census, lambda v: v.get("state:INACTIVE", 0) > 0)
    decided = cells_with(census, lambda v: v.get("decided", 0) > 0)
    for cls, era in sorted(active):
        add("F1", cls, era, "register ACTIVE_YE rows")
    for cls, era in sorted(active):
        if era != "pre2001":
            add("F2", cls, era, "ACTIVE_YE in the designation regime (fas133+)")
    for cls, era in sorted(
        cells_with(census, lambda v: v.get("dedesignated_flag", 0) > 0)
    ):
        add("F3", cls, era, "register DEDESIGNATED flag")
    for cls, era in sorted(exited):
        add("F4", cls, era, "register EXITED_YE rows")
    for cls, era in sorted(inactive):
        add("F5", cls, era, "register INACTIVE rows")
        add("F6", cls, era, "register INACTIVE rows")
    nu_cells: dict[tuple[str, str], list[str]] = {}
    for key, forms in census["nu_forms"].items():
        cls, era = key.split("|")
        named = sorted(f for f in forms if f in {"NU-2", "NU-3", "NU-4", "NU-5", "NU-6"})
        if named:
            nu_cells[(cls.lower(), era)] = named
    for (cls, era), forms in sorted(nu_cells.items()):
        add("F7", cls, era, f"register NU forms {forms}")
    for cls, era in sorted(decided):
        add("F8", cls, era, "decided rows (register cannot split mention/absence)")
        add("F9", cls, era, "decided rows (design-record attestation)")
        add("F10", cls, era, "decided rows (design-record attestation)")
    for cls in CLASSES:
        for era in ERAS[1:]:
            add("F11", cls, era, "standing scope: 3 cells per class, fas133+")
    for era in ERAS:
        add("F12", "cp", era, "standing scope: CP NPNS election, 4 cells")
    probes = census["probe_hits"]
    for key, hits in sorted(probes.items()):
        cls, era = key.split("|")
        if hits.get("aoci_reclass_text", 0) > 0:
            add("F13", cls.lower(), era, "evidence probe: reclassification text")
    for cls in CLASSES:
        for era in ERAS:
            add("F14", cls, era, "priced term account (standing derivation)")
    for cls, era in sorted(cells_with(census, lambda v: v.get("key:embedded", 0) > 0)):
        add("F15", cls, era, "register key:embedded found")
    for cls, era in sorted(cells_with(census, lambda v: v.get("key:ccirs", 0) > 0)):
        add("F16", cls, era, "register key:ccirs found")
    for cls, era in sorted(cells_with(census, lambda v: v.get("key:issuer", 0) > 0)):
        if cls == "eq":
            add("F17", cls, era, "register key:issuer found")
    for key, hits in sorted(probes.items()):
        cls, era = key.split("|")
        if cls == "EQ" and hits.get("warrant_text", 0) > 0:
            add("F18", cls.lower(), era, "evidence probe: warrant text")
    for cls in ("cp", "ir", "fx"):
        for era in ERAS:
            add("F19", cls, era, "standing scope: CP/IR/FX x 4 eras")
    for cls, era in sorted(
        cells_with(census, lambda v: v.get("key:creditdq_context", 0) > 0)
    ):
        add("F20", cls, era, "register key:creditdq_context found")
    for cls, era in sorted(cells_with(census, lambda v: v.get("key:crypto", 0) > 0)):
        add("F21", cls, era, "register key:crypto found")
    for cls, era in sorted(
        cells_with(census, lambda v: v.get("evidence_ex13", 0) > 0)
    ):
        add("F22", cls, era, "register evidence_document=ex13")
    for cls in CLASSES:
        for era in ERAS[1:]:
            add("F23", cls, era, "standing scope: 3 cells per class, fas133+")
        for era in ERAS:
            add("F24", cls, era, "standing scope: 4 cells per class (filing-level)")
            add("F25", cls, era, "table kind set, era discipline (standing family)")
            add("F28", cls, era, "standing scope: 4 cells per class")
    for form in ("held", "dedesignated", "exited", "inactive"):
        add("G1", "gen", "pre2001",
            f"GENERIC-CLASS calibration form: {form}", sub=form)
    return cells


# ---------------------------------------------------------------- stock facts


def stock_facts(bundle) -> dict:
    facts: dict = {}
    idx = bundle.templates
    facts["template_records"] = len(idx)

    def realizers(kind: str):
        out = defaultdict(list)
        for key, rec in idx.items():
            if kind in rec.realizes:
                for cls in rec.classes:
                    for era in rec.eras:
                        out[(cls, era)].append(key)
        return {f"{c}|{e}": v for (c, e), v in sorted(out.items())}

    facts["dedesignate_realizers"] = realizers("DEDESIGNATE")
    facts["discontinue_realizers"] = realizers("DISCONTINUE")
    facts["eq_dedesignation_records"] = sum(
        1 for rec in idx.values() if rec.scope == "eq" and rec.family == "dedesignation"
    )
    facts["gen_change_realizers"] = [
        key
        for key, rec in idx.items()
        if rec.scope in ("gen", "shared")
        and any(k in rec.realizes for k in ("INCREASE", "DECREASE"))
    ]
    facts["npns_records"] = {
        key: {"realizes": list(rec.realizes), "grounds": rec.grounds, "eras": list(rec.eras)}
        for key, rec in idx.items()
        if "npns" in key.lower() or "npns" in rec.id.lower()
    }
    facts["embedded_records"] = [
        key
        for key, rec in idx.items()
        if "embedded" in rec.id.lower()
        or "bifurc" in rec.id.lower()
        or "embedded" in rec.skeleton.lower()
        or "bifurc" in rec.skeleton.lower()
    ]
    nd_rx = re.compile(
        r"not (been )?designated|never designated|did not designate|not designated",
        re.I,
    )
    facts["not_designated_records"] = [
        key
        for key, rec in idx.items()
        if "not_designated" in rec.id
        or nd_rx.search(rec.skeleton)
        or any(nd_rx.search(s.text) for s in rec.fixed_spans)
    ]
    facts["aoci_records"] = {
        key: list(rec.realizes)
        for key, rec in idx.items()
        if "aoci" in rec.id.lower() or "aoci" in rec.skeleton.lower()
    }
    facts["events_records"] = {
        key: {"realizes": list(rec.realizes), "evidence": rec.provenance.evidence}
        for key, rec in idx.items()
        if rec.family == "events"
    }
    facts["consequences_realizes"] = {
        key: list(rec.realizes)
        for key, rec in idx.items()
        if rec.family == "consequences"
    }
    # Paradigm lexemes + the Q5 collision census over fixed spans.
    paradigms = bundle.paradigms
    facts["paradigm_lexemes"] = sorted(paradigms)
    deferred = ("adopt", "evaluate", "apply", "assess", "measure", "recognize")
    facts["deferred_lexemes_present"] = [w for w in deferred if w in paradigms]
    collision_rx = re.compile(
        r"\b(adopt|evaluat|appl|assess|measur|recogniz)\w*", re.I
    )
    collisions = []
    for key, rec in idx.items():
        for span in rec.fixed_spans:
            if collision_rx.search(span.text):
                collisions.append({"record": key, "scope": rec.scope, "span": span.text})
    facts["q5_collisions"] = {
        "count": len(collisions),
        "scopes": sorted({c["scope"] for c in collisions}),
        "items": collisions,
    }
    # Contexts genres as the tree stands.
    facts["contexts_genres"] = dict(
        Counter(rec.family for rec in idx.values() if rec.scope == "contexts")
    )
    facts["w_emb_records"] = [
        key
        for key, rec in idx.items()
        if "w_emb" in rec.provenance.evidence or rec.provenance.source == "S3"
    ]
    # Exotic mechanisms: stock scan over templates + inventory compounds.
    mech_rx = re.compile(
        r"barrier|lookback|knock[- ]?(in|out)|range accrual|binary|digital", re.I
    )
    facts["mechanism_template_hits"] = [
        key for key, rec in idx.items() if mech_rx.search(rec.skeleton)
    ]
    compounds = []
    for comp in bundle.inventory.all():
        for cell in comp.compounds:
            compounds.append(
                {
                    "comp": comp.id,
                    "modifier": cell.modifier,
                    "head": cell.head,
                    "class": cell.risk_class.value,
                    "era": cell.era.value,
                }
            )
    facts["compound_cells"] = compounds
    facts["mechanism_compound_hits"] = [
        c for c in compounds if mech_rx.search(c["modifier"])
    ]
    # Tables: kinds and eras.
    from generator2.tables import table_records

    facts["table_kinds"] = {
        rec.id: {"kind": rec.kind, "eras": list(rec.eras), "classes": list(rec.classes)}
        for rec in table_records().values()
    }
    # F1 (standards): effective_window opening vs phase adoption year.
    pron = []
    for p in bundle.pronouncements.values():
        pw = p.phase_windows or {}
        adoption = pw.get("adoption_at") if isinstance(pw, dict) else None
        pron.append(
            {
                "id": p.id,
                "effective_window": list(p.effective_window)
                if p.effective_window
                else None,
                "adoption_at": adoption,
                "relation": (
                    "opens-at-adoption"
                    if p.effective_window and adoption == p.effective_window[0]
                    else "opens-before-adoption"
                    if p.effective_window and adoption is not None
                    else "unresolved"
                ),
            }
        )
    facts["pronouncements"] = pron
    src_hits = []
    pkg = None
    for cand in (
        Path.cwd() / "generator2",
        Path(__file__).resolve().parent / "generator2",
        Path(__file__).resolve().parent.parent / "generator2",
    ):
        if cand.exists():
            pkg = cand
            break
    if pkg is not None:
        for module in pkg.glob("*.py"):
            if "effective_window" in module.read_text():
                src_hits.append(module.name)
    facts["effective_window_consumers"] = src_hits
    return facts


# ---------------------------------------------------------------- probes

RC = RiskClass
PS = PositionState


def obs_scan(spec, bundle):
    """Per-specimen observations used by several families at once."""
    st = spec.state
    recs = []
    for r in spec.renders:
        rec = bundle.templates.get(r.record_key)
        recs.append((r, rec))
    return {
        "state": st,
        "records": recs,
        "designations": {
            (p.risk_class.value, p.designation.value) for p in st.positions
        },
        "corroborated": {c.risk_class.value for c in st.corroborations},
        "tables": {
            f.detail for r in spec.renders for f in r.fills if f.kind == "table"
        },
        "table_ids": {
            f.source for r in spec.renders for f in r.fills if f.kind == "table"
        },
        "futures": [
            (p.risk_class.value, p.instrument, p.futures_stance)
            for p in st.positions
            if "future" in p.instrument
        ],
        "crypto_positions": [
            (p.risk_class.value, p.instrument)
            for p in st.positions
            if p.instrument in ("crypto_futures", "crypto_forwards")
        ],
        "cp_crypto_flag": st.cp_crypto,
        "ccirs": [
            (p.risk_class.value, p.instrument, p.ccirs)
            for p in st.positions
            if p.instrument == "ccirs"
        ],
        "ccirs_notes": st.ccirs_notes,
    }


def sweep_active(bundle):
    """Requirements-first ACTIVE generation per class x era cell.

    Serves F1/F2/F11/F13/F19/F20/F21/F25 observations."""
    obs: dict[tuple[str, str], dict] = {}
    for ci, cls in enumerate(CLASSES):
        for ei, era in enumerate(ERAS):
            cap = 30 if (cls, era) == ("cp", "offsetting_asu") else 12
            cell = {
                "realized": False,
                "attempts": 0,
                "errors": Counter(),
                "designations": set(),
                "corroborated": False,
                "context_render": False,
                "tables": set(),
                "not_designated_render": False,
                "aoci_render": False,
                "futures": [],
                "crypto": False,
                "specimens": [],
            }
            for s in range(cap):
                seed = BASE_SEED + 1000 + ci * 100 + ei * 10 + s
                spec, err = gen_fact(
                    RequiredFact(RC(cls), target_state=PS.ACTIVE_YE),
                    era,
                    seed,
                    f"active:{cls}:{era}",
                )
                cell["attempts"] += 1
                if spec is None:
                    cell["errors"][err.split(":")[0]] += 1
                    continue
                o = obs_scan(spec, bundle)
                if spec.state.class_state(RC(cls)) is PS.ACTIVE_YE:
                    cell["realized"] = True
                cell["designations"] |= {
                    d for (c, d) in o["designations"] if c == cls
                }
                if cls in o["corroborated"]:
                    cell["corroborated"] = True
                cell["tables"] |= o["tables"]
                cell["futures"].extend(
                    f for f in o["futures"] if f[0] == cls
                )
                if o["crypto_positions"] and cls == "cp":
                    cell["crypto"] = True
                for r, rec in o["records"]:
                    if rec is None:
                        continue
                    if rec.scope == cls and rec.family == "context":
                        cell["context_render"] = True
                    if r.record_key in ND_KEYS:
                        cell["not_designated_render"] = True
                    if r.record_key in AOCI_KEYS and cls in rec.classes:
                        cell["aoci_render"] = True
                if cell["realized"] and cell["tables"] and cell["corroborated"]:
                    break
            obs[(cls, era)] = cell
    return obs


def sweep_facts(bundle):
    """Behavior/target facts per cell: F3, F4, F5, F6 (+F12), F8."""
    out: dict[str, dict[tuple[str, str], dict]] = {
        name: {} for name in ("F3", "F4", "F5", "F6", "F8")
    }
    plans = {
        "F3": lambda c: RequiredFact(RC(c), behavior="dedesignated"),
        "F4": lambda c: RequiredFact(RC(c), target_state=PS.EXITED_YE),
        "F5": lambda c: RequiredFact(RC(c), behavior="absence"),
        "F6": lambda c: RequiredFact(RC(c), behavior="nonuse"),
        "F8": lambda c: RequiredFact(RC(c), behavior="mention"),
    }
    for fam, make in plans.items():
        for ci, cls in enumerate(CLASSES):
            for ei, era in enumerate(ERAS):
                cell = {"realized": False, "attempts": 0, "errors": Counter(),
                        "npns_render": False, "denials_render": False,
                        "aoci_render": False, "detail": ""}
                tries = 1 if fam == "F5" else 4
                for s in range(tries):
                    seed = BASE_SEED + 3000 + ci * 100 + ei * 10 + s
                    spec, err = gen_fact(make(cls), era, seed, f"{fam}:{cls}:{era}")
                    cell["attempts"] += 1
                    if spec is None:
                        cell["errors"][err.split(":")[0]] += 1
                        continue
                    st = spec.state
                    if fam == "F3":
                        cell["realized"] = any(
                            p.risk_class is RC(cls) and p.dedesignated
                            for p in st.positions
                        )
                    elif fam == "F4":
                        cell["realized"] = (
                            st.class_state(RC(cls)) is PS.EXITED_YE
                        )
                    elif fam == "F5":
                        cell["realized"] = (
                            not st.positions_for(RC(cls))
                            and RC(cls) not in st.nonuse
                            and RC(cls) not in st.mention_classes
                        )
                    elif fam == "F6":
                        from generator2.contracts import NonuseSemantics

                        cell["realized"] = (
                            st.nonuse.get(RC(cls))
                            is NonuseSemantics.DID_NOT_HOLD
                        )
                    elif fam == "F8":
                        cell["realized"] = (
                            RC(cls) in st.mention_classes
                            and not st.positions_for(RC(cls))
                        )
                    for r in spec.renders:
                        rec = bundle.templates.get(r.record_key)
                        if rec is None:
                            continue
                        if rec.id.startswith("npns-election"):
                            cell["npns_render"] = True
                        if rec.family == "denials" and rec.scope == cls:
                            cell["denials_render"] = True
                        if r.record_key in AOCI_KEYS and cls in rec.classes:
                            cell["aoci_render"] = True
                    if cell["realized"]:
                        break
                out[fam][(cls, era)] = cell
    return out


def sweep_events(bundle):
    """F14: EXIT facts, wider seed sweep, events-family renders."""
    obs = {}
    for ci, cls in enumerate(CLASSES):
        for ei, era in enumerate(ERAS):
            cell = {"realized": False, "attempts": 0, "forms": set()}
            for s in range(10):
                seed = BASE_SEED + 5000 + ci * 100 + ei * 10 + s
                spec, err = gen_fact(
                    RequiredFact(RC(cls), target_state=PS.EXITED_YE),
                    era,
                    seed,
                    f"F14:{cls}:{era}",
                )
                cell["attempts"] += 1
                if spec is None:
                    continue
                for r in spec.renders:
                    rec = bundle.templates.get(r.record_key)
                    if rec is not None and rec.scope == cls and rec.family == "events":
                        cell["realized"] = True
                        cell["forms"].add(rec.id)
            obs[(cls, era)] = cell
    return obs


def sweep_persona(bundle):
    """Persona-first draws per class x era: tail compositions, F16,
    F17/F18, F20 corroboration, F15 issuer renders, F13 AOCI."""
    obs = {}
    for ci, cls in enumerate(CLASSES):
        for ei, era in enumerate(ERAS):
            cell = {
                "attempts": 0,
                "errors": Counter(),
                "comps": Counter(),
                "ccirs_fx": False,
                "ccirs_ir_mirror": False,
                "ccirs_configs": set(),
                "issuer_render": False,
                "warrant_entered": False,
                "corroborated": False,
                "context_render": False,
                "embedded_render": False,
                "aoci_render": False,
                "futures": [],
                "crypto": False,
            }
            for s in range(36):
                seed = BASE_SEED + 7000 + ci * 1000 + ei * 100 + s
                spec, err = gen_persona_first(
                    era, (cls,), seed, f"persona:{cls}:{era}"
                )
                cell["attempts"] += 1
                if spec is None:
                    cell["errors"][err.split(":")[0]] += 1
                    continue
                st = spec.state
                for p in st.positions:
                    if p.risk_class is RC(cls):
                        cell["comps"][p.instrument] += 1
                    if p.instrument == "ccirs":
                        cell["ccirs_configs"] |= set(st.ccirs_notes)
                        if p.risk_class is RC.FX:
                            cell["ccirs_fx"] = True
                        if p.risk_class is RC.IR and p.ccirs:
                            cell["ccirs_ir_mirror"] = True
                    if "future" in p.instrument and p.risk_class is RC(cls):
                        cell["futures"].append(
                            (p.instrument, p.futures_stance)
                        )
                    if p.instrument in ("crypto_futures", "crypto_forwards"):
                        cell["crypto"] = True
                if cls in {c.risk_class.value for c in st.corroborations}:
                    cell["corroborated"] = True
                for r in spec.renders:
                    rec = bundle.templates.get(r.record_key)
                    if rec is None:
                        continue
                    if rec.grounds == "eq.issuer":
                        cell["issuer_render"] = True
                    if r.record_key in EMBEDDED_KEYS:
                        cell["embedded_render"] = True
                    if r.record_key in AOCI_KEYS and cls in rec.classes:
                        cell["aoci_render"] = True
                    if rec.scope == cls and rec.family == "context":
                        cell["context_render"] = True
                    if rec.grounds != "eq.issuer" and any(
                        f.kind == "entity" and f.detail == "warrant"
                        for f in r.fills
                    ):
                        cell["warrant_entered"] = True
            obs[(cls, era)] = cell
    return obs


def sweep_patterns(bundle):
    """F9 NEAR pairs per cell; F10 conjunction/split/list per era."""
    near: dict[tuple[str, str], dict] = {}
    for ci, cls in enumerate(CLASSES):
        for ei, era in enumerate(ERAS):
            cell = {"widths": {}, "errors": Counter()}
            for w in (6, 8, 10, 15, 20, 35):
                ok = False
                for s in range(2):
                    seed = BASE_SEED + 11000 + ci * 1000 + ei * 100 + w + s
                    req = Request(
                        era=EraId(era),
                        persona=probe_persona(era),
                        requirements=(
                            RequiredFact(RC(cls), target_state=PS.ACTIVE_YE),
                        ),
                        cooccurrence=CooccurrenceSpec(
                            root=LegExpr(RC(cls), "position"),
                            near_pairs=(NearPair("notional", "fair value", w),),
                        ),
                    )
                    try:
                        spec = generate(req, seed)
                        keep(spec, f"F9:{cls}:{era}:{w}")
                        ok = True
                    except Exception as exc:
                        cell["errors"][type(exc).__name__] += 1
                cell["widths"][str(w)] = ok
            near[(cls, era)] = cell
    f10: dict[str, dict] = {}
    from generator2.cooccurrence import AndExpr, NotExpr

    for ei, era in enumerate(ERAS):
        cell = {"conjunction": set(), "split": set(), "same_class": {}}
        for s in range(6):
            seed = BASE_SEED + 13000 + ei * 100 + s
            spec, err = gen_persona_first(
                era, ("ir", "fx"), seed, f"F10conj:{era}",
                pattern="multi-class-conjunction",
            )
            if spec is not None and any(
                p.pattern == "multi-class-conjunction"
                for p in spec.state.proofs.list_slot_proofs
            ):
                cell["conjunction"] = {
                    p.risk_class.value for p in spec.state.positions
                }
            req = Request(
                era=EraId(era),
                persona=probe_persona(era),
                cooccurrence=CooccurrenceSpec(
                    root=AndExpr(
                        (
                            LegExpr(RC.IR, "position"),
                            NotExpr(LegExpr(RC.CR, "position")),
                        )
                    )
                ),
            )
            try:
                spec = composer.render_pattern_specimen(
                    "cross-class-split", req, seed + 40
                )
                keep(spec, f"F10split:{era}")
                if any(
                    p.risk_class is RC.IR for p in spec.state.positions
                ) and not spec.state.positions_for(RC.CR):
                    cell["split"] = {"ir", "cr"}
            except Exception:
                pass
        for ci, cls in enumerate(CLASSES):
            ok = False
            for s in range(6):
                seed = BASE_SEED + 15000 + ei * 1000 + ci * 100 + s
                req = Request(
                    era=EraId(era),
                    persona=probe_persona(era),
                    cooccurrence=CooccurrenceSpec(
                        root=AndExpr(
                            (LegExpr(RC(cls), "position"), LegExpr(RC(cls), "position"))
                        )
                    ),
                )
                try:
                    spec = composer.render_pattern_specimen(
                        "same-class-list-conjunction", req, seed
                    )
                    keep(spec, f"F10list:{cls}:{era}")
                    pairs = [
                        pr
                        for pr in spec.state.proofs.list_slot_proofs
                        if pr.pattern == "same-class-list-conjunction"
                    ]
                    mine = {
                        pair
                        for pr in pairs
                        for pair in pr.pairs
                        if pair[0] == cls
                    }
                    if len(mine) >= 2:
                        ok = True
                except Exception:
                    pass
            cell["same_class"][cls] = ok
        f10[era] = cell
    return near, f10


def sweep_surfaces(bundle):
    """F24 boil (falsepos boilerplate), F28 standards, contexts and
    the falsepos control property, per era."""
    out = {}
    for ei, era in enumerate(ERAS):
        cell = {"boil": False, "standards": False, "contexts": False,
                "fp_control": True, "fp_families": set()}
        for s in range(3):
            seed = BASE_SEED + 17000 + ei * 100 + s
            try:
                spec = falsepos.render_specimen(seed, EraId(era), family="boilerplate")
                keep(spec, f"F24:{era}")
                cell["boil"] = True
                if spec.state.positions:
                    cell["fp_control"] = False
            except Exception:
                pass
            try:
                spec = standards.render_specimen(seed + 30, EraId(era))
                keep(spec, f"F28:{era}")
                cell["standards"] = True
            except Exception:
                pass
            try:
                spec = contexts.render_specimen(seed + 60, EraId(era))
                keep(spec, f"CTX:{era}")
                cell["contexts"] = True
            except Exception:
                pass
            try:
                spec = falsepos.render_specimen(seed + 90, EraId(era))
                keep(spec, f"FP:{era}")
                cell["fp_families"] |= {
                    bundle.templates[r.record_key].family
                    for r in spec.renders
                    if r.record_key in bundle.templates
                }
                if spec.state.positions:
                    cell["fp_control"] = False
            except Exception:
                pass
        out[era] = cell
    return out


def probe_docsets():
    """F22/F23: multi-document specimens on the production path."""
    out = {}
    for ei, era in enumerate(ERAS):
        req = Request(
            era=EraId(era),
            persona=probe_persona(era),
            documents=2,
            cooccurrence=CooccurrenceSpec(root=LegExpr(RC.IR, "position")),
        )
        try:
            spec = generate(req, BASE_SEED + 19000 + ei)
            keep(spec, f"F22:{era}")
            out[era] = {
                "documents": list(spec.state.documents),
                "position_documents": sorted(
                    {p.document for p in spec.state.positions}
                ),
                "registrants": sorted({p.registrant for p in spec.state.positions}),
                "error": None,
            }
        except Exception as exc:
            out[era] = {"error": f"{type(exc).__name__}: {exc}"}
    return out


def probe_gen(bundle):
    """G1: the four gen forms (register truth per form)."""
    out = {}
    # held: persona-first GEN draw.
    held = False
    for s in range(6):
        spec, err = gen_persona_first(
            "pre2001", ("gen",), BASE_SEED + 21000 + s, "G1:held"
        )
        if spec is not None and spec.state.gen_truth:
            held = True
    out["held"] = {"realized": held, "path": "persona-first classes=(gen,)"}
    # inactive: requirements-first nonuse (no instrument draw needed).
    spec, err = gen_fact(
        RequiredFact(RC.GEN, behavior="nonuse"),
        "pre2001",
        BASE_SEED + 21010,
        "G1:inactive",
    )
    out["inactive"] = {
        "realized": bool(
            spec is not None and RC.GEN in spec.state.nonuse
        ),
        "error": err,
        "path": "requirements-first behavior=nonuse",
    }
    # dedesignated / exited: requirements-first (instrument draw).
    for form, fact in (
        ("dedesignated", RequiredFact(RC.GEN, behavior="dedesignated")),
        ("exited", RequiredFact(RC.GEN, target_state=PS.EXITED_YE)),
    ):
        spec, err = gen_fact(fact, "pre2001", BASE_SEED + 21020, f"G1:{form}")
        realized = False
        if spec is not None:
            if form == "dedesignated":
                realized = any(
                    p.risk_class is RC.GEN and p.dedesignated
                    for p in spec.state.positions
                )
            else:
                realized = spec.state.class_state(RC.GEN) is PS.EXITED_YE
        out[form] = {"realized": realized, "error": err,
                     "path": "requirements-first"}
    # gen x change (standing item): INCREASE/DECREASE facts.
    change = {}
    for behavior in ("increase", "decrease"):
        spec, err = gen_fact(
            RequiredFact(RC.GEN, behavior=behavior),
            "fas161",
            BASE_SEED + 21030,
            f"GENCHANGE:{behavior}",
        )
        change[behavior] = {"specimen": spec is not None, "error": err}
    out["change"] = change
    return out


def probe_subjects(bundle):
    """F27: subject-form draws per era, persona path and surface path."""
    rng = random.Random(BASE_SEED + 23000)
    persona_forms: dict[str, set] = defaultdict(set)
    surface_forms: dict[str, set] = defaultdict(set)
    arch_ids = sorted(bundle.intents.archetypes)
    for era in ERAS:
        for i in range(24):
            req = Request(era=EraId(era), persona=arch_ids[i % len(arch_ids)])
            p = composer.expand_persona(req, rng, bundle)
            persona_forms[era].add(p.subject_form)
            sp = composer.surface_persona(bundle, EraId(era), rng)
            surface_forms[era].add(sp.subject_form)
    return {
        "persona_path": {e: sorted(v) for e, v in persona_forms.items()},
        "surface_path": {e: sorted(v) for e, v in surface_forms.items()},
        "era_register_forms": {
            e: sorted(bundle.eras[EraId(e)].subject_forms) for e in ERAS
        },
    }


# ---------------------------------------------------------------- recurrence

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT_SPLIT.split(text) if s.strip()]


def measure_recurrence():
    fallback = None
    try:
        specs = generate_panel("recurrence-panel", BASE_SEED + 30000, 900)
        panel_specs = list(specs)
    except Exception as exc:
        fallback = f"{type(exc).__name__}: {exc}"
        panel_specs = []
        data = composer.bundle()
        panel = data.intents.panels["recurrence-panel"]
        from generator2.contracts import ArmsMix

        archetype_ids = sorted(data.intents.archetypes)
        for i in range(900):
            draw = panel.draws[i % len(panel.draws)]
            seed = BASE_SEED + 30000 + i
            archetype = random.Random(seed).choice(archetype_ids)
            req = Request(
                era=EraId(draw["era"]),
                persona=archetype,
                classes=tuple(RC(c) for c in draw.get("classes", ())),
                arms=ArmsMix(
                    **{k: float(v) for k, v in draw.get("arms", {}).items()}
                ),
            )
            try:
                panel_specs.append(generate(req, seed))
            except Exception:
                pass
    for i, spec in enumerate(panel_specs):
        keep(spec, f"panel:{i}")
    total = 0
    distinct = set()
    doc_freq: Counter = Counter()
    masked_total = 0
    masked_distinct = set()
    masked_doc_freq: Counter = Counter()
    for entry in CORPUS:
        if not entry["source"].startswith("panel:"):
            continue
        seen = set()
        seen_masked = set()
        for sent in split_sentences(entry["text"]):
            norm = " ".join(sent.split())
            total += 1
            distinct.add(norm)
            seen.add(norm)
            masked = re.sub(r"\d+", "0", norm.lower())
            masked = masked.replace(entry["persona_name"].lower(), "<name>")
            masked = masked.replace(entry["ticker"].lower(), "<ticker>")
            masked_total += 1
            masked_distinct.add(masked)
            seen_masked.add(masked)
        for s in seen:
            doc_freq[s] += 1
        for s in seen_masked:
            masked_doc_freq[s] += 1
    return {
        "panel_specimens": len(panel_specs),
        "fallback": fallback,
        "sentences_total": total,
        "sentences_distinct": len(distinct),
        "recurrence": (1 - len(distinct) / total) if total else None,
        "max_documents_per_sentence": max(doc_freq.values()) if doc_freq else 0,
        "sentences_in_more_than_2_documents": sum(
            1 for v in doc_freq.values() if v > 2
        ),
        "masked_recurrence": (
            1 - len(masked_distinct) / masked_total
        )
        if masked_total
        else None,
        "masked_max_documents": max(masked_doc_freq.values())
        if masked_doc_freq
        else 0,
        "masked_sentences_in_more_than_2_documents": sum(
            1 for v in masked_doc_freq.values() if v > 2
        ),
    }


# ---------------------------------------------------------------- nonsense

KNOWN_CONFIGS = (
    "floating_leg",
    "fixed_fixed_framed",
    "pre133_combined",
    "plain_beside_no_ir",
    "fixed_fixed_unframed",
)


def analyze_nonsense(bundle):
    inv = bundle.inventory
    templates = bundle.templates
    hits: dict[str, list] = {n: [] for n in ("N1", "N2", "N3", "N4", "N5", "N6")}
    n5_tier_covered: list = []
    collapsed = []
    pre2001_designation = []
    compound_seen: dict[str, set] = defaultdict(set)  # string -> eras
    doubled_rx = re.compile(r"\b(\w{2,})\s+\1\b", re.I)
    for entry in CORPUS:
        st, text, era = entry["state"], entry["text"], entry["era"]
        named = {
            f.detail
            for r in entry["renders"]
            for f in r.fills
            if f.kind == "entity" and f.source == "instruments"
        }
        for p in st.positions:
            try:
                comp = inv.get(p.instrument)
            except Exception:
                hits["N1"].append(
                    {"form": "unknown instrument", "instrument": p.instrument,
                     "source": entry["source"]}
                )
                continue
            if EraId(era) not in comp.eras:
                hits["N1"].append(
                    {"form": "era-unattested composition", "instrument": comp.id,
                     "class": p.risk_class.value, "era": era,
                     "source": entry["source"]}
                )
            if comp.crypto and era != "offsetting_asu":
                hits["N4"].append(
                    {"form": "crypto outside offsetting era", "instrument": comp.id,
                     "era": era, "source": entry["source"]}
                )
            if (
                comp.risk_class is not None
                and p.risk_class is not comp.risk_class
                and p.risk_class not in comp.grounds
            ):
                hits["N3"].append(
                    {"form": "classed against the record's class",
                     "instrument": comp.id, "record_class": comp.risk_class.value,
                     "position_class": p.risk_class.value,
                     "source": entry["source"]}
                )
            if comp.underlying and comp.risk_class is not p.risk_class:
                hits["N3"].append(
                    {"form": "underlying classing violated",
                     "instrument": comp.id, "underlying": comp.underlying,
                     "position_class": p.risk_class.value,
                     "source": entry["source"]}
                )
            if comp.id == "interest_rate_spread":
                hits["N2"].append({"instrument": comp.id, "source": entry["source"]})
            if comp.risk_class is None and st.gen_resolved_to is not p.risk_class:
                hits["N6"].append(
                    {"form": "generic grounding a class without glue proof",
                     "instrument": comp.id, "class": p.risk_class.value,
                     "source": entry["source"]}
                )
        for cls in CLASSES:
            if st.class_state(RC(cls)) is PS.ACTIVE_YE:
                mine = st.positions_for(RC(cls))
                low = text.lower()

                def spoken(p) -> bool:
                    if p.instrument in named:
                        return True
                    try:
                        comp = inv.get(p.instrument)
                    except Exception:
                        return False
                    return any(
                        sf.lower() in low for sf in comp.surface_forms
                    )

                if not any(spoken(p) for p in mine):
                    # M4 class-level evidence tier (step-6 N-lane
                    # attribution, the standing N5 standard): a
                    # class-scoped non-consequences render standing
                    # for the class asserts the class's activity in
                    # class-generic terms, so the instance is
                    # tier-covered, not manufactured truth. (A
                    # render naming a placed instrument of the
                    # class would already satisfy spoken().)
                    tier = any(
                        (rec := templates.get(r.record_key)) is not None
                        and cls in rec.classes
                        and rec.family != "consequences"
                        for r in entry["renders"]
                    )
                    if tier:
                        n5_tier_covered.append(
                            {"class": cls, "source": entry["source"]}
                        )
                    else:
                        hits["N5"].append(
                            {"form": "active class no render names its instrument",
                             "class": cls, "source": entry["source"]}
                        )
        if era == "pre2001" and re.search(r"designat", text, re.I):
            keys = sorted({r.record_key for r in entry["renders"]})
            pre2001_designation.append(
                {"source": entry["source"], "records": keys}
            )
        for m in doubled_rx.finditer(text):
            collapsed.append(
                {"word": m.group(1), "source": entry["source"], "era": era,
                 "hyphen_adjacent": text[m.end():m.end() + 1] == "-",
                 "context": text[max(0, m.start() - 30):m.end() + 30]}
            )
        low = text.lower()
        for cell in COMPOUND_CELLS:
            s = f"{cell['modifier']} {cell['head']}".lower()
            if s in low:
                compound_seen[s].add(era)
    # Unattested-era compound realizations are N1 hits.
    for cell in COMPOUND_CELLS:
        s = f"{cell['modifier']} {cell['head']}".lower()
        for era in compound_seen.get(s, set()):
            if era != cell["era"]:
                hits["N1"].append(
                    {"form": "compound realized outside its attested era",
                     "compound": s, "attested_era": cell["era"], "seen_era": era}
                )
    return {
        "hits": hits,
        "hit_counts": {k: len(v) for k, v in hits.items()},
        "n5_tier_covered": n5_tier_covered,
        "n5_tier_covered_count": len(n5_tier_covered),
        "collapsed_occurrences": collapsed,
        "collapsed_strict_count": sum(
            1 for c in collapsed if not c["hyphen_adjacent"]
        ),
        "collapsed_hyphen_adjacent_count": sum(
            1 for c in collapsed if c["hyphen_adjacent"]
        ),
        "pre2001_designation_occurrences": pre2001_designation,
        "compound_realizations": {
            s: sorted(eras) for s, eras in sorted(compound_seen.items())
        },
        "corpus_specimens": len(CORPUS),
    }


# ---------------------------------------------------------------- verdicts

ND_KEYS: set = set()
AOCI_KEYS: set = set()
EMBEDDED_KEYS: set = set()
COMPOUND_CELLS: list = []


def verdicts(basis, bundle, active, facts_sweep, events, persona, near, f10,
             surfaces, docsets, gen, census):
    V: dict[tuple, dict] = {}

    def put(fam, cls, era, realized, evidence, partial=False, sub=None):
        V[(fam, cls, era, sub)] = {
            "realized": bool(realized),
            "partial": bool(partial),
            "evidence": evidence,
        }

    for cell in basis:
        fam, cls, era = cell["family"], cell["class"], cell["era"]
        sub = cell.get("sub")
        if fam == "F1":
            o = active[(cls, era)]
            put(fam, cls, era, o["realized"],
                f"ACTIVE_YE proved in {o['attempts']} attempts"
                if o["realized"] else f"errors: {dict(o['errors'])}")
        elif fam == "F2":
            o = active[(cls, era)]
            put(fam, cls, era, "designated" in o["designations"],
                f"designation values observed: {sorted(o['designations'])}")
        elif fam in ("F3", "F4", "F5", "F6", "F8"):
            o = facts_sweep[fam][(cls, era)]
            ev = f"proved in {o['attempts']} attempts" if o["realized"] else (
                f"errors: {dict(o['errors'])}")
            if fam == "F6":
                ev += f"; denials render: {o['denials_render']}"
            put(fam, cls, era, o["realized"], ev)
        elif fam == "F7":
            forms = [
                f for f in re.findall(r"NU-\d", cell["evidence"])
            ]
            o = facts_sweep["F6"][(cls, era)]
            # A form counts where a record naming it in provenance was
            # rendered in this cell's nonuse specimens (NU-3 rides the
            # NPNS election renders instead).
            rendered = {
                r.record_key
                for entry in CORPUS
                if entry["source"] == f"F6:{cls}:{era}"
                for r in entry["renders"]
            }
            per_form = {}
            for form in forms:
                if form == "NU-3":
                    per_form[form] = bool(o["npns_render"])
                else:
                    per_form[form] = any(
                        form in bundle.templates[k].provenance.evidence
                        for k in rendered
                        if k in bundle.templates
                    )
            realized = all(per_form.values()) if per_form else False
            partial = any(per_form.values()) and not realized
            put(fam, cls, era, realized,
                f"per-form: {per_form}", partial=partial)
        elif fam == "F9":
            o = near[(cls, era)]
            proved = [w for w, ok in o["widths"].items() if ok]
            put(fam, cls, era, bool(proved),
                f"widths proved: {proved} of {sorted(o['widths'])}")
        elif fam == "F10":
            o = f10[era]
            realized = (
                o["same_class"].get(cls, False)
                or cls in o["conjunction"]
                or cls in o["split"]
            )
            put(fam, cls, era, realized,
                f"same-class list: {o['same_class'].get(cls)}; "
                f"conjunction classes: {sorted(o['conjunction'])}; "
                f"split classes: {sorted(o['split'])}")
        elif fam == "F11":
            o = active[(cls, era)]
            put(fam, cls, era, o["not_designated_render"],
                "not-designated form rendered over a held position"
                if o["not_designated_render"] else
                "no not-designated record rendered in ACTIVE specimens")
        elif fam == "F12":
            o = facts_sweep["F6"][("cp", era)]
            put(fam, cls, era, o["npns_render"],
                "NPNS election record rendered in CP nonuse specimens"
                if o["npns_render"] else "no NPNS election render")
        elif fam == "F13":
            o1, o2, o3 = (
                active[(cls, era)],
                facts_sweep["F3"][(cls, era)],
                persona[(cls, era)],
            )
            realized = o1["aoci_render"] or o2["aoci_render"] or o3["aoci_render"]
            put(fam, cls, era, realized,
                "AOCI record rendered in a generation for the cell"
                if realized else "no AOCI record rendered")
        elif fam == "F14":
            o = events[(cls, era)]
            put(fam, cls, era, o["realized"],
                f"events forms rendered: {sorted(o['forms'])}")
        elif fam == "F15":
            o = persona[(cls, era)]
            put(fam, cls, era, o["embedded_render"],
                "embedded/bifurcation record rendered"
                if o["embedded_render"] else
                "no embedded/bifurcation record in the class stock rendered")
        elif fam == "F16":
            if cls == "fx":
                o = persona[("fx", era)]
                put(fam, cls, era, o["ccirs_fx"],
                    f"configs noted: {sorted(o['ccirs_configs'])}")
            else:
                o = persona[("fx", era)]
                put(fam, cls, era, o["ccirs_ir_mirror"],
                    "mirror IR position under a BOTH config"
                    if o["ccirs_ir_mirror"] else
                    f"no BOTH-config mirror; notes: {sorted(o['ccirs_configs'])}")
        elif fam == "F17":
            o = persona[("eq", era)]
            put(fam, cls, era, o["issuer_render"],
                "eq.issuer-grounds record rendered on an EQ leg"
                if o["issuer_render"] else "no issuer-side render")
        elif fam == "F18":
            o = persona[("eq", era)]
            realized = o["warrant_entered"] and o["comps"].get("warrant", 0) > 0
            put(fam, cls, era, realized,
                f"warrant placements: {o['comps'].get('warrant', 0)}; "
                f"entered-side render: {o['warrant_entered']}")
        elif fam == "F19":
            futs = active[(cls, era)]["futures"] + persona[(cls, era)]["futures"]
            stanced = [f for f in futs if f[-1] is not None]
            put(fam, cls, era, bool(stanced),
                f"futures positions: {len(futs)}; stanced: {len(stanced)}")
        elif fam == "F20":
            o1, o2 = active[(cls, era)], persona[(cls, era)]
            ctx = o1["context_render"] or o2["context_render"]
            corr = o1["corroborated"] or o2["corroborated"]
            put(fam, cls, era, ctx,
                "class context (creditdq) form rendered inside a composed "
                "book carrying the class" if ctx else
                "corroboration fact only, no context-form render"
                if corr else "neither corroboration nor context render",
                partial=bool(corr and not ctx))
        elif fam == "F21":
            realized = active[("cp", era)]["crypto"] or persona[("cp", era)]["crypto"]
            put(fam, cls, era, realized,
                "crypto composition placed as a CP position"
                if realized else "no crypto placement")
        elif fam == "F22":
            d = docsets[era]
            realized = bool(
                d.get("position_documents")
                and any(x != "doc-1" for x in d["position_documents"])
            ) or len(d.get("documents", [])) > 1
            put(fam, cls, era, realized,
                f"documents: {d.get('documents')}; error: {d.get('error')}")
        elif fam == "F23":
            d = docsets[era]
            realized = len(d.get("registrants", [])) > 1
            put(fam, cls, era, realized,
                f"registrants: {d.get('registrants')}; error: {d.get('error')}")
        elif fam == "F24":
            put(fam, cls, era, surfaces[era]["boil"],
                "boilerplate family renders on the falsepos surface "
                "(filing-level family; per-era evidence)")
        elif fam == "F25":
            o = active[(cls, era)]
            put(fam, cls, era, bool(o["tables"]),
                f"table kinds rendered: {sorted(o['tables'])}")
        elif fam == "F28":
            put(fam, cls, era, surfaces[era]["standards"],
                "standards surface renders in the era "
                "(class-agnostic family; per-era evidence)")
        elif fam == "G1":
            form = cell.get("sub") or cell["evidence"].rsplit(":", 1)[-1].strip()
            o = gen.get(form, {})
            put(fam, cls, era, o.get("realized", False),
                f"form {form}: {o.get('path', '')}; error: {o.get('error')}",
                sub=form)
    return V


# ---------------------------------------------------------------- tail

TAIL_COMPS = {
    "treasury lock": ("ir", "treasury_lock"),
    "FRA": ("ir", "fra"),
    "basis swap": ("ir", "basis_swap"),
    "swaption": ("ir", "swaption"),
    "rate-lock commitment (mortgage pipeline)": ("ir", "rate_lock_commitment"),
    "NDF": ("fx", "ndf"),
    "deal-contingent forward": ("fx", "deal_contingent_forward"),
    "currency futures": ("fx", "currency_futures"),
    "currency collar": ("fx", "currency_collar"),
    "participating forward": ("fx", "participating_forward"),
    "forward freight agreement": ("cp", "forward_freight_agreement"),
    "weather derivative": ("cp", "weather_derivative"),
    "commodity basis swap": ("cp", "commodity_basis_swap"),
    "crypto futures": ("cp", "crypto_futures"),
    "first-to-default basket": ("cr", "cds_basket_ftd"),
    "insured CDS": ("cr", "cds_insured"),
    "issued credit-linked note": ("cr", "credit_linked_note"),
    "swap participation": ("cr", "swap_participation"),
    "credit-contingent swap": ("cr", "credit_contingent_swap"),
    "PRIDES": ("eq", "prides"),
    "FELINE PRIDES": ("eq", "feline_prides"),
    "ASR": ("eq", "asr"),
    "prepaid forward": ("eq", "prepaid_forward"),
    "equity TRS (classed by underlying)": ("eq", "equity_trs"),
}


def tail_verdicts(bundle, persona, nonsense):
    out = []
    inv = bundle.inventory
    placed: dict[str, set] = defaultdict(set)
    named: set[str] = set()
    for (cls, era), o in persona.items():
        for comp_id, n in o["comps"].items():
            if n:
                placed[comp_id].add(era)
    for entry in CORPUS:
        for r in entry["renders"]:
            for f in r.fills:
                if f.kind == "entity" and f.source == "instruments":
                    named.add(f.detail)
    for form, (cls, comp_id) in TAIL_COMPS.items():
        comp = inv.get(comp_id)
        attested = {e.value for e in comp.eras}
        got = placed.get(comp_id, set())
        out.append(
            {
                "form": form,
                "class": cls,
                "carrier": comp_id,
                "attested_eras": sorted(attested),
                "placed_eras": sorted(got),
                "named_in_prose": comp_id in named,
                "realizable": bool(got & attested) and comp_id in named,
            }
        )
    # Record-carried forms.
    rendered_keys = {r.record_key for entry in CORPUS for r in entry["renders"]}
    record_forms = {
        "forward-starting swap": ("ir", "act_forward_starting_entry"),
        "three-way collar": ("cp", "act-three-way-inputs"),
        "collared ASR": ("eq", "eq-prog-asr-collared"),
        "BCF (bifurcated conversion feature)": ("eq", "eq-iss-bcf-bifurcated"),
        "CODES (contingent convertible)": ("eq", "eq-iss-codes-embedded"),
        "convertible hedge/warrant overlay": ("eq", "eq-iss-overlay"),
        "PRIDES settlement": ("eq", "eq-iss-prides-settlement"),
    }
    for form, (cls, rec_id) in record_forms.items():
        keys = {k for k in rendered_keys if k.endswith(":" + rec_id)}
        out.append(
            {
                "form": form,
                "class": cls,
                "carrier": rec_id,
                "rendered": bool(keys),
                "realizable": bool(keys),
            }
        )
    # Text-carried forms.
    texts = [(e["era"], e["text"].lower()) for e in CORPUS]
    text_forms = {
        "costless collar": "costless collar",
        "interest rate spread (context only)": "interest rate spread",
        "net-investment-hedge CCIRS form": "net investment hedge",
        "exotic mechanisms (barrier/lookback/knock/digital/range accrual)": None,
    }
    mech_rx = re.compile(
        r"barrier|lookback|knock[- ]?(in|out)|range accrual|binary option|digital option"
    )
    for form, needle in text_forms.items():
        if needle is None:
            eras = sorted({e for e, t in texts if mech_rx.search(t)})
            out.append({"form": form, "class": "cross-class",
                        "carrier": "stock scan (templates + compounds)",
                        "rendered_eras": eras, "realizable": bool(eras)})
        else:
            eras = sorted({e for e, t in texts if needle in t})
            out.append({"form": form, "class": "per carrier",
                        "carrier": f"text form {needle!r}",
                        "rendered_eras": eras, "realizable": bool(eras)})
    # CCIRS configurations observed through the production path.
    notes = set()
    for (cls, era), o in persona.items():
        notes |= o["ccirs_configs"]
    configs_seen = sorted(
        {c for c in KNOWN_CONFIGS if any(c in n for n in notes)}
    )
    out.append(
        {
            "form": "CCIRS priced configurations",
            "class": "ir/fx",
            "carrier": "ccirs composition + projection config draw",
            "configs_seen": configs_seen,
            "configs_carried": list(KNOWN_CONFIGS),
            "realizable": bool(configs_seen),
        }
    )
    return out


# ---------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowns", default="register/knowns.csv")
    ap.add_argument("--census-script", default="census/coverage_census.py")
    ap.add_argument("--out", default="step6-results.json")
    ap.add_argument("--log", default="step6-log.md")
    args = ap.parse_args()

    census = run_census(Path(args.knowns), Path(args.census_script))
    basis = build_basis(census)
    bundle = composer.bundle()
    facts = stock_facts(bundle)
    global ND_KEYS, AOCI_KEYS, EMBEDDED_KEYS, COMPOUND_CELLS
    ND_KEYS = set(facts["not_designated_records"])
    AOCI_KEYS = set(facts["aoci_records"])
    EMBEDDED_KEYS = set(facts["embedded_records"])
    COMPOUND_CELLS = facts["compound_cells"]

    active = sweep_active(bundle)
    facts_sweep = sweep_facts(bundle)
    events = sweep_events(bundle)
    surfaces = sweep_surfaces(bundle)
    docsets = probe_docsets()
    gen = probe_gen(bundle)
    subjects = probe_subjects(bundle)
    panel = measure_recurrence()
    persona = sweep_persona(bundle)
    near, f10 = sweep_patterns(bundle)
    nonsense = analyze_nonsense(bundle)
    tail = tail_verdicts(bundle, persona, nonsense)
    V = verdicts(
        basis, bundle, active, facts_sweep, events, persona, near, f10,
        surfaces, docsets, gen, census,
    )

    cell_rows = []
    for cell in basis:
        v = V.get(
            (cell["family"], cell["class"], cell["era"], cell.get("sub")), {}
        )
        cell_rows.append({**cell, **v})
    fam_summary = {}
    for row in cell_rows:
        s = fam_summary.setdefault(
            row["family"], {"cells": 0, "realized": 0, "partial": 0}
        )
        s["cells"] += 1
        s["realized"] += int(bool(row.get("realized")))
        s["partial"] += int(bool(row.get("partial")))
    cls_summary = {}
    for row in cell_rows:
        s = cls_summary.setdefault(
            row["class"], {"cells": 0, "realized": 0, "partial": 0}
        )
        s["cells"] += 1
        s["realized"] += int(bool(row.get("realized")))
        s["partial"] += int(bool(row.get("partial")))
    total_cells = len(cell_rows)
    total_realized = sum(int(bool(r.get("realized"))) for r in cell_rows)

    results = {
        "seed_base": BASE_SEED,
        "register_rows_total": census["register_rows_total"],
        "register_current_keys": census["current_keys"],
        "basis_cells": total_cells,
        "realized_cells": total_realized,
        "realized_fraction": total_realized / total_cells if total_cells else None,
        "bar_fraction_standing": 346 / 394,
        "family_summary": fam_summary,
        "class_summary": cls_summary,
        "cells": cell_rows,
        "stock_facts": facts,
        "panel": panel,
        "nonsense": nonsense,
        "tail": tail,
        "subjects": subjects,
        "docsets": docsets,
        "gen": gen,
        "f9_widths": {
            f"{c}|{e}": o["widths"] for (c, e), o in near.items()
        },
        "f10": f10,
        "corpus_specimens": len(CORPUS),
    }
    Path(args.out).write_text(json.dumps(results, indent=1, default=str))

    lines = [
        "# Step-6 coverage measurement — run log",
        "",
        f"Basis (re-derived): {total_cells} cells; realized {total_realized} "
        f"({total_realized / total_cells:.3f}); standing bar 346/394 "
        f"({346 / 394:.3f}).",
        f"Register: {census['register_rows_total']} deposited rows, "
        f"{census['current_keys']} current keys.",
        f"Corpus: {len(CORPUS)} specimens.",
        "",
        "## Families",
        "",
    ]
    for fam in sorted(fam_summary):
        s = fam_summary[fam]
        lines.append(
            f"- {fam}: {s['realized']}/{s['cells']} realized, "
            f"{s['partial']} partial"
        )
    lines += ["", "## Classes", ""]
    for cls in sorted(cls_summary):
        s = cls_summary[cls]
        lines.append(f"- {cls}: {s['realized']}/{s['cells']} realized")
    lines += [
        "",
        "## Panel (recurrence)",
        "",
        f"- specimens {panel['panel_specimens']}; sentences "
        f"{panel['sentences_distinct']}/{panel['sentences_total']} distinct; "
        f"recurrence {panel['recurrence']}; max docs/sentence "
        f"{panel['max_documents_per_sentence']}; sentences in >2 docs "
        f"{panel['sentences_in_more_than_2_documents']}; masked recurrence "
        f"{panel['masked_recurrence']}",
        "",
        "## Nonsense hit counts",
        "",
    ]
    for k, v in sorted(nonsense["hit_counts"].items()):
        lines.append(f"- {k}: {v}")
    lines.append(
        f"- collapsed-form occurrences: {len(nonsense['collapsed_occurrences'])}"
        f" (strict {nonsense['collapsed_strict_count']}, hyphen-adjacent "
        f"{nonsense['collapsed_hyphen_adjacent_count']})"
    )
    lines.append(
        "- pre2001 designation-language occurrences: "
        f"{len(nonsense['pre2001_designation_occurrences'])}"
    )
    lines += ["", "## Tail forms not realizable", ""]
    for t in tail:
        if not t.get("realizable"):
            lines.append(f"- {t['form']} ({t.get('carrier')})")
    Path(args.log).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
