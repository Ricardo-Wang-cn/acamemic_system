import tempfile
import unittest
from pathlib import Path

from src.rag.embedding import _resolve_local_snapshot


class EmbeddingTests(unittest.TestCase):
    def test_explicit_local_model_path_never_uses_hub(self):
        with tempfile.TemporaryDirectory() as directory:
            expected = Path(directory).resolve()
            self.assertEqual(_resolve_local_snapshot(directory), expected)


if __name__ == "__main__":
    unittest.main()
