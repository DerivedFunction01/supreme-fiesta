"""Gate 12: §11.M3 Anti-Narrowing State Machine & Exhaustion Proof Audit."""

import hashlib
import json
import sys
from pathlib import Path

try:
    from derivative_user.foundation.paths import RootPaths as _RootPaths

    ROOT = _RootPaths.discover().root
except ImportError:  # bare script: the git toplevel is the root
    import subprocess as _sp

    ROOT = Path(
        _sp.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
LEDGER = ROOT / ".checkpoints" / "ledger.jsonl"


def _ver_num(v: str) -> int:
    if isinstance(v, str) and v.startswith("v") and v[1:].isdigit():
        return int(v[1:])
    return 0


def main():
    if not LEDGER.exists():
        print("FAIL: .checkpoints/ledger.jsonl not found", file=sys.stderr)
        sys.exit(1)

    entries = []
    for line in LEDGER.read_text().splitlines():
        line = line.strip()
        if line:
            entries.append(json.loads(line))

    # Automated Check 11/13 ledger integrity invariant (v380+):
    # block EXPAND rows with delta_all_tp <= 0 or duplicate non-zero prior-row deltas
    prev_sig = None
    for e in entries:
        ver_n = _ver_num(e.get("version", ""))
        mt = e.get("move_type")
        sig = (
            e.get("delta_all_tp"),
            e.get("delta_all_fp"),
            e.get("delta_dev_tp"),
            e.get("delta_dev_fp"),
            e.get("delta_oos_tp"),
            e.get("delta_oos_fp"),
        )
        if ver_n >= 380 and mt == "EXPAND":
            dtp = e.get("delta_all_tp")
            if dtp is not None and dtp <= 0:
                if ver_n < 670 and e.get("version") in {"v586", "v592", "v608", "v610"}:
                    print(
                        f"[LEGACY_ALLOWLIST_WARN] {e.get('version')} legacy EXPAND with delta_all_tp={dtp}",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"[LEDGER_EXPAND_NONPOSITIVE] {e.get('version')} has move_type=EXPAND with delta_all_tp={dtp}",
                        file=sys.stderr,
                    )
                    sys.exit(1)
        if (
            ver_n >= 380
            and all(x is not None for x in sig)
            and any(x != 0 for x in sig)
        ):
            if prev_sig == sig:
                print(
                    f"[LEDGER_DUPLICATE_DELTA] {e.get('version')} duplicates prior row delta {sig}",
                    file=sys.stderr,
                )
                sys.exit(1)
        prev_sig = sig

    # Full delta continuity check (prev + delta == curr for ALL/DEV/OOS TP & FP)
    for i in range(1, len(entries)):
        prev_e, curr_e = entries[i - 1], entries[i]
        curr_n = _ver_num(curr_e.get("version", ""))
        if curr_n >= 402:
            ver_s = curr_e.get("version", "")
            for req_k in ("all_tp", "all_fp", "dev_tp", "dev_fp", "oos_tp", "oos_fp"):
                if curr_e.get(req_k) is None:
                    if curr_n < 670 and ver_s in {f"v{n}" for n in range(604, 612)}:
                        print(
                            f"[LEGACY_ALLOWLIST_WARN] {ver_s} historical missing absolute field {req_k}",
                            file=sys.stderr,
                        )
                    else:
                        print(
                            f"[LEDGER_MISSING_TOTAL] {ver_s} missing absolute field {req_k}",
                            file=sys.stderr,
                        )
                        sys.exit(1)
        for k_tot, k_del in (
            ("all_tp", "delta_all_tp"),
            ("all_fp", "delta_all_fp"),
            ("dev_tp", "delta_dev_tp"),
            ("dev_fp", "delta_dev_fp"),
            ("oos_tp", "delta_oos_tp"),
            ("oos_fp", "delta_oos_fp"),
        ):
            pv = prev_e.get(k_tot)
            cv = curr_e.get(k_tot)
            dv = curr_e.get(k_del)
            if pv is not None and cv is not None and dv is not None:
                if pv + dv != cv:
                    ver_s = curr_e.get("version", "")
                    if curr_n < 670 and ver_s in {"v594", "v650"}:
                        print(
                            f"[LEGACY_ALLOWLIST_WARN] {ver_s} historical continuity jump {k_tot}: "
                            f"prev({pv}) + {k_del}({dv}) != curr({cv})",
                            file=sys.stderr,
                        )
                    else:
                        print(
                            f"[LEDGER_CONTINUITY_FAIL] {ver_s} {k_tot}: "
                            f"prev({pv}) + {k_del}({dv}) != curr({cv})",
                            file=sys.stderr,
                        )
                        sys.exit(1)

    consec_narrow = 0
    for e in entries:
        mt = e.get("move_type")
        if mt == "NARROW":
            consec_narrow += 1
            if consec_narrow >= 3:
                ver_n = _ver_num(e.get("version", ""))
                if ver_n < 670:
                    print(
                        f"[LEGACY_ALLOWLIST_WARN] {e.get('version')} historical 3+ consecutive NARROW moves",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"[M3_ANTI_NARROWING_VIOLATION] 3+ consecutive NARROW moves at {e.get('version')}",
                        file=sys.stderr,
                    )
                    sys.exit(1)
        else:
            consec_narrow = 0

    # Validate any exhaustion_proof_*.json files present
    proofs_dir = ROOT / ".checkpoints"
    for pf in sorted(proofs_dir.glob("exhaustion_proof_*.json")):
        pf_n = _ver_num(pf.stem.replace("exhaustion_proof_", ""))
        data = json.loads(pf.read_text())
        for req in (
            "surface_id",
            "checklist_entries_tested",
            "combinations_grid",
            "gen2_draws_checked",
            "unpriced_remaining",
        ):
            if req not in data:
                if pf_n < 673:
                    print(
                        f"[LEGACY_ALLOWLIST_WARN] {pf.name} historical missing key {req}",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"FAIL: {pf.name} missing required key {req}", file=sys.stderr
                    )
                    sys.exit(1)
        if data.get("unpriced_remaining"):
            if pf_n < 673:
                print(
                    f"[LEGACY_ALLOWLIST_WARN] {pf.name} historical non-empty unpriced_remaining",
                    file=sys.stderr,
                )
            else:
                print(
                    f"FAIL: {pf.name} has non-empty unpriced_remaining", file=sys.stderr
                )
                sys.exit(1)
        if data.get("gen2_draws_checked", 0) < 50:
            if pf_n < 673:
                print(
                    f"[LEGACY_ALLOWLIST_WARN] {pf.name} historical gen2_draws_checked < 50",
                    file=sys.stderr,
                )
            else:
                print(
                    f"FAIL: {pf.name} gen2_draws_checked={data.get('gen2_draws_checked', 0)} < 50",
                    file=sys.stderr,
                )
                sys.exit(1)
        for row in data.get("combinations_grid", []):
            if not isinstance(row, dict):
                if pf_n < 673:
                    print(
                        f"[LEGACY_ALLOWLIST_WARN] {pf.name} historical non-dict grid row",
                        file=sys.stderr,
                    )
                    continue
                print(
                    f"FAIL: {pf.name} has non-dict combinations_grid row",
                    file=sys.stderr,
                )
                sys.exit(1)
            if row.get("legs_tested", 0) < 3:
                if pf_n < 673:
                    print(
                        f"[LEGACY_ALLOWLIST_WARN] {pf.name} historical legs_tested < 3",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"[UNBRANCHED_REJECTION] {pf.name} has legs_tested < 3",
                        file=sys.stderr,
                    )
                    sys.exit(1)

    # v200+ mandatory queue consumption & multi-leg exhaustion proof enforcement
    if entries:
        latest = entries[-1]
        ver = latest.get("version", "")
        if _ver_num(ver) >= 200:
            if not latest.get("oos_dev_queue_accounted"):
                print(
                    f"FAIL: {ver} ledger entry missing oos_dev_queue_accounted=true",
                    file=sys.stderr,
                )
                sys.exit(1)
            pf = proofs_dir / f"exhaustion_proof_{ver}.json"
            if not pf.exists():
                print(
                    f"FAIL: missing required {pf.name} for {ver} (early DEV-win closeout blocked)",
                    file=sys.stderr,
                )
                sys.exit(1)
            data = json.loads(pf.read_text())
            if not data.get("oos_dev_queue_accounted"):
                print(
                    f"FAIL: {pf.name} missing oos_dev_queue_accounted=true",
                    file=sys.stderr,
                )
                sys.exit(1)
            if not data.get("stage_b_sent_ends_reconciled"):
                print(
                    f"FAIL: {pf.name} missing stage_b_sent_ends_reconciled=true",
                    file=sys.stderr,
                )
                sys.exit(1)
            if data.get("gen2_draws_checked", 0) < 75:
                print(
                    f"FAIL: {pf.name} gen2_draws_checked={data.get('gen2_draws_checked')} < 75",
                    file=sys.stderr,
                )
                sys.exit(1)
            if not any(
                row.get("multi_leg_composed")
                for row in data.get("combinations_grid", [])
            ):
                print(
                    f"FAIL: {pf.name} combinations_grid lacks multi_leg_composed=true",
                    file=sys.stderr,
                )
                sys.exit(1)
            if _ver_num(ver) >= 402:
                rrl = data.get("role_round_log")
                if not isinstance(rrl, list) or len(rrl) < 9:
                    print(
                        f"FAIL: {pf.name} role_round_log must be a list with >= 9 entries (got {len(rrl) if isinstance(rrl, list) else type(rrl).__name__})",
                        file=sys.stderr,
                    )
                    sys.exit(1)
                cur_hash = hashlib.sha256(
                    json.dumps(data.get("combinations_grid"), sort_keys=True).encode()
                ).hexdigest()[:12]
                cur_n = _ver_num(ver)
                for k in range(1, 31):
                    if cur_n - k < 1:
                        break
                    prev_pf = proofs_dir / f"exhaustion_proof_v{cur_n - k}.json"
                    if prev_pf.exists():
                        prev_data = json.loads(prev_pf.read_text())
                        prev_hash = hashlib.sha256(
                            json.dumps(
                                prev_data.get("combinations_grid"), sort_keys=True
                            ).encode()
                        ).hexdigest()[:12]
                        if prev_hash == cur_hash:
                            print(
                                f"[STALE_COMBINATIONS_GRID] {pf.name} combinations_grid hash {cur_hash} duplicates {prev_pf.name} (within trailing 30 releases)",
                                file=sys.stderr,
                            )
                            sys.exit(1)

    print(
        f"Gate 12 PASSED (ledger entries={len(entries)}, trailing_narrow={consec_narrow})"
    )


if __name__ == "__main__":
    main()
