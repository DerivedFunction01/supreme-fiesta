"""Step 5's campaign call site: the three oracle legs over the
stores of record. All inputs arrive as arguments (the call-site
configuration is untracked by design); all outputs land in the
work directory the caller names.

Modes:
  leg1-prep   write the harvest leaves file (plan legs + leaf
              queries) for the venue counts fire
  leg1        run the adapted plan over a fresh counts fire and
              compare leaf counts against the counts master
  leg2        the register-face campaign over held packet bodies
  leg2-report aggregate leg2's per-batch verdicts into cells
  leg3        the generator-face render collection + bridge
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from derivative_user.engine.families import proof, proofchains, proofplan  # noqa: E402
from derivative_user.engine.families.stageb import run_chain  # noqa: E402

BATCH_SIZE = 200

ADJUDICATED = {
    "ACTIVE_YE": "active_ye",
    "EXITED_YE": "exited_ye",
    "INACTIVE": "inactive",
}


# -- Leg 1 ------------------------------------------------------------


def leg1_prep(args: argparse.Namespace) -> dict:
    compiled = proofplan.load_compiled(args.compiled)
    master = json.loads(Path(args.master).read_text())["counts"]
    adapted = proofplan.adapt(
        compiled, master, snapshot_id=proof.SNAPSHOT_ID, allow_form_refusals=True
    )
    leaves = [
        {"id": step.leaf_id, "query": step.expression} for step in adapted.plan.steps
    ]
    kinds = {step.leaf_id: "leg" for step in adapted.plan.steps}
    for leaf in compiled["leaves"]:
        query = proof.leaf_query_text(leaf)
        if query is not None:
            leaves.append({"id": leaf["source"], "query": query})
            kinds[leaf["source"]] = "leaf"
    out = Path(args.workdir) / "leaves.json"
    out.write_text(json.dumps(leaves, indent=1))
    (Path(args.workdir) / "leg1-kinds.json").write_text(json.dumps(kinds, indent=1))
    return {
        "legs": len(adapted.plan.steps),
        "form_leg_refusals": list(adapted.form_leg_refusals),
        "leaves_file": str(out),
        "harvest_entries": len(leaves),
    }


def leg1_convert(args: argparse.Namespace) -> dict:
    """Split a harvest counts file into the fresh-counts form
    run_leg1 reads: legs and leaves separated by the prep kinds."""
    counts = json.loads(Path(args.fresh_counts).read_text())
    kinds = json.loads((Path(args.workdir) / "leg1-kinds.json").read_text())
    out = {"legs": {}, "leaves": {}}
    for leaf_id, row in counts.items():
        kind = kinds.get(leaf_id)
        if kind is not None:
            out[kind + "s"][leaf_id] = row
    (Path(args.workdir) / "fresh-counts.json").write_text(json.dumps(out, indent=1))
    return {"legs": len(out["legs"]), "leaves": len(out["leaves"])}


def leg1(args: argparse.Namespace) -> dict:
    compiled = proofplan.load_compiled(args.compiled)
    master = json.loads(Path(args.master).read_text())["counts"]
    fresh = json.loads(Path(args.fresh_counts).read_text())
    adapted = proofplan.adapt(
        compiled, master, snapshot_id=proof.SNAPSHOT_ID, allow_form_refusals=True
    )
    result = proof.run_leg1(
        adapted,
        compiled,
        fresh.get("legs", {}),
        fresh.get("leaves", {}),
        master,
    )
    out = {
        "executed_steps": result.executed_steps,
        "plan_steps": len(adapted.plan.steps),
        "refusal": result.refusal,
        "not_run": list(result.not_run),
        "split_fires": list(result.split_fires),
        "form_leg_refusals": list(adapted.form_leg_refusals),
        "inversion": {
            "consumers": adapted.inversion.consumers,
            "legs": adapted.inversion.legs,
            "dependents_resolved": adapted.inversion.dependents_resolved,
            "mismatches": list(adapted.inversion.mismatches),
        },
        "leaf_comparison": list(result.leaf_comparison),
        "zero_disagreements": list(result.zero_families),
    }
    (Path(args.workdir) / "leg1.json").write_text(json.dumps(out, indent=1))
    return out


# -- Leg 2 ------------------------------------------------------------


def load_register(args: argparse.Namespace):
    # The register input arrives as JSON rows (the call site's
    # staging converts its CSV interchange export; tracked code
    # holds no CSV loader — tables of record are Parquet and the
    # sanctioned CSV surfaces are named in the scanner's home).
    rows = json.loads(Path(args.knowns).read_text())
    packets = Path(args.packets)
    truth: dict[str, dict[str, str]] = {}
    eras: dict[str, str] = {}
    for row in rows:
        state = ADJUDICATED.get(row["state"])
        if state is None:
            continue
        doc = f"{row['cik']}_{row['fiscal_year']}"
        if not (packets / doc).is_dir():
            continue
        truth.setdefault(doc, {})[row["risk_class"]] = state
        eras[doc] = proof.era_of(int(row["fiscal_year"]))
    return truth, eras


def document_detectors(compiled: dict) -> list[dict]:
    """The document-tier detectors: compositions and class leaf
    unions, each with its target state and classes."""
    detectors = [
        {
            "name": "ir_anchor_ge2",
            "target": "active_ye",
            "classes": ["ir"],
            "compositions": ["ir.anchor.ge2@20", "ir.anchor.ge2@35"],
        },
        {
            "name": "tree_mc1_ir",
            "target": "active_ye",
            "classes": ["ir"],
            "compositions": ["tree.mc1-ir"],
        },
        {
            "name": "fx_gate_ge2",
            "target": "active_ye",
            "classes": ["fx"],
            "compositions": ["fx.gate.ge2@20", "fx.gate.ge2@35"],
        },
        {
            "name": "fx_gate_any",
            "target": "active_ye",
            "classes": ["fx"],
            "compositions": ["fx.gate.any@20"],
        },
        {
            "name": "cp_prefix_family",
            "target": "active_ye",
            "classes": ["cp"],
            "compositions": ["cp.prefix-family"],
        },
        {
            "name": "eq_pairs",
            "target": "active_ye",
            "classes": ["eq"],
            "compositions": [
                c["name"]
                for c in compiled["compositions"]
                if c["name"].startswith("eq.pair.")
            ],
        },
    ]
    excluded = (".nu_", ".nd_", ".anchor.", ".gate.", ".specimen.", ".pair.")
    member_keys = {
        member for comp in compiled["compositions"] for member in comp["members"]
    }
    for cls in ("ir", "fx", "cp", "cr", "eq", "gen"):
        keys = [
            leaf["key"]
            for leaf in compiled["leaves"]
            if leaf["class"] == cls
            and not any(part in leaf["source"] for part in excluded)
            and leaf["key"] not in member_keys
        ]
        detectors.append(
            {
                "name": f"{cls}_active_leaves",
                "target": "active_ye",
                "classes": [cls],
                "leaf_keys": keys,
            }
        )
    detectors.append(
        {
            "name": "dedesig_language",
            "target": "dedesignated",
            "classes": list(proofchains.ALL_CLASSES),
            "leaf_keys": [
                leaf["key"]
                for leaf in compiled["leaves"]
                if leaf["source"] == "gen.near_dedesig_hedge"
            ],
        }
    )
    return detectors


def resolve_document_detectors(store, compiled, detectors, eras):
    """Fired doc sets per document detector over one batch."""
    leg_docs = proof.leg_doc_sets(store, compiled)
    universe = frozenset(store.doc_ids)
    leaf_docs = proof.leaf_doc_sets(compiled, leg_docs, universe)
    set_docs = proof.set_doc_sets(compiled, leg_docs, universe)
    evaluator = proof.CompositionEvaluator(compiled, leaf_docs, set_docs, leg_docs)
    leaves_by_key = {leaf["key"]: leaf for leaf in compiled["leaves"]}
    comps_by_name = {c["name"]: c for c in compiled["compositions"]}
    era_docs: dict[str, set[str]] = {}
    for doc in store.doc_ids:
        era_docs.setdefault(eras[doc], set()).add(doc)
    era_docs = {era: frozenset(docs) for era, docs in era_docs.items()}

    def era_filter(docs, eras_of):
        if docs is None:
            return None
        allowed: frozenset[str] = frozenset()
        for era in eras_of:
            allowed = allowed | era_docs.get(era, frozenset())
        return docs & allowed

    fires: dict[str, frozenset[str] | None] = {}
    for detector in detectors:
        docs: frozenset[str] | None = frozenset()
        for name in detector.get("compositions", []):
            comp_docs = era_filter(
                evaluator.evaluate(name), comps_by_name[name]["eras"]
            )
            if comp_docs is None:
                docs = None
                break
            docs = docs | comp_docs
        if docs is not None:
            for key in detector.get("leaf_keys", []):
                leaf_set = era_filter(leaf_docs.get(key), leaves_by_key[key]["eras"])
                if leaf_set is None:
                    docs = None
                    break
                docs = docs | leaf_set
        fires[detector["name"]] = docs
    return fires


def load_specimens(args: argparse.Namespace) -> dict:
    """The named failure specimens whose evidence spans leg 2
    records: a call-site input (label -> register doc id) supplied
    untracked, per this file's standing form — the doc ids are
    live specifics and stand in no tracked file. Absent the
    input, no specimen evidence is recorded."""
    if not args.specimens:
        return {}
    return json.loads(Path(args.specimens).read_text())


def leg2(args: argparse.Namespace) -> dict:
    compiled = proofplan.load_compiled(args.compiled)
    specimen_docs = load_specimens(args)
    truth, eras = load_register(args)
    patterns = proof.all_slot_patterns(compiled)
    span_detectors = proofchains.span_detectors(compiled)
    doc_detectors = document_detectors(compiled)
    packets = Path(args.packets)
    shard_k, shard_n = 0, 1
    if args.shard:
        shard_k, shard_n = (int(part) for part in args.shard.split("/"))
    suffix = f"-s{shard_k}" if args.shard else ""
    verdicts_path = Path(args.workdir) / f"leg2-verdicts{suffix}.jsonl"
    done: set[int] = set()
    if verdicts_path.exists():
        for line in verdicts_path.read_text().splitlines():
            if line.strip():
                done.add(json.loads(line)["batch"])
    docs = sorted(truth)
    batches = [docs[i : i + BATCH_SIZE] for i in range(0, len(docs), BATCH_SIZE)]
    with open(verdicts_path, "a") as sink:
        for index, batch_docs in enumerate(batches):
            if index % shard_n != shard_k:
                continue
            if index in done:
                continue
            bodies = []
            for doc in batch_docs:
                raw = (packets / doc / "primary.bin").read_bytes()
                bodies.append((doc, raw.decode("utf-8", errors="replace")))
            store = proof.build_batch(bodies, patterns)
            record: dict = {
                "batch": index,
                "docs": batch_docs,
                "refused_bodies": list(store.refused_bodies),
                "fires": {},
                "evidence": {},
            }
            provider = store.provider()
            for detector in span_detectors:
                result = run_chain(detector.chain, provider)
                record["fires"][detector.name] = sorted(result.documents)
                for doc, spans in result.evidence:
                    if doc in specimen_docs.values():
                        record["evidence"].setdefault(doc, {})[detector.name] = [
                            list(span) for span in spans
                        ]
            doc_fires = resolve_document_detectors(store, compiled, doc_detectors, eras)
            for name, fired in doc_fires.items():
                record["fires"][name] = None if fired is None else sorted(fired)
            sink.write(json.dumps(record) + "\n")
            sink.flush()
            store.close()
    return {"batches": len(batches), "docs": len(docs)}


def leg2_report(args: argparse.Namespace) -> dict:
    compiled = proofplan.load_compiled(args.compiled)
    truth, eras = load_register(args)
    span_detectors = {d.name: d for d in proofchains.span_detectors(compiled)}
    doc_detectors = {d["name"]: d for d in document_detectors(compiled)}
    fires: dict[str, set[str]] = {}
    refused: list = []
    lines: list[str] = []
    for path in sorted(Path(args.workdir).glob("leg2-verdicts*.jsonl")):
        lines.extend(path.read_text().splitlines())
    for line in lines:
        if not line.strip():
            continue
        record = json.loads(line)
        refused.extend(record["refused_bodies"])
        for name, docs in record["fires"].items():
            if docs is not None:
                fires.setdefault(name, set()).update(docs)
    cells: dict = {}
    for name, fired in fires.items():
        detector = span_detectors.get(name) or doc_detectors.get(name)
        if hasattr(detector, "target_state"):
            target = detector.target_state
            classes = detector.classes
        else:
            target = detector["target"]
            classes = detector["classes"]
        for cls in classes:
            for era in ("pre2001", "fas133", "fas161", "offsetting_asu", "all"):
                cell_truth = {
                    doc: states[cls]
                    for doc, states in truth.items()
                    if cls in states and (era == "all" or eras[doc] == era)
                }
                scored = proof.precision_recall({name: fired}, cell_truth, target)
                cells[f"{name}|{cls}|{era}"] = scored[name]
    out: dict = {
        "population": {"docs": len(truth), "by_state_class": {}},
        "refused_bodies": refused,
        "cells": cells,
        "fires_total": {name: len(docs) for name, docs in fires.items()},
    }
    for _doc, states in truth.items():
        for cls, state in states.items():
            key = f"{cls}|{state}"
            out["population"]["by_state_class"][key] = (
                out["population"]["by_state_class"].get(key, 0) + 1
            )
    (Path(args.workdir) / "leg2.json").write_text(json.dumps(out, indent=1))
    return out


# -- Leg 3 ------------------------------------------------------------


def _norm(text: str) -> str:
    return " ".join(str(text).lower().split())


def bridge(compiled: dict, renders: list[dict]) -> dict:
    """The leaf-shape bridge: every distinct proposed shape read
    against the compiled set. Correspondence classes: exact (the
    shape stands as a compiled leg), phrase-chain / composition /
    leaf-carried (the shape's pair or tokens stand together in
    one compiled leaf or composition), head-token (a TERM whose
    head token stands as a token leg), divergent (nothing in the
    compiled set carries it)."""
    token_legs: set[str] = set()
    phrase_legs: set[str] = set()
    near_pairs: set[tuple[str, str]] = set()
    leaf_tokens: list[set[str]] = []
    for leaf in compiled["leaves"]:
        tokens: set[str] = set()
        for leg in leaf["legs"]:
            if leg.startswith("token("):
                token_legs.add(leg[len("token(") : -1])
                tokens.add(leg[len("token(") : -1])
            elif leg.startswith("phrase("):
                phrase_legs.add(leg[len("phrase(") : -1])
                tokens.update(leg[len("phrase(") : -1].split())
            elif leg.startswith("near("):
                left, right, _w = leg[len("near(") : -1].rsplit(",", 2)
                near_pairs.add(tuple(sorted((left, right))))
                tokens.update((left, right))
        leaf_tokens.append(tokens)
    comp_tokens: list[set[str]] = []
    leaves_by_key = {leaf["key"]: leaf for leaf in compiled["leaves"]}
    for comp in compiled["compositions"]:
        tokens = set()
        for member in comp["members"]:
            leaf = leaves_by_key.get(member)
            if leaf is not None:
                for leg in leaf["legs"]:
                    tokens.update(
                        _norm(leg).replace("(", " ").replace(")", " ").split()
                    )
        comp_tokens.append(tokens)

    def correspond(shape: dict) -> str:
        kind = str(shape["kind"]).upper()
        if kind == "TERM":
            text = _norm(shape["text"])
            if text in token_legs or text in phrase_legs:
                return "exact"
            head = text.split()[-1] if text.split() else ""
            if head in token_legs:
                return "head-token"
            return "divergent"
        if kind == "PHRASE":
            text = _norm(shape["text"])
            if text in phrase_legs:
                return "exact"
            words = set(text.split())
            if any(words <= tokens for tokens in leaf_tokens):
                return "leaf-carried"
            return "divergent"
        if kind == "NEAR":
            a, b = _norm(shape["a"]), _norm(shape["b"])
            if tuple(sorted((a, b))) in near_pairs:
                return "exact"
            if any(a in text and b in text for text in phrase_legs):
                return "phrase-chain"
            if any({a, b} <= tokens for tokens in leaf_tokens):
                return "leaf-carried"
            if any({a, b} <= tokens for tokens in comp_tokens):
                return "composition"
            return "divergent"
        return "divergent"

    distinct: dict[tuple, dict] = {}
    for render in renders:
        family = render["record_key"].split(":")[0]
        for shape in render["leaf_shapes"]:
            key = (
                str(shape["kind"]),
                _norm(shape["text"]),
                _norm(shape["a"]),
                _norm(shape["b"]),
                shape["width"],
                shape["record"],
            )
            if key not in distinct:
                distinct[key] = {
                    "kind": str(shape["kind"]),
                    "text": shape["text"],
                    "a": shape["a"],
                    "b": shape["b"],
                    "width": shape["width"],
                    "record": shape["record"],
                    "family": family,
                    "correspondence": correspond(shape),
                }
    by_family: dict[str, dict] = {}
    divergent: list[dict] = []
    for shape in distinct.values():
        fam = by_family.setdefault(shape["family"], {})
        fam[shape["correspondence"]] = fam.get(shape["correspondence"], 0) + 1
        if shape["correspondence"] == "divergent":
            divergent.append(shape)
    return {
        "distinct_shapes": len(distinct),
        "by_family": by_family,
        "divergent": divergent,
    }


def leg3(args: argparse.Namespace) -> dict:
    sys.path.insert(0, args.greenfield)
    compiled = proofplan.load_compiled(args.compiled)
    from generator2 import contexts, falsepos, standards  # noqa: E402
    from generator2 import templates as gen_templates  # noqa: E402
    from generator2.contracts import EraId  # noqa: E402
    from generator2.generate import generate_panel  # noqa: E402

    records = gen_templates.load_templates()
    renders: list[dict] = []

    def add_render(render, truth, era):
        record = records.get(render.record_key)
        renders.append(
            {
                "doc": f"gen-{len(renders) + 1}",
                "text": render.text,
                "record_key": render.record_key,
                "classes": [str(c) for c in record.classes] if record else [],
                "grounds": record.grounds if record else "",
                "truth": truth,
                "era": era,
                "leaf_shapes": [
                    {
                        "kind": str(shape.kind),
                        "text": shape.text,
                        "a": shape.a,
                        "b": shape.b,
                        "width": shape.width,
                        "record": shape.record,
                    }
                    for shape in render.leaf_shapes
                ],
            }
        )

    def state_value(value) -> str:
        return str(getattr(value, "value", value)).lower()

    for panel_id in ("proof-panel", "recurrence-panel"):
        for seed in range(5):
            for specimen in generate_panel(panel_id, seed, 6):
                truth = {
                    "positions": [
                        {
                            "class": state_value(p.risk_class),
                            "state": state_value(p.state),
                            "terminated": p.terminated,
                            "dedesignated": p.dedesignated,
                        }
                        for p in specimen.state.positions
                    ],
                    "nonuse": {
                        state_value(k): state_value(v)
                        for k, v in specimen.state.nonuse.items()
                    },
                    "mention_classes": [
                        state_value(c) for c in specimen.state.mention_classes
                    ],
                }
                for render in specimen.renders:
                    add_render(render, truth, state_value(specimen.state.era))
    for era in EraId:
        for seed in range(3):
            for surface, maker in (
                ("falsepos", falsepos.render_specimen),
                ("contexts", contexts.render_specimen),
                ("standards", standards.render_specimen),
            ):
                try:
                    specimen = maker(seed, era)
                except Exception:
                    continue
                truth = {
                    "positions": [],
                    "nonuse": {},
                    "mention_classes": [],
                    "surface": surface,
                }
                for render in specimen.renders:
                    add_render(render, truth, state_value(era))

    patterns = proof.all_slot_patterns(compiled)
    span_detectors = proofchains.span_detectors(compiled)
    doc_detectors = document_detectors(compiled)
    eras = {render["doc"]: render["era"] for render in renders}
    fires: dict[str, set[str]] = {}
    for start in range(0, len(renders), BATCH_SIZE):
        batch = renders[start : start + BATCH_SIZE]
        store = proof.build_batch(
            [(render["doc"], render["text"]) for render in batch], patterns
        )
        provider = store.provider()
        for detector in span_detectors:
            result = run_chain(detector.chain, provider)
            fires.setdefault(detector.name, set()).update(result.documents)
        doc_fires = resolve_document_detectors(store, compiled, doc_detectors, eras)
        for name, fired in doc_fires.items():
            if fired is not None:
                fires.setdefault(name, set()).update(fired)
        store.close()

    fp_fires: dict[str, list[str]] = {}
    for render in renders:
        if render["grounds"] == "fp-only":
            fired_by = [name for name, docs in fires.items() if render["doc"] in docs]
            if fired_by:
                fp_fires[render["doc"]] = fired_by
    out = {
        "renders": len(renders),
        "fires_total": {name: len(docs) for name, docs in fires.items()},
        "fp_fires": fp_fires,
        "bridge": bridge(compiled, renders),
        "render_records": [
            {
                "doc": render["doc"],
                "record_key": render["record_key"],
                "grounds": render["grounds"],
                "classes": render["classes"],
                "era": render["era"],
                "truth": render["truth"],
                "fired_by": sorted(
                    name for name, docs in fires.items() if render["doc"] in docs
                ),
            }
            for render in renders
        ],
    }
    (Path(args.workdir) / "leg3.json").write_text(json.dumps(out, indent=1))
    return {"renders": len(renders), "fp_fires": len(fp_fires)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode",
        choices=(
            "leg1-prep",
            "leg1-convert",
            "leg1",
            "leg2",
            "leg2-report",
            "leg3",
        ),
    )
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--compiled", default="census/stage-a-compiled.json")
    parser.add_argument("--master")
    parser.add_argument("--fresh-counts")
    parser.add_argument("--knowns")
    parser.add_argument("--specimens")
    parser.add_argument("--packets")
    parser.add_argument("--greenfield")
    parser.add_argument("--shard")
    args = parser.parse_args()
    Path(args.workdir).mkdir(parents=True, exist_ok=True)
    result = {
        "leg1-prep": leg1_prep,
        "leg1-convert": leg1_convert,
        "leg1": leg1,
        "leg2": leg2,
        "leg2-report": leg2_report,
        "leg3": leg3,
    }[args.mode](args)
    print(json.dumps(result, indent=1)[:2000])


if __name__ == "__main__":
    main()
