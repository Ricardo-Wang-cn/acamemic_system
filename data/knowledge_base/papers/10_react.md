---
doc_id: paper_react_2022
title: ReAct: Synergizing Reasoning and Acting in Language Models
category: agent_method
source_url: https://arxiv.org/abs/2210.03629
tags: [ReAct, Agent, tool use, reasoning, action]
---

# ReAct

## 核心问题

只让语言模型直接输出答案时，模型容易缺少外部证据；只调用工具又缺少推理规划。ReAct 探索如何让模型在推理和行动之间交替，从而完成更可靠的任务。

## 方法概括

ReAct 让模型生成 reasoning trace 和 action。模型先思考下一步需要什么信息，再调用工具获取观察结果，然后继续推理，直到输出最终答案。

## 关键贡献

- 为工具调用型 Agent 提供了清晰范式。
- 将推理步骤和外部环境反馈结合，提高可解释性。
- 适合搜索、问答、调研、任务执行等场景。

## 局限

- 推理轨迹过长会增加成本。
- 工具返回质量差时会误导后续步骤。
- 需要良好的停止条件和错误处理。

## 可用于调研报告的角度

适合用于说明本项目为什么采用 Orchestrator 调度 Search、Analysis、Writer 多个 Agent，以及为什么需要结构化 JSON 通信协议。
