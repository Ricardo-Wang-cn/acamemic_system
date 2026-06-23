# RAG Seed Knowledge Base

本目录是 Multi-Agent 学术文献调研系统的初始 RAG 知识库。

用途：

- 为 Analysis Agent 提供经典方法背景、论文分析维度和术语解释。
- 为 Writer Agent 提供学术调研报告结构、对比表和写作规范。
- 为演示阶段提供可稳定检索的种子文档，避免系统完全依赖实时网络搜索。

建议加载策略：

- 文档格式：Markdown
- chunk_size：500 tokens
- overlap：100 tokens
- retrieve_top_k：5
- embedding：BAAI/bge-m3 或 bge-large-zh-v1.5
- 向量库：ChromaDB，本地持久化

目录说明：

- `papers/`：经典论文和代表性方法卡片。
- `surveys/`：综述型背景资料。
- `writing/`：调研报告写作模板和输出规范。
- `methodology/`：系统综述、评价指标、数据集等方法论资料。

注意：本知识库中的论文摘要均为课程项目用途的二次整理和中文概括，不直接复制原论文摘要。后续如果需要更高可信度，可以把真实 PDF 或 BibTeX 元数据加入同一目录。
