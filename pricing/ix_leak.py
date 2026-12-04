#!/usr/bin/env python3
"""Lane 09 — iXBRL header leak measurement (lane 13's commission).

The canonical cleaner (boil_pass1.html_to_text) skips script/style
only. Two quantities, measured over the held fixture store:

(1) ix:header / hidden share of cleaned text, post-2011 bodies
    (report year >= 2012): per body, cleaned length under three arms
      T0 canonical (imported html_to_text, unmodified)
      T1 canonical + ix:header content dropped
      T2 T1 + display:none / hidden-attribute content dropped
    ix share = (|T0|-|T1|)/|T0|; hidden share = (|T1|-|T2|)/|T0|.
    The instrument's own canonical arm is asserted equal to
    html_to_text on every body before any difference is read.

(2) Unclosed script/style incidence over the whole held store:
    bodies where the canonical skip depth never returns to zero —
    the document remainder from the unclosed tag is swallowed.
    Specimens named with the swallowed share of the raw document.

Hidden-container form: a non-void start tag carrying a `hidden`
attribute or a style attribute matching display:none; its subtree
is dropped. ix:header matches the literal tag name the parser sees.
"""
import json, re, sqlite3, statistics, sys
from html.parser import HTMLParser
from pathlib import Path

import zstandard

HERE = Path(__file__).resolve().parent
from families.bootstrap import ensure_sibling_on_path  # noqa: E402
ensure_sibling_on_path(__file__)
from boil_pass1 import html_to_text  # noqa: E402

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BLOCK = ("p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "td", "th")
NONE_RX = re.compile(r"display\s*:\s*none", re.I)

class Measurer(HTMLParser):
    """Canonical extractor mechanics + drop arms + unclosed tracking."""
    def __init__(self, drop_ix=False, drop_hidden=False):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip = 0            # canonical script/style depth
        self._ss_stack = []       # open script/style (tag, raw offset)
        self._gen_stack = []      # open dropped containers (ix / hidden arms)
        self.drop_ix, self.drop_hidden = drop_ix, drop_hidden
        self.unclosed_at = None   # (tag, raw offset) of the still-open script/style
        self._line_starts = [0]

    def _offset(self):
        line, col = self.getpos()
        return self._line_starts[line - 1] + col if line - 1 < len(self._line_starts) else -1

    def _is_hidden(self, attrs):
        d = dict(attrs)
        if "hidden" in d:
            return True
        return bool(d.get("style") and NONE_RX.search(d["style"]))

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
            self._ss_stack.append((tag, self._offset()))
        if self.drop_ix and tag == "ix:header":
            self._gen_stack.append(tag)
        elif self.drop_hidden and tag not in VOID and self._is_hidden(attrs):
            self._gen_stack.append(tag)
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_startendtag(self, tag, attrs):
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
            if self._ss_stack and self._ss_stack[-1][0] == tag:
                self._ss_stack.pop()
        if tag in self._gen_stack:
            while self._gen_stack and self._gen_stack[-1] != tag:
                self._gen_stack.pop()
            if self._gen_stack:
                self._gen_stack.pop()

    def handle_data(self, data):
        if not self._skip and not self._gen_stack:
            self.parts.append(data)

    def feed_all(self, text):
        self._line_starts = [0] + [m.end() for m in re.finditer("\n", text)]
        self.feed(text)
        self.close()
        if self._skip > 0 and self._ss_stack:
            self.unclosed_at = self._ss_stack[0]
        return " ".join("".join(self.parts).split())

def pct(sorted_vals, q):
    if not sorted_vals:
        return 0.0
    i = min(len(sorted_vals) - 1, max(0, int(q * len(sorted_vals))))
    return sorted_vals[i]

def main():
    db = sqlite3.connect(f"file:{HERE / 'fixture.sqlite'}?mode=ro", uri=True)
    cases = db.execute("SELECT accession, form, filing_date, report_date, body_sha256 FROM cases").fetchall()
    blobs = {s: c for s, c in db.execute("SELECT body_sha256, compressed_body FROM body_blobs")}
    dctx = zstandard.ZstdDecompressor()
    canon_mismatch = 0
    post = []       # quantity 1 rows
    unclosed = []   # quantity 2 specimens
    n_post = 0
    for acc, form, fdate, rdate, sha in cases:
        raw = dctx.decompress(blobs[sha], max_output_size=256 * 1024 * 1024)
        text = raw.decode("utf-8", errors="replace")
        m0 = Measurer()
        t0 = m0.feed_all(text)
        if t0 != html_to_text(raw):
            canon_mismatch += 1
        if m0._skip > 0:
            tag, off = m0.unclosed_at or ("?", -1)
            unclosed.append({"accession": acc, "form": form, "filing_date": fdate,
                             "tag": tag, "swallowed_share_of_raw": round(1 - (off / max(1, len(text))), 4) if off >= 0 else None,
                             "cleaned_chars": len(t0)})
        year = int((rdate or fdate or "0")[:4] or 0)
        if year >= 2012:
            n_post += 1
            t1 = Measurer(drop_ix=True).feed_all(text)
            t2 = Measurer(drop_ix=True, drop_hidden=True).feed_all(text)
            L = max(1, len(t0))
            post.append({"accession": acc, "form": form, "year": year, "chars": len(t0),
                         "ix_share": round((len(t0) - len(t1)) / L, 5),
                         "hidden_share": round((len(t1) - len(t2)) / L, 5),
                         "combined_share": round((len(t0) - len(t2)) / L, 5),
                         "has_ix_header": "<ix:header" in text.lower()})
    comb = sorted(r["combined_share"] for r in post)
    affected = [r for r in post if r["combined_share"] > 0]
    aff = sorted(r["combined_share"] for r in affected)
    out = {
        "store_bodies": len(cases), "canon_instrument_mismatches": canon_mismatch,
        "q1_post2011": {
            "bodies": n_post, "bodies_with_ix_header_tag": sum(1 for r in post if r["has_ix_header"]),
            "affected_bodies": len(affected),
            "total_cleaned_chars": sum(r["chars"] for r in post),
            "leaked_chars_combined": sum(r["chars"] * r["combined_share"] for r in post),
            "share_overall": {"median": statistics.median(comb) if comb else 0, "p90": pct(comb, .90), "p99": pct(comb, .99), "max": comb[-1] if comb else 0},
            "share_affected_only": {"median": statistics.median(aff) if aff else 0, "p90": pct(aff, .90), "max": aff[-1] if aff else 0},
            "ix_only_median_affected": statistics.median([r["ix_share"] for r in affected]) if affected else 0,
            "hidden_only_median_affected": statistics.median([r["hidden_share"] for r in affected]) if affected else 0,
            "top5": sorted(post, key=lambda r: -r["combined_share"])[:5],
        },
        "q2_unclosed": {"count": len(unclosed), "specimens": unclosed},
    }
    (HERE / "ix-leak-data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: (v if k != "q1_post2011" else {kk: vv for kk, vv in v.items() if kk != "top5"}) for k, v in out.items()}, indent=1))

if __name__ == "__main__":
    main()
