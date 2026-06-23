---
doc_id: writing_paper_analysis_schema
title: 单篇论文结构化分析 Schema
category: writing_template
tags: [paper analysis, JSON schema, structured output]
---

# 单篇论文结构化分析 Schema

## 推荐字段

```json
{
  "title": "论文标题",
  "year": 2024,
  "research_problem": "论文要解决的问题",
  "method_category": "方法类别",
  "core_method": "核心方法概括",
  "key_contributions": ["贡献1", "贡献2", "贡献3"],
  "datasets_or_benchmarks": ["数据集1", "数据集2"],
  "metrics": ["指标1", "指标2"],
  "limitations": ["局限1", "局限2"],
  "relevance_to_query": 0.0,
  "recommended_use_in_report": "背景/代表工作/对比/未来方向"
}
```

## 分析规范

- `key_contributions` 不要写成论文摘要复述，应提炼为方法或实验层面的真实贡献。
- `limitations` 可以来自论文自述，也可以基于方法特点合理分析，但需要避免过度臆测。
- `relevance_to_query` 使用 0 到 1 分数，便于 Orchestrator 排序。
- `recommended_use_in_report` 帮助 Writer Agent 决定该论文放在哪个章节。

## 可作为 Analysis Agent 的输出约束

本项目微调 Qwen2.5-1.5B 时，可以把这个 Schema 作为训练样本的目标输出格式。
