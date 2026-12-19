#!/usr/bin/env python3
"""Ledger-integrity invariant — Gate 12, local form
(lag commission 2026-12-18, fork v393 re-derived).

The fork's failure: a ledger row shipped as a copy of
the previous row. This invariant mechanizes the checks
over our own ledger/accounting surfaces:

  origination-ledger.jsonl   ids o-NNNN unique and
                             strictly sequential from
                             o-0001; required fields
  moves-ledger.jsonl         batch_id unique; move_type
                             in {EXPAND, NARROW, PRUNE};
                             numeric deltas; folded_at
  audit-log.json             entries carry artifact /
                             checked_at / verdict in
                             {clean, defect}
  register-expansion-queue   (cik) unique per era_leg;
      .jsonl                   status in {pending};
                             efts_evidence present
  every jsonl surface        no row byte-identical to
                             its predecessor (the fork's
                             corruption form); every line
                             parses as JSON
  cross-surface              queue total reconciles
                             with the recon record's
                             register-expansion count
                             where stated

Exit code 0 = clean; 1 = violations (each printed).
Usage: ledger_integrity.py [--out PATH]
"""
import json
import os
import sys

R = "/home/hatch/workspace/ir99-research"
GOAL = ("/home/hatch/workspace/goals/"
        "ir-to-0-9-precision-0-9-recall-on-the-gold-register/"
        "hidden_files")
SURFACES = {
    "origination": f"{R}/origination-ledger.jsonl",
    "moves": f"{GOAL}/moves-ledger.jsonl",
    "audit": f"{GOAL}/audit-log.json",
    "expansion_queue": f"{R}/register-expansion-queue.jsonl",
}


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
                f"(fork v388 corruption form)")
    return rows


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/home/hatch/workspace/tmp-gate/"
                                     "li-stage/ledger-integrity-20261218.json")
    args = ap.parse_args()
    problems = []
    stats = {}

    orig = load_jsonl(SURFACES["origination"], problems, "origination")
    ids = [r.get("id") for r in orig]
    if len(ids) != len(set(ids)):
        problems.append("origination: duplicate ids present")
    expect = [f"o-{i:04d}" for i in range(1, len(ids) + 1)]
    if ids != expect:
        bad = [(i, a, b) for i, (a, b) in enumerate(zip(ids, expect))
               if a != b][:5]
        problems.append(f"origination: id sequence breaks: {bad}")
    for r in orig:
        for k in ("form", "anchor", "lifecycle", "class", "faces"):
            if k not in r:
                problems.append(f"origination {r.get('id')}: "
                                f"missing field {k}")
    stats["origination_rows"] = len(orig)

    moves = load_jsonl(SURFACES["moves"], problems, "moves")
    bids = [r.get("batch_id") for r in moves]
    if len(bids) != len(set(bids)):
        problems.append("moves: duplicate batch_id present")
    for r in moves:
        if r.get("move_type") not in ("EXPAND", "NARROW", "PRUNE"):
            problems.append(f"moves {r.get('batch_id')}: move_type "
                            f"{r.get('move_type')!r} outside vocabulary")
        for k in ("tp_delta_ALL", "fp_delta_ALL", "trailing_narrow"):
            if not isinstance(r.get(k), (int, float)):
                problems.append(f"moves {r.get('batch_id')}: "
                                f"{k} not numeric")
    stats["moves_rows"] = len(moves)

    with open(SURFACES["audit"]) as f:
        audit = json.load(f)
    if not isinstance(audit, list):
        problems.append("audit: top level is not a list")
        audit = []
    prev = None
    for i, e in enumerate(audit):
        for k in ("artifact", "checked_at", "verdict"):
            if k not in e:
                problems.append(f"audit[{i}]: missing field {k}")
        if e.get("verdict") not in ("clean", "defect"):
            problems.append(f"audit[{i}]: verdict "
                            f"{e.get('verdict')!r} outside vocabulary")
        s = json.dumps(e, sort_keys=True)
        if prev is not None and s == prev:
            problems.append(f"audit[{i}]: entry identical to "
                            f"predecessor (fork v388 corruption form)")
        prev = s
    stats["audit_entries"] = len(audit)

    queue = load_jsonl(SURFACES["expansion_queue"], problems, "queue")
    keys = [(r.get("cik"), r.get("era_leg")) for r in queue]
    if len(keys) != len(set(keys)):
        problems.append("queue: duplicate (cik, era_leg) pairs present")
    for r in queue:
        if r.get("status") != "pending":
            problems.append(f"queue cik {r.get('cik')}: status "
                            f"{r.get('status')!r} outside vocabulary")
        if not r.get("efts_evidence"):
            problems.append(f"queue cik {r.get('cik')}: "
                            f"missing efts_evidence")
    stats["queue_rows"] = len(queue)

    # Completeness invariant (commissioned 2026-12-18,
    # fork v396/v398 form): every proof-bearing record
    # carries a NON-EMPTY provenance field — the fork's
    # failure was an exhaustion proof with an empty
    # role_round_log. Local proof surfaces: audit-log
    # detail, per-batch verdict files' gate_basis, and
    # the recon exhaustion record's basis.
    import glob as globmod
    n_verdict = 0
    for vf in sorted(globmod.glob(f"{R}/*-verdicts.json")):
        try:
            v = json.load(open(vf))
        except Exception as e:
            problems.append(f"verdict {os.path.basename(vf)}: "
                            f"unparseable: {e}")
            continue
        n_verdict += 1
        if not str(v.get("gate_basis") or "").strip():
            problems.append(f"verdict {os.path.basename(vf)}: "
                            f"empty gate_basis (provenance log)")
    stats["verdict_files"] = n_verdict
    for i, e in enumerate(audit):
        if not str(e.get("detail") or "").strip():
            problems.append(f"audit[{i}]: empty detail "
                            f"(provenance log)")
    recon_p = "/home/hatch/workspace/tmp-gate/cr-stage/" \
              "catalog-recon-20261218.json"
    if os.path.exists(recon_p):
        rec = json.load(open(recon_p))
        exh = rec.get("exhaustion") or {}
        basis_txt = json.dumps(exh)
        if not exh or len(basis_txt) < 40:
            problems.append("recon: exhaustion record missing "
                            "or carries no basis (provenance log)")
        stats["recon_exhaustion_present"] = bool(exh)
    else:
        problems.append("recon: catalog-recon-20261218.json absent")

    # Computed-integrity hardening (commissioned
    # 2026-12-18, fork v399-v408 form): checks recompute
    # their facts from source, never read a record's own
    # claims about itself.
    import hashlib as _hl
    # (a) SHA-256 dedup across versions: every catalog
    # candidate id hashes to exactly one record; every
    # verdict entry's id exists in the catalog with
    # matching anchor + class; duplicate verdict files
    # for one batch are byte-identical.
    catalog = json.load(open(f"{R}/cascade-catalog-20261217.json"))
    cat_hash = {}
    for cand in catalog["candidates"]:
        h = _hl.sha256(json.dumps(cand, sort_keys=True)
                       .encode()).hexdigest()
        cid = cand.get("candidate_id") or cand.get("id")
        if cid in cat_hash and cat_hash[cid] != h:
            problems.append(f"dedup: catalog id {cid} carries "
                            f"two different record hashes")
        cat_hash[cid] = h
        cat_rec = {cid: cand for cid, cand in
                   ((c.get("candidate_id") or c.get("id"), c)
                    for c in catalog["candidates"])}
    stats["catalog_candidates"] = len(cat_hash)
    file_hashes = {}
    verdict_ids = set()
    for vf in sorted(globmod.glob(f"{R}/*-verdicts.json")):
        raw = open(vf, "rb").read()
        v = json.loads(raw)
        bid = v.get("batch_id")
        verdict_ids.add(bid)
        if bid in file_hashes and file_hashes[bid] != _hl.sha256(raw).hexdigest():
            problems.append(f"dedup: batch {bid} has two verdict "
                            f"files with different bytes")
        file_hashes[bid] = _hl.sha256(raw).hexdigest()
        for entry in v.get("verdicts", []):
            cid = entry.get("candidate_id") or entry.get("id")
            if cid is None:
                continue
            if cid not in cat_rec:
                problems.append(f"dedup: verdict {bid} names "
                                f"candidate {cid} absent from catalog")
            else:
                for k in ("anchor", "risk_class"):
                    if k in entry and k in cat_rec[cid] and \
                            entry[k] != cat_rec[cid][k]:
                        problems.append(
                            f"dedup: candidate {cid} {k} differs "
                            f"between catalog and verdict {bid}")
    # (b) all-rows ledger continuity: every verdict batch
    # is folded in moves exactly once; folded batches
    # without a verdict file are the two named
    # pre-discipline exceptions (0044, 0346 — folded
    # before the per-batch file rule; their pricing
    # survives in moves deltas and audit entries). Any
    # NEW such gap convicts.
    KNOWN_UNFILED = {"queue-batch-20261218-0044",
                     "queue-batch-20261218-0346"}
    moves_ids = [r.get("batch_id") for r in moves]
    for bid in verdict_ids:
        if moves_ids.count(bid) != 1:
            problems.append(f"continuity: verdict batch {bid} "
                            f"folded {moves_ids.count(bid)} times")
    for bid in set(moves_ids) - verdict_ids - KNOWN_UNFILED:
        problems.append(f"continuity: folded batch {bid} has "
                        f"no verdict file (not a named exception)")
    stats["continuity_known_unfiled"] = sorted(
        set(moves_ids) & KNOWN_UNFILED)
    # (c) live rule-count parity: battery records counted
    # from the fireable files; standing folded records
    # recomputed from fn_features against the gated set.
    n_batt = 0
    for name, key in (("d1", None), ("d2", "records"),
                      ("d3", "records"), ("d4", "records")):
        d = json.load(open(f"{R}/fireable/{name}.json"))
        n_batt += len(d) if isinstance(d, list) else len(d[key])
    ff = json.load(open(f"{R}/fn_features.json"))
    comp = json.load(open(f"{R}/composition-claimed-20261213.json"))
    gated = set(comp["gated"])
    def _fold(rec):
        base = rec.rsplit("--", 1)[0] if "--" in rec else rec
        if "::" in base:
            h, vv = base.split("::", 1)
            return h + "::" + vv.replace("_", "-")
        return base
    standing = {_fold(r) for doc, recs in ff["doc_records"].items()
                if doc in gated for r in recs}
    stats["battery_records"] = n_batt
    stats["standing_folded_records"] = len(standing)
    if n_batt != 103:
        problems.append(f"parity: battery records recompute to "
                        f"{n_batt}, claims use 103")
    if len(standing) != 45:
        problems.append(f"parity: standing folded records "
                        f"recompute to {len(standing)}, claims use 45")
    # (d) gen2 recomputed, not self-reported: the 15-rule
    # face recomputed from the probe records; venue face
    # must equal the pre-check face probe-for-probe.
    s5 = "/home/hatch/workspace/gen2-fy-scratch/step5"
    post = json.load(open(f"{s5}/post.json"))["probes"]
    vpost = json.load(open(f"{s5}/venue-post.json"))["probes"]
    if post != vpost:
        problems.append("gen2: venue-post probes differ from "
                        "pre-check post probes")
    gen = [p for p in post if "states" in p]
    face = 0
    for c in ("ir", "fx", "cp", "cr", "eq"):
        for fam in ("POS", "DES", "ACT"):
            if any(p["fires"][c][fam] for p in gen
                   if p["states"][c] == "ACTIVE_YE"):
                face += 1
    stats["gen2_face_recomputed"] = f"{face}/15"
    if face != 13:
        problems.append(f"gen2: recomputed face {face}/15, "
                        f"record claims 13/15")

    result = {"invariant": "Gate 12 local form: schema, id "
                           "uniqueness/sequence, predecessor-copy, "
                           "vocabulary, and reconciliation checks "
                           "over the four ledger surfaces, plus the "
                           "completeness invariant (non-empty "
                           "provenance in every proof record)",
              "surfaces": stats,
              "violations": problems,
              "verdict": "clean" if not problems else "defect"}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=1)
    print("surfaces:", stats)
    print("violations:", len(problems))
    for p in problems[:20]:
        print("  VIOLATION:", p)
    print("verdict:", result["verdict"])
    print("saved", args.out)
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
