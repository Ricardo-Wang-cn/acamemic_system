import unittest
from pathlib import Path

from src.rag.document_loader import KnowledgeDocumentLoader, chunk_text


class DocumentLoaderTests(unittest.TestCase):
    def test_chunk_text_has_overlap(self):
        text = "段落内容。" * 500
        chunks = list(chunk_text(text, chunk_size=100, overlap=20))
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(chunks))

    def test_load_seed_knowledge_base(self):
        root = Path(__file__).resolve().parents[2] / "data" / "knowledge_base"
        chunks = KnowledgeDocumentLoader(str(root), chunk_size=500, overlap=100).load()
        self.assertGreaterEqual(len(chunks), 18)
        self.assertTrue(any(item.source == "papers/05_vit.md" for item in chunks))


if __name__ == "__main__":
    unittest.main()
