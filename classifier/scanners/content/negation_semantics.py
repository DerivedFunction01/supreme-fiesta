"""Negation semantics scanner for bare stems, proxies, and boilerplate.

Honors valid auditor exceptions unless denied by auditor_rules.json."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from classifier.scanners.base import Finding, Scanner
from classifier.scanners.files import rel

EXCEPTIONS_PATH = Path("classifier/config/exceptions.json")
AUDITOR_RULES_PATH = Path("classifier/config/auditor_rules.json")
LEDGER_PATH = Path("classifier/rounds/ledger.jsonl")
FORMS_DIR = Path("classifier/forms")
PER_FORM_NEG_CAP = 25

REQUIRED_EXCEPTION_FIELDS = (
    "id",
    "rule_id",
    "form_id",
    "phrase_sha256",
    "scope",
    "reason",
    "cik_count_verified",
    "oos_impact_verified",
    "approved_at_utc",
    "producer_session_id",
    "verifier_session_id",
    "verifier_role",
    "expires_at_round",
)

# Helper / vocabulary / metadata JSON files under classifier/forms/
# that are not executable leaf forms.
_NON_FORM_PREFIXES = ("core-", "defs-", "census")
_NON_FORM_INFIXES = ("-battery-",)

BARE_STEMS: tuple[str, ...] = (
    "we do not have",
    "do not have any",
    "the company does not have",
    "we currently have no",
    "have not entered into any",
    "not have a material effect",
    "not enter into any",
    "we do not hedge",
    "we did not have any",
    "rates would not have had",
    "we do not currently",
    "we currently do not",
    "do not currently expose",
    "the trust is not",
    "we had no such",
)

COVER_PROXY_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bcheckmark\s+if\b", re.I),
    re.compile(r"\bcheck\s+if\s+a\s+smaller\b", re.I),
    re.compile(r"\bsmaller\s+reporting\s+company\b", re.I),
    re.compile(r"\bemerging\s+growth\s+company\b", re.I),
    re.compile(r"\baccelerated\s+filer\b", re.I),
    re.compile(r"\breturn\s+to\s+compliance\s+within\b", re.I),
    re.compile(r"\bis\s+no\s+disclosure\s+of\s+delinquent\b", re.I),
    re.compile(r"\bregulation\s+s\s+b\s+is\s+not\b", re.I),
)

OTC_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bnot\s+listed\s+or\s+traded\s+on\b", re.I),
)

BOILERPLATE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bwhether\s+or\s+not\s+a\s+trial\b", re.I),
    re.compile(r"\bsubject\s+to\s+special\s+rules\s+not\b", re.I),
    re.compile(r"\bbe\s+paid\s+to\s+our\s+directors\b", re.I),
    re.compile(r"\boffering\s+was\s+terminated\s+on\b", re.I),
    re.compile(r"\btransaction\s+fees\s+paid\s+by\s+transferors\b", re.I),
    re.compile(r"\bopen\s+source\s+software\b", re.I),
    re.compile(r"\bfiduciary\s+duty\b", re.I),
    re.compile(r"\bdeferred\s+tax\b", re.I),
    re.compile(r"\baudit\s+committee\b", re.I),
)

DATE_PINNED_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bjune\s+1998\b", re.I),
    re.compile(r"\bin\s+june\b", re.I),
    re.compile(r"\basu\s+2020\s+06\b", re.I),
    re.compile(r"\bfasb\s+issued\s+statement\b", re.I),
)

DERIVATIVE_OBJECT_TERMS: tuple[str, ...] = (
    "derivative",
    "derivatives",
    "swap",
    "swaps",
    "forward",
    "forwards",
    "option",
    "options",
    "futures",
    "collar",
    "collars",
    "cap",
    "caps",
    "floor",
    "floors",
    "swaption",
    "swaptions",
    "warrant",
    "warrants",
    "hedge",
    "hedges",
    "hedging",
    "interest rate",
    "foreign currency",
    "commodity",
    "credit default",
    "notional",
)


def phrase_sha256(phrase: str) -> str:
    """Canonical lowercase-stripped SHA-256 for exception matching."""
    norm = " ".join(phrase.lower().split())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def _current_round(root: Path) -> int:
    ledger = root / LEDGER_PATH
    if not ledger.is_file():
        return 0
    lines = [ln for ln in ledger.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return 0
    try:
        last = json.loads(lines[-1])
        m = re.search(r"(\d+)$", str(last.get("round_id", "")))
        if m:
            return int(m.group(1))
    except (json.JSONDecodeError, ValueError):
        pass
    return len(lines)


def _load_denied_exceptions(root: Path) -> set[tuple[str, str]]:
    """Return {(rule_id, phrase_sha256)} denied by auditor_rules.json."""
    path = root / AUDITOR_RULES_PATH
    if not path.is_file():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return set()
    denied: set[tuple[str, str]] = set()
    for rule in data.get("rules", []):
        if not isinstance(rule, dict):
            continue
        if rule.get("kind") != "exception_denial":
            continue
        if rule.get("enabled", True) is False:
            continue
        rid = str(rule.get("target_rule_id", "") or "")
        ph = str(rule.get("pattern", "") or "").strip().lower()
        if rid or ph:
            denied.add((rid, ph))
    return denied


def _load_approved_exceptions(root: Path) -> set[tuple[str, str, str]]:
    """Return valid non-expired {(rule_id, form_id, phrase_sha256)} exemptions."""
    path = root / EXCEPTIONS_PATH
    if not path.is_file():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return set()
    items = data.get("exceptions", []) if isinstance(data, dict) else []
    if not isinstance(items, list) or len(items) > 25:
        return set()
    denied = _load_denied_exceptions(root)
    cur_round = _current_round(root)
    allowed_roles = {"meta_audit", "auditor", "verifier", "manager"}
    approved: set[tuple[str, str, str]] = set()
    for exc in items:
        if not isinstance(exc, dict):
            continue
        if any(exc.get(field) in (None, "") for field in REQUIRED_EXCEPTION_FIELDS):
            continue
        prod = str(exc.get("producer_session_id", "")).strip()
        ver = str(exc.get("verifier_session_id", "")).strip()
        role = str(exc.get("verifier_role", exc.get("author_role", ""))).strip()
        if not ver or not prod or ver == prod or role not in allowed_roles:
            continue
        exp = exc.get("expires_at_round")
        if not isinstance(exp, int):
            continue
        if cur_round > 0 and (exp < cur_round or exp > cur_round + 20):
            continue
        rid = str(exc.get("rule_id", "")).strip()
        fid = str(exc.get("form_id", "")).strip()
        ph = str(exc.get("phrase_sha256", "")).strip().lower()
        if not (rid and fid and ph):
            continue
        if (rid, ph) in denied or ("", ph) in denied or (rid, "") in denied:
            continue
        approved.add((rid, fid, ph))
    return approved


def _is_helper_record(name: str) -> bool:
    if name.startswith(_NON_FORM_PREFIXES):
        return True
    return any(infix in name for infix in _NON_FORM_INFIXES)


def _has_object_anchor(neg_item: dict, phrase: str) -> bool:
    """True if negation carries an or_series/local_window or object noun."""
    low = phrase.lower()
    if any(term in low for term in DERIVATIVE_OBJECT_TERMS):
        return True
    if neg_item.get("local_window"):
        return True
    for leg in neg_item.get("legs") or []:
        if isinstance(leg, dict) and leg.get("or_series"):
            return True
    return False


def _extract_negation_items(data: dict) -> list[tuple[dict, str]]:
    """Return list of (neg_dict, phrase_str) from pattern.leaf.negations."""
    leaf = (data.get("pattern") or {}).get("leaf") or {}
    negs = leaf.get("negations") or []
    out: list[tuple[dict, str]] = []
    for item in negs:
        if isinstance(item, str):
            out.append(({}, item))
        elif isinstance(item, dict):
            if isinstance(item.get("phrase"), str):
                out.append((item, item["phrase"]))
            for leg in item.get("legs") or []:
                if isinstance(leg, dict):
                    if isinstance(leg.get("phrase"), str):
                        out.append((item, leg["phrase"]))
                    for term in leg.get("or_series") or []:
                        if isinstance(term, str):
                            out.append((item, term))
    return out


def _check_phrase_rules(
    relpath: str,
    form_name: str,
    neg_item: dict,
    phrase: str,
    approved: set[tuple[str, str, str]],
) -> list[Finding]:
    findings: list[Finding] = []
    low = " ".join(phrase.lower().split())
    ph = phrase_sha256(phrase)

    def _emit(rule_id: str, rule_code: str, msg: str) -> None:
        if (rule_id, form_name, ph) in approved:
            return
        findings.append(
            Finding(
                scanner="negation_semantics",
                rule=rule_code,
                path=relpath,
                line=None,
                message=f"{msg}: {phrase!r}",
            )
        )

    if any(low == stem or low.startswith(stem + " ") or stem in low for stem in BARE_STEMS):
        if not _has_object_anchor(neg_item, phrase):
            _emit("NO_GENERIC_STEM", "negation/bare-stem", "bare unanchored verb/denial stem")

    for pat in COVER_PROXY_PATTERNS:
        if pat.search(low):
            _emit("NO_COVER_PROXY", "negation/cover-proxy", "SEC cover-page/filing-proxy chrome")
            break

    for pat in OTC_PATTERNS:
        if pat.search(low):
            _emit("NO_OTC_UNLISTED", "negation/otc-unlisted", "unanchored OTC unlisted exclusion")
            break

    for pat in BOILERPLATE_PATTERNS:
        if pat.search(low):
            _emit("NO_BOILERPLATE_LEAK", "negation/boilerplate-leak", "unrelated boilerplate negation")
            break

    for pat in DATE_PINNED_PATTERNS:
        if pat.search(low):
            _emit("NO_DATE_PINNED_NEG", "negation/date-pinned", "date/ASU-pinned negation")
            break

    return findings


def scan(root: Path) -> list[Finding]:
    forms_dir = root / FORMS_DIR
    if not forms_dir.is_dir():
        return []
    approved = _load_approved_exceptions(root)
    findings: list[Finding] = []
    for path in sorted(forms_dir.glob("*.json")):
        if _is_helper_record(path.name):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            findings.append(
                Finding(
                    scanner="negation_semantics",
                    rule="negation/invalid-json",
                    path=rel(root, path),
                    line=None,
                    message=f"invalid form JSON: {exc}",
                )
            )
            continue
        if not isinstance(data, dict):
            continue
        relpath = rel(root, path)
        status = str(data.get("status", "")).strip()
        leaf = (data.get("pattern") or {}).get("leaf") or {}
        legs = leaf.get("legs") or []
        if status != "inert" and len(legs) == 0:
            findings.append(
                Finding(
                    scanner="negation_semantics",
                    rule="negation/empty-legs",
                    path=relpath,
                    line=None,
                    message=f"non-inert form (status={status!r}) has empty leaf.legs",
                )
            )
        neg_items = _extract_negation_items(data)
        if len(neg_items) > PER_FORM_NEG_CAP:
            findings.append(
                Finding(
                    scanner="negation_semantics",
                    rule="negation/per-form-cap",
                    path=relpath,
                    line=None,
                    message=f"form has {len(neg_items)} flattened negation phrases (cap {PER_FORM_NEG_CAP})",
                )
            )
        for neg_item, phrase in neg_items:
            findings.extend(_check_phrase_rules(relpath, path.name, neg_item, phrase, approved))
    return findings


SCANNER = Scanner(
    name="negation_semantics",
    description="block bare stems, cover proxies, boilerplate leaks, date pins, and empty legs",
    run=scan,
)
