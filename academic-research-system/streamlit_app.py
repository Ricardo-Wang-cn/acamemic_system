from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import streamlit as st

from src.core.config import AppConfig
from src.core.graph import build_pipeline


st.set_page_config(
    page_title="Multi-Agent 学术文献调研系统",
    page_icon=None,
    layout="wide",
)


@st.cache_resource(show_spinner="正在初始化 Agent 流水线……")
def load_pipeline():
    """Create the pipeline once; the local model itself remains lazily loaded."""
    config = AppConfig.load()
    return config, build_pipeline(config)


def configure_pipeline(
    config: AppConfig,
    pipeline: Any,
    max_papers: int,
    strict_api: bool,
    strict_local_model: bool,
) -> None:
    config.max_papers_to_analyze = max_papers
    config.api.allow_fallback = not strict_api
    config.model.allow_fallback = not strict_local_model
    pipeline.planner_agent.allow_fallback = not strict_api
    pipeline.writer_agent.allow_fallback = not strict_api
    pipeline.analysis_agent.allow_fallback = not strict_local_model


def event_rows(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows = []
    for event in events:
        details = []
        for key in (
            "backend",
            "model",
            "result_count",
            "successful_model_calls",
            "total_analyses",
            "reason",
            "error",
        ):
            value = event.get(key)
            if value not in (None, "", []):
                details.append("{}={}".format(key, value))
        rows.append(
            {
                "阶段/工具": event.get("tool", "unknown"),
                "状态": event.get("status", "unknown"),
                "详情": "；".join(details),
            }
        )
    return rows


def paper_rows(papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [
        {
            "标题": paper.get("title", ""),
            "作者": ", ".join(paper.get("authors", [])[:4]),
            "年份": paper.get("year") or "",
            "来源": paper.get("source", ""),
            "引用数": paper.get("citation_count", 0),
            "链接": paper.get("url", ""),
        }
        for paper in papers
    ]


def render_sidebar(config: AppConfig):
    st.sidebar.header("运行设置")
    max_papers = st.sidebar.slider("最多分析论文数", 1, 10, config.max_papers_to_analyze)
    st.sidebar.subheader("搜索工具")
    use_arxiv = st.sidebar.checkbox("启用 arXiv 搜索", value=False)
    use_openalex = st.sidebar.checkbox(
        "启用 OpenAlex 搜索", value=False
    )
    use_tavily = st.sidebar.checkbox(
        "启用 Tavily 通用联网搜索",
        value=False,
        disabled=not bool(config.search.tavily_api_key),
        help="需要在 .env 中配置 TAVILY_API_KEY",
    )
    if not config.search.tavily_api_key:
        st.sidebar.caption("Tavily 未配置 Key，当前不可选。")
    st.sidebar.caption("未勾选的搜索工具不会产生任何请求；这些开关不影响 DeepSeek 模型调用。")
    search_sources = []
    if use_arxiv:
        search_sources.append("arxiv_search")
    if use_openalex:
        search_sources.append("openalex_search")
    if use_tavily:
        search_sources.append("tavily_search")

    strict_api = st.sidebar.checkbox(
        "严格要求 API 模型成功", value=False, help="失败时不使用确定性规划和模板报告降级"
    )
    strict_local = st.sidebar.checkbox(
        "严格要求本地模型成功", value=False, help="失败时不使用规则分析降级"
    )

    st.sidebar.divider()
    st.sidebar.subheader("模型配置")
    if config.api.api_key:
        st.sidebar.success("DeepSeek API Key 已读取")
    else:
        st.sidebar.error("未读取到 DEEPSEEK_API_KEY")
    st.sidebar.caption("API 模型：`{}`".format(config.api.model))
    st.sidebar.caption("本地模型：`{}`".format(Path(config.model.path).name))
    st.sidebar.caption("Embedding：`{}`".format(config.rag.embedding_model))
    return max_papers, search_sources, strict_api, strict_local


def render_result(state: Any) -> None:
    if state.status == "done":
        st.success(
            "调研完成：检索 {} 篇论文，完成 {} 篇分析。".format(
                len(state.papers), len(state.paper_analyses)
            )
        )
    else:
        st.error("任务状态：{}".format(state.status))

    report_tab, calls_tab, papers_tab, web_tab, warnings_tab = st.tabs(
        ["调研报告", "调用记录", "论文数据", "网页资料", "运行告警"]
    )
    with report_tab:
        st.markdown(state.final_report_md)
        filename = (
            Path(state.final_report_path).name
            if state.final_report_path
            else "research_report.md"
        )
        st.download_button(
            "下载 Markdown 报告",
            data=state.final_report_md.encode("utf-8"),
            file_name=filename,
            mime="text/markdown",
            use_container_width=True,
        )
        if state.final_report_path:
            st.caption("服务器保存路径：`{}`".format(state.final_report_path))

    with calls_tab:
        rows = event_rows(state.tool_events)
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)
        else:
            st.info("暂无调用记录。")
        st.caption("只有状态为 success 才表示对应模型或工具在本次运行中真实调用成功。")

    with papers_tab:
        rows = paper_rows(state.papers)
        if rows:
            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True,
                column_config={"链接": st.column_config.LinkColumn("链接")},
            )
        else:
            st.info("本次没有获得论文数据。")

    with web_tab:
        if state.web_results:
            st.dataframe(
                [
                    {
                        "标题": item.get("title", ""),
                        "相关度": item.get("relevance_score", 0.0),
                        "链接": item.get("url", ""),
                        "内容摘要": item.get("content", "")[:500],
                    }
                    for item in state.web_results
                ],
                use_container_width=True,
                hide_index=True,
                column_config={"链接": st.column_config.LinkColumn("链接")},
            )
        else:
            st.info("本次没有调用 Tavily，或 Tavily 未返回网页资料。")

    with warnings_tab:
        if state.errors:
            for error in state.errors:
                st.warning(error)
        else:
            st.success("本次运行没有记录到告警。")


def main() -> None:
    st.title("Multi-Agent 学术文献调研系统")
    st.caption("DeepSeek API 规划与写作 · arXiv / OpenAlex 搜索 · 本地微调 Qwen 分析 · RAG 增强")

    try:
        config, pipeline = load_pipeline()
    except Exception as error:
        st.error("系统初始化失败：{}".format(error))
        st.stop()

    max_papers, search_sources, strict_api, strict_local = render_sidebar(config)
    topic = st.text_area(
        "请输入学术研究问题",
        placeholder="例如：Vision Transformer 在医学图像分割中的应用",
        height=110,
    )

    if st.button("开始调研", type="primary", use_container_width=True):
        topic = topic.strip()
        if not topic:
            st.warning("请先输入研究问题。")
        else:
            configure_pipeline(
                config, pipeline, max_papers, strict_api, strict_local
            )
            try:
                with st.status("Agent 正在执行调研任务……", expanded=True) as status:
                    st.write("正在规划研究主题并检索本地知识库……")
                    st.write("随后将搜索论文、调用本地分析模型并生成报告。")
                    state = pipeline.run(
                        topic,
                        offline=False,
                        rebuild_index=False,
                        search_sources=search_sources,
                    )
                    status.update(label="调研任务执行完成", state="complete", expanded=False)
                st.session_state["last_research_state"] = state
            except Exception as error:
                st.error("调研任务失败：{}".format(error))

    state = st.session_state.get("last_research_state")
    if state is not None:
        st.divider()
        render_result(state)


if __name__ == "__main__":
    main()
