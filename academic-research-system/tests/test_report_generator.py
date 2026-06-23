import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.output.report_generator import save_markdown


class ReportGeneratorTests(unittest.TestCase):
    def test_each_report_uses_a_new_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            first = save_markdown("first", directory, "report.md")
            second = save_markdown("second", directory, "report.md")
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_text(encoding="utf-8"), "first")
            self.assertEqual(second.read_text(encoding="utf-8"), "second")
            self.assertTrue(first.name.startswith("report_"))


if __name__ == "__main__":
    unittest.main()
