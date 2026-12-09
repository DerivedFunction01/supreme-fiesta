"""Partition ingest tests: section, paragraph/table-row, and
sentence span sets over held bodies, on the store's token
axis — the levels Stage B scopes by. Furniture (page lines,
the contents run) lands in the furniture set and never in a
section set; script content is not on the axis at all.
"""

from __future__ import annotations

import unittest

from derivative_user.engine.families.bodyread import html_to_text
from derivative_user.engine.families.partitions import (
    FURNITURE,
    PARAGRAPHS,
    SECTION_PREFIX,
    SECTIONS,
    SENTENCES,
    TABLE_ROWS,
    PartitionIndex,
    build_partitions,
)

DOC = "doc-1"

BODY = """
<html><body>
<script>var swaps = "not content";</script>
<p>Table of Contents</p>
<p>Item 1. Business 3</p>
<p>Item 7A. Quantitative Disclosures 45</p>
<p>Note 4. Derivative Instruments 22</p>
<p>Item 1. Business</p>
<p>The Company uses interest rate swaps. Notional amounts are large.</p>
<table>
<tr><td>Swap</td><td>100</td></tr>
<tr><td>Cap</td><td>200</td></tr>
</table>
<p>Item 7A. Quantitative Disclosures</p>
<p>Market risk is discussed here.</p>
<p>Note 3. Derivative Instruments</p>
<p>The swaps are designated as hedges.</p>
<p>12</p>
</body></html>
"""


def tokens_of(body: str) -> list[str]:
    return html_to_text(body).split()


def texts(body: str, spans: frozenset) -> list[str]:
    tokens = tokens_of(body)
    return sorted(" ".join(tokens[start:end]) for _, start, end in spans)


class SectionPartitionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sets = build_partitions(DOC, BODY)

    def test_sections_carry_their_content(self) -> None:
        item1 = self.sets[f"{SECTION_PREFIX}item-1"]
        self.assertEqual(len(item1), 1)
        section_text = texts(BODY, item1)[0]
        self.assertIn("uses interest rate swaps", section_text)
        self.assertIn("Cap", section_text)  # the table stands in Item 1
        self.assertNotIn("Market risk", section_text)

    def test_item_7a_and_note_sections(self) -> None:
        item7a = texts(BODY, self.sets[f"{SECTION_PREFIX}item-7a"])[0]
        self.assertIn("Market risk is discussed here", item7a)
        self.assertNotIn("designated as hedges", item7a)
        note3 = texts(BODY, self.sets[f"{SECTION_PREFIX}note-3"])[0]
        self.assertIn("designated as hedges", note3)

    def test_contents_run_is_furniture_not_sections(self) -> None:
        furniture = texts(BODY, self.sets[FURNITURE])
        self.assertIn("Item 1. Business 3", furniture)
        self.assertIn("Note 4. Derivative Instruments 22", furniture)
        self.assertIn("12", furniture)
        # No Note 4 section exists: the contents listing of it
        # never starts a section.
        self.assertNotIn(f"{SECTION_PREFIX}note-4", self.sets)
        for span_text in texts(BODY, self.sets[SECTIONS]):
            self.assertNotIn("Business 3", span_text)

    def test_script_content_is_off_the_axis(self) -> None:
        for spans in self.sets.values():
            for span_text in texts(BODY, spans):
                self.assertNotIn("not content", span_text)


class TableRowPartitionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sets = build_partitions(DOC, BODY)

    def test_rows_are_their_cells(self) -> None:
        rows = texts(BODY, self.sets[TABLE_ROWS])
        self.assertEqual(rows, ["Cap 200", "Swap 100"])

    def test_no_row_contains_both_rows(self) -> None:
        tokens = tokens_of(BODY)
        for _, start, end in self.sets[TABLE_ROWS]:
            row_text = " ".join(tokens[start:end])
            self.assertFalse("Swap" in row_text and "Cap" in row_text)


class SentencePartitionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sets = build_partitions(DOC, BODY)

    def test_sentences_split_inside_the_block(self) -> None:
        sentences = texts(BODY, self.sets[SENTENCES])
        self.assertIn("The Company uses interest rate swaps.", sentences)
        self.assertIn("Notional amounts are large.", sentences)

    def test_paragraphs_cover_the_blocks(self) -> None:
        paragraphs = texts(BODY, self.sets[PARAGRAPHS])
        self.assertIn(
            "The Company uses interest rate swaps. Notional amounts are large.",
            paragraphs,
        )


class TaglessBodyTests(unittest.TestCase):
    def test_plain_text_is_one_implicit_block(self) -> None:
        sets = build_partitions(DOC, "One sentence here. Another follows it.")
        self.assertEqual(
            texts("One sentence here. Another follows it.", sets[SENTENCES]),
            ["Another follows it.", "One sentence here."],
        )
        self.assertEqual(len(sets[PARAGRAPHS]), 1)


class PartitionIndexTests(unittest.TestCase):
    def test_index_unions_and_names_misses(self) -> None:
        index = PartitionIndex()
        index.add(DOC, BODY)
        index.add("doc-2", "<p>Item 2. Properties</p><p>Land is held.</p>")
        sections = index.sets(SECTIONS)
        self.assertIsNotNone(sections)
        assert sections is not None
        self.assertEqual({doc for doc, _, _ in sections}, {DOC, "doc-2"})
        self.assertIsNone(index.sets(f"{SECTION_PREFIX}item-9"))
        self.assertIn(f"{SECTION_PREFIX}item-2", index.names())


if __name__ == "__main__":
    unittest.main()
