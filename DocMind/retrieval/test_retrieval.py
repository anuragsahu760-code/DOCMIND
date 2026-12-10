"""Small local checks for reciprocal rank fusion."""

import unittest

from retrieval.hybrid import reciprocal_rank_fusion


class HybridSearchTests(unittest.TestCase):
    """Check that RRF combines and deduplicates rankings."""

    def test_fusion_promotes_items_seen_in_both_lists(self) -> None:
        lexical = [{"id": "a", "filename": "a.txt", "score": 2},
                   {"id": "b", "filename": "b.txt", "score": 1}]
        semantic = [{"id": "b", "filename": "b.txt", "score": 0.9}]
        results = reciprocal_rank_fusion([lexical, semantic], rrf_k=10)
        self.assertEqual([item["id"] for item in results], ["b", "a"])
