"""Small local checks for ingestion text helpers."""

import unittest

from ingest.transform import clean_text, split_text


class TransformTests(unittest.TestCase):
    """Check simple cleaning and overlapping splits."""

    def test_clean_text_removes_extra_spacing(self) -> None:
        self.assertEqual(clean_text(" A\t B\n\n\nC "), "A B\n\nC")

    def test_split_text_keeps_overlap(self) -> None:
        chunks = split_text("one two three four five", chunk_size=3, overlap=1)
        self.assertEqual(chunks, ["one two three", "three four five"])
