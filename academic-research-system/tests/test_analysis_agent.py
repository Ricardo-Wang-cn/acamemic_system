import json
import tempfile
import unittest
from pathlib import Path

from src.agents.analysis_agent import (
    AnalysisAgent,
    _tokenizer_load_kwargs,
    extract_json,
    normalize_analysis,
)


class AnalysisAgentTests(unittest.TestCase):
    def test_extract_json_from_markdown_fence(self):
        value = extract_json('说明\n```json\n{"method_category":"ViT"}\n```')
        self.assertEqual(value["method_category"], "ViT")

    def test_normalize_analysis_clamps_scores(self):
        value = normalize_analysis(
            {
                "method_category": "ViT",
                "research_problem": "problem",
                "core_method": "method",
                "key_contributions": "contribution",
                "limitations": ["limitation"],
                "application_scenarios": [],
                "relevance_score": 1.5,
                "recommended_use_in_report": "代表工作",
                "confidence": -1,
            },
            "Paper",
        )
        self.assertEqual(value["relevance_score"], 1.0)
        self.assertEqual(value["confidence"], 0.0)
        self.assertEqual(value["key_contributions"], ["contribution"])

    def test_normalize_analysis_coerces_non_string_report_use_to_str(self):
        value = normalize_analysis(
            {
                "method_category": "ViT",
                "research_problem": "problem",
                "core_method": "method",
                "key_contributions": [],
                "limitations": [],
                "application_scenarios": [],
                "relevance_score": 0.5,
                "recommended_use_in_report": {"section": "background"},
                "confidence": 0.5,
            },
            "Paper",
        )
        self.assertIsInstance(value["recommended_use_in_report"], str)

    def test_normalize_analysis_joins_report_use_string_array(self):
        value = normalize_analysis(
            {
                "method_category": "BERT",
                "research_problem": "problem",
                "core_method": "method",
                "key_contributions": [],
                "limitations": [],
                "application_scenarios": [],
                "relevance_score": 0.8,
                "recommended_use_in_report": ["技术背景", "方法对比"],
                "confidence": 0.85,
            },
            "Paper",
        )
        self.assertEqual(value["recommended_use_in_report"], "技术背景；方法对比")

    def test_normalize_analysis_joins_all_scalar_string_arrays(self):
        value = normalize_analysis(
            {
                "method_category": ["classic_paper"],
                "research_problem": ["传统微调需要标注数据"],
                "core_method": ["decoder-only Transformer"],
                "key_contributions": ["展示少样本学习能力"],
                "limitations": ["训练成本高"],
                "application_scenarios": ["文本生成"],
                "relevance_score": 0.7,
                "recommended_use_in_report": ["代表性工作"],
                "confidence": 0.8,
            },
            "Language Models are Few-Shot Learners",
        )
        self.assertEqual(value["method_category"], "classic_paper")
        self.assertEqual(value["research_problem"], "传统微调需要标注数据")
        self.assertEqual(value["core_method"], "decoder-only Transformer")
        self.assertEqual(value["recommended_use_in_report"], "代表性工作")

    def test_normalize_analysis_aliases_relevance_to_query(self):
        """relevance_to_query must be mapped to relevance_score."""
        value = normalize_analysis(
            {
                "method_category": "CV",
                "research_problem": "problem",
                "core_method": "method",
                "key_contributions": ["contribution"],
                "limitations": [],
                "application_scenarios": [],
                "relevance_to_query": 0.85,
                "recommended_use_in_report": "代表工作",
                "confidence": 0.7,
            },
            "Paper",
        )
        self.assertEqual(value["relevance_score"], 0.85)

    def test_normalize_analysis_fills_missing_fields_with_defaults(self):
        """Missing optional fields should get sensible defaults, not crash."""
        value = normalize_analysis(
            {
                "method_category": "NLP",
                "research_problem": "问题",
                "core_method": "方法",
                "recommended_use_in_report": "背景",
                # intentionally missing: key_contributions, limitations,
                # application_scenarios, relevance_score, confidence
            },
            "Paper",
        )
        self.assertEqual(value["key_contributions"], [])
        self.assertEqual(value["limitations"], [])
        self.assertEqual(value["application_scenarios"], [])
        self.assertEqual(value["relevance_score"], 0.5)
        self.assertEqual(value["confidence"], 0.5)

    def test_disabled_model_marks_fallback(self):
        agent = AnalysisAgent("/missing", enabled=False)
        result = agent.analyze(
            {"title": "Vision Transformer", "abstract": "A transformer for image tasks."},
            "vision transformer",
        )
        self.assertEqual(result["analysis_backend"], "rule_based_fallback")

    def test_transformers_5_tokenizer_config_is_compatible_with_4_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "tokenizer_config.json").write_text(
                json.dumps({"extra_special_tokens": ["<|im_start|>"]}),
                encoding="utf-8",
            )
            kwargs = _tokenizer_load_kwargs(directory)
        self.assertEqual(kwargs["extra_special_tokens"], {})


if __name__ == "__main__":
    unittest.main()
