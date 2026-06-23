from __future__ import annotations

from datetime import datetime
import json
from typing import Dict, List, Optional

from src.core.state import PaperAnalysis, PaperMetadata, RagDocument, WebResult
from src.models.api_client import OpenAICompatibleClient


class WriterAgent:
    """API report writer with a deterministic, explicitly labelled fallback."""

    def __init__(
        self,
        api_client: Optional[OpenAICompatibleClient] = None,
        api_enabled: bool = True,
        allow_fallback: bool = True,
        max_tokens: int = 4000,
        temperature: float = 0.2,
    ) -> None:
        self.api_client = api_client
        self.api_enabled = api_enabled
        self.allow_fallback = allow_fallback
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.last_backend = "not_invoked"
        self.last_error = ""

    def write(
        self,
        topic: str,
        papers: List[PaperMetadata],
        analyses: List[PaperAnalysis],
        rag_documents: List[RagDocument],
        errors: List[str],
        web_results: Optional[List[WebResult]] = None,
    ) -> str:
        self.last_error = ""
        if self.api_enabled and self.api_client is not None:
            try:
                report = self._write_api(
                    topic, papers, analyses, rag_documents, errors, web_results or []
                )
                self.last_backend = "api:{}".format(self.api_client.model)
                return report
            except Exception as error:
                self.last_error = str(error)
                if not self.allow_fallback:
                    raise
                errors.append("API Writer 未调用成功：{}".format(error))
        self.last_backend = "template_fallback"
        return self._write_template(
            topic, papers, analyses, rag_documents, errors, web_results or []
        )

    def _write_api(
        self,
        topic: str,
        papers: List[PaperMetadata],
        analyses: List[PaperAnalysis],
        rag_documents: List[RagDocument],
        errors: List[str],
        web_results: List[WebResult],
    ) -> str:
        evidence = {
            "topic": topic,
            "papers": papers,
            "local_model_analyses": analyses,
            "rag_context": [
                {
                    "source": item.get("source", ""),
                    "category": item.get("category", ""),
                    "content": item.get("content", "")[:1800],
                }
                for item in rag_documents[:5]
            ],
            "runtime_warnings": errors,
            "web_search_results": web_results,
        }
        content = self.api_client.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "你是学术调研系统的 Writer Agent。只能依据用户提供的检索结果、"
                        "本地模型分析和 RAG 上下文写作，不得补造论文、作者、年份、实验数字或链接。"
                        "输出完整 Markdown，不要使用代码围栏。必须包含：摘要、研究背景、"
                        "代表性工作分析、方法对比表、挑战与未来方向、参考文献。"
                        "保留英文论文标题，正文使用中文；明确区分事实与推断。"
                    ),
                },
                {
                    "role": "user",
                    "content": "请根据以下结构化证据生成报告：\n{}".format(
                        json.dumps(evidence, ensure_ascii=False)
                    ),
                },
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        content = content.strip()
        if content.startswith("```markdown") and content.endswith("```"):
            content = content[len("```markdown") : -3].strip()
        required = ("摘要", "研究背景", "代表性工作", "方法对比", "挑战", "参考文献")
        missing = [section for section in required if section not in content]
        if missing:
            raise ValueError("API report missing sections: {}".format(", ".join(missing)))
        return content + "\n"

    def _write_template(
        self,
        topic: str,
        papers: List[PaperMetadata],
        analyses: List[PaperAnalysis],
        rag_documents: List[RagDocument],
        errors: List[str],
        web_results: List[WebResult],
    ) -> str:
        analysis_by_title = {item.get("title", ""): item for item in analyses}
        lines = [
            "# {}：学术文献调研报告".format(topic),
            "",
            "> 生成时间：{}  \n> 文献数量：{}；分析数量：{}".format(
                datetime.now().strftime("%Y-%m-%d %H:%M"), len(papers), len(analyses)
            ),
            "",
            "## 摘要",
            "",
            self._abstract(topic, papers, analyses),
            "",
            "## 1. 研究背景",
            "",
            self._background(topic, rag_documents),
            "",
            "## 2. 代表性工作分析",
            "",
        ]
        if papers:
            for index, paper in enumerate(papers, 1):
                lines.extend(self._paper_section(index, paper, analysis_by_title.get(paper.get("title", ""))))
        else:
            lines.append("本次未从学术搜索工具获得可验证论文，因此不生成虚构的代表性工作。")
            lines.append("")
        lines.extend(["## 3. 方法对比", "", self._comparison(papers, analysis_by_title), ""])
        if web_results:
            lines.extend(["## 补充网页资料", ""])
            for item in web_results:
                lines.append(
                    "- [{}]({})：{}".format(
                        item.get("title", "网页资料"),
                        item.get("url", ""),
                        item.get("content", "")[:300],
                    )
                )
            lines.append("")
        lines.extend(
            [
                "## 4. 挑战与未来方向",
                "",
                self._future_directions(analyses),
                "",
                "## 5. 参考文献",
                "",
            ]
        )
        if papers:
            for index, paper in enumerate(papers, 1):
                authors = ", ".join(paper.get("authors", [])[:5]) or "作者信息缺失"
                lines.append(
                    "{}. {}. **{}**. {}. [{}]({})".format(
                        index,
                        authors,
                        paper.get("title", "Untitled"),
                        paper.get("year") or "年份未知",
                        paper.get("source", "source"),
                        paper.get("url", ""),
                    )
                )
        else:
            lines.append("暂无可验证参考文献。")
        if errors:
            lines.extend(["", "## 附录：运行告警", ""])
            lines.extend("- {}".format(error) for error in errors)
        lines.extend(
            [
                "",
                "---",
                "",
                "分析后端说明：`qwen2.5-1.5b-paper-analysis-merged` 表示调用本地微调模型；"
                "`rule_based_fallback` 表示模型不可用时的显式兜底，相关结论需人工复核。",
                "报告生成后端：`template_fallback`（API Writer 未成功调用时使用）。",
            ]
        )
        return "\n".join(lines).strip() + "\n"

    def _abstract(
        self, topic: str, papers: List[PaperMetadata], analyses: List[PaperAnalysis]
    ) -> str:
        if not papers:
            return (
                "本报告围绕“{}”执行了多源检索与本地知识库增强，但当前未取得可验证论文。"
                "报告保留检索状态并避免补写未经来源支持的结论。".format(topic)
            )
        categories = sorted(
            {item.get("method_category", "") for item in analyses if item.get("method_category")}
        )
        return (
            "本报告围绕“{}”，综合 arXiv、OpenAlex 搜索结果与本地 RAG 知识库，"
            "筛选 {} 篇文献并完成 {} 篇结构化分析。当前文献涉及{}。"
            "报告从研究问题、核心方法、贡献和局限四个维度进行归纳，并保留来源链接以便复核。"
        ).format(topic, len(papers), len(analyses), "、".join(categories[:5]) or "多类技术路线")

    def _background(self, topic: str, rag_documents: List[RagDocument]) -> str:
        if not rag_documents:
            return "本节聚焦“{}”。本次未检索到本地知识库上下文，背景论述从略。".format(topic)
        sources = "、".join(dict.fromkeys(doc.get("source", "") for doc in rag_documents[:4]))
        return (
            "“{}”需要同时关注问题定义、方法谱系、评价方式与可复现证据。"
            "本报告使用本地知识库中的 {} 作为背景与写作结构参考；这些材料用于增强组织，"
            "不替代原论文证据。"
        ).format(topic, sources)

    def _paper_section(
        self, index: int, paper: PaperMetadata, analysis: Optional[PaperAnalysis]
    ) -> List[str]:
        lines = ["### 2.{} {}".format(index, paper.get("title", "Untitled")), ""]
        if analysis is None:
            lines.extend(["未完成结构化分析。", ""])
            return lines
        lines.extend(
            [
                "- **方法类别**：{}".format(analysis.get("method_category", "未知")),
                "- **研究问题**：{}".format(analysis.get("research_problem", "未知")),
                "- **核心方法**：{}".format(analysis.get("core_method", "未知")),
                "- **主要贡献**：{}".format("；".join(analysis.get("key_contributions", [])) or "未知"),
                "- **局限**：{}".format("；".join(analysis.get("limitations", [])) or "未知"),
                "- **相关度/置信度**：{:.2f} / {:.2f}".format(
                    analysis.get("relevance_score", 0.0), analysis.get("confidence", 0.0)
                ),
                "- **分析后端**：`{}`".format(analysis.get("analysis_backend", "unknown")),
                "",
            ]
        )
        return lines

    def _comparison(
        self, papers: List[PaperMetadata], analyses: Dict[str, PaperAnalysis]
    ) -> str:
        rows = [
            "| 论文 | 年份 | 方法类别 | 核心思想 | 主要优势/贡献 | 局限 |",
            "|---|---:|---|---|---|---|",
        ]
        for paper in papers:
            analysis = analyses.get(paper.get("title", ""), {})
            rows.append(
                "| {} | {} | {} | {} | {} | {} |".format(
                    _cell(paper.get("title", "")),
                    paper.get("year") or "-",
                    _cell(analysis.get("method_category", "未分析")),
                    _cell(analysis.get("core_method", "未分析")),
                    _cell("；".join(analysis.get("key_contributions", [])) or "未分析"),
                    _cell("；".join(analysis.get("limitations", [])) or "未分析"),
                )
            )
        if not papers:
            rows.append("| 暂无可验证论文 | - | - | - | - | - |")
        return "\n".join(rows)

    def _future_directions(self, analyses: List[PaperAnalysis]) -> str:
        limitations = []
        for item in analyses:
            limitations.extend(item.get("limitations", []))
        if not limitations:
            return "由于有效分析结果不足，暂不推断具体未来方向。建议扩展检索词并人工复核原文。"
        selected = list(dict.fromkeys(limitations))[:5]
        return "\n".join(
            ["现有工作的主要挑战可由已识别局限归纳："]
            + ["- {}".format(item) for item in selected]
            + ["- 后续研究应在统一数据集和指标下验证改进，避免跨任务直接比较结果。"]
        )


def _cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")[:240]
