---
doc_id: paper_transformer_2017
title: Attention Is All You Need
category: classic_paper
source_url: https://arxiv.org/abs/1706.03762
tags: [Transformer, self-attention, sequence modeling, encoder-decoder]
---

# Attention Is All You Need

## 核心问题

传统序列建模大量依赖 RNN 或 CNN，训练并行度有限，长距离依赖建模成本高。Transformer 的目标是用自注意力机制替代循环结构，提高并行训练效率并增强全局依赖建模能力。

## 方法概括

Transformer 使用 encoder-decoder 架构。Encoder 负责把输入序列编码为上下文表示，Decoder 逐步生成输出序列。每一层包含多头自注意力、前馈网络、残差连接和层归一化。位置编码用于补充序列顺序信息。

## 关键贡献

- 提出完全基于 attention 的序列转导模型，减少对循环结构的依赖。
- 多头注意力允许模型从不同子空间捕获词间关系。
- 显著提升机器翻译任务的训练效率，成为后续大语言模型和视觉 Transformer 的基础。

## 局限

- 标准 self-attention 对序列长度是二次复杂度，长文本成本高。
- 原始架构主要面向文本序列，迁移到视觉、语音等领域时需要额外结构设计。

## 可用于调研报告的角度

当用户研究 Transformer、LLM、ViT、跨模态模型或 Agent 推理模型时，本条可作为“技术源头”和“方法演进”背景。
