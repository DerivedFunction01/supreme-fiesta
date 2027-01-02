"""Matching: the word lists over the corpus token stream, one pass,
to hit rows in the hit relation's form. The corpus token stream is
the matcher's one consumed stream; no stage here tokenizes corpus
text or re-splits a sentence."""

from __future__ import annotations

import pathlib

from classifier.querytree import trie as trie_mod
from corpus.producer import dag_specs
from corpus.producer import tokenize as tokenize_mod

from . import lists as lists_mod

REGEX_WINDOW_MAX = 8
MATCH_BATCH_ROWS = 64

_CORPUS_STREAM_PATTERN = tokenize_mod.TOKEN_RE
"""The corpus stream pattern: the tokenizer module's compiled
token form, the pattern's one home, registered here under the
corpus stream name."""

if "corpus" not in trie_mod.STREAMS:
    trie_mod.STREAMS["corpus"] = _CORPUS_STREAM_PATTERN
    trie_mod.STREAM_TOKENIZERS["corpus"] = (
        lambda text: (
            [m.group(0).lower()
             for m in _CORPUS_STREAM_PATTERN.finditer(text.lower())],
            [(m.start(), m.end())
             for m in _CORPUS_STREAM_PATTERN.finditer(text.lower())],
        )
    )


def _spans_of(sentences):
    spans = []
    offset = 0
    for sentence in sentences:
        length = len(sentence)
        spans.append((offset, offset + length))
        offset += length
    return spans


class CorpusIndex:
    """The per-run document index over corpus records or parquet parts.

    When built via from_corpus(), stores only part references and
    row-group/row offsets so no whole-corpus record list or sentence
    list copy stands in memory. When built directly from an iterable
    of records, retains references without copying sentence lists."""

    def __init__(self, records=None, *, _part_refs=None, _entries=None,
                 _offsets=None):
        self._records = None
        self._part_refs = _part_refs
        self._entries = _entries
        self._offsets = _offsets
        if records is not None:
            self._records = []
            for record in records:
                self._records.append((record, record["sentences"]))

    @classmethod
    def from_corpus(cls, corpus):
        """Build a reference-and-offset index over verified parquet
        corpus parts without loading or copying sentence lists."""
        import pyarrow.parquet as pq

        part_refs = []
        entries = []
        offsets = {}
        for part, path in corpus.iter_parts():
            part_index = len(part_refs)
            part_refs.append((part, path))
            pq_file = pq.ParquetFile(path)
            for rg_idx in range(pq_file.num_row_groups):
                table = pq_file.read_row_group(
                    rg_idx, columns=["filing_key"]
                )
                for row_idx, filing_key in enumerate(
                    table.column(0).to_pylist()
                ):
                    loc = (part_index, rg_idx, row_idx)
                    entries.append((filing_key, loc))
                    offsets[filing_key] = loc
        return cls(
            None, _part_refs=part_refs, _entries=entries, _offsets=offsets
        )

    @property
    def filing_keys(self):
        if self._entries is not None:
            return [filing_key for filing_key, _ in self._entries]
        return [record["filing_key"] for record, _ in self._records]

    def documents(self):
        """Yield (record, sentences) pairs in corpus order."""
        if self._part_refs is not None:
            import pyarrow.parquet as pq

            for _part, path in self._part_refs:
                pq_file = pq.ParquetFile(path)
                for batch in pq_file.iter_batches(batch_size=MATCH_BATCH_ROWS):
                    for record in batch.to_pylist():
                        yield record, record["sentences"]
            return
        for pair in self._records:
            yield pair

    def sentence_spans(self, filing_key):
        """One document's sentence spans as (start, end) token
        ranges over its concatenated token stream."""
        if self._offsets is not None:
            import pyarrow.parquet as pq

            part_index, rg_idx, row_idx = self._offsets[filing_key]
            _part, path = self._part_refs[part_index]
            pq_file = pq.ParquetFile(path)
            table = pq_file.read_row_group(rg_idx, columns=["sentences"])
            sentences = table.column(0)[row_idx].as_py()
            return _spans_of(sentences)
        for record, sentences in self._records:
            if record["filing_key"] == filing_key:
                return _spans_of(sentences)
        raise KeyError(filing_key)


def _regex_hits(entry, tokens):
    """One regex entry's hits over one sentence's tokens, as
    (start, end) token ranges: at each start, the longest window
    within the bound that fullmatches, if any."""
    hits = []
    if len(tokens) == 0:
        return hits
    single = " " not in entry.text and "\\s" not in entry.text
    if single:
        for index, token in enumerate(tokens):
            if entry.pattern.fullmatch(token):
                hits.append((index, index + 1))
        return hits
    for start in range(len(tokens)):
        best = None
        upper = min(len(tokens), start + REGEX_WINDOW_MAX)
        for end in range(start + 1, upper + 1):
            if entry.pattern.fullmatch(" ".join(tokens[start:end])):
                best = (start, end)
        if best is not None:
            hits.append(best)
    return hits


def _match_document(record, sentences, matcher, list_set, by_id):
    """Match one document's sentences, returning (hit_rows, coverage_row)."""
    hit_rows = []
    sentences_read = 0
    for sentence_index, tokens in enumerate(sentences):
        occurrences = {}
        for entry_id, start, _end in matcher.match(tokens):
            occurrences.setdefault(entry_id, []).append(start)
        for entry in list_set.regex_entries():
            for start, _end in _regex_hits(entry, tokens):
                occurrences.setdefault(entry.entry_id, []).append(start)
        for entry_id, starts in occurrences.items():
            entry = by_id[entry_id]
            hit_rows.append({
                "filing_key": record["filing_key"],
                "accession": record["accession"],
                "cik": record["cik"],
                "fiscal_year": int(record["fiscal_year"]),
                "sentence_index": sentence_index,
                "entry_id": entry_id,
                "token_positions": sorted(set(starts)),
                "slot_assignments": list(entry.slot_assignments),
            })
        sentences_read += 1
    fully_read = (
        sentences_read == len(sentences)
        and bool(record.get("fully_read", True))
    )
    coverage_row = {
        "filing_key": record["filing_key"],
        "accession": record["accession"],
        "cik": record["cik"],
        "fiscal_year": int(record["fiscal_year"]),
        "fully_read": fully_read,
        "sentence_count": len(sentences),
    }
    return hit_rows, coverage_row


def iter_match_batches(source, list_set, batch_size=MATCH_BATCH_ROWS):
    """Yield (hit_batch, coverage_batch, doc_count) per batch without
    holding the whole corpus or hit population in memory. Accepts a
    Corpus (streamed batch-wise from verified parquet parts), a
    CorpusIndex, or any iterable of records."""
    matcher = trie_mod.Matcher("corpus", list_set.trie_patterns())
    by_id = list_set.by_id()

    def _chunks():
        if hasattr(source, "iter_batches"):
            for _part, batch in source.iter_batches(batch_size=batch_size):
                yield [(rec, rec["sentences"]) for rec in batch.to_pylist()]
            return
        pairs = (
            source.documents()
            if isinstance(source, CorpusIndex)
            else ((rec, rec["sentences"]) for rec in source)
        )
        chunk = []
        for pair in pairs:
            chunk.append(pair)
            if len(chunk) >= batch_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk

    for chunk in _chunks():
        hit_batch = []
        coverage_batch = []
        for record, sentences in chunk:
            doc_hits, doc_cov = _match_document(
                record, sentences, matcher, list_set, by_id
            )
            hit_batch.extend(doc_hits)
            coverage_batch.append(doc_cov)
        yield hit_batch, coverage_batch, len(chunk)


def stage_match_to_parquet(source, list_set, staging_dir,
                           batch_size=MATCH_BATCH_ROWS):
    """Match source in batches and stage each batch's hit and coverage
    rows straight to parquet parts under staging_dir. Returns the
    staged part paths and counts; never sorts the whole population in
    memory."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    staging_dir = pathlib.Path(staging_dir)
    hit_dir = staging_dir / "hits"
    cov_dir = staging_dir / "coverage"
    hit_dir.mkdir(parents=True, exist_ok=True)
    cov_dir.mkdir(parents=True, exist_ok=True)
    hit_schema = dag_specs.hit_relation_spec().schema
    cov_schema = dag_specs.coverage_relation_spec().schema
    hit_parts = []
    coverage_parts = []
    doc_total = 0
    hit_total = 0
    cov_total = 0
    for hit_batch, coverage_batch, doc_count in iter_match_batches(
        source, list_set, batch_size=batch_size
    ):
        doc_total += doc_count
        if hit_batch:
            part_path = hit_dir / f"batch-{len(hit_parts):05d}.parquet"
            table = pa.Table.from_pylist(hit_batch, schema=hit_schema)
            pq.write_table(table, part_path)
            hit_parts.append(part_path)
            hit_total += len(hit_batch)
        if coverage_batch:
            part_path = cov_dir / f"batch-{len(coverage_parts):05d}.parquet"
            table = pa.Table.from_pylist(coverage_batch, schema=cov_schema)
            pq.write_table(table, part_path)
            coverage_parts.append(part_path)
            cov_total += len(coverage_batch)
    return {
        "hit_parts": hit_parts,
        "coverage_parts": coverage_parts,
        "documents": doc_total,
        "hit_count": hit_total,
        "coverage_count": cov_total,
    }


def match_index_with_coverage(index, list_set):
    """Every hit row and per-document coverage row over the index,
    sorted by each relation's sort order."""
    matcher = trie_mod.Matcher("corpus", list_set.trie_patterns())
    by_id = list_set.by_id()
    rows = []
    coverage_rows = []
    for record, sentences in index.documents():
        doc_hits, doc_cov = _match_document(
            record, sentences, matcher, list_set, by_id
        )
        rows.extend(doc_hits)
        coverage_rows.append(doc_cov)
    rows.sort(key=lambda row: (
        row["filing_key"], row["sentence_index"], row["entry_id"],
    ))
    coverage_rows.sort(key=lambda row: row["filing_key"])
    return rows, coverage_rows


def match_index(index, list_set):
    """Every hit row over the index, in the hit relation's sort
    order (filing_key, sentence_index, entry_id)."""
    return match_index_with_coverage(index, list_set)[0]


def match_records_with_coverage(records, list_set):
    """Every hit row and coverage row over an iterable of corpus
    records: the per-run index built once, then one-pass match."""
    return match_index_with_coverage(CorpusIndex(records), list_set)


def match_records(records, list_set):
    """Every hit row over an iterable of corpus records: the
    per-run index built once, then the one-pass match."""
    return match_index(CorpusIndex(records), list_set)
