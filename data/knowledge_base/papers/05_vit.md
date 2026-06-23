---
doc_id: paper_vit_2020
title: An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale
category: classic_paper
source_url: https://arxiv.org/abs/2010.11929
tags: [Vision Transformer, ViT, image patches, image classification]
---

# Vision Transformer

## 核心问题

Transformer 在 NLP 中表现强大，但计算机视觉长期由 CNN 主导。ViT 探索是否可以把图像切成 patch，并像处理词序列一样使用 Transformer 完成视觉识别。

## 方法概括

ViT 将图像划分为固定大小 patch，把每个 patch 展平并映射为 token，再加入位置编码，输入标准 Transformer encoder。分类时通常使用 class token 的表示。

## 关键贡献

- 证明纯 Transformer 架构可以在大规模数据上完成高质量视觉识别。
- 推动视觉领域从强卷积归纳偏置转向数据驱动的全局建模。
- 成为医学图像分割、目标检测、多模态学习等方向的重要基础。

## 局限

- 对数据规模和预训练依赖较强。
- 原始 ViT 缺少 CNN 的局部结构先验，小数据场景容易不稳定。
- 高分辨率图像下 attention 成本较高。

## 可用于调研报告的角度

适合回答“Vision Transformer 为什么重要”“ViT 与 CNN 的区别”“ViT 在医学影像中的迁移挑战”等问题。
