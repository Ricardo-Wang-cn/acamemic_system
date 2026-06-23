---
doc_id: paper_rag_2020
title: Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks
category: classic_paper
source_url: https://arxiv.org/abs/2005.11401
tags: [RAG, retrieval augmented generation, dense retrieval, factual generation]
---

# Retrieval-Augmented Generation

## 核心问题

生成模型的参数知识难以及时更新，且容易产生事实错误。RAG 关注如何在生成前检索外部知识，让模型基于可追溯文本回答知识密集型问题。

## 方法概括

RAG 将检索器和生成器结合。检索器从知识库中找相关文档，生成器根据用户问题和检索片段生成答案。知识库可以更新而不必重新训练全部模型。

## 关键贡献

- 提高知识密集型任务中的事实性和可更新性。
- 将参数记忆和非参数知识库结合。
- 成为企业知识库、论文问答和学术调研系统的核心技术。

## 局限

- 检索质量直接影响生成质量。
- 文档切片、embedding、top_k、rerank 都会影响最终效果。
- 检索片段不足时模型仍可能补全或幻觉。

## 可用于调研报告的角度

本项目的 Analysis Agent 和 Writer Agent 都可以使用 RAG：前者增强论文分析背景，后者规范调研报告格式。
