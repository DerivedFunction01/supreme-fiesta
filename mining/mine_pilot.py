#!/usr/bin/env python3
"""Design-time n-gram mining pilot over held 10-K fixtures.

Reads the edgar-sec renderer fixture store (sqlite: cases + body_blobs,
zstd-compressed HTM bodies), samples N documents stratified across filing
years, strips HTML to text, segments crudely at Item 7 / 7A / 8 headings,
and reports:

  * co-occurrence distance distributions (words) between instrument words
    and anchor lemmas (fair value, notional, designated, outstanding,
    counterparty, risk management);
  * the most frequent 2/3/4-grams within +/-15 words of a derivative
    subject-lemma mention (derivat* / hedg*), split by section.

This is design-time evidence for probe vocabulary and NEAR widths
(QUERY-TREE-PLAN.md, "Design-time mining"). It is not a runtime stage.

Usage:
    python mine_pilot.py --db <fixture.sqlite> --n 60 --out pilot-60.md
Requires: zstandard (present in the edgar-sec venv on this VM).
Re-run at full scale on a venue with --n 1000 (or larger fixture stores).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser

import zstandard

# --------------------------------------------------------------------------
# Vocabulary
# --------------------------------------------------------------------------

SUBJECT_RE = re.compile(r"^(derivat|hedg)")  # derivat*, hedg*
INSTRUMENTS = {
    "swap", "swaps",
    "forward", "forwards",
    "future", "futures",
    "option", "options",
    "cap", "caps",
    "collar", "collars",
}
# anchor name -> token tuple to find (matched on token stream)
ANCHORS = {
    "fair value": ("fair", "value"),
    "notional": ("notional",),
    "designated": ("designated",),
    "outstanding": ("outstanding",),
    "counterparty": ("counterparty",),
    "counterparties": ("counterparties",),
    "risk management": ("risk", "management"),
}
# merged anchor reporting groups
ANCHOR_GROUPS = {
    "fair value": ["fair value"],
    "notional": ["notional"],
    "designated": ["designated"],
    "outstanding": ["outstanding"],
    "counterparty": ["counterparty", "counterparties"],
    "risk management": ["risk management"],
}

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "by",
    "as", "at", "is", "are", "was", "were", "be", "been", "it", "its",
    "we", "our", "us", "this", "that", "these", "those", "with", "from",
    "into", "which", "such", "may", "will", "not", "no", "any", "all",
}

TOKEN_RE = re.compile(r"[a-z][a-z'\-]*")

# Heading patterns searched in stripped text (char offsets). Pilot-crude:
# the LAST occurrence of each item heading is taken as the body heading
# (tables of contents sit early in the document).
HEADING_PATTERNS = {
    "item7": re.compile(
        r"\bitem\s+7\b(?!\s*a\b)|\bmanagement'?s discussion and analysis\b",
        re.IGNORECASE,
    ),
    "item7a": re.compile(
        r"\bitem\s+7a\b|\bquantitative and qualitative disclosures about market risk\b",
        re.IGNORECASE,
    ),
    "item8": re.compile(
        r"\bitem\s+8\b|\bfinancial statements and supplementary data\b",
        re.IGNORECASE,
    ),
}
SECTION_ORDER = ["item7", "item7a", "notes", "other"]
SECTION_LABEL = {
    "item7": "Item 7 (MD&A)",
    "item7a": "Item 7A (market risk)",
    "notes": "Item 8 / notes",
    "other": "other",
}


# --------------------------------------------------------------------------
# HTML -> text
# --------------------------------------------------------------------------

class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(raw: bytes) -> str:
    text = raw.decode("utf-8", errors="replace")
    parser = TextExtractor()
    parser.feed(text)
    return " ".join("".join(parser.parts).split())


# --------------------------------------------------------------------------
# Sampling: stratified across filing years, deterministic
# --------------------------------------------------------------------------

def sample_cases(con: sqlite3.Connection, n: int) -> list[sqlite3.Row]:
    rows = con.execute(
        "SELECT capture_id, target_id, accession, form, filing_date, report_date,"
        " body_sha256, byte_size FROM cases ORDER BY filing_date, accession"
    ).fetchall()
    by_year: dict[str, list] = defaultdict(list)
    for r in rows:
        by_year[(r["filing_date"] or "????")[:4]].append(r)
    years = sorted(by_year)
    total = len(rows)
    # proportional allocation, at least 1 per year, then fix up to exactly n
    alloc = {y: max(1, round(n * len(by_year[y]) / total)) for y in years}
    while sum(alloc.values()) > n:
        y = max((yy for yy in years if alloc[yy] > 1),
                key=lambda yy: alloc[yy] / len(by_year[yy]))
        alloc[y] -= 1
    while sum(alloc.values()) < n:
        y = max(years, key=lambda yy: len(by_year[yy]) - alloc[yy])
        alloc[y] += 1
    picked = []
    for y in years:
        group = by_year[y]
        k = min(alloc[y], len(group))
        step = len(group) / k
        picked.extend(group[int(i * step)] for i in range(k))
    return picked


# --------------------------------------------------------------------------
# Segmentation and tokenisation
# --------------------------------------------------------------------------

def segment_spans(text: str) -> dict[str, tuple[int, int]]:
    """Return {section: (start, end)} char spans using last heading hits."""
    cuts: dict[str, int] = {}
    for name in ("item7", "item7a", "item8"):
        hits = [m.start() for m in HEADING_PATTERNS[name].finditer(text)]
        if hits:
            cuts[name] = hits[-1]
    spans: dict[str, tuple[int, int]] = {}
    bounds = sorted((pos, name) for name, pos in cuts.items())
    prev_pos, prev_name = 0, "other"
    for pos, name in bounds:
        spans[prev_name] = (prev_pos, pos)
        prev_pos, prev_name = pos, name
    spans[prev_name] = (prev_pos, len(text))
    out = {}
    for name, span in spans.items():
        key = "notes" if name == "item8" else name
        if key in out:  # merge duplicate 'other' fragments
            out[key] = (min(out[key][0], span[0]), max(out[key][1], span[1]))
        else:
            out[key] = span
    return out


def tokens_of(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def find_phrase_positions(tokens: list[str], phrase: tuple[str, ...]) -> list[int]:
    k = len(phrase)
    return [i for i in range(len(tokens) - k + 1) if tuple(tokens[i:i + k]) == phrase]


def percentile(sorted_vals: list[int], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    idx = (len(sorted_vals) - 1) * p
    lo, hi = math.floor(idx), math.ceil(idx)
    if lo == hi:
        return float(sorted_vals[int(idx)])
    return sorted_vals[lo] * (hi - idx) + sorted_vals[hi] * (idx - lo)


# --------------------------------------------------------------------------
# Main mining pass
# --------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--out", required=True)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    cases = sample_cases(con, args.n)
    dctx = zstandard.ZstdDecompressor()

    failures: list[dict] = []
    docs_meta: list[dict] = []
    # distances[anchor_group] = list of word distances (nearest anchor per
    # instrument occurrence)
    distances: dict[str, list[int]] = defaultdict(list)
    distances_by_instr: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    # n-grams near subject mentions, per section, per n
    ngrams: dict[str, dict[int, Counter]] = {s: {2: Counter(), 3: Counter(), 4: Counter()} for s in SECTION_ORDER}
    subject_mentions = Counter()
    instrument_mentions = Counter()
    docs_with_subject = 0
    section_token_counts = Counter()
    heading_found = Counter()

    for case in cases:
        meta = {"accession": case["accession"], "filing_date": case["filing_date"],
                "report_date": case["report_date"], "form": case["form"]}
        blob = con.execute(
            "SELECT compressed_body FROM body_blobs WHERE body_sha256 = ?",
            (case["body_sha256"],),
        ).fetchone()
        if blob is None:
            failures.append({**meta, "error": "body blob missing"})
            continue
        try:
            raw = dctx.decompress(blob[0], max_output_size=64 * 1024 * 1024)
        except Exception as exc:  # noqa: BLE001 - pilot records all failures
            failures.append({**meta, "error": f"zstd decompress failed: {exc}"})
            continue
        text = html_to_text(raw)
        if len(text) < 500:
            failures.append({**meta, "error": f"stripped text too short ({len(text)} chars)"})
            continue
        meta["chars"] = len(text)
        docs_meta.append(meta)

        spans = segment_spans(text)
        for sec in spans:
            heading_found[sec] += 1
        doc_has_subject = False

        for sec in SECTION_ORDER:
            if sec not in spans:
                continue
            start, end = spans[sec]
            toks = tokens_of(text[start:end])
            section_token_counts[sec] += len(toks)
            if not toks:
                continue

            subj_pos = [i for i, t in enumerate(toks) if SUBJECT_RE.match(t)]
            instr_pos = [(i, t) for i, t in enumerate(toks) if t in INSTRUMENTS]
            subject_mentions[sec] += len(subj_pos)
            for _, t in instr_pos:
                instrument_mentions[t] += 1
            if subj_pos:
                doc_has_subject = True

            # anchor positions in this section
            anchor_pos: dict[str, list[int]] = {}
            for group, names in ANCHOR_GROUPS.items():
                pos: list[int] = []
                for nm in names:
                    pos.extend(find_phrase_positions(toks, ANCHORS[nm]))
                anchor_pos[group] = sorted(pos)

            # nearest-anchor distance per instrument occurrence (bisect on
            # the sorted anchor positions; section-wide nearest is recorded
            # but the report reads proximity conditionally, see dist_row)
            import bisect

            for i, t in instr_pos:
                for group, plist in anchor_pos.items():
                    if not plist:
                        continue
                    k = bisect.bisect_left(plist, i)
                    cand = [abs(i - plist[j]) for j in (k - 1, k) if 0 <= j < len(plist)]
                    d = min(cand)
                    distances[group].append(d)
                    distances_by_instr[t][group].append(d)

            # n-grams within +/-15 words of a subject mention
            windows: list[tuple[int, int]] = []
            for p in subj_pos:
                windows.append((max(0, p - 15), min(len(toks), p + 16)))
            if windows:
                covered = set()
                for a, b in windows:
                    covered.update(range(a, b))
                for n in (2, 3, 4):
                    for i in range(len(toks) - n + 1):
                        if not all(j in covered for j in range(i, i + n)):
                            continue
                        gram = tuple(toks[i:i + n])
                        if all(w in STOPWORDS for w in gram):
                            continue
                        ngrams[sec][n][gram] += 1

        if doc_has_subject:
            docs_with_subject += 1

    # ------------------------------------------------------------------
    # Report
    # ------------------------------------------------------------------
    def dist_row(group: str, vals: list[int]) -> str:
        # Percentiles are read conditionally: over instrument occurrences
        # whose nearest anchor sits within 100 words. A section-wide nearest
        # anchor mostly measures section length, not proximity structure.
        if not vals:
            return f"| {group} | 0 | – | – | – | – | – | – | – |"
        s = sorted(vals)
        near = [v for v in s if v <= 100]
        within = lambda w: f"{100.0 * sum(1 for v in s if v <= w) / len(s):.0f}%"  # noqa: E731
        if not near:
            return f"| {group} | {len(s)} | 0 | – | – | – | {within(10)} | {within(20)} | {within(25)} |"
        return (
            f"| {group} | {len(s)} | {len(near)} | {percentile(near, 0.25):.0f} "
            f"| {percentile(near, 0.50):.0f} | {percentile(near, 0.75):.0f} | {percentile(near, 0.90):.0f} "
            f"| {within(10)} | {within(20)} | {within(25)} |"
        )

    years = Counter((m["filing_date"] or "????")[:4] for m in docs_meta)
    lines: list[str] = []
    lines.append("# Fixture mining pilot — 60 10-K documents")
    lines.append("")
    lines.append(f"Source store: `fix-renderer-10k-htm/fixture.sqlite` (1,000 cases). "
                 f"Sample: {len(docs_meta)} documents processed, stratified across filing years "
                 f"({min(years)}–{max(years)}); {len(failures)} failed (listed at the end).")
    lines.append("")
    lines.append("Sample by filing year: " + ", ".join(f"{y}:{years[y]}" for y in sorted(years)) + ".")
    lines.append("")
    lines.append(f"Documents with at least one derivative subject-lemma mention "
                 f"(derivat*/hedg*): {docs_with_subject} of {len(docs_meta)}. "
                 f"Total subject mentions: {sum(subject_mentions.values())} "
                 f"(Item 7: {subject_mentions['item7']}, Item 7A: {subject_mentions['item7a']}, "
                 f"notes: {subject_mentions['notes']}, other: {subject_mentions['other']}).")
    lines.append("")
    lines.append("Instrument mentions (all sections): " +
                 ", ".join(f"{t}:{c}" for t, c in instrument_mentions.most_common()) + ".")
    lines.append("")
    lines.append("Section sizes (tokens): " +
                 ", ".join(f"{SECTION_LABEL[s]}: {section_token_counts[s]:,}" for s in SECTION_ORDER) +
                 f". Documents where each heading was located: " +
                 ", ".join(f"{SECTION_LABEL[s]}: {heading_found[s]}" for s in ('item7', 'item7a', 'notes')) + ".")
    lines.append("")
    lines.append("## Co-occurrence distances: instrument word -> nearest anchor (words)")
    lines.append("")
    lines.append("One observation per instrument occurrence that has the anchor anywhere in the "
                 "same section; distance is to the *nearest* anchor occurrence in that section. "
                 "Percentile columns are computed over the occurrences whose nearest anchor is "
                 "within 100 words (the 'n <=100' column) — a section-wide nearest anchor mostly "
                 "measures section length, not proximity. The 'within N' columns are shares of all "
                 "observations, and are the direct NEAR-width evidence.")
    lines.append("")
    lines.append("| anchor | n obs | n <=100 | p25 (<=100) | p50 (<=100) | p75 (<=100) | p90 (<=100) | within 10 | within 20 | within 25 |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for group in ANCHOR_GROUPS:
        lines.append(dist_row(group, distances[group]))
    lines.append("")
    lines.append("Per-instrument medians (p50, conditional on nearest anchor within 100 words) "
                 "for the main instruments:")
    lines.append("")
    lines.append("| instrument | " + " | ".join(ANCHOR_GROUPS) + " |")
    lines.append("|---|" + "---|" * len(ANCHOR_GROUPS))
    for instr in ("swap", "swaps", "forward", "forwards", "option", "options", "cap", "caps"):
        cells = []
        for group in ANCHOR_GROUPS:
            near = sorted(v for v in distances_by_instr[instr][group] if v <= 100)
            cells.append(f"{percentile(near, 0.5):.0f} (n={len(near)})" if near else "–")
        lines.append(f"| {instr} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("Caution on the raw instrument counts: bare `future` and `option(s)` are known "
                 "ambiguous forms (future periods/operations; stock compensation) — their counts "
                 "are vocabulary volume, not derivative evidence, and are exactly the loose forms "
                 "the cascade must rescue with anchors or not at all.")
    lines.append("")
    for sec in SECTION_ORDER:
        lines.append(f"## Top n-grams within 15 words of a derivative mention — {SECTION_LABEL[sec]}")
        lines.append("")
        for n in (2, 3, 4):
            top = ngrams[sec][n].most_common(15 if n < 4 else 10)
            if not top:
                lines.append(f"{n}-grams: none.")
                lines.append("")
                continue
            lines.append(f"{n}-grams: " + "; ".join(f"{' '.join(g)} ({c})" for g, c in top) + ".")
            lines.append("")
    lines.append("## Failures")
    lines.append("")
    if failures:
        for f in failures:
            lines.append(f"- {f['accession']} (filed {f['filing_date']}): {f['error']}")
    else:
        lines.append("None — every sampled body decompressed and stripped to usable text.")
    lines.append("")
    lines.append("Method notes: headings located by regex on stripped text, last occurrence taken "
                 "as the body heading (crude pilot segmentation; TOC hits sit early). Distances are "
                 "within-section only. N-grams are counted over windows of +/-15 words around each "
                 "subject-lemma mention; all-stopword n-grams excluded. Script: `mining/mine_pilot.py`.")
    lines.append("")

    with open(args.out, "w") as fh:
        fh.write("\n".join(lines))
    if args.json_out:
        payload = {
            "docs": docs_meta,
            "failures": failures,
            "distances": {g: sorted(v) for g, v in distances.items()},
            "subject_mentions": dict(subject_mentions),
            "instrument_mentions": dict(instrument_mentions),
            "section_token_counts": dict(section_token_counts),
        }
        with open(args.json_out, "w") as fh:
            json.dump(payload, fh)
    print(f"processed={len(docs_meta)} failures={len(failures)} "
          f"subject_docs={docs_with_subject} subject_mentions={sum(subject_mentions.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
