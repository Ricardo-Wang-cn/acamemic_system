import unittest

from src.agents.writer_agent import WriterAgent


class WriterAgentTests(unittest.TestCase):
    def test_writer_contains_required_sections_and_backend(self):
        papers = [
            {
                "title": "Paper A",
                "authors": ["Author"],
                "year": 2024,
                "url": "https://example.test/paper",
                "source": "test",
            }
        ]
        analyses = [
            {
                "title": "Paper A",
                "method_category": "Transformer",
                "research_problem": "Problem",
                "core_method": "Method",
                "key_contributions": ["Contribution"],
                "limitations": ["Limitation"],
                "relevance_score": 0.9,
                "confidence": 0.8,
                "analysis_backend": "qwen2.5-1.5b-paper-analysis-merged",
            }
        ]
        report = WriterAgent().write("Topic", papers, analyses, [], [])
        for section in ("## 摘要", "## 1. 研究背景", "## 3. 方法对比", "## 5. 参考文献"):
            self.assertIn(section, report)
        self.assertIn("qwen2.5-1.5b-paper-analysis-merged", report)


if __name__ == "__main__":
    unittest.main()
