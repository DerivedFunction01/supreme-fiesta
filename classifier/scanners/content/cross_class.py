"""Cross-class isolation scanner for ir/fx/cp/cr/eq forms.

Convicts a form whose negations cite another class's exclusive
stems, and allowlists CCIRS."""

from __future__ import annotations

import json
import re
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.files import rel

FORMS_DIR = Path("classifier/forms")
CLASS_PREFIXES: tuple[str, ...] = ("ir", "fx", "cp", "cr", "eq")

# Multi-class forms explicitly allowlisted for combined instruments (CCIRS).
MULTICLASS_ALLOWLIST: dict[str, frozenset[str]] = {
    "fx-gen2-6m-t19-ccirs-combination.json": frozenset({"fx", "ir"}),
    "fx-gen2-f16-ccirs.json": frozenset({"fx", "ir"}),
    "ir-gen2-f16-ccirs.json": frozenset({"ir", "fx"}),
}

# High-signal class-exclusive multi-word stems derived from the domain taxonomy.
CLASS_EXCLUSIVE_STEMS: dict[str, tuple[str, ...]] = {
    "ir": ("interest rate", "interest-rate", "libor", "sofr", "swaption", "basis swap"),
    "fx": ("foreign currency", "foreign exchange", "currency swap", "fx forward", "currency forward"),
    "cp": ("crude oil", "natural gas", "brent", "wti", "commodity swap", "commodity price", "jet fuel"),
    "cr": ("credit default", "cds", "cdx", "credit protection", "credit linked"),
    "eq": ("equity swap", "share repurchase", "capped call", "accelerated share repurchase", "equity forward"),
}


def _form_class(filename: str) -> str | None:
    m = re.match(r"^(ir|fx|cp|cr|eq)[-_]", filename)
    return m.group(1) if m else None


def _extract_negation_phrases(data: dict) -> list[str]:
    leaf = (data.get("pattern") or {}).get("leaf") or {}
    negs = leaf.get("negations") or []
    out: list[str] = []
    for item in negs:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            if isinstance(item.get("phrase"), str):
                out.append(item["phrase"])
            for leg in item.get("legs") or []:
                if isinstance(leg, dict):
                    if isinstance(leg.get("phrase"), str):
                        out.append(leg["phrase"])
                    for term in leg.get("or_series") or []:
                        if isinstance(term, str):
                            out.append(term)
    return out


def scan(root: Path) -> list[Finding]:
    forms_dir = root / FORMS_DIR
    if not forms_dir.is_dir():
        return []
    findings: list[Finding] = []
    for path in sorted(forms_dir.glob("*.json")):
        if "-battery-" in path.name:
            continue
        cls = _form_class(path.name)
        if cls is None:
            continue
        allowed = MULTICLASS_ALLOWLIST.get(path.name, frozenset({cls}))
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        relpath = rel(root, path)
        for phrase in _extract_negation_phrases(data):
            low = " ".join(phrase.lower().split())
            for other_cls in CLASS_PREFIXES:
                if other_cls in allowed:
                    continue
                matched_stem: str | None = None
                for stem in CLASS_EXCLUSIVE_STEMS.get(other_cls, ()):
                    if re.search(rf"\b{re.escape(stem)}\b", low):
                        matched_stem = stem
                        break
                if matched_stem is not None:
                    findings.append(
                        Finding(
                            scanner="cross_class",
                            rule=f"cross-class/{cls}-cites-{other_cls}",
                            path=relpath,
                            line=None,
                            message=(
                                f"form class {cls} negation cites {other_cls}-exclusive "
                                f"stem {matched_stem!r}: {phrase!r}"
                            ),
                        )
                    )
    return findings


SCANNER = Scanner(
    name="cross_class",
    description="enforce class-exclusive isolation across ir/fx/cp/cr/eq forms",
    run=scan,
)
