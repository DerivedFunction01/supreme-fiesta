"""IR 0.9/0.9 Phase 0 scoring harness: the plan's frozen yardstick.
Scores per-cell claims against a frozen gold frame (parity and
temporal protocols, per era, at the frozen threshold), recall on
the full frame and on the frame's reachable population."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from derivative_user.foundation.atomic import write_text_atomic

THRESHOLD = 0.5
TEMPORAL_MIN_FY = 2020
STATES = ("ACTIVE_YE", "INACTIVE", "EXITED_YE")


@dataclass(frozen=True)
class Cell:
    """One decided IR cell of a frame, at its key's head accession."""

    cik: int
    fiscal_year: int
    accession: str
    era: str
    state: str
    dedesignated: bool
    reachability: str | None


@dataclass(frozen=True)
class Claim:
    """One system's claim on a cell: a probability or a bare claim."""

    cik: int
    fiscal_year: int
    accession: str | None
    prob_active: float | None
    claim: bool | None
    flag_claim: bool | None

    @property
    def positive(self) -> bool:
        """Positive iff prob_active >= THRESHOLD, or claim is true."""
        if self.prob_active is not None:
            return self.prob_active >= THRESHOLD
        return bool(self.claim)


def _norm_accession(raw: Any) -> str:
    return str(raw or "").replace("-", "").strip()


def _bool(raw: Any) -> bool:
    if isinstance(raw, bool):
        return raw
    return str(raw).strip().lower() in ("true", "1", "yes")


def load_frame(path: str | Path) -> tuple[list[Cell], dict[str, Any]]:
    """Read a frame file: lane 13's CSV export or canonical JSON.
    Era and reachability are carried as data, never remapped; the
    returned meta names the reachability column when one stands."""
    p = Path(path)
    if p.suffix == ".csv":
        with p.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        reach_col = next(
            (
                c
                for c in ("reachability_basis", "reachability")
                if rows and c in rows[0]
            ),
            None,
        )
        cells = [
            Cell(
                cik=int(r["cik"]),
                fiscal_year=int(r["fiscal_year"]),
                accession=_norm_accession(r["accession"]),
                era=str(r["era"]),
                state=str(r["ir_state"]),
                dedesignated=_bool(r["dedesignated"]),
                reachability=(str(r[reach_col]) if reach_col else None),
            )
            for r in rows
        ]
    else:
        rows = _read_json_rows(p)
        cells = [
            Cell(
                cik=int(r["cik"]),
                fiscal_year=int(r["fiscal_year"]),
                accession=_norm_accession(r["accession"]),
                era=str(r["era"]),
                state=str(r["state"]),
                dedesignated=_bool(r["dedesignated"]),
                reachability=(
                    str(r["reachability"])
                    if r.get("reachability") is not None
                    else None
                ),
            )
            for r in rows
        ]
        reach_col = (
            "reachability" if any(c.reachability is not None for c in cells) else None
        )
    meta = {
        "reachability_carried": reach_col is not None,
        "reachability_column": reach_col,
    }
    return cells, meta


def _read_json_rows(p: Path) -> list[dict[str, Any]]:
    text = p.read_text(encoding="utf-8").strip()
    if text.startswith("["):
        return list(json.loads(text))
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def load_claims(path: str | Path) -> list[Claim]:
    """Read a claims file (JSON, JSONL, or CSV) into Claim rows."""
    p = Path(path)
    if p.suffix == ".csv":
        with p.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    else:
        rows = _read_json_rows(p)
    out: list[Claim] = []
    for r in rows:
        prob = r.get("prob_active")
        claim = r.get("claim")
        flag = r.get("flag_claim")
        out.append(
            Claim(
                cik=int(r["cik"]),
                fiscal_year=int(r["fiscal_year"]),
                accession=(
                    _norm_accession(r["accession"]) if r.get("accession") else None
                ),
                prob_active=float(prob) if prob is not None else None,
                claim=_bool(claim) if claim is not None else None,
                flag_claim=_bool(flag) if flag is not None else None,
            )
        )
    return out


def load_errata(path: str | Path) -> set[tuple[int, int]]:
    """Errata keys from a freeze record: {(cik, fiscal_year)}.
    Errata cells stand in the frame as frozen; score_frame
    excludes them from every denominator (see its errata line)."""
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    return {(int(e["cik"]), int(e["fiscal_year"])) for e in record.get("errata", [])}


def parity_half(accession: str) -> int:
    """The parity protocol's half: sha1(accession) parity, 0 or 1.
    Mirrors the classifier scoring account's construction exactly:
    int(sha1 hex digest, 16) mod 2 over the normalized accession."""
    return int(hashlib.sha1(accession.encode()).hexdigest(), 16) % 2


def _match(cells: list[Cell], claims: list[Claim]) -> tuple[dict[int, Claim], int]:
    """Match claims to cells by key, accession disambiguating.
    Returns (cell index -> claim, claims outside the frame)."""
    by_key: dict[tuple[int, int], list[int]] = {}
    for i, cell in enumerate(cells):
        by_key.setdefault((cell.cik, cell.fiscal_year), []).append(i)
    matched: dict[int, Claim] = {}
    outside = 0
    for claim in claims:
        idxs = by_key.get((claim.cik, claim.fiscal_year), [])
        if claim.accession is not None:
            idxs = [i for i in idxs if cells[i].accession == claim.accession]
        if not idxs:
            outside += 1
            continue
        if len(idxs) > 1:
            raise ValueError(
                f"ambiguous claim for key "
                f"{claim.cik}x{claim.fiscal_year}: {len(idxs)} cells"
            )
        matched[idxs[0]] = claim
    return matched, outside


def _block(
    cells: list[Cell],
    matched: dict[int, Claim],
    idxs: list[int],
    reachable_value: str | None,
) -> dict[str, Any]:
    """One protocol read: P/R at the threshold, FP split by state."""
    tp = fp_inactive = fp_exited = fn = tn = 0
    r_tp = r_fn = r_pos = 0
    for i in idxs:
        cell = cells[i]
        claim = matched.get(i)
        positive = claim.positive if claim is not None else False
        active = cell.state == "ACTIVE_YE"
        if positive and active:
            tp += 1
        elif positive and cell.state == "INACTIVE":
            fp_inactive += 1
        elif positive:
            fp_exited += 1
        elif active:
            fn += 1
        else:
            tn += 1
        if reachable_value is not None and (cell.reachability == reachable_value):
            if active:
                r_pos += 1
                if positive:
                    r_tp += 1
                else:
                    r_fn += 1
    fp = fp_inactive + fp_exited
    out: dict[str, Any] = {
        "support": len(idxs),
        "positives": tp + fn,
        "tp": tp,
        "fp": fp,
        "fp_inactive": fp_inactive,
        "fp_exited": fp_exited,
        "fn": fn,
        "tn": tn,
        "precision": (tp / (tp + fp)) if (tp + fp) else None,
        "recall": (tp / (tp + fn)) if (tp + fn) else None,
        "reachable_recall": None,
    }
    if reachable_value is not None:
        out["reachable_support"] = sum(
            1 for i in idxs if cells[i].reachability == reachable_value
        )
        out["reachable_positives"] = r_pos
        out["reachable_tp"] = r_tp
        out["reachable_fn"] = r_fn
        out["reachable_recall"] = (r_tp / (r_tp + r_fn)) if (r_tp + r_fn) else None
    return out


def _reads(
    cells: list[Cell],
    matched: dict[int, Claim],
    idxs: list[int],
    reachable_value: str | None,
) -> dict[str, Any]:
    """The protocol set over one cell subset: parity + temporal."""
    half0 = [i for i in idxs if parity_half(cells[i].accession) == 0]
    half1 = [i for i in idxs if parity_half(cells[i].accession) == 1]
    temporal = [i for i in idxs if cells[i].fiscal_year >= TEMPORAL_MIN_FY]
    return {
        "overall": _block(cells, matched, idxs, reachable_value),
        "parity": {
            "half0": _block(cells, matched, half0, reachable_value),
            "half1": _block(cells, matched, half1, reachable_value),
            "pooled": _block(cells, matched, idxs, reachable_value),
        },
        "temporal_2020plus": _block(cells, matched, temporal, reachable_value),
    }


def score_frame(
    cells: list[Cell],
    claims: list[Claim],
    frame_meta: dict[str, Any] | None = None,
    reachable_value: str | None = None,
    reachability_instrument: str | None = None,
    errata: set[tuple[int, int]] | None = None,
) -> dict[str, Any]:
    """The yardstick report over one frame and one system's claims.
    Errata cells are excluded from every read and denominator;
    a claim on one reads on the errata line, never as TP or FP."""
    matched, outside = _match(cells, claims)
    carried = bool(frame_meta and frame_meta.get("reachability_carried"))
    if not carried:
        reachable_value = None
    errata_idx = {
        i for i, c in enumerate(cells) if errata and (c.cik, c.fiscal_year) in errata
    }
    all_idx = [i for i in range(len(cells)) if i not in errata_idx]
    by_state = Counter(c.state for c in cells)
    by_value = Counter(c.reachability for c in cells if c.reachability)
    active_by_value = Counter(
        c.reachability for c in cells if c.reachability and c.state == "ACTIVE_YE"
    )
    report: dict[str, Any] = {
        "threshold": THRESHOLD,
        "frame": {
            "cells": len(cells),
            "by_state": {s: by_state.get(s, 0) for s in STATES},
            "eras": sorted({c.era for c in cells}),
            "dedesignated": sum(1 for c in cells if c.dedesignated),
            "dedesignated_by_state": {
                s: sum(1 for c in cells if c.dedesignated and c.state == s)
                for s in STATES
            },
            "reachability": {
                "carried": carried,
                "instrument": reachability_instrument,
                "reachable_value": reachable_value,
                "by_value": dict(by_value),
                "active_by_value": dict(active_by_value),
            },
        },
        "claims": {
            "rows": len(claims),
            "matched": len(matched),
            "outside_frame": outside,
            "with_flag_claim": sum(1 for c in claims if c.flag_claim is not None),
        },
    }
    report.update(_reads(cells, matched, all_idx, reachable_value))
    report["per_era"] = {
        era: _reads(
            cells,
            matched,
            [i for i in all_idx if cells[i].era == era],
            reachable_value,
        )
        for era in report["frame"]["eras"]
    }
    report["dedesignated_line"] = _flag_line(cells, matched, all_idx)
    if errata is not None:
        report["errata"] = {
            "cells": len(errata_idx),
            "keys": sorted(
                f"{cells[i].cik}_{cells[i].fiscal_year}" for i in errata_idx
            ),
            "claimed_positive": sum(
                1
                for i in errata_idx
                if matched.get(i) is not None and matched[i].positive
            ),
            "dedesignated": sum(1 for i in errata_idx if cells[i].dedesignated),
            "note": (
                "errata cells stand in the frame as frozen and are "
                "excluded from every denominator and the reachable "
                "population; they are not misses and not targets"
            ),
        }
    return report


def _flag_line(
    cells: list[Cell], matched: dict[int, Claim], idxs: list[int]
) -> dict[str, Any]:
    """The dedesignation flag read, scored apart from state claims."""
    flagged = [i for i in idxs if cells[i].dedesignated]
    scored = [
        i
        for i in flagged
        if matched.get(i) is not None and matched[i].flag_claim is not None
    ]
    line: dict[str, Any] = {
        "population": len(flagged),
        "by_state": {s: sum(1 for i in flagged if cells[i].state == s) for s in STATES},
        "flag_scored": bool(scored),
    }
    if not scored:
        line["note"] = "no flag claims scored"
        return line
    tp = sum(1 for i in scored if matched[i].flag_claim)
    fp = sum(
        1
        for i in idxs
        if matched.get(i) is not None
        and matched[i].flag_claim
        and not cells[i].dedesignated
    )
    fn = len(flagged) - tp
    line.update(
        {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": (tp / (tp + fp)) if (tp + fp) else None,
            "recall": (tp / (tp + fn)) if (tp + fn) else None,
        }
    )
    return line


def _fmt(value: Any) -> str:
    return "—" if value is None else f"{value:.4f}"


def render_markdown(report: dict[str, Any]) -> str:
    """Findings-first Markdown rendering of a yardstick report."""
    pooled = report["parity"]["pooled"]
    temporal = report["temporal_2020plus"]
    frame = report["frame"]
    lines = [
        "# IR score — frozen-frame yardstick read",
        "",
        f"Parity pooled at threshold {report['threshold']}: "
        f"P {_fmt(pooled['precision'])} / R {_fmt(pooled['recall'])} "
        f"(TP {pooled['tp']}, FP {pooled['fp']} "
        f"= {pooled['fp_inactive']} INACTIVE + "
        f"{pooled['fp_exited']} EXITED_YE, FN {pooled['fn']}).",
        f"Temporal (FY>={TEMPORAL_MIN_FY}): "
        f"P {_fmt(temporal['precision'])} / "
        f"R {_fmt(temporal['recall'])}.",
        "",
        f"Frame: {frame['cells']} cells "
        f"({frame['by_state']['ACTIVE_YE']} ACTIVE_YE / "
        f"{frame['by_state']['INACTIVE']} INACTIVE / "
        f"{frame['by_state']['EXITED_YE']} EXITED_YE); "
        f"dedesignated {frame['dedesignated']}.",
    ]
    if report.get("errata") and report["errata"]["cells"]:
        err = report["errata"]
        lines.append(
            f"Errata: {err['cells']} cells "
            f"({', '.join(err['keys'])}) excluded from every "
            f"denominator and the reachable population; "
            f"{err['claimed_positive']} claimed positive, read "
            f"here, not as TP or FP."
        )
    reach = frame["reachability"]
    if reach["carried"]:
        lines.append(
            f"Reachable population ({reach['instrument']}; "
            f"reachable = {reach['reachable_value']}): "
            f"{reach['by_value'].get(reach['reachable_value'], 0)} "
            f"cells, {reach['active_by_value'].get(reach['reachable_value'], 0)} "
            f"ACTIVE_YE; recall on it stands beside the full-frame "
            f"recall in every read."
        )
    else:
        lines.append(
            "Reachability not carried by this frame: the "
            "reachable-denominator face reports not carried."
        )
    lines += ["", "## Per era (parity pooled / temporal)", ""]
    lines.append(
        "| era | P (parity) | R (parity) | R reachable | P (temporal) | R (temporal) |"
    )
    lines.append("|---|---|---|---|---|---|")
    for era, reads in report["per_era"].items():
        pp = reads["parity"]["pooled"]
        tp_ = reads["temporal_2020plus"]
        lines.append(
            f"| {era} | {_fmt(pp['precision'])} | "
            f"{_fmt(pp['recall'])} | {_fmt(pp['reachable_recall'])} | "
            f"{_fmt(tp_['precision'])} | {_fmt(tp_['recall'])} |"
        )
    flag = report["dedesignated_line"]
    lines += ["", "## Dedesignated flag", ""]
    if flag["flag_scored"]:
        lines.append(
            f"Population {flag['population']}; flag claims score "
            f"P {_fmt(flag['precision'])} / R {_fmt(flag['recall'])} "
            f"(TP {flag['tp']}, FP {flag['fp']}, FN {flag['fn']})."
        )
    else:
        lines.append(
            f"Population {flag['population']} "
            f"({flag['by_state']['ACTIVE_YE']} ACTIVE_YE / "
            f"{flag['by_state']['EXITED_YE']} EXITED_YE / "
            f"{flag['by_state']['INACTIVE']} INACTIVE); "
            f"no flag claims scored."
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    """CLI: frame + claims in, JSON account + Markdown read out."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frame", required=True)
    parser.add_argument("--claims", required=True)
    parser.add_argument("--reachable-value")
    parser.add_argument("--reachability-instrument")
    parser.add_argument("--freeze-record")
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    args = parser.parse_args(argv)
    cells, meta = load_frame(args.frame)
    claims = load_claims(args.claims)
    report = score_frame(
        cells,
        claims,
        frame_meta=meta,
        reachable_value=args.reachable_value,
        reachability_instrument=args.reachability_instrument,
        errata=load_errata(args.freeze_record) if args.freeze_record else None,
    )
    write_text_atomic(Path(args.out_json), json.dumps(report, indent=1) + "\n")
    write_text_atomic(Path(args.out_md), render_markdown(report))
    pooled = report["parity"]["pooled"]
    print(
        f"parity pooled: P {_fmt(pooled['precision'])} "
        f"R {_fmt(pooled['recall'])} over {report['frame']['cells']} cells"
    )


if __name__ == "__main__":
    main()
