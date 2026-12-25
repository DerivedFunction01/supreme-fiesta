"""Build the positional inverted index EFTSIndex consumes from the scored frame's
own filing texts (build_index carries the schema). The build also emits the
index-side sentence-ends store (doc_sentence_ends): per document, the token
position at which each sentence ends; index data for the translator's backend."""

from __future__ import annotations

import argparse
import json
import pickle
import sys
from array import array
from pathlib import Path

from production.efts_pure_scorer import DUCK_DB
from production.efts_token_matcher import tokenize_alnum

_TERMINATORS = ".!?"


def _is_token_char(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ("0" <= ch <= "9")


def sentence_ends(text: str) -> array:
    """Sentence end positions in token space: entry i is the token count at which
    sentence i ends. A sentence ends at a terminator ('.', '!', '?') followed by
    whitespace or the text's end; the last entry equals len(tokenize_alnum(text))."""
    ends = array("I")
    count = 0
    in_token = False
    last = len(text) - 1
    for i, ch in enumerate(text):
        if _is_token_char(ch):
            in_token = True
            continue
        if in_token:
            count += 1
            in_token = False
        if ch in _TERMINATORS and (i == last or text[i + 1].isspace()):
            if count and (not ends or ends[-1] != count):
                ends.append(count)
    if in_token:
        count += 1
    if count and (not ends or ends[-1] != count):
        ends.append(count)
    return ends


def build_index(
    rows: list[dict],
    duckdb_path: Path,
    frame_name: str,
    expected_docs: int,
) -> dict:
    """Write one frame's DuckDB hit cache (doc_meta, efts_vocab, index_frame,
    doc_sentence_ends). expected_docs is the frame's declared full size; a
    short build is refused by the cohort guard at load."""
    import duckdb

    if expected_docs < len(rows):
        raise ValueError(
            f"declared full size {expected_docs} is smaller than the "
            f"build's {len(rows)} documents"
        )
    vocab: dict[str, list[tuple[int, array]]] = {}
    meta: list[tuple] = []
    sent_rows: list[tuple[int, bytes]] = []
    for doc_idx, row in enumerate(rows):
        tokens = tokenize_alnum(str(row["text"]))
        sent_rows.append((doc_idx, sentence_ends(str(row["text"])).tobytes()))
        meta.append(
            (
                doc_idx,
                str(row["doc_id"]),
                int(row["cik"]),
                int(row["fy"]),
                str(row["era"]),
                str(row["accession"]),
            )
        )
        per_tok: dict[str, array] = {}
        for pos, tok in enumerate(tokens):
            per_tok.setdefault(tok, array("I")).append(pos)
        for tok, positions in per_tok.items():
            vocab.setdefault(tok, []).append((doc_idx, positions))

    duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(duckdb_path))
    try:
        con.execute("DROP TABLE IF EXISTS doc_meta")
        con.execute("DROP TABLE IF EXISTS efts_vocab")
        con.execute("DROP TABLE IF EXISTS index_frame")
        con.execute("DROP TABLE IF EXISTS doc_sentence_ends")
        con.execute(
            "CREATE TABLE doc_meta (doc_idx INTEGER, doc_id VARCHAR, "
            "cik BIGINT, fy INTEGER, era VARCHAR, accession VARCHAR)"
        )
        con.execute(
            "CREATE TABLE efts_vocab (token VARCHAR, doc_idxs BLOB, pos_blobs BLOB)"
        )
        con.execute(
            "CREATE TABLE index_frame (frame_name VARCHAR, expected_docs INTEGER)"
        )
        con.execute("CREATE TABLE doc_sentence_ends (doc_idx INTEGER, ends BLOB)")
        con.executemany("INSERT INTO doc_meta VALUES (?, ?, ?, ?, ?, ?)", meta)
        con.executemany("INSERT INTO doc_sentence_ends VALUES (?, ?)", sent_rows)
        vocab_rows = []
        for tok in sorted(vocab):
            entries = vocab[tok]
            doc_idxs = array("I", [d for d, _ in entries])
            pos_blobs = pickle.dumps([p.tobytes() for _, p in entries])
            vocab_rows.append((tok, doc_idxs.tobytes(), pos_blobs))
        con.executemany("INSERT INTO efts_vocab VALUES (?, ?, ?)", vocab_rows)
        con.execute(
            "INSERT INTO index_frame VALUES (?, ?)", [frame_name, expected_docs]
        )
    finally:
        con.close()

    return {
        "frame_name": frame_name,
        "expected_docs": expected_docs,
        "n_docs": len(rows),
        "vocab_tokens": len(vocab),
        "sentence_docs": len(sent_rows),
        "duckdb_path": str(duckdb_path),
    }


def _load_manifest(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if "text" not in row:
            row["text"] = Path(row["text_path"]).read_text(
                encoding="utf-8", errors="replace"
            )
        rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build an EFTS positional index with its "
        "index-side sentence-ends store."
    )
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--frame-name", required=True)
    ap.add_argument("--expected-docs", type=int, default=None)
    ap.add_argument("--out", type=Path, default=DUCK_DB)
    args = ap.parse_args(argv)
    rows = _load_manifest(args.manifest)
    expected = args.expected_docs if args.expected_docs is not None else len(rows)
    summary = build_index(rows, args.out, args.frame_name, expected)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
