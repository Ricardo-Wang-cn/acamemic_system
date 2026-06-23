---
doc_id: paper_swin_2021
title: Swin Transformer: Hierarchical Vision Transformer using Shifted Windows
category: classic_paper
source_url: https://arxiv.org/abs/2103.14030
tags: [Swin Transformer, shifted windows, hierarchical representation, vision backbone]
---

# Swin Transformer

## 核心问题

原始 ViT 对高分辨率图像计算成本高，且缺少类似 CNN 的层次化特征。Swin Transformer 关注如何构建适合检测、分割等密集预测任务的通用视觉骨干。

## 方法概括

Swin Transformer 使用局部窗口 self-attention 降低复杂度，并通过 shifted window 在相邻窗口之间传递信息。模型按阶段逐步降低分辨率、增加通道数，形成层次化表示。

## 关键贡献

- 将 Transformer 设计成通用视觉 backbone。
- 局部窗口注意力兼顾效率和局部建模。
- 在目标检测、语义分割和医学图像任务中被广泛借鉴。

## 局限

- 窗口大小、层级结构等超参数会影响性能。
- 全局关系需要通过多层 shifted window 间接传播。
- 计算仍高于许多轻量 CNN。

## 可用于调研报告的角度

适合用于讨论 ViT 在医学图像分割中的改进路线，尤其是 U-Net 结构、Swin-Unet、层次化特征和局部窗口注意力。
