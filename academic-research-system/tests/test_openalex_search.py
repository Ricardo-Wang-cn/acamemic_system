import unittest

from src.tools.openalex_search import _normalize_work, _restore_abstract


class OpenAlexSearchTests(unittest.TestCase):
    def test_restore_abstract_from_inverted_index(self):
        self.assertEqual(
            _restore_abstract({"retrieval": [0], "generation": [2], "augmented": [1]}),
            "retrieval augmented generation",
        )

    def test_normalize_work(self):
        paper = _normalize_work(
            {
                "id": "https://openalex.org/W123",
                "display_name": "A Paper",
                "publication_year": 2024,
                "primary_location": {
                    "landing_page_url": "https://doi.org/10.1/test",
                    "source": {"display_name": "Test Journal"},
                },
                "cited_by_count": 12,
                "abstract_inverted_index": {"hello": [0], "world": [1]},
                "authorships": [{"author": {"display_name": "Ada"}}],
            }
        )
        self.assertEqual(paper["paper_id"], "W123")
        self.assertEqual(paper["authors"], ["Ada"])
        self.assertEqual(paper["abstract"], "hello world")
        self.assertEqual(paper["source"], "openalex")
