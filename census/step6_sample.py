"""Step 6 sample draw: the priced population under the owner's
sample ruling — a stratified draw of each shard's population,
not the corpus. Strata are (adjudicated state, era); allocation
is proportional with a per-stratum floor, under a named seed.
Outputs per shard: a sample manifest (seed, drawn ids, strata
counts, body shas) and the register subset for the drawn docs.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from derivative_user.engine.families.proof.proof import era_of  # noqa: E402
from derivative_user.foundation.atomic import write_text_atomic  # noqa: E402

ADJUDICATED = {"ACTIVE_YE", "EXITED_YE", "INACTIVE"}
BATCH_SIZE = 200
SHARD_N = 6
PER_SHARD = 150
STRATUM_FLOOR = 3
SEED = "20261209"


def universe(knowns: list[dict], want: dict) -> list[str]:
    docs = {
        f"{row['cik']}_{row['fiscal_year']}"
        for row in knowns
        if row["state"] in ADJUDICATED
    }
    return sorted(docs & set(want))


def doc_strata(knowns: list[dict]) -> dict[str, tuple[str, str]]:
    strata: dict[str, tuple[str, str]] = {}
    for row in knowns:
        doc = f"{row['cik']}_{row['fiscal_year']}"
        strata.setdefault(doc, (row["state"], era_of(int(row["fiscal_year"]))))
    return strata


def draw_shard(
    population: list[str], strata: dict[str, tuple[str, str]], seed: str, shard: int
) -> list[str]:
    by_stratum: dict[tuple[str, str], list[str]] = {}
    for doc in population:
        by_stratum.setdefault(strata[doc], []).append(doc)
    total = len(population)
    alloc: dict[tuple[str, str], int] = {}
    for key, members in by_stratum.items():
        share = round(PER_SHARD * len(members) / total)
        alloc[key] = min(len(members), max(STRATUM_FLOOR, share))
    while sum(alloc.values()) > PER_SHARD:
        key = max(alloc, key=lambda k: alloc[k] - STRATUM_FLOOR)
        if alloc[key] <= STRATUM_FLOOR:
            break
        alloc[key] -= 1
    drawn: list[str] = []
    rng = random.Random(f"step6-sample-{seed}-s{shard}")
    for key in sorted(by_stratum):
        members = sorted(by_stratum[key])
        rng.shuffle(members)
        drawn.extend(members[: alloc[key]])
    return sorted(drawn)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--knowns", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--seed", default=SEED)
    args = parser.parse_args()

    knowns = json.loads(Path(args.knowns).read_text())
    want = json.loads(Path(args.manifest).read_text())["docs"]
    docs = universe(knowns, want)
    strata = doc_strata(knowns)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    record: dict = {"seed": args.seed, "per_shard": {}, "basis": {}}
    for shard in range(SHARD_N):
        population = [
            doc
            for index, doc in enumerate(docs)
            if (index // BATCH_SIZE) % SHARD_N == shard
        ]
        drawn = draw_shard(population, strata, args.seed, shard)
        counts: dict[str, int] = {}
        for doc in drawn:
            key = "|".join(strata[doc])
            counts[key] = counts.get(key, 0) + 1
        sample_manifest = {
            "seed": args.seed,
            "shard": shard,
            "shard_population": len(population),
            "drawn": drawn,
            "strata_counts": counts,
            "docs": {doc: want[doc] for doc in drawn},
        }
        write_text_atomic(
            outdir / f"step6-sample-manifest-s{shard}.json",
            json.dumps(sample_manifest, indent=1),
        )
        drawn_set = set(drawn)
        rows = [
            row for row in knowns if f"{row['cik']}_{row['fiscal_year']}" in drawn_set
        ]
        write_text_atomic(
            outdir / f"knowns-step6-sample-s{shard}.json", json.dumps(rows)
        )
        record["per_shard"][str(shard)] = {
            "population": len(population),
            "drawn": len(drawn),
            "strata_counts": counts,
        }
    record["basis"] = {
        "population_docs": len(docs),
        "per_shard_target": PER_SHARD,
        "stratum_floor": STRATUM_FLOOR,
        "strata": "adjudicated state x era (proof.era_of bands)",
    }
    write_text_atomic(outdir / "step6-sample-record.json", json.dumps(record, indent=1))
    print(json.dumps({"docs": len(docs), "seed": args.seed}))


if __name__ == "__main__":
    main()
