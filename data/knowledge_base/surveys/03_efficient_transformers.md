---
doc_id: survey_efficient_transformers
title: Efficient Transformers 综述
category: survey
tags: [efficient Transformer, attention complexity, long sequence, sparse attention]
---

# Efficient Transformers 综述

## 背景

标准 self-attention 的计算和显存开销通常随序列长度二次增长。长文本、高分辨率图像、视频和三维医学图像都会放大这一问题。

## 主要路线

- 稀疏注意力：只计算局部或预定义模式的 attention。
- 低秩近似：用低维结构近似完整 attention 矩阵。
- 线性注意力：改变 attention 计算形式，使复杂度接近线性。
- 窗口注意力：在局部窗口内计算 attention，常见于视觉任务。
- 检索增强：不把全部知识压入上下文，而是按需检索相关片段。

## 分析维度

- 复杂度是否真的降低。
- 是否牺牲全局依赖建模能力。
- 是否适合 GPU、Apple Silicon 或 CPU 环境。
- 是否容易集成到现有模型和任务中。

## 报告写作提示

讨论效率模型时，应同时报告精度、速度、显存、可扩展性和实现复杂度。只写“更快”或“更省显存”是不够的。
