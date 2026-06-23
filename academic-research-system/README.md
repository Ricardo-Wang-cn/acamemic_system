# Multi-Agent 学术文献调研系统（MVP）

输入学术研究主题后，系统按“API 模型规划 → 本地知识检索 → 多源论文搜索 → 本地微调模型分析 → API 模型写报告”的双模型流水线运行。

当前版本刻意保持简单，不依赖 LangGraph 动态路由。每个 Agent 已有独立接口，后续可以把 `src/core/graph.py` 替换为 `StateGraph`，而无需重写搜索、分析和写作模块。

## 已实现

- Orchestrator Agent：调用 DeepSeek API 标准化主题并生成英文搜索词，然后管理状态和工具调度。
- Search Agent：并行调用 arXiv 与无需 Key 的 OpenAlex，按标题去重；单个工具失败不会中断流水线。
- Analysis Agent：使用 HuggingFace Transformers 直接加载已 merge 的 Qwen2.5-1.5B；约束并校验结构化 JSON。
- RAG：优先使用 ChromaDB + `BAAI/bge-m3`，依赖缺失时显式切换到内存词法检索。
- Writer Agent：调用 DeepSeek API，基于搜索结果、本地模型 JSON 与 RAG 上下文生成报告；模板仅作为降级。
- CLI：输出 `outputs/report.md`，可额外打印完整 JSON 状态。
- 错误处理：重试搜索工具、保留部分结果、禁止虚构未搜索到的论文。

> 项目不使用 Ollama。`rule_based_fallback` 和 `template_fallback` 只用于故障降级，不算作双模型调用成功。报告末尾会输出调用记录表。

## 目录

```text
academic-research-system/
├── main.py
├── config.yaml
├── requirements.txt
├── scripts/smoke_analysis_model.py
├── src/
│   ├── agents/
│   ├── core/
│   ├── output/
│   ├── rag/
│   ├── tools/
│   └── utils/
├── tests/
├── data/
└── outputs/
```

## 环境安装

建议使用 Python 3.10 或 3.11。Apple Silicon 机器执行：

```bash
cd /Users/wangyitao/Desktop/大作业v2.0/academic-research-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

首次启用 BGE-M3 时会下载 embedding 模型。若只想先验证轻量流水线，可不安装依赖，使用离线命令；系统会用词法 RAG。

## 运行

### Streamlit 图形界面

```bash
cd /Users/wangyitao/Desktop/大作业v2.0/academic-research-system
conda activate acasystem
streamlit run streamlit_app.py
```

浏览器打开 `http://localhost:8501`。页面支持研究问题输入、按需勾选 arXiv、OpenAlex、Tavily 搜索工具、Markdown 报告预览与下载、论文/网页资料表格、双模型调用记录和运行告警。未勾选的搜索工具不会发送请求。Pipeline 使用 Streamlit 资源缓存，本地模型不会因普通页面交互而重复加载。

### 命令行

在 `.env` 中填写 DeepSeek 配置：

```env
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-pro
```

`DEEPSEEK_MODEL` 必须使用 API 服务商实际提供的模型标识；如果其 V4 接口仍使用别名（例如 `deepseek-chat`），应填写该别名。

完整双模型流程（DeepSeek API + 本地微调模型）：

```bash
python main.py "Vision Transformer在医学图像分割中的应用"
```

也可以先启动，再在终端输入问题：

```bash
python main.py
# 请输入你想调研的学术问题：
```

轻量离线验证（不加载 1.5B 模型）：

```bash
python main.py --offline --no-local-model --no-api --json-state \
  "Vision Transformer在医学图像分割中的应用"
```

严格模式：本地模型加载或 JSON 输出失败时立即报错，不允许规则兜底：

```bash
python main.py --strict-model "Retrieval-Augmented Generation的最新进展"
```

答辩前建议同时启用两个严格开关，任何一侧未真实调用都会直接失败：

```bash
python main.py --strict-api --strict-model --json-state \
  "Vision Transformer在医学图像分割中的应用"
```

报告默认写入 `outputs/`，每次使用时间戳生成新文件，不会覆盖历史报告：

```text
/Users/wangyitao/Desktop/大作业v2.0/academic-research-system/outputs/report_20260621_195230.md
```

## 单独证明微调模型被调用

安装依赖后执行：

```bash
python scripts/smoke_analysis_model.py --device mps
```

脚本设置 `allow_fallback=False`，因此只有 merged 模型成功加载、生成合法 JSON 且 `analysis_backend` 为 `qwen2.5-1.5b-paper-analysis-merged` 才会以状态码 0 结束。建议答辩时保留这段终端输出。

Apple Silicon 默认使用 MPS + FP16；CPU 使用 FP32。若 MPS 遇到算子兼容问题，可改用 `--device cpu`，但推理会明显变慢。模型是懒加载的，只有实际分析第一篇论文时才占用内存。

## 配置与密钥

- `DEEPSEEK_API_KEY`、`DEEPSEEK_BASE_URL`、`DEEPSEEK_MODEL`：由 `.env` 读取，不写入 YAML。
- `TAVILY_API_KEY`：已预留工具实现，当前 MVP 默认搜索链未启用 Tavily。
- 模型和知识库路径位于 `config.yaml`。

OpenAlex 和 arXiv 都不需要 API Key。不要把其他服务的 API Key 写入仓库。

## 测试

```bash
pytest -q
# 未安装 pytest 时也可以：
python -m unittest discover -s tests -v
```

测试不加载大模型，也不访问网络，覆盖文档切片、结构化 JSON 解析、搜索去重与故障降级、报告章节和后端标记。

## 当前边界与下一步

API Writer 已接入，确定性模板保留为故障降级。下一阶段建议依次加入：

1. LangGraph `StateGraph` 和质量审核回路。
2. Tavily 通用网页搜索。
3. Markdown 转 PDF 与 Gradio 页面。
