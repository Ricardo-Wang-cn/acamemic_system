import unittest

from src.agents.search_agent import SearchAgent


class FakeTool:
    def __init__(self, name, papers):
        self.name = name
        self.papers = papers
        self.call_count = 0

    def search(self, query, max_results):
        self.call_count += 1
        return self.papers[:max_results]


class BrokenTool:
    name = "broken"

    def search(self, query, max_results):
        raise RuntimeError("expected failure")


class SearchAgentTests(unittest.TestCase):
    def test_only_selected_tools_are_called(self):
        arxiv = FakeTool("arxiv_search", [])
        openalex = FakeTool("openalex_search", [])
        tavily = FakeTool("tavily_search", [])
        agent = SearchAgent([arxiv, openalex, tavily])
        agent.search("topic", enabled_tools=["arxiv_search"])
        self.assertEqual(arxiv.call_count, 1)
        self.assertEqual(openalex.call_count, 0)
        self.assertEqual(tavily.call_count, 0)

    def test_empty_selection_calls_no_tools(self):
        arxiv = FakeTool("arxiv_search", [])
        agent = SearchAgent([arxiv])
        agent.search("topic", enabled_tools=[])
        self.assertEqual(arxiv.call_count, 0)

    def test_search_agent_deduplicates_and_degrades(self):
        short = {
            "title": "Attention Is All You Need",
            "abstract": "short",
            "source": "arxiv",
            "citation_count": 0,
        }
        rich = {
            "title": "Attention Is All You Need",
            "abstract": "a much richer abstract",
            "source": "openalex",
            "citation_count": 100,
        }
        agent = SearchAgent([FakeTool("a", [short]), FakeTool("b", [rich]), BrokenTool()])
        result = agent.search("transformer")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["source"], "openalex")
        self.assertTrue(any(event["status"] == "failed" for event in agent.events))


if __name__ == "__main__":
    unittest.main()
