"""The rounds ledger: validation, pricing, and append (SCHEMA.md §11).

The ledger stands at classifier/rounds/ledger.jsonl, one entry per
round, appended by the round itself. This module is the entry's one
home: it validates an entry against §11's form, appends a validated
entry, and prices a round's decision records into the entry's
prices and controls.

Pricing is on the drawn face, per class x era branch, with the
DEV/OOS split in its standing md5 form — the campaign split key
md5('lane14-sep-split:' + doc) over the doc id, DEV on the even
half — and under campaign counting: a claimed doc is a true
positive when its gold state is ACTIVE_YE or EXITED_YE, a false
positive when its gold state is any other state or it is absent
from gold, and a gold positive the round did not claim — by a
non-positive decision or by no decision at all — is a false
negative. Precision is stated before recall in every price cell.
Era branches and control pricing are classifier.core's (era_branch,
price_controls); this module composes them, never redefines them.
Gen records are counted beside the class cells, never inside them.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from classifier.core import era_branch, price_controls
from classifier.formset import CLASSES

DEFAULT_LEDGER_PATH = Path(__file__).resolve().parent / "rounds" / "ledger.jsonl"

REQUIRED_ROUND_KEYS = (
    "round_id",
    "frame",
    "prices",
    "controls",
    "errors",
    "fold_ins",
    "dispositions",
)

FRAME_KEYS = ("run_id", "source", "selection", "counts", "form_set")

ERA_BRANCHES = ("pre133", "fas133", "fas161", "offsetting", "asu2017")

SPLITS = ("dev", "oos")

FP_BOUNDARY_BUCKETS = (
    "boilerplate_context_prose",
    "false_friend_prose",
    "residue_shapes",
    "carriage_error",
    "scope_error",
)

FN_MISS_BUCKETS = (
    "vocabulary_gap",
    "scope_miss",
    "section_miss",
    "table_form_miss",
    "unpromoted_seed",
)

_POSITIVE_STATES = ("ACTIVE_YE", "EXITED_YE")

_PRICE_CELL_KEYS = ("precision", "recall", "tp", "fp", "fn")

_CONTROL_KEYS = ("agreed", "total", "certifying_disagreements", "agreement")


def dev_oos_split(doc_id: str) -> str:
    """The standing split half for a doc id: 'dev' on the even half
    of md5('lane14-sep-split:' + doc_id), 'oos' on the odd half."""
    digest = hashlib.md5(("lane14-sep-split:" + str(doc_id)).encode("utf-8"))
    return "dev" if int(digest.hexdigest(), 16) % 2 == 0 else "oos"


def _pr_from_counts(tp: int, fp: int, fn: int) -> dict:
    return {
        "precision": tp / (tp + fp) if (tp + fp) else None,
        "recall": tp / (tp + fn) if (tp + fn) else None,
        "tp": tp,
        "fp": fp,
        "fn": fn,
    }


def price_round(
    decisions: list[dict],
    gold_states: dict[tuple[str, str], str],
    control_states: dict[tuple[str, str], str] | None = None,
) -> dict:
    """Price a round's decision records against gold and controls.

    decisions are decision records (key, class, state); gold_states
    maps (key, class) to the gold state on the drawn face;
    control_states maps (key, class) to the control set's decided
    states and may be omitted. Returns the ledger entry's prices
    and controls, plus the round's counts: decided class cells and
    gen records, counted beside the cells, so the entry reconciles
    against its frame (SCHEMA.md §11). A decision record carrying
    an unknown class, or missing a key it must carry, raises
    ValueError naming it — a record is never silently skipped.
    """
    buckets: dict[str, dict[str, dict[str, dict[str, int]]]] = {}
    decided_cells = 0
    gen_records = 0
    seen: set[tuple[str, str]] = set()

    def slot_for(key: str, cls: str) -> dict:
        fy = int(str(key).rsplit("_", 1)[1])
        return (
            buckets.setdefault(cls, {})
            .setdefault(era_branch(fy), {})
            .setdefault(dev_oos_split(key), {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
        )

    for record in decisions:
        for field in ("key", "class", "state"):
            if field not in record:
                raise ValueError(f"decision record missing key: {field}")
        cls = record["class"]
        if cls == "gen":
            gen_records += 1
            continue
        if cls not in CLASSES:
            raise ValueError(f"decision record carries unknown class: {cls}")
        decided_cells += 1
        key = record["key"]
        seen.add((key, cls))
        got_pos = record["state"] in _POSITIVE_STATES
        want_pos = gold_states.get((key, cls)) in _POSITIVE_STATES
        slot = slot_for(key, cls)
        if got_pos and want_pos:
            slot["tp"] += 1
        elif got_pos:
            slot["fp"] += 1
        elif want_pos:
            slot["fn"] += 1
        else:
            slot["tn"] += 1

    for (key, cls), want in gold_states.items():
        if cls not in CLASSES or (key, cls) in seen:
            continue
        if want in _POSITIVE_STATES:
            slot_for(key, cls)["fn"] += 1

    prices: dict[str, dict] = {}
    for cls in sorted(buckets):
        prices[cls] = {}
        for era in sorted(buckets[cls]):
            prices[cls][era] = {
                split: _pr_from_counts(cell["tp"], cell["fp"], cell["fn"])
                for split, cell in sorted(buckets[cls][era].items())
            }

    return {
        "prices": prices,
        "controls": price_controls(decisions, control_states or {}),
        "counts": {"decided_cells": decided_cells, "gen_records": gen_records},
    }


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _is_rate(value: object) -> bool:
    return value is None or (
        isinstance(value, (int, float)) and not isinstance(value, bool)
        and 0.0 <= value <= 1.0
    )


def _validate_prices(prices: object) -> list[str]:
    problems: list[str] = []
    if not isinstance(prices, dict):
        return ["prices must be a JSON object"]
    for cls, eras in prices.items():
        if cls not in CLASSES:
            problems.append(f"prices carries unknown class: {cls}")
            continue
        if not isinstance(eras, dict):
            problems.append(f"prices.{cls} must be a JSON object")
            continue
        for era, splits in eras.items():
            if era not in ERA_BRANCHES:
                problems.append(f"prices.{cls} carries unknown era branch: {era}")
                continue
            if not isinstance(splits, dict):
                problems.append(f"prices.{cls}.{era} must be a JSON object")
                continue
            for split, cell in splits.items():
                where = f"prices.{cls}.{era}.{split}"
                if split not in SPLITS:
                    problems.append(f"prices.{cls}.{era} carries unknown split: {split}")
                    continue
                if not isinstance(cell, dict):
                    problems.append(f"{where} must be a JSON object")
                    continue
                for field in _PRICE_CELL_KEYS:
                    if field not in cell:
                        problems.append(f"{where} missing key: {field}")
                for field in ("tp", "fp", "fn"):
                    if field in cell and not _is_count(cell[field]):
                        problems.append(f"{where}.{field} must be a non-negative integer")
                for field in ("precision", "recall"):
                    if field in cell and not _is_rate(cell[field]):
                        problems.append(f"{where}.{field} must be a rate or null")
    return problems


def _validate_controls(controls: object) -> list[str]:
    problems: list[str] = []
    if not isinstance(controls, dict):
        return ["controls must be a JSON object"]
    for cls, cell in controls.items():
        if cls not in CLASSES:
            problems.append(f"controls carries unknown class: {cls}")
            continue
        if not isinstance(cell, dict):
            problems.append(f"controls.{cls} must be a JSON object")
            continue
        for field in _CONTROL_KEYS:
            if field not in cell:
                problems.append(f"controls.{cls} missing key: {field}")
        for field in ("agreed", "total", "certifying_disagreements"):
            if field in cell and not _is_count(cell[field]):
                problems.append(f"controls.{cls}.{field} must be a non-negative integer")
        if "agreement" in cell and not _is_rate(cell["agreement"]):
            problems.append(f"controls.{cls}.agreement must be a rate or null")
    return problems


def _bucket_leaf_names(node: object, names: set[str]) -> None:
    if isinstance(node, dict):
        for name, value in node.items():
            if isinstance(value, dict):
                _bucket_leaf_names(value, names)
            elif isinstance(value, int) and not isinstance(value, bool):
                names.add(name)


def _validate_errors(errors: object) -> list[str]:
    problems: list[str] = []
    if not isinstance(errors, dict):
        return ["errors must be a JSON object"]
    families = (
        (("fp_buckets", "fp"), FP_BOUNDARY_BUCKETS, "fp"),
        (("fn_buckets", "fn"), FN_MISS_BUCKETS, "fn"),
    )
    for root_keys, named, label in families:
        for root_key in root_keys:
            if root_key not in errors:
                continue
            names: set[str] = set()
            _bucket_leaf_names(errors[root_key], names)
            for name in sorted(names):
                if name in CLASSES or name in ERA_BRANCHES:
                    continue
                if name not in named:
                    problems.append(f"errors {label} bucket is not a named bucket: {name}")
            stack = [errors[root_key]]
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    stack.extend(node.values())
                elif isinstance(node, (int, float)) and node < 0:
                    problems.append(f"errors {label} bucket counts must be non-negative")
                    break
    return problems


def validate_entry(entry: dict) -> list[str]:
    """Validate one round entry against SCHEMA.md §11; returns the
    problems by name, empty when the entry stands in the form."""
    problems: list[str] = []
    if not isinstance(entry, dict):
        return ["ledger entry is not a JSON object"]
    for key in REQUIRED_ROUND_KEYS:
        if key not in entry:
            problems.append(f"missing required key: {key}")
    if "round_id" in entry and not (
        isinstance(entry["round_id"], str) and entry["round_id"]
    ):
        problems.append("round_id must be a non-empty string")
    if "frame" in entry:
        frame = entry["frame"]
        if isinstance(frame, dict):
            for fkey in FRAME_KEYS:
                if fkey not in frame:
                    problems.append(f"frame missing required key: {fkey}")
        else:
            problems.append("frame must be a JSON object")
    if "prices" in entry:
        problems.extend(_validate_prices(entry["prices"]))
    if "controls" in entry:
        problems.extend(_validate_controls(entry["controls"]))
    if "errors" in entry:
        problems.extend(_validate_errors(entry["errors"]))
    for list_key in ("fold_ins", "dispositions"):
        if list_key in entry and not isinstance(entry[list_key], list):
            problems.append(f"{list_key} must be a list")
    return problems


def validate_ledger_file(path: Path = DEFAULT_LEDGER_PATH) -> list[str]:
    """Validate every non-empty line of the ledger at path. A
    round_id standing on more than one line is a problem by name:
    round identity is unique over the whole ledger."""
    if not path.is_file():
        return [f"missing rounds ledger: {path.name}"]
    problems: list[str] = []
    seen: dict[str, int] = {}
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            entry = json.loads(raw)
        except json.JSONDecodeError as exc:
            problems.append(f"line {lineno}: invalid JSON ({exc})")
            continue
        for problem in validate_entry(entry):
            problems.append(f"line {lineno}: {problem}")
        if isinstance(entry, dict):
            round_id = entry.get("round_id")
            if isinstance(round_id, str) and round_id:
                if round_id in seen:
                    problems.append(
                        f"line {lineno}: duplicate round_id: {round_id} "
                        f"(first stands at line {seen[round_id]})"
                    )
                else:
                    seen[round_id] = lineno
    return problems


def append_entry(entry: dict, path: Path = DEFAULT_LEDGER_PATH) -> None:
    """Validate and append one round entry to the ledger. An entry
    that does not stand in §11's form raises ValueError naming its
    problems and is not appended; an entry whose round_id already
    stands in the ledger is refused the same way, so round identity
    stays unique over the whole ledger."""
    problems = validate_entry(entry)
    if problems:
        raise ValueError("invalid round ledger entry: " + "; ".join(problems))
    round_id = entry.get("round_id")
    if isinstance(round_id, str) and round_id and path.is_file():
        for raw in path.read_text(encoding="utf-8").splitlines():
            if not raw.strip():
                continue
            try:
                standing = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if isinstance(standing, dict) and standing.get("round_id") == round_id:
                raise ValueError(
                    f"round_id already stands in the ledger: {round_id}"
                )
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
