import unittest

from src.agents.api_planner import APIPlannerAgent
from src.agents.writer_agent import WriterAgent


class FakeAPIClient:
    model = "deepseek-v4-test"

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def chat(self, messages, **kwargs):
        self.calls.append({"messages": messages, **kwargs})
        return self.responses.pop(0)


class APIAgentTests(unittest.TestCase):
    def test_api_planner_generates_search_plan(self):
        client = FakeAPIClient(
            [
                '{"research_topic":"医学图像分割中的视觉Transformer",'
                '"search_query":"vision transformer medical image segmentation",'
                '"focus_areas":["架构","数据集","局限"]}'
            ]
        )
        planner = APIPlannerAgent(client, allow_fallback=False)
        plan = planner.plan("ViT在医学分割中的应用")
        self.assertEqual(plan["search_query"], "vision transformer medical image segmentation")
        self.assertEqual(planner.last_backend, "api:deepseek-v4-test")
        self.assertEqual(len(client.calls), 1)

    def test_api_planner_repairs_truncated_json_once(self):
        client = FakeAPIClient(
            [
                '{"research_topic":"RAG","search_query":"unterminated',
                '{"research_topic":"RAG","search_query":"retrieval augmented generation",'
                '"focus_areas":["方法","评估","局限"]}',
            ]
        )
        planner = APIPlannerAgent(client, allow_fallback=False, max_tokens=500)
        plan = planner.plan("RAG")
        self.assertEqual(plan["search_query"], "retrieval augmented generation")
        self.assertEqual(len(client.calls), 2)
        self.assertEqual(client.calls[1]["temperature"], 0.0)
        self.assertEqual(client.calls[1]["max_tokens"], 1000)

    def test_api_writer_uses_structured_local_analysis(self):
        markdown = (
            "# 报告\n## 摘要\n内容\n## 研究背景\n内容\n"
            "## 代表性工作分析\n内容\n## 方法对比\n内容\n"
            "## 挑战与未来方向\n内容\n## 参考文献\n内容"
        )
        client = FakeAPIClient([markdown])
        writer = WriterAgent(client, allow_fallback=False)
        report = writer.write(
            "topic",
            [{"title": "Paper", "url": "https://example.test"}],
            [{"title": "Paper", "analysis_backend": "qwen2.5-1.5b-paper-analysis-merged"}],
            [],
            [],
        )
        self.assertIn("## 参考文献", report)
        self.assertEqual(writer.last_backend, "api:deepseek-v4-test")
        sent = client.calls[0]["messages"][1]["content"]
        self.assertIn("qwen2.5-1.5b-paper-analysis-merged", sent)


if __name__ == "__main__":
    unittest.main()
