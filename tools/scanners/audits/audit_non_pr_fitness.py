"""Gate 10: Non-P/R Structural Fitness, Complexity Budget, and 2-Fold DEV CV Audit."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("DERIVATIVE_USER_SENT_ENDS_PKL", "/tmp/nonexistent_sent_ends.pkl")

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
sys.path.insert(0, str(ROOT))

from production.efts_pure_rules import RULES_BY_CLASS
from production.efts_pure_scorer import (
    FULL_COHORT_NAME,
    EFTSIndex,
    EFTSRule,
    ENear,
    EPhrase,
    EToken,
    enforce_full_cohort,
    load_knowns,
)
from tools.scanners.audits.audit_domain_semantics import APPROVED_MH1_EXCEPTIONS


def load_rules_from_ref(ref: str):
    import pickle
    import shutil
    import tarfile

    tmpdir = tempfile.mkdtemp(prefix="fiesta_g10_base_")
    try:
        arch = subprocess.run(
            ["git", "archive", "--format=tar", ref],
            cwd=ROOT,
            capture_output=True,
        )
        if arch.returncode != 0:
            err = arch.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Gate 10: git archive failed for base_ref={ref}: {err}")
        tar_path = os.path.join(tmpdir, "base.tar")
        with open(tar_path, "wb") as tf:
            tf.write(arch.stdout)
        with tarfile.open(tar_path, "r") as tar:
            tar.extractall(path=tmpdir)
        os.unlink(tar_path)

        pkl_path = os.path.join(tmpdir, "base_rules.pkl")
        sub_code = (
            "import pickle, sys; "
            f"sys.path.insert(0, {tmpdir!r}); "
            "from production.rules import RULES_BY_CLASS; "
            f"open({pkl_path!r}, 'wb').write(pickle.dumps(RULES_BY_CLASS))"
        )
        sub_env = dict(os.environ)
        sub_env["PYTHONPATH"] = tmpdir
        sub_env["DERIVATIVE_USER_SENT_ENDS_PKL"] = "/tmp/nonexistent_sent_ends.pkl"
        sub = subprocess.run(
            [sys.executable, "-c", sub_code],
            cwd=tmpdir,
            env=sub_env,
            capture_output=True,
            text=True,
        )
        if sub.returncode != 0:
            raise RuntimeError(
                f"Gate 10: subprocess import of production.rules failed for base_ref={ref}: {sub.stderr.strip()}"
            )
        with open(pkl_path, "rb") as pf:
            return pickle.load(pf)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def check_structural_tier(rule: EFTSRule):
    elems = set()
    nears = [l for l in rule.pos.legs if isinstance(l, ENear)]
    for i in range(len(nears)):
        for j in range(i + 1, len(nears)):
            if (
                ({nears[i].left, nears[i].right} & {nears[j].left, nears[j].right})
                and nears[i].width <= 8
                and nears[j].width <= 8
            ):
                elems.add("enear_2hop")
    if len(rule.pos.or_series) >= 2 and all(
        len(s.split()) <= 3 for s in rule.pos.or_series
    ):
        elems.add("or_series")
    elif len(rule.pos.legs) >= 3:
        elems.add("eand_3legs")
    if any(isinstance(l, EPhrase) and len(l.text.split()) <= 3 for l in rule.pos.legs):
        elems.add("ephrase")
    if any(
        (isinstance(l, EToken) and l.token.startswith("{fy"))
        or (
            isinstance(l, ENear)
            and (l.left.startswith("{fy") or l.right.startswith("{fy"))
        )
        for l in rule.pos.legs
    ):
        elems.add("fy_pin")
    if rule.neg or rule.sent_neg:
        elems.add("inst_neg_cascade")
    trivial = len(rule.pos.legs) < 3 and len(rule.pos.or_series) == 0
    return len(elems), trivial


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--base-ref", default="HEAD~1", help="Git ref to compare against"
    )
    args = parser.parse_args()

    # If working tree has uncommitted changes in efts_pure_rules.py, compare against HEAD
    diff_chk = subprocess.run(
        ["git", "diff", "--quiet", "production/efts_pure_rules.py", "production/rules"],
        cwd=ROOT,
    )
    base_ref = "HEAD" if diff_chk.returncode != 0 else args.base_ref

    try:
        base_rules_map = load_rules_from_ref(base_ref)
    except Exception as exc:
        print(f"FAIL Gate 10: cannot load base ref {base_ref}: {exc}", file=sys.stderr)
        sys.exit(1)
    if not base_rules_map:
        print(
            f"FAIL Gate 10: empty RULES_BY_CLASS for base ref {base_ref}",
            file=sys.stderr,
        )
        sys.exit(1)

    errors = []
    added_rules = []
    modified_neg_rules = []

    for rc, cur_rules in RULES_BY_CLASS.items():
        base_rules = base_rules_map.get(rc, [])
        base_by_id = {r.rule_id: r for r in base_rules}
        cur_negs_tot = sum(len(r.neg) + len(r.sent_neg) for r in cur_rules)
        base_negs_tot = sum(len(r.neg) + len(r.sent_neg) for r in base_rules)
        delta_negs = cur_negs_tot - base_negs_tot
        removed_big_neg = any(
            (
                len(r.neg) + len(r.sent_neg) >= 15
                and r.rule_id not in {x.rule_id for x in cur_rules}
            )
            for r in base_rules
        )
        if removed_big_neg and delta_negs > 0:
            errors.append(
                f"[{rc.upper()}] Refactored >=15-neg rule but delta(negs_tot)={delta_negs:+d} > 0"
            )
        elif not removed_big_neg and delta_negs > 6:
            errors.append(
                f"[{rc.upper()}] delta(negs_tot)={delta_negs:+d} exceeds class budget +6"
            )

        for r in cur_rules:
            if r.rule_id not in base_by_id:
                n_elems, trivial = check_structural_tier(r)
                nt = len(r.neg) + len(r.sent_neg)
                if trivial:
                    errors.append(
                        f"[TRIVIAL_FRAGMENT] {rc.upper()} {r.rule_id}: <3 legs and no or_series"
                    )
                if n_elems < 3:
                    errors.append(
                        f"[TIER_BELOW_2] {rc.upper()} {r.rule_id}: only {n_elems} structural elements (need >=3)"
                    )
                if nt > 12:
                    errors.append(
                        f"[NEG_BLOAT] {rc.upper()} {r.rule_id}: negs_tot={nt} > 12"
                    )
                if r.tier == "tier1_5":
                    errors.append(
                        f"[TIER1_5_BANNED] {rc.upper()} {r.rule_id}: tier1_5 leaves banned (0 DEV FP workaround)"
                    )
                if (
                    r.min_hits < 2
                    and f"MH1:{rc}:{r.rule_id}" not in APPROVED_MH1_EXCEPTIONS
                ):
                    errors.append(
                        f"[MH1_BANNED] {rc.upper()} {r.rule_id}: min_hits={r.min_hits} < 2 banned (require min_hits >= 2)"
                    )
                if r.sent_neg:
                    errors.append(
                        f"[DEAD_SENT_NEG_BANNED] {rc.upper()} {r.rule_id}: sent_neg is dead under sent_ends=None (use scoped neg)"
                    )
                has_or = len(r.pos.or_series) >= 2 and all(
                    len(s.split()) <= 3 for s in r.pos.or_series
                )
                has_ep = any(
                    isinstance(l, EPhrase) and len(l.text.split()) <= 3
                    for l in r.pos.legs
                )
                has_fy = any(
                    (isinstance(l, EToken) and l.token.startswith("{fy"))
                    or (
                        isinstance(l, ENear)
                        and (l.left.startswith("{fy") or l.right.startswith("{fy"))
                    )
                    for l in r.pos.legs
                )
                if (
                    not (has_or and has_ep and has_fy)
                    and f"MH1:{rc}:{r.rule_id}" not in APPROVED_MH1_EXCEPTIONS
                ):
                    errors.append(
                        f"[UNCOMPOSED_RULE] {rc.upper()} {r.rule_id}: require or_series + <=3-word EPhrase + {{fy}}"
                    )
                added_rules.append((rc, r))
            else:
                br = base_by_id[r.rule_id]
                if len(r.neg) + len(r.sent_neg) > len(br.neg) + len(br.sent_neg):
                    modified_neg_rules.append((rc, br, r))

    if added_rules or modified_neg_rules:
        hf_duck = Path(
            os.environ.get("DERIVATIVE_USER_DUCKDB_PATH")
            or (ROOT / "var" / "cache" / "hf_full" / FULL_COHORT_NAME)
        )
        if not hf_duck.exists():
            raise FileNotFoundError(f"Gate 10 requires HF DuckDB HitCache: {hf_duck}")
        idx = EFTSIndex(duckdb_path=hf_duck)
        enforce_full_cohort(len(idx.meta), hf_duck)
        print(f"Gate 10 corpus: {len(idx.meta)} docs ({hf_duck.name})")
        dev_docs = {d for d, m in enumerate(idx.meta) if int(m["cik"]) % 2 == 0}
        fold0 = {d for d in dev_docs if int(idx.meta[d]["cik"]) % 4 == 0}
        fold1 = {d for d in dev_docs if int(idx.meta[d]["cik"]) % 4 == 2}
        counts_cache = idx.compute_class_counts()
        bp_hs = idx.eval_bp_hs(candidate_docs=dev_docs)

        for rc, r in added_rules:
            g = load_knowns(rc)
            base_pred = idx.score_class_rules(
                rc,
                base_rules_map[rc],
                candidate_docs=dev_docs,
                counts_cache=counts_cache,
                bp_hs=bp_hs,
            )
            raw_hits = idx.eval_query(r.pos, candidate_docs=dev_docs)
            if r.era_max is not None:
                raw_hits = {d for d in raw_hits if int(idx.meta[d]["fy"]) <= r.era_max}
            uncov = raw_hits - base_pred
            added = (
                (
                    idx.score_class_rules(
                        rc,
                        base_rules_map[rc] + [r],
                        candidate_docs=uncov,
                        counts_cache=counts_cache,
                        bp_hs=bp_hs,
                    )
                    - base_pred
                )
                if uncov
                else set()
            )
            pos_dev = {
                d
                for d in dev_docs
                if g.get((idx.meta[d]["cik"], idx.meta[d]["fy"])) == "ACTIVE_YE"
            }
            inact_dev = {
                d
                for d in dev_docs
                if g.get((idx.meta[d]["cik"], idx.meta[d]["fy"])) == "INACTIVE"
            }
            exit_dev = {
                d
                for d in dev_docs
                if g.get((idx.meta[d]["cik"], idx.meta[d]["fy"])) == "EXITED_YE"
            }
            utp = added & pos_dev
            ufp_in = added & inact_dev
            ufp_ex = added & exit_dev
            a, b = len(utp & fold0), len(utp & fold1)
            fa, fb = len((ufp_in | ufp_ex) & fold0), len((ufp_in | ufp_ex) & fold1)
            bal = min(a, b) / max(1, max(a, b))
            if max(fa, fb) > 1 or len(ufp_in) > 1:
                errors.append(
                    f"[LATE_FP_LEAK] {rc.upper()} {r.rule_id}: uFP_inactive={len(ufp_in)}, FoldFPs=({fa},{fb}), uTP={len(utp)}"
                )
            if len(utp) >= 2:
                if a < 1 or b < 1 or bal < 0.33:
                    errors.append(
                        f"[CV_UNSTABLE] {rc.upper()} {r.rule_id}: FoldA={a}/-{fa}, FoldB={b}/-{fb}, bal={bal:.2f}"
                    )
            elif len(ufp_in) > 0 or len(ufp_ex) > 0:
                errors.append(
                    f"[LATE_FP_LEAK] {rc.upper()} {r.rule_id}: uTP={len(utp)} < 2 requires 0 DEV FPs (got inact={len(ufp_in)}, exit={len(ufp_ex)})"
                )

        for rc, br, nr in modified_neg_rules:
            g = load_knowns(rc)
            neg_dev = {
                d
                for d in dev_docs
                if g.get((idx.meta[d]["cik"], idx.meta[d]["fy"]))
                in ("EXITED_YE", "INACTIVE")
            }
            old_p = idx.score_class_rules(
                rc,
                [br],
                candidate_docs=dev_docs,
                counts_cache=counts_cache,
                bp_hs=bp_hs,
            )
            new_p = idx.score_class_rules(
                rc,
                [nr],
                candidate_docs=dev_docs,
                counts_cache=counts_cache,
                bp_hs=bp_hs,
            )
            removed_fps = (old_p - new_p) & neg_dev
            ciks = {idx.meta[d]["cik"] for d in removed_fps}
            if len(removed_fps) <= 1 or len(ciks) < 2:
                errors.append(
                    f"[MICRO_NEG_OVERFIT] {rc.upper()} {nr.rule_id}: neg patch removed {len(removed_fps)} DEV FPs across {len(ciks)} CIKs (need >=2 FPs across >=2 CIKs)"
                )

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Gate 10 PASSED (added={len(added_rules)}, modified_neg={len(modified_neg_rules)}, base_ref={base_ref})"
    )


if __name__ == "__main__":
    main()
