from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TypedDict


class PaperMetadata(TypedDict, total=False):
    paper_id: str
    title: str
    authors: List[str]
    year: Optional[int]
    venue: str
    citation_count: int
    abstract: str
    url: str
    source: str


class RagDocument(TypedDict, total=False):
    content: str
    source: str
    category: str
    score: float


class WebResult(TypedDict, total=False):
    title: str
    url: str
    content: str
    relevance_score: float
    source: str


class PaperAnalysis(TypedDict, total=False):
    title: str
    method_category: str
    research_problem: str
    core_method: str
    key_contributions: List[str]
    limitations: List[str]
    application_scenarios: List[str]
    relevance_score: float
    recommended_use_in_report: str
    confidence: float
    analysis_backend: str


@dataclass
class ResearchState:
    user_query: str
    research_topic: str = ""
    search_query: str = ""
    focus_areas: List[str] = field(default_factory=list)
    papers: List[PaperMetadata] = field(default_factory=list)
    web_results: List[WebResult] = field(default_factory=list)
    rag_documents: List[RagDocument] = field(default_factory=list)
    paper_analyses: List[PaperAnalysis] = field(default_factory=list)
    final_report_md: str = ""
    final_report_path: str = ""
    status: str = "planning"
    errors: List[str] = field(default_factory=list)
    tool_events: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_query": self.user_query,
            "research_topic": self.research_topic,
            "search_query": self.search_query,
            "focus_areas": self.focus_areas,
            "papers": self.papers,
            "web_results": self.web_results,
            "rag_documents": self.rag_documents,
            "paper_analyses": self.paper_analyses,
            "final_report_path": self.final_report_path,
            "status": self.status,
            "errors": self.errors,
            "tool_events": self.tool_events,
        }
