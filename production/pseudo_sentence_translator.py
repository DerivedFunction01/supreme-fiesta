"""PseudoSentenceTranslator: the one presentation contract for sentence forms
(CHECKLIST 11.R10). A sentence form enters only as its input, as data. NEAR
emission (EFTS-facing): the explicit doc-level NEAR form. Index backend
(index-side): exact sentence-scope evaluation over the sentence-ends store."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from production.efts_pure_scorer import (
    EFTSIndex,
    EFTSQuery,
    EFTSRule,
    ELeg,
    ENear,
    EPhrase,
    ESentenceQuery,
    EToken,
)

FY_TOKENS = ("{fy}", "{fy_m1}", "{fy_p1}")
_SCOPE_WINDOWS: dict[str, int | None] = {
    "sent_fy2": 2,
    "sent_fy5": 5,
    "sent_pos": None,
}

_SLACK_BASIS = (
    "NEAR distances are token counts set at the p99 sentence-length bound "
    "(L={L} tokens, measured over 2,904,510 drawn-face sentence units: "
    "median 23, mean 27.4, p90 47, p99 100, p99.9 211, max 733). Any "
    "same-sentence pair inside a <={L}-token sentence is admitted (recall "
    "preserved); cross-sentence pairs within the distance are also "
    "admitted (precision cost). Residual recall risk: leg pairs inside "
    "sentences longer than {L} tokens (1% of sentences). Joins bind token "
    "types, not occurrences: two legs anchored on different occurrences of "
    "the anchor token are admitted, a further widening inside the same "
    "direction."
)

_REFUSAL = (
    "sent_neg sentence-exhaustion guard: the doc dies only if every "
    "anchor-bearing sentence is also a sent_neg-bearing sentence. No "
    "doc-level NEAR form carries exhaustion over sentences; the wrapper "
    "refuses rather than approximates. The nearest doc-level guard "
    "(local_neg token-window span subtraction) is a different constraint "
    "and may be proposed at repricing as a variant, never as this "
    "rule's translation."
)

_OR_SERIES_ANCHOR = "<first token of any or_series phrase>"


class SentenceFormRefused(ValueError):
    """A presented sentence form the translator refuses, with the
    refusal reason carried on the exception."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class PseudoSentenceTranslation:
    """The NEAR emission's output record: the emitted doc-level
    form, or the refusal. Exactly one of the two is set."""

    output: dict[str, Any] | None
    refusal: str | None

    @property
    def translated(self) -> bool:
        return self.output is not None

    def record(self, rule: dict[str, Any]) -> dict[str, Any]:
        """The pair-file record shape: input beside output, with
        the refusal in place of an output when refused."""
        if self.output is not None:
            return {"wrapper_input": rule, "wrapper_output": self.output}
        return {
            "wrapper_input": rule,
            "wrapper_output": None,
            "refusal": self.refusal,
        }


@dataclass(frozen=True)
class SentenceScopeForm:
    """The index backend's compilation of one presented sentence form: the
    document-level positive query, the exact sentence-scope leaf the sentence
    pass applies over its survivors, and the guards carried unchanged."""

    rule_id: str
    risk_class: str
    pos: EFTSQuery
    sentence: ESentenceQuery
    neg: tuple[EFTSQuery, ...] = ()
    local_neg: tuple[EFTSQuery, ...] = ()
    local_neg_win: int = 12
    min_hits: int = 1
    era_max: int | None = None
    tier: str = "standard"


def _leg_from_record(leg: dict[str, Any]) -> ELeg:
    kind = leg["t"]
    if kind == "token":
        return EToken(str(leg["v"]))
    if kind == "phrase":
        return EPhrase(str(leg["v"]))
    if kind == "near":
        return ENear(
            str(leg["left"]),
            str(leg["right"]),
            int(leg["w"]),
            bool(leg.get("ordered", False)),
        )
    raise ValueError(f"unknown leg kind {kind!r} in sentence-form record")


def _query_from_record(query: dict[str, Any]) -> EFTSQuery:
    return EFTSQuery(
        legs=tuple(_leg_from_record(leg) for leg in query.get("legs", [])),
        or_series=tuple(str(item) for item in query.get("or_series", [])),
    )


def _is_fy_token_leg(leg: dict[str, Any]) -> bool:
    return leg["t"] == "token" and leg["v"] in FY_TOKENS


def _is_fy_leg(leg: dict[str, Any]) -> bool:
    if _is_fy_token_leg(leg):
        return True
    return leg["t"] == "near" and (
        leg["left"] in FY_TOKENS or leg["right"] in FY_TOKENS
    )


def _leg_anchor(leg: dict[str, Any]) -> str:
    if leg["t"] == "near":
        return str(leg["left"])
    if leg["t"] == "phrase":
        return str(leg["v"]).split()[0]
    return str(leg["v"])


class PseudoSentenceTranslator:
    """The sole contract for sentence forms. Pure and deterministic: same
    input, same output, no environment read. Its one configuration input is
    L, the sentence-length bound the NEAR distances derive from."""

    def __init__(self, L: int = 100) -> None:
        if L <= 0:
            raise ValueError("L must be a positive token count")
        self.L = L

    # -- shared input handling -------------------------------------

    def _prepare(self, rule: dict[str, Any]) -> tuple[int | None, list]:
        """Validate a presented form and return its sentence window (None for
        the pure co-occurrence scope). A form carrying a sentence-exhaustion
        guard is refused here, so both output paths refuse it identically."""
        if rule.get("sent_neg"):
            raise SentenceFormRefused(_REFUSAL)
        scope = rule["scope"]
        if scope not in _SCOPE_WINDOWS:
            raise ValueError(f"unknown sentence scope {scope!r}")
        legs = rule["pos"]["legs"]
        if not legs:
            raise ValueError("a sentence form carries no legs")
        return _SCOPE_WINDOWS[scope], legs

    # -- the NEAR emission (EFTS-facing) ---------------------------

    def translate(self, rule: dict[str, Any]) -> PseudoSentenceTranslation:
        """Emit the explicit doc-level NEAR form for a presented
        sentence form, or the refusal record."""
        try:
            window, legs_in = self._prepare(rule)
        except SentenceFormRefused as refused:
            return PseudoSentenceTranslation(None, refused.reason)
        L = self.L
        or_series = list(rule["pos"].get("or_series", []))
        anchor_idx = next(i for i, leg in enumerate(legs_in) if not _is_fy_leg(leg))
        anchor = legs_in[anchor_idx]
        at = _leg_anchor(anchor)
        rest = [leg for i, leg in enumerate(legs_in) if i != anchor_idx]
        main = [leg for leg in rest if not _is_fy_leg(leg)]
        fy_group = [leg for leg in rest if _is_fy_leg(leg)]
        out_legs: list[dict[str, Any]] = [dict(anchor, role="anchor")]
        joins: list[dict[str, Any]] = []
        dropped: list[dict[str, Any]] = []
        fy_joins: list[dict[str, Any]] = []
        cooc_live = bool(or_series)

        def emit_cooc_join(la: str, fy_near: bool = False) -> None:
            out_legs.append(
                {
                    "t": "near",
                    "left": la,
                    "right": at,
                    "w": L,
                    "ordered": False,
                    "role": "cooccurrence_join",
                    "for_leg_anchor": la,
                }
            )
            expresses = (
                "same-sentence co-occurrence of this fy-NEAR leg with "
                "the anchor leg (the fy-NEAR leg itself carries verbatim)"
                if fy_near
                else "same-sentence co-occurrence of this leg with the anchor leg"
            )
            joins.append(
                {
                    "form": "NEAR",
                    "left": la,
                    "right": at,
                    "w": L,
                    "ordered": False,
                    "expresses": expresses,
                }
            )

        def emit_retained(leg: dict[str, Any]) -> None:
            nonlocal cooc_live
            out_legs.append(dict(leg, role="leg"))
            cooc_live = True
            la = _leg_anchor(leg)
            if la != at:
                emit_cooc_join(la, fy_near=_is_fy_leg(leg))

        def emit_token(leg: dict[str, Any]) -> None:
            nonlocal cooc_live
            v = leg["v"]
            cooc_live = True
            if v == at:
                dropped.append(
                    {
                        "leg": leg,
                        "reason": "token presence implied by the anchor leg",
                    }
                )
                return
            out_legs.append(
                {
                    "t": "near",
                    "left": v,
                    "right": at,
                    "w": L,
                    "ordered": False,
                    "role": "join_for_token_leg",
                    "for": leg,
                }
            )
            joins.append(
                {
                    "form": "NEAR",
                    "left": v,
                    "right": at,
                    "w": L,
                    "ordered": False,
                    "expresses": "same-sentence co-occurrence of this "
                    "token leg with the anchor leg",
                }
            )

        for leg in main:
            if leg["t"] == "token":
                emit_token(leg)
            else:
                emit_retained(leg)
        for leg in fy_group:
            if _is_fy_token_leg(leg):
                if window is not None:
                    fy_joins.append(leg)
                else:
                    out_legs.append(dict(leg, role="leg"))
            else:
                emit_retained(leg)
        if or_series:
            joins.append(
                {
                    "form": "NEAR",
                    "left": _OR_SERIES_ANCHOR,
                    "right": at,
                    "w": L,
                    "ordered": False,
                    "expresses": "same-sentence co-occurrence of the "
                    "or_series group with the anchor leg",
                }
            )
        for leg in fy_joins:
            w = (window + 1) * L  # type: ignore[operator]
            out_legs.append(
                {
                    "t": "near",
                    "left": leg["v"],
                    "right": at,
                    "w": w,
                    "ordered": False,
                    "role": "fy_window_join",
                }
            )
            joins.append(
                {
                    "form": "NEAR",
                    "left": leg["v"],
                    "right": at,
                    "w": w,
                    "ordered": False,
                    "expresses": f"fiscal-year token within +-{window} "
                    "sentences of the anchor sentence",
                }
            )
        output = {
            "form": "doc_level_near",
            "kind": "pseudo_sentence_level",
            "translation_class": "slack_wider",
            "slack": {
                "direction": "wider",
                "favors": "recall",
                "costs": "precision",
                "basis": _SLACK_BASIS.format(L=L),
            },
            "mechanisms": {
                "cooccurrence_live": cooc_live,
                "fy_window_live": window is not None and bool(fy_joins),
                "fy_window": window if (window is not None and fy_joins) else None,
            },
            "anchor_token": at,
            "legs": out_legs,
            "or_series": or_series,
            "joins": joins,
            "legs_dropped_as_implied": dropped,
            "guards_carried_verbatim": {
                "neg": rule.get("neg", []),
                "local_neg": rule.get("local_neg", []),
                "local_neg_win": rule.get("local_neg_win", 12),
            },
            "min_hits": rule.get("min_hits", 1),
            "era_max": rule.get("era_max"),
        }
        return PseudoSentenceTranslation(output, None)

    def translate_to_rule(self, rule: dict[str, Any]) -> EFTSRule:
        """The NEAR emission as a scorer rule: the emitted legs and
        or_series as the positive query, the guards carried
        verbatim, min_hits and era_max unchanged."""
        translation = self.translate(rule)
        if translation.output is None:
            raise SentenceFormRefused(translation.refusal or "")
        out = translation.output
        guards = out["guards_carried_verbatim"]
        return EFTSRule(
            rule_id=str(rule["id"]),
            risk_class=str(rule["class"]),
            pos=EFTSQuery(
                legs=tuple(_leg_from_record(leg) for leg in out["legs"]),
                or_series=tuple(out["or_series"]),
            ),
            neg=tuple(_query_from_record(q) for q in guards["neg"]),
            tier=str(rule.get("tier", "standard")),
            era_max=out["era_max"],
            min_hits=int(out["min_hits"]),
            local_neg=tuple(_query_from_record(q) for q in guards["local_neg"]),
            local_neg_win=int(guards["local_neg_win"]),
        )

    # -- the index backend (local, exact) --------------------------

    def compile_index_backend(self, rule: dict[str, Any]) -> SentenceScopeForm:
        """Compile a presented sentence form to the scorer's exact
        sentence-scope leaf evaluation: the full positive query at
        document level, then the sentence leaf over its survivors."""
        window, _ = self._prepare(rule)
        pos = _query_from_record(rule["pos"])
        sentence = ESentenceQuery(
            legs=pos.legs, or_series=pos.or_series, fy_window=window
        )
        return SentenceScopeForm(
            rule_id=str(rule["id"]),
            risk_class=str(rule["class"]),
            pos=pos,
            sentence=sentence,
            neg=tuple(_query_from_record(q) for q in rule.get("neg", [])),
            local_neg=tuple(_query_from_record(q) for q in rule.get("local_neg", [])),
            local_neg_win=int(rule.get("local_neg_win", 12)),
            min_hits=int(rule.get("min_hits", 1)),
            era_max=rule.get("era_max"),
            tier=str(rule.get("tier", "standard")),
        )

    def evaluate_index(
        self,
        index: EFTSIndex,
        form: SentenceScopeForm,
        candidate_docs: set[int] | None = None,
    ) -> set[int]:
        """Run a compiled form over an index that holds the texts:
        document-level positive pass, exact sentence pass over the
        survivors, then the carried guards in the scorer's order."""
        pos_docs = index.eval_query(form.pos, candidate_docs=candidate_docs)
        if not pos_docs:
            return set()
        pos_docs = index.eval_sentence_query(form.sentence, pos_docs)
        if not pos_docs:
            return set()
        if form.era_max is not None:
            pos_docs = {d for d in pos_docs if index.meta[d]["fy"] <= form.era_max}
            if not pos_docs:
                return set()
        for nq in form.neg:
            pos_docs -= index.eval_query(nq, candidate_docs=pos_docs)
            if not pos_docs:
                return set()
        if form.local_neg:
            carrier = EFTSRule(
                rule_id=form.rule_id,
                risk_class=form.risk_class,
                pos=form.pos,
                tier=form.tier,
                local_neg=form.local_neg,
                local_neg_win=form.local_neg_win,
            )
            pos_docs = index.eval_span_subtract(
                carrier, pos_docs, window=form.local_neg_win
            )
            if not pos_docs:
                return set()
        if form.min_hits > 1:
            cnts = index.count_primary_leg(form.pos, pos_docs)
            pos_docs = {d for d in pos_docs if cnts.get(d, 0) >= form.min_hits}
        return pos_docs
