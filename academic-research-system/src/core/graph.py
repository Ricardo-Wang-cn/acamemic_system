from __future__ import annotations

from src.agents.analysis_agent import AnalysisAgent
from src.agents.api_planner import APIPlannerAgent
from src.agents.orchestrator import OrchestratorAgent
from src.agents.search_agent import SearchAgent
from src.agents.writer_agent import WriterAgent
from src.core.config import AppConfig
from src.models.api_client import OpenAICompatibleClient
from src.rag.vector_store import KnowledgeBase
from src.tools.arxiv_search import ArxivSearchTool
from src.tools.openalex_search import OpenAlexSearchTool
from src.tools.tavily_search import TavilySearchTool


def build_pipeline(config: AppConfig) -> OrchestratorAgent:
    """Build the MVP graph facade; replace internals with LangGraph in v1.1."""
    tools = [
        ArxivSearchTool(
            timeout=config.search.timeout_seconds,
            max_retries=config.search.max_retries,
        ),
        OpenAlexSearchTool(
            timeout=config.search.timeout_seconds,
            max_retries=config.search.max_retries,
        ),
    ]
    if config.search.tavily_api_key:
        tools.append(
            TavilySearchTool(
                api_key=config.search.tavily_api_key,
                timeout=config.search.timeout_seconds,
            )
        )
    search_agent = SearchAgent(tools, config.search.max_results_per_source)
    api_client = OpenAICompatibleClient(
        api_key=config.api.api_key,
        base_url=config.api.base_url,
        model=config.api.model,
        timeout_seconds=config.api.timeout_seconds,
        max_retries=config.api.max_retries,
        retry_backoff_seconds=config.api.retry_backoff_seconds,
    )
    planner_agent = APIPlannerAgent(
        client=api_client,
        enabled=config.api.enabled,
        allow_fallback=config.api.allow_fallback,
        max_tokens=config.api.planner_max_tokens,
        temperature=config.api.temperature,
    )
    analysis_agent = AnalysisAgent(
        model_path=config.model.path,
        enabled=config.model.enabled,
        allow_fallback=config.model.allow_fallback,
        device=config.model.device,
        max_new_tokens=config.model.max_new_tokens,
        temperature=config.model.temperature,
    )
    rag = KnowledgeBase(
        knowledge_base_path=config.rag.knowledge_base_path,
        persist_directory=config.rag.persist_directory,
        embedding_model=config.rag.embedding_model,
        collection_name=config.rag.collection_name,
        backend=config.rag.backend,
        chunk_size=config.rag.chunk_size,
        chunk_overlap=config.rag.chunk_overlap,
    )
    writer_agent = WriterAgent(
        api_client=api_client,
        api_enabled=config.api.enabled,
        allow_fallback=config.api.allow_fallback,
        max_tokens=config.api.writer_max_tokens,
        temperature=config.api.temperature,
    )
    return OrchestratorAgent(
        config, planner_agent, search_agent, analysis_agent, writer_agent, rag
    )
