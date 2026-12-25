"""The five gate validators (spec §7) over the data tree. Each reports
findings by record id; zero findings is the gate form. Validators read
the raw tree so a malformed record is reported, not raised past. Loaders
fail fast on the same rules at load time; this is the standalone gate pass.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache
from pathlib import Path, PurePosixPath

from generator2 import paths
from generator2.records import Refusal, load_dataset
from generator2.stock import arrays, entities, intents, paradigms, tables, templates

CLASS_SCOPES = frozenset({"ir", "fx", "cp", "cr", "eq", "gen"})


@dataclass(frozen=True)
class Finding:
    validator: str
    record: str
    message: str


def _strings(
    node: object, key: str = "", span_text: bool = False
) -> Iterator[tuple[str, str, bool]]:
    """Yield (key, string, is-fixed-span-text) for every string in a JSON
    structure. The third element is true only for the `text` value of an
    entry in a `fixed_spans` list — declared skeleton (spec §4.1), not prose."""
    if isinstance(node, str):
        yield key, node, span_text
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from _strings(v, str(k), span_text and k == "text")
    elif isinstance(node, list):
        for item in node:
            yield from _strings(item, key, key == "fixed_spans")


def _data_files(root: Path) -> list[Path]:
    return paths.dataset_files(root)


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


# --- 7.1 no-bare-literal -------------------------------------------------

_SENTENCE_END = (".", "!", "?")


def _prose_shaped(text: str) -> bool:
    if "{" in text and "}" in text:
        return True
    return len(text) >= 30 and " " in text and text.rstrip().endswith(_SENTENCE_END)


def _literal_allowed(root: Path, path: Path, key: str, span_text: bool = False) -> bool:
    rel = _rel(root, path)
    if rel.startswith("templates/"):
        # A declared fixed span's text is part of the skeleton (spec
        # §4.1); its discipline is the fixity checks, not this scan.
        return span_text or key in {"skeleton", "caption", "heading"}
    if rel.startswith("tables/"):
        return key in {"caption", "heading"}
    if rel.startswith("arrays/"):
        return True  # array entry values are the atomic home
    if rel.startswith("paradigms/"):
        return key == "text"
    if PurePosixPath(rel) == _PRONOUNCEMENTS_REL:
        return key == "title"
    if PurePosixPath(rel) == _POPULATION_REL:
        return key == "name"
    return False


def no_bare_literal(root: Path) -> tuple[Finding, ...]:
    findings = []
    for path in _data_files(root):
        data = load_dataset(path)
        for key, text, span_text in _strings(data):
            if _prose_shaped(text) and not _literal_allowed(root, path, key, span_text):
                findings.append(
                    Finding(
                        "no-bare-literal",
                        _rel(root, path),
                        f"prose-shaped string outside a named atomic "
                        f"home (key {key!r}): {text[:60]!r}",
                    )
                )
    findings.extend(_fixity_findings(root))
    return tuple(findings)


# --- fixity discipline (part of the no-bare-literal validator) ------------

# A skeleton span is a SLOT or FIXED; a fixed span needs a closed-set reason and
# a citation resolving to a checkable source. Subjects, verbs, instruments, amounts,
# and dates are dynamic by default, verbs paradigm slots; GRAMMAR_FRAME licenses none.

# The register's rule ids, enumerated at census S8 (register v20).
REGISTER_RULE_IDS = frozenset(
    {"R-A1"}
    | {f"R-B{i}" for i in range(1, 16)}
    | {f"R-D{i}" for i in range(1, 9)}
    | {f"R-S{i}" for i in range(1, 5)}
)

FUNCTION_WORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "of",
        "to",
        "in",
        "on",
        "for",
        "and",
        "or",
        "with",
        "by",
        "at",
        "from",
        "as",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "not",
        "no",
        "under",
        "per",
        "into",
        "over",
        "after",
        "before",
        "during",
        "between",
        "through",
        "than",
        "then",
        "if",
        "when",
        "its",
        "it",
        "such",
        "other",
    }
)

_PRONOUNCEMENTS_REL = paths.PRONOUNCEMENTS_FILE.relative_to(paths.DATA_DIR)
_POPULATION_REL = paths.POPULATION_FILE.relative_to(paths.DATA_DIR)

_AMOUNT_DATE = re.compile(
    r"\$\s?\d|\b\d{1,3}(?:,\d{3})+\b|\b(?:19|20)\d{2}\b"
    r"|\b(?:January|February|March|April|May|June|July|August|"
    r"September|October|November|December)\b"
)

_MINED_ID_RE = re.compile(r"^T\d+$")
_TOKEN_RE = re.compile(r"[A-Za-z']+")


@cache
def _form_re(form: str) -> re.Pattern[str]:
    """The whole-word pattern for a cited form, compiled once per form."""
    return re.compile(r"\b" + re.escape(form) + r"\b", re.IGNORECASE)


def _contains(form: str, text: str) -> bool:
    return _form_re(form).search(text) is not None


def _citation_resolves(citation: str, pronouncement_ids: set[str]) -> bool:
    kind, _, ident = citation.partition(":")
    if not ident:
        return False
    if kind == "pronouncement":
        return ident in pronouncement_ids
    if kind == "rule":
        return ident in REGISTER_RULE_IDS
    if kind == "mined":
        return bool(_MINED_ID_RE.match(ident)) or "-" in ident
    return kind in {"specimen", "tagger", "grammar"}


def _fixity_findings(root: Path) -> tuple[Finding, ...]:
    findings: list[Finding] = []
    verb_forms: set[str] = set()
    for path in _data_files(root / "paradigms"):
        for raw in load_dataset(path).get("paradigms", []):
            for form in raw.get("forms", {}).values():
                if len(form.get("text", "")) >= 3:
                    verb_forms.add(form["text"])
    instrument_forms: set[str] = set()
    for path in _data_files(root / "entities" / "instruments"):
        for raw in load_dataset(path).get("records", []):
            instrument_forms.add(str(raw.get("head", "")))
            instrument_forms.update(raw.get("surface_forms", []))
    instrument_forms.discard("")
    subject_values: set[str] = set()
    for path in _data_files(root / "arrays"):
        data = load_dataset(path)
        raws = [data] if "array" in data else data.get("arrays", [])
        for raw in raws:
            if str(raw.get("array", "")).startswith(("subjects", "self_reference")):
                for entry in raw.get("entries", []):
                    value = entry.get("value") if isinstance(entry, dict) else entry
                    if value:
                        subject_values.add(str(value))
    for path in _data_files(root / "eras"):
        subject_values.update(load_dataset(path).get("subject_forms", []))
    pronouncement_ids = (
        {
            str(r["id"])
            for r in load_dataset(root / "entities" / "pronouncements.parquet").get(
                "records", []
            )
        }
        if (root / "entities" / "pronouncements.parquet").is_file()
        else set()
    )

    base = root / "templates"
    for path in paths.dataset_files(base):
        scope = path.parent.relative_to(base).as_posix()
        for raw in load_dataset(path).get("records", []):
            rid = f"{scope}/{path.stem}:{raw.get('id')}"
            _, segments = templates.skeleton_segments(str(raw.get("skeleton", "")))
            raw_spans = raw.get("fixed_spans", [])
            undeclared, orphans = templates.tile_fixed_spans(
                segments,
                tuple(str(s.get("text", "")).strip() for s in raw_spans),
            )
            for segment in undeclared:
                findings.append(
                    Finding(
                        "no-bare-literal",
                        rid,
                        f"fixed span {segment!r} carries no fixity declaration (a)",
                    )
                )
            for orphan in orphans:
                findings.append(
                    Finding(
                        "no-bare-literal",
                        rid,
                        f"declared fixed span {orphan!r} does not "
                        "appear in the skeleton (a)",
                    )
                )
            for span in raw_spans:
                text = str(span.get("text", "")).strip()
                reason = str(span.get("reason", ""))
                citation = str(span.get("citation", ""))
                if not _citation_resolves(citation, pronouncement_ids):
                    findings.append(
                        Finding(
                            "no-bare-literal",
                            rid,
                            f"fixity citation {citation!r} does not "
                            "resolve to a checkable source (c)",
                        )
                    )
                if reason == "GRAMMAR_FRAME":
                    tokens = _TOKEN_RE.findall(text.lower())
                    content = [t for t in tokens if t not in FUNCTION_WORDS]
                    if content:
                        findings.append(
                            Finding(
                                "no-bare-literal",
                                rid,
                                f"GRAMMAR_FRAME span licenses no "
                                f"content tokens, carries {content} (b)",
                            )
                        )
                    continue
                # Dynamic categories: licensed only by SPECIMEN_LITERAL
                # or TERM_OF_ART (CAPTION additionally licenses an
                # instrument name — a caption names its table).
                licensed = reason in {"SPECIMEN_LITERAL", "TERM_OF_ART"}
                if not licensed:
                    if any(_contains(f, text) for f in verb_forms):
                        findings.append(
                            Finding(
                                "no-bare-literal",
                                rid,
                                "fixed span carries a conjugated verb "
                                "form: verbs are paradigm slots (b)",
                            )
                        )
                    if any(_contains(f, text) for f in subject_values):
                        findings.append(
                            Finding(
                                "no-bare-literal",
                                rid,
                                "fixed span carries a subject form: "
                                "subjects are dynamic (b)",
                            )
                        )
                    if reason != "CAPTION" and any(
                        _contains(f, text) for f in instrument_forms
                    ):
                        findings.append(
                            Finding(
                                "no-bare-literal",
                                rid,
                                "fixed span carries an instrument form "
                                "beyond its reason's license (b)",
                            )
                        )
                if reason != "SPECIMEN_LITERAL" and _AMOUNT_DATE.search(text):
                    findings.append(
                        Finding(
                            "no-bare-literal",
                            rid,
                            "fixed span carries an amount or date: "
                            "amounts and dates are dynamic (b)",
                        )
                    )
    return tuple(findings)


# --- 7.2 slot-resolution completeness ------------------------------------


def slot_resolution(root: Path) -> tuple[Finding, ...]:
    findings = []
    try:
        template_index = templates.load_templates(root / "templates")
    except Refusal as exc:
        # A record the loader refuses is reported, not raised past:
        # the gate pass names every defect it can reach.
        return (Finding("slot-resolution", "templates", str(exc)),)
    array_index = arrays.load_arrays(root / "arrays")
    paradigm_index = paradigms.load_paradigms(root / "paradigms")
    entity_sets = entities.entity_set_names(root / "entities")
    pattern_index = intents.load_intents(root / "intents").patterns
    for key, record in template_index.items():
        for slot_name, slot in record.slots.items():
            problem = None
            if slot.kind == "array" and slot.source not in array_index:
                problem = f"array {slot.source!r} does not exist"
            elif slot.kind == "entity" and slot.source not in entity_sets:
                problem = f"entity set {slot.source!r} does not exist"
            elif slot.kind == "paradigm":
                lexeme, _, role = slot.source.partition(":")
                if lexeme not in paradigm_index:
                    problem = f"paradigm lexeme {lexeme!r} does not exist"
                elif role and role not in paradigm_index[lexeme].roles:
                    problem = f"paradigm {lexeme!r} has no role {role!r}"
            elif slot.kind == "state" and slot.source not in templates.STATE_FIELDS:
                problem = f"state field {slot.source!r} is not on the schema"
            elif slot.kind == "era" and slot.source not in templates.ERA_FIELDS:
                problem = f"era field {slot.source!r} is not an era value"
            elif slot.kind == "derived" and slot.source not in templates.DERIVATIONS:
                problem = f"derivation {slot.source!r} is not registered"
            elif slot.kind == "list" and slot.source not in pattern_index:
                problem = (
                    f"list slot names pattern {slot.source!r}, which "
                    "is not an intents/patterns record"
                )
            if problem:
                findings.append(
                    Finding("slot-resolution", key, f"slot {slot_name!r}: {problem}")
                )
    for table_id, record in tables.table_records(root / "tables").items():
        if record.header_array not in array_index:
            findings.append(
                Finding(
                    "slot-resolution",
                    f"tables:{table_id}",
                    f"header array {record.header_array!r} does not exist",
                )
            )
    return tuple(findings)


# --- 7.3 attestation completeness -----------------------------------------


def _provenance_ok(raw: dict) -> bool:
    prov = raw.get("provenance") or raw.get("attestation") or {}
    return bool(prov.get("source")) and bool(prov.get("evidence"))


def attestation_completeness(root: Path) -> tuple[Finding, ...]:
    findings = []
    for path in _data_files(root / "entities" / "instruments"):
        for raw in load_dataset(path).get("records", []):
            rid = f"{path.stem}:{raw.get('id')}"
            if path.stem == "generic":
                # A generic record carries NO class; declaring one is
                # a class record filed wrong.
                if raw.get("class"):
                    findings.append(
                        Finding(
                            "attestation",
                            rid,
                            "generic record declares a class: generic forms carry none",
                        )
                    )
                if not raw.get("eras"):
                    findings.append(
                        Finding("attestation", rid, "composition lacks eras")
                    )
            elif not raw.get("class") or not raw.get("eras"):
                findings.append(
                    Finding("attestation", rid, "composition lacks class or eras")
                )
            if not _provenance_ok(raw):
                findings.append(
                    Finding("attestation", rid, "composition lacks attestation")
                )
            for cell in raw.get("compounds", []):
                if not all(
                    cell.get(f)
                    for f in ("modifier", "head", "class", "era", "attestation")
                ) or not _provenance_ok(cell):
                    findings.append(
                        Finding(
                            "attestation",
                            rid,
                            "compound cell lacks one of modifier / head / "
                            "class / era / attestation",
                        )
                    )
    for path in _data_files(root / "paradigms"):
        for raw in load_dataset(path).get("paradigms", []):
            for form_name, form in raw.get("forms", {}).items():
                if not form.get("attestation"):
                    findings.append(
                        Finding(
                            "attestation",
                            f"{raw.get('lexeme')}:{form_name}",
                            "paradigm form lacks attestation",
                        )
                    )
    for path in _data_files(root / "templates"):
        for raw in load_dataset(path).get("records", []):
            if not _provenance_ok(raw):
                findings.append(
                    Finding(
                        "attestation",
                        f"{path.stem}:{raw.get('id')}",
                        "template record lacks provenance",
                    )
                )
    return tuple(findings)


# --- 7.4 name-form validation ----------------------------------------------

_PLUS_JOIN = re.compile(r"[A-Za-z]\+[A-Za-z]")
_B_WRAP = re.compile(r"^b[A-Z][A-Za-z]*b$")


def name_form(root: Path) -> tuple[Finding, ...]:
    findings = []
    for path in _data_files(root):
        for _key, text, _span_text in _strings(load_dataset(path)):
            if _PLUS_JOIN.search(text):
                findings.append(
                    Finding(
                        "name-form",
                        _rel(root, path),
                        f"census damage pattern (+ join) in {text[:60]!r}",
                    )
                )
            for token in text.split():
                if _B_WRAP.match(token.strip(".,;:")):
                    findings.append(
                        Finding(
                            "name-form",
                            _rel(root, path),
                            f"census damage pattern (\\b wrap) in {token!r}",
                        )
                    )
    for override in entities.load_company_overrides(root / "entities" / "companies"):
        from generator2.stock import names

        try:
            member = names.is_population_member(override.name)
        except ImportError:
            findings.append(
                Finding(
                    "name-form",
                    override.name,
                    "registrant population unavailable: override cannot be verified",
                )
            )
            continue
        if not member:
            findings.append(
                Finding(
                    "name-form",
                    override.name,
                    "persona override name is not in the registrant population",
                )
            )
    return tuple(findings)


# --- 7.5 category membership ------------------------------------------------


def category_membership(root: Path) -> tuple[Finding, ...]:
    findings = []
    base = root / "templates"
    for path in paths.dataset_files(base):
        scope = path.parent.relative_to(base).as_posix()
        first = PurePosixPath(scope).parts[0]
        family = path.stem
        for raw in load_dataset(path).get("records", []):
            rid = f"{scope}/{family}:{raw.get('id')}"
            if raw.get("category") != first:
                findings.append(
                    Finding(
                        "category-membership",
                        rid,
                        f"declared category {raw.get('category')!r} "
                        f"disagrees with folder scope {scope!r}",
                    )
                )
            grounds = raw.get("grounds")
            realizes = [str(r) for r in raw.get("realizes", [])]
            if first == "standards" and raw.get("phase") not in templates.PHASES:
                findings.append(
                    Finding(
                        "category-membership",
                        rid,
                        "a standards record carries a phase "
                        "(announcement / pending / adoption / post)",
                    )
                )
            if first == "falsepos" and grounds != "fp-only":
                findings.append(
                    Finding(
                        "category-membership",
                        rid,
                        "a falsepos record's only office is hit mass: "
                        "grounds must be fp-only",
                    )
                )
            if first == "contexts" and grounds != "none":
                findings.append(
                    Finding(
                        "category-membership",
                        rid,
                        "a context record grounds nothing: grounds must be none",
                    )
                )
            if first in CLASS_SCOPES:
                if grounds == "fp-only":
                    findings.append(
                        Finding(
                            "category-membership",
                            rid,
                            "hit-mass mass does not sit in a class scope",
                        )
                    )
                if family == "denials" and not any(
                    r.startswith("NONUSE") for r in realizes
                ):
                    findings.append(
                        Finding(
                            "category-membership",
                            rid,
                            "a denials-family record must realize NONUSE",
                        )
                    )
                if family != "denials" and any(
                    r.startswith("NONUSE") for r in realizes
                ):
                    findings.append(
                        Finding(
                            "category-membership",
                            rid,
                            "non-use statements are the class's denials "
                            "family, nowhere else",
                        )
                    )
                if family == "dedesignation" and not any(
                    r.startswith("DEDESIGNATE") for r in realizes
                ):
                    findings.append(
                        Finding(
                            "category-membership",
                            rid,
                            "the dedesignation family carries the event "
                            "forms only (R-B6)",
                        )
                    )
                if family != "dedesignation" and any(
                    r.startswith("DEDESIGNATE") for r in realizes
                ):
                    findings.append(
                        Finding(
                            "category-membership",
                            rid,
                            "dedesignation event forms live in the "
                            "dedesignation family only; the not-designated "
                            "state lives in positions",
                        )
                    )
    return tuple(findings)


# --- the pass ----------------------------------------------------------------

VALIDATORS = (
    no_bare_literal,
    slot_resolution,
    attestation_completeness,
    name_form,
    category_membership,
)


def validate_all(root: Path | None = None) -> tuple[Finding, ...]:
    """All five validators over the data tree (default: the package's
    own tree). Zero findings is the gate form."""
    base = root if root is not None else paths.DATA_DIR
    findings: list[Finding] = []
    for validator in VALIDATORS:
        findings.extend(validator(base))
    return tuple(findings)


def assert_valid(root: Path | None = None) -> None:
    findings = validate_all(root)
    if findings:
        lines = "\n".join(f"[{f.validator}] {f.record}: {f.message}" for f in findings)
        raise Refusal(f"data tree validation failed:\n{lines}")
