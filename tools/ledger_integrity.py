#!/usr/bin/env python3
"""Ledger-integrity invariant (CHECKLIST 11.R9): schema,
id sequence, predecessor-copy, provenance, dedup,
continuity, and recomputed-parity checks over the ledger
surfaces a JSON config names. Exit 0 = clean; 1 = violations.
"""

import argparse
import glob as globmod
import hashlib
import json
import os
import sys
from pathlib import Path

MOVE_TYPES = ("EXPAND", "NARROW", "PRUNE")
VERDICTS = ("clean", "defect")
ORIGINATION_FIELDS = ("form", "anchor", "lifecycle", "class", "faces")


def load_jsonl(path, problems, name):
    rows, raw = [], []
    with open(path) as f:
        for i, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip():
                problems.append(f"{name}:{i} blank line")
                continue
            raw.append(line)
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                problems.append(f"{name}:{i} unparseable: {e}")
    for i in range(1, len(raw)):
        if raw[i] == raw[i - 1]:
            problems.append(
                f"{name}:{i + 1} row byte-identical to predecessor "
                f"(the copy-of-previous-row corruption form)"
            )
    return rows


def check_origination(rows, problems, stats):
    ids = [r.get("id") for r in rows]
    if len(ids) != len(set(ids)):
        problems.append("origination: duplicate ids present")
    expect = [f"o-{i:04d}" for i in range(1, len(ids) + 1)]
    if ids != expect:
        bad = [
            (i, a, b)
            for i, (a, b) in enumerate(zip(ids, expect, strict=True))
            if a != b
        ][:5]
        problems.append(f"origination: id sequence breaks: {bad}")
    for r in rows:
        for k in ORIGINATION_FIELDS:
            if k not in r:
                problems.append(f"origination {r.get('id')}: missing field {k}")
    stats["origination_rows"] = len(rows)


def check_moves(rows, problems, stats):
    bids = [r.get("batch_id") for r in rows]
    if len(bids) != len(set(bids)):
        problems.append("moves: duplicate batch_id present")
    for r in rows:
        if r.get("move_type") not in MOVE_TYPES:
            problems.append(
                f"moves {r.get('batch_id')}: move_type "
                f"{r.get('move_type')!r} outside vocabulary"
            )
        for k in ("tp_delta_ALL", "fp_delta_ALL", "trailing_narrow"):
            if not isinstance(r.get(k), (int, float)):
                problems.append(f"moves {r.get('batch_id')}: {k} not numeric")
    stats["moves_rows"] = len(rows)
    return bids


def check_audit(path, problems, stats):
    with open(path) as f:
        audit = json.load(f)
    if not isinstance(audit, list):
        problems.append("audit: top level is not a list")
        audit = []
    prev = None
    for i, e in enumerate(audit):
        for k in ("artifact", "checked_at", "verdict"):
            if k not in e:
                problems.append(f"audit[{i}]: missing field {k}")
        if e.get("verdict") not in VERDICTS:
            problems.append(
                f"audit[{i}]: verdict {e.get('verdict')!r} outside vocabulary"
            )
        if not str(e.get("detail") or "").strip():
            problems.append(f"audit[{i}]: empty detail (provenance log)")
        s = json.dumps(e, sort_keys=True)
        if prev is not None and s == prev:
            problems.append(
                f"audit[{i}]: entry identical to predecessor "
                f"(the copy-of-previous-row corruption form)"
            )
        prev = s
    stats["audit_entries"] = len(audit)
    return audit


def check_queue(rows, problems, stats):
    keys = [(r.get("cik"), r.get("era_leg")) for r in rows]
    if len(keys) != len(set(keys)):
        problems.append("queue: duplicate (cik, era_leg) pairs present")
    for r in rows:
        if r.get("status") != "pending":
            problems.append(
                f"queue cik {r.get('cik')}: status "
                f"{r.get('status')!r} outside vocabulary"
            )
        if not r.get("efts_evidence"):
            problems.append(f"queue cik {r.get('cik')}: missing efts_evidence")
    stats["queue_rows"] = len(rows)


def check_verdicts(cfg, problems, stats):
    """Provenance + SHA-256 dedup over the verdict files and
    the catalog they name."""
    cat_rec = {}
    catalog_path = cfg.get("catalog")
    if catalog_path:
        catalog = json.load(open(catalog_path))
        cat_hash = {}
        for cand in catalog["candidates"]:
            h = hashlib.sha256(json.dumps(cand, sort_keys=True).encode()).hexdigest()
            cid = cand.get("candidate_id") or cand.get("id")
            if cid in cat_hash and cat_hash[cid] != h:
                problems.append(
                    f"dedup: catalog id {cid} carries two different record hashes"
                )
            cat_hash[cid] = h
            cat_rec[cid] = cand
        stats["catalog_candidates"] = len(cat_hash)
    file_hashes = {}
    verdict_ids = set()
    n_verdict = 0
    for vf in sorted(globmod.glob(cfg["verdict_glob"])):
        raw = open(vf, "rb").read()
        try:
            v = json.loads(raw)
        except Exception as e:
            problems.append(f"verdict {os.path.basename(vf)}: unparseable: {e}")
            continue
        n_verdict += 1
        if not str(v.get("gate_basis") or "").strip():
            problems.append(
                f"verdict {os.path.basename(vf)}: empty gate_basis (provenance log)"
            )
        bid = v.get("batch_id")
        verdict_ids.add(bid)
        digest = hashlib.sha256(raw).hexdigest()
        if bid in file_hashes and file_hashes[bid] != digest:
            problems.append(
                f"dedup: batch {bid} has two verdict files with different bytes"
            )
        file_hashes[bid] = digest
        if not catalog_path:
            continue
        for entry in v.get("verdicts", []):
            cid = entry.get("candidate_id") or entry.get("id")
            if cid is None:
                continue
            if cid not in cat_rec:
                problems.append(
                    f"dedup: verdict {bid} names candidate {cid} absent from catalog"
                )
            else:
                for k in ("anchor", "risk_class"):
                    if k in entry and k in cat_rec[cid] and entry[k] != cat_rec[cid][k]:
                        problems.append(
                            f"dedup: candidate {cid} {k} differs "
                            f"between catalog and verdict {bid}"
                        )
    stats["verdict_files"] = n_verdict
    return verdict_ids


def check_continuity(verdict_ids, moves_ids, cfg, problems, stats):
    known_unfiled = set(cfg.get("known_unfiled") or [])
    for bid in verdict_ids:
        if moves_ids.count(bid) != 1:
            problems.append(
                f"continuity: verdict batch {bid} folded {moves_ids.count(bid)} times"
            )
    for bid in set(moves_ids) - verdict_ids - known_unfiled:
        problems.append(
            f"continuity: folded batch {bid} has no verdict "
            f"file (not a named exception)"
        )
    stats["continuity_known_unfiled"] = sorted(set(moves_ids) & known_unfiled)


def check_recon(cfg, problems, stats):
    recon_p = cfg.get("recon")
    if not recon_p:
        return
    if not os.path.exists(recon_p):
        problems.append(f"recon: {os.path.basename(recon_p)} absent")
        return
    rec = json.load(open(recon_p))
    exh = rec.get("exhaustion") or {}
    basis_txt = json.dumps(exh)
    if not exh or len(basis_txt) < 40:
        problems.append(
            "recon: exhaustion record missing or carries no basis (provenance log)"
        )
    stats["recon_exhaustion_present"] = bool(exh)


def _fold(rec):
    base = rec.rsplit("--", 1)[0] if "--" in rec else rec
    if "::" in base:
        h, vv = base.split("::", 1)
        return h + "::" + vv.replace("_", "-")
    return base


def check_parity(cfg, problems, stats):
    """Computed integrity: counts recompute from source,
    never from a record's own claims about itself."""
    parity = cfg.get("parity")
    if not parity:
        return
    fire = parity["fireable"]
    n_batt = 0
    for name, key in fire["layout"].items():
        d = json.load(open(Path(fire["dir"]) / f"{name}.json"))
        n_batt += len(d) if isinstance(d, list) else len(d[key])
    ff = json.load(open(parity["fn_features"]))
    comp = json.load(open(parity["composition"]))
    gated = set(comp["gated"])
    standing = {
        _fold(r)
        for doc, recs in ff["doc_records"].items()
        if doc in gated
        for r in recs
    }
    stats["battery_records"] = n_batt
    stats["standing_folded_records"] = len(standing)
    if n_batt != fire["battery_records"]:
        problems.append(
            f"parity: battery records recompute to {n_batt}, "
            f"claims use {fire['battery_records']}"
        )
    if len(standing) != parity["standing_folded"]:
        problems.append(
            f"parity: standing folded records recompute to "
            f"{len(standing)}, claims use {parity['standing_folded']}"
        )


def check_gen2(cfg, problems, stats):
    gen2 = cfg.get("gen2")
    if not gen2:
        return
    s5 = gen2["step_dir"]
    post = json.load(open(f"{s5}/post.json"))["probes"]
    vpost = json.load(open(f"{s5}/venue-post.json"))["probes"]
    if post != vpost:
        problems.append("gen2: venue-post probes differ from pre-check post probes")
    gen = [p for p in post if "states" in p]
    face = 0
    for c in ("ir", "fx", "cp", "cr", "eq"):
        for fam in ("POS", "DES", "ACT"):
            if any(p["fires"][c][fam] for p in gen if p["states"][c] == "ACTIVE_YE"):
                face += 1
    total = gen2.get("face_total", 15)
    stats["gen2_face_recomputed"] = f"{face}/{total}"
    if face != gen2["expected_face"]:
        problems.append(
            f"gen2: recomputed face {face}/{total}, record "
            f"claims {gen2['expected_face']}/{total}"
        )


def run_checks(cfg):
    problems = []
    stats = {}
    surfaces = cfg["surfaces"]
    orig = load_jsonl(surfaces["origination"], problems, "origination")
    check_origination(orig, problems, stats)
    moves = load_jsonl(surfaces["moves"], problems, "moves")
    moves_ids = check_moves(moves, problems, stats)
    check_audit(surfaces["audit"], problems, stats)
    queue = load_jsonl(surfaces["expansion_queue"], problems, "queue")
    check_queue(queue, problems, stats)
    verdict_ids = check_verdicts(cfg, problems, stats)
    check_continuity(verdict_ids, moves_ids, cfg, problems, stats)
    check_recon(cfg, problems, stats)
    check_parity(cfg, problems, stats)
    check_gen2(cfg, problems, stats)
    return stats, problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    cfg = json.load(open(args.config))
    stats, problems = run_checks(cfg)
    result = {
        "invariant": "ledger integrity: schema, id "
        "uniqueness/sequence, predecessor-copy, vocabulary, "
        "provenance, dedup, continuity, and recomputed-parity "
        "checks over the configured ledger surfaces",
        "surfaces": stats,
        "violations": problems,
        "verdict": "clean" if not problems else "defect",
    }
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(result, indent=1)
        try:
            from derivative_user.foundation.atomic import (
                write_text_atomic,
            )

            write_text_atomic(out, payload)
        except ImportError:
            staged = out.with_name(f".{out.name}.tmp-{os.getpid()}")
            staged.write_text(payload)
            os.replace(staged, out)
    print("surfaces:", stats)
    print("violations:", len(problems))
    for p in problems[:20]:
        print("  VIOLATION:", p)
    print("verdict:", result["verdict"])
    if args.out:
        print("saved", args.out)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
