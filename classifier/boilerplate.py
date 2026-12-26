"""Reusable boilerplate sentence classification over per-filing index records.

Tags boilerplate sentences once by reusable semantic class using posting
lookups over the filing's existing token stream and sentence boundaries
(no regex scanning over raw text), so forms can exclude boilerplate classes
consistently instead of duplicating literal negation strings across records.

All patterns are derived generically from accounting disclosure structure:
- hedge_documentation: inception documentation & effectiveness policy prose
- aoci_reclassification_policy: generic AOCI reclassification policy prose
- designation_definition: generic definitional prose for hedge types
- policy_may_use: hypothetical/permissible "may use" policy statements
- equity_comp_plan: stock-based / equity incentive compensation plans
- filing_furniture: table-of-contents, signature-block, and caption prose
- cross_reference_pointer: pointers to other notes, exhibits, or disclosures
- libor_transition: LIBOR fallback / SOFR / ARRC transition disclosure prose
- immaterial_dismissal: immaterial-effect / immaterial-fair-value dismissals
"""

from __future__ import annotations

from typing import Mapping, Sequence

# Reusable boilerplate class -> tuple of token-phrase cues (any cue matching
# inside a sentence marks that sentence with the class label).
BOILERPLATE_CLASSES: dict[str, tuple[tuple[str, ...], ...]] = {
    "hedge_documentation": (
        ("formal", "documentation"),
        ("at", "inception", "for", "all", "hedging"),
        ("hedging", "relationships", "are", "documented"),
        ("assess", "hedge", "effectiveness"),
    ),
    "aoci_reclassification_policy": (
        ("reclassified", "from", "accumulated", "other", "comprehensive", "income"),
        ("amounts", "reclassified", "from", "aoci"),
    ),
    "designation_definition": (
        ("types", "of", "hedge", "accounting"),
        ("cash", "flow", "hedge", "and", "fair", "value", "hedge"),
    ),
    "policy_may_use": (
        ("may", "use", "derivative"),
        ("will", "enter", "into", "forward", "exchange"),
        ("from", "time", "to", "time", "the", "company", "will", "enter"),
        ("may", "enter", "into"),
        ("from", "time", "to", "time", "may"),
        ("retain", "the", "flexibility"),
        ('may', 'periodically', 'enter', 'into'),
    ),
    "equity_comp_plan": (
        ("equity", "plan"),
        ("incentive", "plan"),
        ("equity", "incentive", "plan"),
        ("stock", "option", "plan"),
        ("equity", "awards"),
        ("espp",),
        ("rsu",),
        ("rsus",),
    ),
    "filing_furniture": (
        ("table", "of", "contents"),
        ("pursuant", "to", "the", "requirements", "of", "section"),
        ("signatures",),
    ),
    "cross_reference_pointer": (
        ("for", "further", "information", "see"),
        ("refer", "to", "note"),
        ("incorporated", "by", "reference"),
        ("see", "note"),
    ),
    "libor_transition": (
        ("libor", "fallback"),
        ("alternative", "reference", "rate"),
        ("reference", "rate", "reform"),
        ("sofr", "transition"),
    ),
    "immaterial_dismissal": (
        ("immaterial", "effect"),
        ("immaterial", "fair", "value"),
        ("immaterial", "notional"),
        ("not", "material", "to", "our", "financial"),
    ),
    "accounting_standard_summary": (
        ("this", "fsp", "requires"),
        ("objective", "of", "the", "fsp"),
        ("fsp", "is", "to", "expand"),
        ("is", "intended", "to", "improve", "financial", "reporting"),
        ("this", "update", "clarifies"),
        ("not", "subject", "to", "asu"),
        ("disclosure", "requirements", "for", "derivative", "instruments"),
        ("addresses", "whether", "fas", "133"),
        ("dig", "b36", "addresses"),
    ),
    "fair_value_input_hierarchy": (
        ("observable", "inputs", "include"),
        ("quoted", "market", "prices", "from", "active", "markets"),
    ),
    "stock_comp_net_share": (
        ("net", "share", "settlement", "of"),
        ("related", "to", "net", "share"),
        ("to", "net", "share", "settlement"),
    ),
    "debt_discount_amort": (
        ("of", "debt", "discount", "and"),
    ),
    "equity_offering_program": (
        ("at", "the", "market", "equity", "program"),
        ("at", "the", "market", "offering", "program"),
        ("equity", "distribution", "agreement"),
    ),
    "off_balance_sheet_disclaimer": (
        ("availability", "of", "off", "balance", "sheet"),
        ("aware", "of", "the", "availability", "of", "off", "balance", "sheet"),
    ),
    "risk_factor_non_derivative_policy": (
        ("do", "not", "engage", "in", "commodity", "futures", "trading"),
        ("not", "to", "engage", "in", "commodity", "futures", "trading"),
        ("never", "engaged", "in", "commodity", "futures", "trading"),
    ),
    "cash_flow_statement_line": (
        ("consolidated", "statements", "of", "cash", "flows"),
        ("cash", "flows", "from", "operating", "activities"),
        ("operating", "activities", "changes", "in"),
    ),
    "earnings_per_share_note": (
        ("diluted", "earnings", "per", "share"),
        ("weighted", "average", "shares", "outstanding"),
        ("treasury", "stock", "method"),
        ("anti", "dilutive", "securities"),
    ),
    "litigation_reference": (
        ("the", "complaint", "relates", "to"),
        ("in", "the", "litigation"),
        ("class", "action", "lawsuit"),
        ("damages", "equitable", "relief", "fees"),
        ("were", "of", "poor", "quality"),
    ),
    "credit_agreement_definition": (
        ("shall", "mean", "all", "obligations"),
        ("hedge", "agreements", "means"),
        ("hedging", "agreements", "shall", "mean"),
        ("hedging", "obligations", "of", "any", "person", "means"),
        ("financial", "undertaking", "of", "a", "person", "means"),
        ("interest", "expense", "means", "for", "any", "period"),
        ("specified", "transaction", "means"),
        ("form", "of", "master", "agreement", "dated"),
        ("derivatives", "obligations", "of", "any", "person"),
        ("swap", "agreement", "means"),
        ("hedging", "agreement", "means"),
        ("rate", "protection", "agreement", "means"),
    ),
    "non_use_statement": (
        ("do", "not", "include", "the", "use", "of", "derivative"),
        ("did", "not", "hold", "any", "derivative"),
        ("had", "no", "open", "foreign", "exchange"),
        ("has", "no", "forward", "exchange", "contracts"),
        ("no", "derivative", "instruments", "outstanding"),
        ("does", "not", "expect", "to", "engage"),
        ("have", "any", "outstanding", "derivative"),
        ("other", "foreign", "hedging", "arrangements"),
        ("have", "not", "entered", "into"),
        ('had', 'no', 'interest', 'rate'),
        ('no', 'forward', 'exchange', 'contracts', 'outstanding'),
        ('no', 'foreign', 'exchange', 'contracts', 'outstanding'),
        ('no', 'open', 'foreign', 'exchange', 'contracts'),
        ('do', 'not', 'currently', 'use', 'derivative'),
        ('had', 'no', 'interest', 'rate', 'swaps'),
    ),
    "speculative_trading_disclaimer": (
        ("trading", "or", "other", "speculative", "purposes"),
        ("commodity", "futures", "trading", "or", "hedging"),
        ("instrument", "transactions", "for", "trading"),
    ),
    "cva_dva_valuation_adjustment": (
        ("counterparty", "credit", "risk", "adjustments"),
        ("observed", "in", "the", "credit", "default"),
        ("futures", "contracts", "variation", "margin"),
    ),
    "no_fx_hedging_policy": (
        ("manage", "this", "risk", "due"),
        ("forward", "contracts", "or", "into", "foreign", "currency"),
        ("contracts", "or", "other", "foreign", "hedging"),
    ),
    "derivative_accounting_note": (
        ("for", "derivative", "accounting", "under"),
        ("derivative", "accounting", "under", "asc"),
    ),
    "non_gaap_reconciliation": (
        ("acquisition", "and", "integration", "costs"),
        ("amortization", "of", "prepaid", "lease"),
        ("gains", "losses", "on", "retirement"),
    ),
    "aoci_balance_sheet_line": (
        ("accumulated", "other", "comprehensive", "loss"),
    ),
    "cds_market_indicator_reference": (
        ('credit', 'default', 'swap', 'spread'),
        ('credit', 'default', 'swap', 'rates'),
        ('credit', 'default', 'swap', 'pricing'),
        ('five', 'year', 'credit', 'default', 'swap'),
        ('cds', 'spreads'),
        ('cds', 'spread'),
    ),
    "embedded_derivative_standard_summary": (
        ('hybrid', 'contracts', 'that', 'contain', 'features'),
        ('recognize', 'all', 'free', 'standing', 'and', 'embedded', 'derivative'),
        ('beneficial', 'conversion', 'feature', 'embedded', 'in'),
        ('possesses', 'economic', 'characteristics', 'that', 'are', 'not', 'clearly', 'and', 'closely'),
        ('properly', 'identified', 'all', 'derivative', 'instruments'),
        ('separate', 'accounting', 'for', 'the', 'host', 'contract'),
        ('133', 'applies', 'to', 'derivatives', 'embedded'),
        ('applies', 'to', 'derivatives', 'embedded', 'in', 'other', 'contracts'),
    ),
    "arm_loan_cap_boilerplate": (
        ('interest', 'rate', 'cap', 'with', 'a', 'lifetime', 'cap'),
        ('annual', 'interest', 'rate', 'cap'),
    ),
    "receivables_credit_risk_concentration": (
        ("credit", "risk", "associated", "with", "accounts", "receivable"),
        ("credit", "risk", "associated", "with", "trade", "receivables"),
        ("credit", "risk", "associated", "with", "these", "trade", "receivables"),
        ("credit", "risk", "associated", "with", "its", "customers"),
        ("credit", "risk", "associated", "with", "assets", "sold"),
        ("credit", "risk", "associated", "with", "financial", "instruments", "with", "off", "balance", "sheet"),
        ("credit", "risk", "associated", "with", "a", "particular", "security"),
        ("credit", "risk", "associated", "with", "cash"),
        ("no", "credit", "risk", "associated", "with"),
        ("credit", "risk", "associated", "with", "receivables"),
        ("credit", "risk", "associated", "with", "such", "loans"),
        ("credit", "risk", "exposure", "associated", "with", "these", "commitments"),
    ),
    "equity_line_of_credit_boilerplate": (
        ("home", "equity", "lines", "of", "credit"),
        ("stockholders", "equity"),
        ("shareholders", "equity"),
        ("portfolio", "equity"),
        ("effect", "of", "equity", "income"),
        ("interest", "sensitive", "equity", "securities"),
        ("affect", "equity", "and", "earnings"),
        ("home", "equity", "line", "of", "credit"),
        ("equity", "lines", "of", "credit"),
        ("economic", "value", "of", "equity"),
        ("return", "on", "equity", "and", "assets"),
        ("assets", "liabilities", "and", "stockholders", "equity"),
        ("liabilities", "and", "stockholders", "equity"),
        ("net", "income", "and", "shareholders", "equity"),
    ),
    "isda_swap_definition": (
        ("basis", "swap", "forward", "rate"),
        ("commodity", "swap", "commodity", "option"),
        ("equity", "or", "equity", "index", "swap"),
        ("bond", "option", "interest", "rate", "option"),
        ("cross", "currency", "rate", "swap"),
    ),
    "market_risk_item_heading": (
        ("quantitative", "and", "qualitative", "disclosures", "about", "market", "risk"),
    ),
    "asc815_generic_hedge_rule": (
        ("for", "a", "derivative", "not", "designated", "as", "a", "hedging", "instrument"),
    ),
    "cftc_mandatory_clearing_boilerplate": (
        ("the", "cftc", "currently", "requires", "only", "a", "limited", "class", "of", "swap"),
        ("currently", "swap", "dealers", "major", "swap", "participants", "commodity", "pools"),
        ("cftc", "currently", "requires", "only"),
        ("mandatory", "clearing", "and", "trade", "execution"),
        ("major", "swap", "participants", "commodity", "pools"),
        ("end", "user", "exception", "from", "mandatory", "clearing"),
        ("dodd", "frank", "act", "swap", "clearing"),
    ),
    "credit_commitment_loc_boilerplate": (
        ("standby", "letters", "of", "credit"),
        ("commitments", "to", "extend", "credit"),
        ("unused", "lines", "of", "credit"),
        ("letters", "of", "credit", "and", "financial", "guarantees"),
        ("commercial", "letters", "of", "credit"),
        ("financial", "standby", "letters", "of", "credit"),
        ("unfunded", "loan", "commitments"),
    ),
    "hypothetical_rate_sensitivity_boilerplate": (
        ("hypothetical", "basis", "point"),
        ("100", "basis", "point", "increase"),
        ("100", "basis", "point", "decrease"),
        ("200", "basis", "point", "increase"),
        ("200", "basis", "point", "decrease"),
        ("basis", "point", "change", "in", "interest", "rates"),
        ("while", "we", "anticipate", "that", "adjustable", "rate", "loans"),
        ("derivative", "financial", "instruments", "may", "include"),
    ),
}


def _phrase_positions(postings: Mapping[str, Sequence[int]], phrase: tuple[str, ...]) -> list[int]:
    """Return starting token ordinals where the exact contiguous phrase occurs."""
    if not phrase:
        return []
    first = postings.get(phrase[0])
    if not first:
        return []
    if len(phrase) == 1:
        return list(first)
    sets = [set(postings.get(tok, ())) for tok in phrase[1:]]
    if any(not s for s in sets):
        return []
    hits: list[int] = []
    for pos in first:
        if all((pos + offset) in sets[offset - 1] for offset in range(1, len(phrase))):
            hits.append(pos)
    return hits


def _sentence_index_for_pos(sentence_ends: Sequence[int], pos: int) -> int:
    """Return 0-based sentence ordinal containing token position `pos`."""
    lo, hi = 0, len(sentence_ends) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if pos < sentence_ends[mid]:
            hi = mid
        else:
            lo = mid + 1
    return lo


def tag_boilerplate_sentences(
    index_record: Mapping,
    classes: Mapping[str, tuple[tuple[str, ...], ...]] | None = None,
) -> list[dict]:
    """Classify each boilerplate sentence once across an index record.

    Returns a sorted list of dicts:
        {"sentence_idx": int, "start": int, "end": int, "labels": list[str]}
    """
    postings = index_record.get("postings") or {}
    sentence_ends = index_record.get("sentence_ends") or []
    if not postings or not sentence_ends:
        return []

    spec = BOILERPLATE_CLASSES if classes is None else classes
    by_sentence: dict[int, set[str]] = {}
    for label, phrases in spec.items():
        for phrase in phrases:
            for pos in _phrase_positions(postings, phrase):
                s_idx = _sentence_index_for_pos(sentence_ends, pos)
                if 0 <= s_idx < len(sentence_ends):
                    by_sentence.setdefault(s_idx, set()).add(label)

    out: list[dict] = []
    for s_idx in sorted(by_sentence):
        start = 0 if s_idx == 0 else sentence_ends[s_idx - 1]
        end = sentence_ends[s_idx]
        out.append(
            {
                "sentence_idx": s_idx,
                "start": start,
                "end": end,
                "labels": sorted(by_sentence[s_idx]),
            }
        )
    return out


def boilerplate_sentence_indices(
    index_record: Mapping,
    labels: Sequence[str] | None = None,
    classes: Mapping[str, tuple[tuple[str, ...], ...]] | None = None,
) -> set[int]:
    """Return sentence ordinals carrying any of `labels` (or any boilerplate label)."""
    wanted = set(labels) if labels is not None else None
    hits: set[int] = set()
    for row in tag_boilerplate_sentences(index_record, classes=classes):
        if wanted is None or (wanted.intersection(row["labels"])):
            hits.add(row["sentence_idx"])
    return hits
