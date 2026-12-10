"""Step 6 pricing: every compiled candidate fired over the gold
register's held bodies, per batch, resumable. The population is
the step-3 compiled artifact entire (leaves, sets, compositions,
span detectors under three span caps); aggregation is the
portfolio module's work over the register truth."""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from derivative_user.engine.families.chainspec import (  # noqa: E402
    ChainSpec,
    NearJoin,
    OrderedJoin,
)
from derivative_user.engine.families.proof import (  # noqa: E402
    proof,
    proofchains,
    proofplan,
)
from derivative_user.engine.families.stageb import run_chain  # noqa: E402
from derivative_user.foundation.atomic import write_text_atomic  # noqa: E402

BATCH_SIZE = 200
ADJUDICATED = {
    "ACTIVE_YE": "active_ye",
    "EXITED_YE": "exited_ye",
    "INACTIVE": "inactive",
}
SPAN_CAPS = (None, 20, 15)


def cap_expr(expr, cap: int):
    """The expression with every positional width capped: the
    global span cap applied as a candidate variable."""
    if isinstance(expr, NearJoin):
        return dataclasses.replace(expr, width=min(expr.width, cap))
    if isinstance(expr, OrderedJoin):
        return dataclasses.replace(expr, widths=tuple(min(w, cap) for w in expr.widths))
    fields = {}
    for field in dataclasses.fields(expr):
        value = getattr(expr, field.name)
        if dataclasses.is_dataclass(value):
            fields[field.name] = cap_expr(value, cap)
        elif isinstance(value, tuple):
            fields[field.name] = tuple(
                cap_expr(item, cap) if dataclasses.is_dataclass(item) else item
                for item in value
            )
        else:
            fields[field.name] = value
    return dataclasses.replace(expr, **fields)


def capped_chain(spec: ChainSpec, cap: int | None) -> ChainSpec:
    if cap is None:
        return spec
    return ChainSpec(
        target_state=spec.target_state,
        root=cap_expr(spec.root, cap),
        slot_sets=spec.slot_sets,
    )


def load_universe(args: argparse.Namespace) -> list[str]:
    rows = json.loads(Path(args.knowns).read_text())
    packets = Path(args.packets)
    docs: set[str] = set()
    for row in rows:
        if row["state"] not in ADJUDICATED:
            continue
        doc = f"{row['cik']}_{row['fiscal_year']}"
        if (packets / doc).is_dir():
            docs.add(doc)
    return sorted(docs)


def batch_fires(store, compiled, span_variants) -> dict:
    """Every candidate's fired doc set over one batch."""
    leg_docs = proof.leg_doc_sets(store, compiled)
    universe = frozenset(store.doc_ids)
    leaf_docs = proof.leaf_doc_sets(compiled, leg_docs, universe)
    set_docs = proof.set_doc_sets(compiled, leg_docs, universe)
    evaluator = proof.CompositionEvaluator(compiled, leaf_docs, set_docs, leg_docs)
    doc_fires: dict[str, list[str] | None] = {}
    for key, docs in leaf_docs.items():
        doc_fires[f"leaf:{key}"] = None if docs is None else sorted(docs)
    for name, docs in set_docs.items():
        doc_fires[f"set:{name}"] = None if docs is None else sorted(docs)
    for comp in compiled["compositions"]:
        docs = evaluator.evaluate(comp["name"])
        doc_fires[f"comp:{comp['name']}"] = None if docs is None else sorted(docs)
    span_fires: dict[str, list[str]] = {}
    provider = store.provider()
    for det_name, _cap, spec in span_variants:
        result = run_chain(spec, provider)
        span_fires[det_name] = sorted(result.documents)
    return {"doc_fires": doc_fires, "span_fires": span_fires}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiled", required=True)
    parser.add_argument("--knowns", required=True)
    parser.add_argument("--packets", required=True)
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--shard-k", type=int, default=0)
    parser.add_argument("--shard-n", type=int, default=1)
    parser.add_argument("--progress", default="")
    args = parser.parse_args()

    compiled = proofplan.load_compiled(args.compiled)
    patterns = proof.all_slot_patterns(compiled)
    span_variants = []
    for detector in proofchains.span_detectors(compiled):
        for cap in SPAN_CAPS:
            name = detector.name if cap is None else f"{detector.name}@cap{cap}"
            span_variants.append((name, cap, capped_chain(detector.chain, cap)))
    docs = load_universe(args)
    batches = [docs[i : i + BATCH_SIZE] for i in range(0, len(docs), BATCH_SIZE)]
    shard_k, shard_n = args.shard_k, args.shard_n
    suffix = f"-s{shard_k}" if shard_n != 1 else ""
    verdicts_path = Path(args.workdir) / f"step6-verdicts{suffix}.jsonl"
    Path(args.workdir).mkdir(parents=True, exist_ok=True)
    done: set[int] = set()
    if verdicts_path.exists():
        for line in verdicts_path.read_text().splitlines():
            if line.strip():
                done.add(json.loads(line)["batch"])
    packets = Path(args.packets)
    shard_batches = [i for i in range(len(batches)) if i % shard_n == shard_k]
    progress_path = Path(args.progress) if args.progress else None

    def emit_progress() -> None:
        if progress_path is None:
            return
        priced = sum(len(batches[i]) for i in done if i in shard_batches)
        payload = {
            "shard": [shard_k, shard_n],
            "batches_done": len(done),
            "batches_total": len(shard_batches),
            "docs_priced": priced,
            "docs_total": sum(len(batches[i]) for i in shard_batches),
        }
        write_text_atomic(progress_path, json.dumps(payload))
        print("PRICING_PROGRESS " + json.dumps(payload), flush=True)

    emit_progress()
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
            fires = batch_fires(store, compiled, span_variants)
            record = {
                "batch": index,
                "docs": batch_docs,
                "refused_bodies": list(store.refused_bodies),
                **fires,
            }
            sink.write(json.dumps(record) + "\n")
            sink.flush()
            store.close()
            done.add(index)
            emit_progress()
    print(
        json.dumps(
            {"batches": len(batches), "docs": len(docs), "shard": [shard_k, shard_n]}
        )
    )


if __name__ == "__main__":
    main()
