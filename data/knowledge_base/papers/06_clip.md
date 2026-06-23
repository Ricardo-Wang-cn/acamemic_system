---
doc_id: paper_clip_2021
title: Learning Transferable Visual Models From Natural Language Supervision
category: classic_paper
source_url: https://arxiv.org/abs/2103.00020
tags: [CLIP, multimodal learning, contrastive learning, zero-shot]
---

# CLIP

## 核心问题

传统视觉模型依赖人工标注类别，迁移到新类别时成本高。CLIP 研究如何利用互联网规模的图文配对数据学习可迁移视觉表示。

## 方法概括

CLIP 同时训练图像编码器和文本编码器，通过对比学习让匹配的图文表示接近，不匹配的表示远离。推理时可以用自然语言类别描述进行 zero-shot 分类。

## 关键贡献

- 展示自然语言监督可以提升视觉模型的开放词表迁移能力。
- 连接了视觉识别、文本语义和多模态检索。
- 为后续多模态 Agent、图文检索和视觉问答提供基础。

## 局限

- 训练数据噪声和偏见会影响模型行为。
- 细粒度专业领域，如医学影像，需要领域数据适配。
- 对空间定位任务不如专门的检测或分割模型直接。

## 可用于调研报告的角度

适合用于多模态模型、图文检索、开放词表分类、医学多模态预训练等主题。
