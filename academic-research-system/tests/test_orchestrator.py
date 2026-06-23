import unittest

from src.agents.orchestrator import OrchestratorAgent
from src.core.config import AppConfig


class _Planner:
    last_backend = "api:test"
    last_error = ""
    client = type("Client", (), {"model": "test"})()

    def plan(self, query):
        return {"research_topic": query, "search_query": query, "focus_areas": []}


class _Search:
    events = []
    web_results = []

    def search(self, query, enabled_tools):
        return [{"title": "Paper", "abstract": "Abstract"}]


class _Analysis:
    def analyze(self, paper, topic, rag_documents):
        raise RuntimeError("local model failed")


class _Writer:
    def write(self, *args):
        raise AssertionError("writer must not run after a strict local-model failure")


class _KnowledgeBase:
    active_backend = "test"

    def build(self, rebuild=False):
        return None

    def retrieve(self, topic, top_k=5):
        return []


class OrchestratorTests(unittest.TestCase):
    def test_strict_local_model_failure_is_not_swallowed(self):
        config = AppConfig()
        config.model.allow_fallback = False
        pipeline = OrchestratorAgent(
            config, _Planner(), _Search(), _Analysis(), _Writer(), _KnowledgeBase()
        )
        with self.assertRaisesRegex(RuntimeError, "local model failed"):
            pipeline.run("topic", search_sources=["arxiv_search"])


if __name__ == "__main__":
    unittest.main()
