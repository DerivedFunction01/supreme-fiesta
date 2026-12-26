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

The error census is populated, never left to stand empty against
the counts it must account for: fn_census emits the FN bucket
census skeleton from a round's own misses — every missed gold
positive in exactly one named miss bucket, or in the unclassified
bucket when the round carries no classification for the miss — and
price_round returns that skeleton with its prices. validate_entry
reconciles each family's bucket counts against the round's prices
at the grain the census carries (per class and era branch where
it carries them, and in total) and refuses an entry whose buckets
do not reconcile: an entry with false negatives standing and
fn_buckets empty is refused by name.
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

# The census's residue bucket: a miss the round carries no
# classification for stands here, counted and named, never dropped.
# It is not one of §11's miss families; it is where a miss waits
# for the round's census pass to name its family.
UNCLASSIFIED_FN_BUCKET = "unclassified_miss"

_POSITIVE_STATES = ("ACTIVE_YE", "EXITED_YE")

_PRICE_CELL_KEYS = ("precision", "recall", "tp", "fp", "fn")

_CONTROL_KEYS = ("agreed", "total", "certifying_disagreements", "agreement")

# The optional job provenance block (§11): the run that produced
# the round's numbers — its job identity and the backend's run
# identity, the parent commit and form-set version it ran
# against, and its submitted/completed stamps. Written by the
# probe runner's collect (classifier/jobs/runner.py), never by
# hand; validated for shape and vocabulary only when present.
# Entries without the block stand as they are — the block is
# additive, never required retroactively.
JOB_KEYS = (
    "job_id",
    "run_id",
    "parent_commit",
    "form_set_version",
    "submitted_at",
    "completed_at",
)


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


def fn_census(
    decisions: list[dict],
    gold_states: dict[tuple[str, str], str],
    classifications: dict[tuple[str, str], str] | None = None,
) -> dict:
    """The round's FN bucket census skeleton, per class x era branch.

    Every missed gold positive in the round — a gold positive the
    round claimed with a non-positive decision, or did not decide
    at all — stands in exactly one bucket: the miss family a
    classification names for it, or the unclassified bucket when
    the round carries no classification for the miss. A miss is
    never dropped: the census's counts reconcile with the FN counts
    price_round states over the same records, and validate_entry
    refuses an entry whose buckets do not reconcile with its
    prices. classifications maps (key, class) to a bucket name; a
    name outside §11's miss families raises ValueError naming it.
    A decision record carrying an unknown class, or missing a key
    it must carry, raises ValueError naming it, as in price_round.
    """
    classifications = classifications or {}
    for cell_key, bucket in classifications.items():
        if bucket not in FN_MISS_BUCKETS:
            raise ValueError(
                f"FN classification for {cell_key} names an unknown "
                f"miss bucket: {bucket}"
            )
    decided: dict[tuple[str, str], dict] = {}
    for record in decisions:
        for field in ("key", "class", "state"):
            if field not in record:
                raise ValueError(f"decision record missing key: {field}")
        cls = record["class"]
        if cls == "gen":
            continue
        if cls not in CLASSES:
            raise ValueError(f"decision record carries unknown class: {cls}")
        decided[(record["key"], cls)] = record
    census: dict[str, dict[str, dict[str, int]]] = {}
    for (key, cls), want in gold_states.items():
        if cls not in CLASSES or want not in _POSITIVE_STATES:
            continue
        record = decided.get((key, cls))
        if record is not None and record["state"] in _POSITIVE_STATES:
            continue
        bucket = classifications.get((key, cls), UNCLASSIFIED_FN_BUCKET)
        fy = int(str(key).rsplit("_", 1)[1])
        cell = census.setdefault(cls, {}).setdefault(era_branch(fy), {})
        cell[bucket] = cell.get(bucket, 0) + 1
    return {
        cls: {
            era: dict(sorted(cell.items()))
            for era, cell in sorted(eras.items())
        }
        for cls, eras in sorted(census.items())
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
    and controls, plus the round's counts — decided class cells
    and gen records, counted beside the cells, so the entry
    reconciles against its frame (SCHEMA.md §11) — and the round's
    FN bucket census skeleton (fn_census over the same records,
    unclassified where the round carries no classification). A
    decision record carrying an unknown class, or missing a key
    it must carry, raises ValueError naming it — a record is never
    silently skipped.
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
        "fn_census": fn_census(decisions, gold_states),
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
        (("fn_buckets", "fn"), FN_MISS_BUCKETS + (UNCLASSIFIED_FN_BUCKET,), "fn"),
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


def _bucket_leaf_sum(node: object) -> int:
    if isinstance(node, dict):
        return sum(_bucket_leaf_sum(value) for value in node.values())
    if isinstance(node, int) and not isinstance(node, bool):
        return node
    return 0


def _price_totals(prices: dict, field: str):
    """Per-class and per-(class, era) totals of one count field
    (fp or fn) over a prices object, at the census's grain: splits
    summed, classes and era branches outside the named sets left
    to _validate_prices to refuse."""
    per_class: dict[str, int] = {}
    per_era: dict[tuple[str, str], int] = {}
    for cls, eras in prices.items():
        if cls not in CLASSES or not isinstance(eras, dict):
            continue
        class_total = 0
        for era, splits in eras.items():
            if era not in ERA_BRANCHES or not isinstance(splits, dict):
                continue
            era_total = 0
            for cell in splits.values():
                if isinstance(cell, dict) and _is_count(cell.get(field)):
                    era_total += cell[field]
            per_era[(cls, era)] = era_total
            class_total += era_total
        per_class[cls] = class_total
    return per_class, per_era


def _validate_census_reconciliation(errors: object, prices: object) -> list[str]:
    """The error census reconciles with the prices it stands
    beside: each family's bucket counts sum to the family's total
    in the prices, and at every grain the census carries — per
    class, and per era branch within a class — its sums equal the
    prices' counts at that grain. A family whose prices stand
    above zero with its buckets absent or empty does not
    reconcile, and is refused by name."""
    problems: list[str] = []
    if not isinstance(errors, dict) or not isinstance(prices, dict):
        return problems
    for buckets_key, field in (("fp_buckets", "fp"), ("fn_buckets", "fn")):
        per_class, per_era = _price_totals(prices, field)
        total = sum(per_class.values())
        if buckets_key not in errors:
            if total > 0:
                problems.append(
                    f"errors is missing {buckets_key} while the prices "
                    f"state {field} {total}"
                )
            continue
        buckets = errors[buckets_key]
        bucket_total = _bucket_leaf_sum(buckets)
        if bucket_total != total:
            problems.append(
                f"errors {buckets_key} counts sum to {bucket_total}, "
                f"not the {total} {field} the prices state"
            )
        if not isinstance(buckets, dict):
            continue
        if not any(key in CLASSES for key in buckets):
            continue
        for cls, cls_total in per_class.items():
            got = _bucket_leaf_sum(buckets.get(cls, {}))
            if got != cls_total:
                problems.append(
                    f"errors {buckets_key}.{cls} counts sum to {got}, "
                    f"not the {cls_total} {field} the prices state "
                    f"for {cls}"
                )
            node = buckets.get(cls)
            if not isinstance(node, dict):
                continue
            if not any(key in ERA_BRANCHES for key in node):
                continue
            for era in ERA_BRANCHES:
                if (cls, era) not in per_era:
                    continue
                got_era = _bucket_leaf_sum(node.get(era, {}))
                if got_era != per_era[(cls, era)]:
                    problems.append(
                        f"errors {buckets_key}.{cls}.{era} counts sum "
                        f"to {got_era}, not the {per_era[(cls, era)]} "
                        f"{field} the prices state for {cls} {era}"
                    )
    return problems


def _validate_job(job: object) -> list[str]:
    """Validate an entry's optional job provenance block: every
    named key present, the identities and versions non-empty
    strings, the run identity and the stamps strings or null (a
    round may fold a job whose record carries no run identity
    yet, and a stamp lands when its act lands). Shape and
    vocabulary only — the census reconciliation owns the numbers,
    and no check against prices stands here."""
    problems: list[str] = []
    if not isinstance(job, dict):
        return ["job must be a JSON object"]
    for key in JOB_KEYS:
        if key not in job:
            problems.append(f"job missing key: {key}")
    for field in ("job_id", "parent_commit", "form_set_version"):
        if field in job and not (
            isinstance(job[field], str) and job[field]
        ):
            problems.append(f"job.{field} must be a non-empty string")
    for field in ("run_id", "submitted_at", "completed_at"):
        if field in job and job[field] is not None and not isinstance(
            job[field], str
        ):
            problems.append(f"job.{field} must be a string or null")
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
        if "prices" in entry:
            problems.extend(
                _validate_census_reconciliation(entry["errors"], entry["prices"])
            )
    for list_key in ("fold_ins", "dispositions"):
        if list_key in entry and not isinstance(entry[list_key], list):
            problems.append(f"{list_key} must be a list")
    if "job" in entry:
        problems.extend(_validate_job(entry["job"]))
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
        # The canonical line form is state_store.verify_ledger_export's
        # definition (sorted keys, compact separators); the writer
        # writes that form so an append stands canonical by
        # construction, not by a later re-export.
        fh.write(json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n")
