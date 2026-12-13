"""Build the JOINT step6 pricing inputs from the venue-built joint
packet manifest: sub-shard sample manifests + knowns files, in the
standing step6_sample output form (mirrors build_fx_inputs.py),
plus per-front coverage and a build record with every sha.

Sub-shards: the found docs of the union face (sorted), cut into
consecutive 200-doc sub-shards. Each sub-shard's sample manifest
carries its docs' body shas exactly as the venue manifest build
computed them (step6_run's derive re-verifies each one); its
knowns file carries every merged register row (all five classes)
for the sub-shard's docs. Every found sha is cross-verified here
against the FX + CR seed packet manifests: a disagreement stops
the build, never resolves silently.
"""
import hashlib
import json
from pathlib import Path

JOINT = Path("/home/hatch/workspace/fx-front-scratch/joint")
FORMATION = Path("/home/hatch/workspace/fx-front-scratch/formation")
CR_PACKET = Path("/home/hatch/workspace/cr-front-scratch/packet/"
                 "packet-manifest-cr.json")
SUB = 200
# Fire grouping: SUB stays the checkpoint unit (one sub-shard =
# one promoted verdict file); a fire prices RANGE_SIZE consecutive
# sub-shards. The record's "ranges" section is the builders' basis.
RANGE_SIZE = 9
SEED = "20261212-joint"
FRONTS = ["fx_remaining", "cr_remaining", "cp_drawn", "eq_drawn"]
FRONT_CLASS = {"fx_remaining": "fx", "cr_remaining": "cr",
               "cp_drawn": "cp", "eq_drawn": "eq"}


def era(y: int) -> str:
    return ("pre133" if y <= 2000 else "fas133" if y <= 2008
            else "fas161" if y <= 2012 else "offsetting" if y <= 2018
            else "asu2017")


def sha_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    packet = json.loads((JOINT / "joint-packet-manifest.json").read_text())
    shas: dict[str, str] = packet["docs"]
    summary = json.loads((JOINT / "joint-manifest-build.json").read_text())
    union_doc = json.loads((JOINT / "union-docs.json").read_text())
    merged = json.loads((JOINT / "knowns-joint-merged.json").read_text())

    # Cross-verify against the seed packet manifests (FX + CR).
    seed: dict[str, str] = {}
    for path in (FORMATION / "fx-packet-manifest.json", CR_PACKET):
        for doc, sha in json.loads(path.read_text())["docs"].items():
            if doc in seed and seed[doc] != sha:
                raise SystemExit(f"SEED SELF-DISAGREE on {doc}")
            seed[doc] = sha
    overlap = [d for d in shas if d in seed]
    disagree = [d for d in overlap if shas[d] != seed[d]]
    print(f"seed overlap: {len(overlap)} docs, disagreements: {len(disagree)}")
    if disagree:
        raise SystemExit(f"SHA DISAGREE on {disagree[:5]}")

    # Per-front coverage over the union face.
    found = set(shas)
    coverage = {}
    for front in FRONTS:
        docs = union_doc[front]
        held = [d for d in docs if d in found]
        coverage[front] = {"docs": len(docs), "held": len(held),
                           "absent": len(docs) - len(held),
                           "absent_docs": sorted(set(docs) - found)}
        print(f"{front}: {len(docs)} docs, held {len(held)}, "
              f"absent {len(docs) - len(held)}")

    rows_by_doc: dict[str, list] = {}
    state_by_doc_class: dict[str, dict[str, str]] = {}
    for row in merged:
        doc = f"{row['cik']}_{row['fiscal_year']}"
        rows_by_doc.setdefault(doc, []).append(row)
        state_by_doc_class.setdefault(doc, {})[row["class"]] = row["state"]
    # Drawn-class state per doc: first front (in FRONTS order) whose
    # drawn set contains the doc names its strata state.
    drawn_state: dict[str, str] = {}
    for front in FRONTS:
        cls = FRONT_CLASS[front]
        for doc in union_doc[front]:
            if doc not in drawn_state:
                drawn_state[doc] = state_by_doc_class[doc][cls]

    docs = sorted(shas)
    outdir = JOINT / "inputs"
    outdir.mkdir(exist_ok=True)
    record = {"seed": SEED, "sub_shard_size": SUB,
              "union_docs": len(union_doc["union"]),
              "found_docs": len(docs),
              "missing_docs": summary["missing"],
              "seed_verified": summary.get("seed_verified"),
              "coverage": {f: {k: v for k, v in c.items()
                               if k != "absent_docs"}
                           for f, c in coverage.items()},
              "absent_by_front": {f: c["absent_docs"]
                                  for f, c in coverage.items()},
              "sub_shards": {}}
    for k, start in enumerate(range(0, len(docs), SUB)):
        part = docs[start:start + SUB]
        counts: dict[str, int] = {}
        for doc in part:
            fy = int(doc.rsplit("_", 1)[1])
            key = f"{drawn_state[doc]}|{era(fy)}"
            counts[key] = counts.get(key, 0) + 1
        manifest = {
            "seed": SEED,
            "shard": k,
            "shard_population": len(docs),
            "drawn": part,
            "strata_counts": counts,
            "docs": {doc: shas[doc] for doc in part},
        }
        mname = f"step6-joint-sample-manifest-s{k}.json"
        (outdir / mname).write_text(json.dumps(manifest, indent=1))
        rows = [row for doc in part for row in rows_by_doc[doc]]
        kname = f"knowns-step6-joint-sample-s{k}.json"
        (outdir / kname).write_text(json.dumps(rows))
        record["sub_shards"][str(k)] = {
            "docs": len(part),
            "knowns_rows": len(rows),
            "manifest_file": mname,
            "manifest_sha256": sha_of(outdir / mname),
            "knowns_file": kname,
            "knowns_sha256": sha_of(outdir / kname),
            "strata_counts": counts,
        }
        print(f"s{k}: {len(part)} docs, {len(rows)} knowns rows")
    # Range grouping for the job builders: consecutive sub-shards
    # per fire, with the per-sub-shard sha pairs in list order (the
    # job script's SHARD_SUMS arg) and the range's total doc count
    # (the fire's units). Sub-shard files and shas are unchanged.
    ranges = []
    keys = sorted(record["sub_shards"], key=int)
    for start in range(0, len(keys), RANGE_SIZE):
        group = keys[start:start + RANGE_SIZE]
        ranges.append({
            "range_index": len(ranges),
            "first": int(group[0]),
            "last": int(group[-1]),
            "shards": [int(g) for g in group],
            "docs": sum(record["sub_shards"][g]["docs"] for g in group),
            "shard_sums": ",".join(
                f"{record['sub_shards'][g]['manifest_sha256']}"
                f":{record['sub_shards'][g]['knowns_sha256']}"
                for g in group),
        })
    record["range_size"] = RANGE_SIZE
    record["ranges"] = ranges
    for r in ranges:
        print(f"range r{r['first']}-{r['last']}: {r['docs']} docs, "
              f"{len(r['shards'])} sub-shards")
    (JOINT / "joint-inputs-record.json").write_text(
        json.dumps(record, indent=1))
    print("record: joint-inputs-record.json")


if __name__ == "__main__":
    main()
