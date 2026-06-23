from __future__ import annotations

from typing import List, Optional

from src.agents.analysis_agent import AnalysisAgent
from src.agents.api_planner import APIPlannerAgent
from src.agents.search_agent import SearchAgent
from src.agents.writer_agent import WriterAgent
from src.core.config import AppConfig
from src.core.state import ResearchState
from src.output.report_generator import save_markdown
from src.rag.vector_store import KnowledgeBase
from src.utils.logger import get_logger


logger = get_logger(__name__)


class OrchestratorAgent:
    """MVP sequential orchestrator with explicit state and failure degradation."""

    def __init__(
        self,
        config: AppConfig,
        planner_agent: APIPlannerAgent,
        search_agent: SearchAgent,
        analysis_agent: AnalysisAgent,
        writer_agent: WriterAgent,
        knowledge_base: KnowledgeBase,
    ) -> None:
        self.config = config
        self.planner_agent = planner_agent
        self.search_agent = search_agent
        self.analysis_agent = analysis_agent
        self.writer_agent = writer_agent
        self.knowledge_base = knowledge_base

    def run(
        self,
        user_query: str,
        offline: bool = False,
        rebuild_index: bool = False,
        search_sources: Optional[List[str]] = None,
    ) -> ResearchState:
        state = ResearchState(user_query=user_query)
        state.status = "planning"
        try:
            plan = self.planner_agent.plan(user_query)
        except Exception as error:
            raise RuntimeError("DeepSeek Planner 失败：{}".format(error)) from error
        topic = plan["research_topic"]
        state.research_topic = topic
        state.search_query = plan["search_query"]
        state.focus_areas = plan["focus_areas"]
        planner_is_api = self.planner_agent.last_backend.startswith("api:")
        state.tool_events.append(
            {
                "tool": "api_orchestrator_plan",
                "status": "success" if planner_is_api else "fallback",
                "backend": self.planner_agent.last_backend,
                "model": self.planner_agent.client.model if planner_is_api else "",
            }
        )
        if self.planner_agent.last_error:
            state.errors.append(
                "API Orchestrator 未调用成功：{}".format(self.planner_agent.last_error)
            )
        try:
            state.status = "retrieving"
            self.knowledge_base.build(rebuild=rebuild_index)
            state.rag_documents = self.knowledge_base.retrieve(
                topic, top_k=self.config.rag.top_k
            )
            state.tool_events.append(
                {
                    "tool": "rag_retrieval",
                    "status": "success",
                    "backend": self.knowledge_base.active_backend,
                    "result_count": len(state.rag_documents),
                }
            )
        except Exception as error:
            state.errors.append("RAG 检索失败：{}".format(error))
            state.tool_events.append(
                {"tool": "rag_retrieval", "status": "failed", "error": str(error)}
            )

        if not offline:
            state.status = "searching"
            enabled_sources = (
                search_sources
                if search_sources is not None
                else ["arxiv_search", "openalex_search"]
            )
            if enabled_sources:
                state.papers = self.search_agent.search(
                    state.search_query, enabled_tools=enabled_sources
                )
                state.web_results = self.search_agent.web_results
            else:
                state.tool_events.append(
                    {
                        "tool": "academic_search",
                        "status": "skipped",
                        "reason": "no search source selected",
                    }
                )
            state.tool_events.extend(self.search_agent.events)
            for event in self.search_agent.events:
                if event.get("status") == "failed":
                    state.errors.append(
                        "搜索工具 {} 失败：{}".format(
                            event.get("tool", "unknown"), event.get("error", "未知错误")
                        )
                    )
            if enabled_sources and not state.papers and not state.web_results:
                state.errors.append("学术搜索未返回论文；报告不会编造文献。")
        else:
            state.tool_events.append(
                {"tool": "academic_search", "status": "skipped", "reason": "offline mode"}
            )

        state.papers = state.papers[: self.config.max_papers_to_analyze]
        state.status = "analyzing"
        for paper in state.papers:
            try:
                analysis = self.analysis_agent.analyze(
                    paper, topic, state.rag_documents
                )
                state.paper_analyses.append(analysis)
            except Exception as error:
                state.errors.append(
                    "论文《{}》分析失败：{}".format(paper.get("title", ""), error)
                )
                if not self.config.model.allow_fallback:
                    raise RuntimeError(
                        "本地 merged Qwen 分析失败：{}".format(error)
                    ) from error
        analysis_backends = sorted(
            {item.get("analysis_backend", "unknown") for item in state.paper_analyses}
        )
        local_success_count = sum(
            item.get("analysis_backend") == "qwen2.5-1.5b-paper-analysis-merged"
            for item in state.paper_analyses
        )
        state.tool_events.append(
            {
                "tool": "local_analysis_model",
                "status": (
                    "success"
                    if local_success_count == len(state.paper_analyses) and local_success_count > 0
                    else "fallback"
                    if state.paper_analyses
                    else "skipped"
                ),
                "model": "qwen2.5-1.5b-paper-analysis-merged",
                "successful_model_calls": local_success_count,
                "total_analyses": len(state.paper_analyses),
                "backends": analysis_backends,
            }
        )
        if state.paper_analyses and local_success_count < len(state.paper_analyses):
            state.errors.append(
                "本地微调模型未完成全部分析：成功调用 {}/{} 次。".format(
                    local_success_count, len(state.paper_analyses)
                )
            )

        state.status = "writing"
        try:
            state.final_report_md = self.writer_agent.write(
                topic,
                state.papers,
                state.paper_analyses,
                state.rag_documents,
                state.errors,
                state.web_results,
            )
        except Exception as error:
            raise RuntimeError("DeepSeek Writer 失败：{}".format(error)) from error
        writer_is_api = self.writer_agent.last_backend.startswith("api:")
        state.tool_events.append(
            {
                "tool": "api_writer",
                "status": "success" if writer_is_api else "fallback",
                "backend": self.writer_agent.last_backend,
                "model": self.writer_agent.api_client.model if writer_is_api else "",
            }
        )
        state.final_report_md = self._append_model_call_evidence(state)
        try:
            path = save_markdown(
                state.final_report_md,
                self.config.output.directory,
                self.config.output.filename,
            )
            state.final_report_path = str(path.resolve())
            state.status = "done"
        except OSError as error:
            state.errors.append("报告写入失败：{}".format(error))
            state.status = "error"
        return state

    @staticmethod
    def _normalize_topic(query: str) -> str:
        return " ".join(query.strip().split())

    @staticmethod
    def _append_model_call_evidence(state: ResearchState) -> str:
        relevant = {
            event.get("tool"): event
            for event in state.tool_events
            if event.get("tool")
            in ("api_orchestrator_plan", "local_analysis_model", "api_writer")
        }
        planner = relevant.get("api_orchestrator_plan", {})
        local = relevant.get("local_analysis_model", {})
        writer = relevant.get("api_writer", {})
        appendix = [
            "## 附录：双模型调用记录",
            "",
            "| 调用阶段 | 目标模型 | 状态 | 实际后端/次数 |",
            "|---|---|---|---|",
            "| 研究规划 | API 模型 | {} | {} |".format(
                planner.get("status", "unknown"), planner.get("backend", "-")
            ),
            "| 论文结构化分析 | 本地 merged Qwen2.5-1.5B | {} | {}/{} 次 |".format(
                local.get("status", "unknown"),
                local.get("successful_model_calls", 0),
                local.get("total_analyses", 0),
            ),
            "| 最终报告生成 | API 模型 | {} | {} |".format(
                writer.get("status", "unknown"), writer.get("backend", "-")
            ),
            "",
            "> 只有状态为 `success` 才表示对应模型在本次运行中被真实调用；"
            "`fallback` 不计入双模型调用成功。",
        ]
        return state.final_report_md.rstrip() + "\n\n" + "\n".join(appendix) + "\n"
