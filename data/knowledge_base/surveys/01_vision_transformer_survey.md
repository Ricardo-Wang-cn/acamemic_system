---
doc_id: survey_vision_transformer
title: Vision Transformer 研究脉络综述
category: survey
tags: [Vision Transformer, survey, CNN comparison, dense prediction]
---

# Vision Transformer 研究脉络综述

## 背景

Vision Transformer 将图像表示为 token 序列，用 self-attention 建模远距离依赖。与 CNN 相比，ViT 更强调全局交互和数据驱动，但在小数据、密集预测和高分辨率场景中需要结构改造。

## 主要路线

1. 纯 ViT 路线：将图像切成 patch 后输入标准 Transformer，代表工作是 ViT。
2. 层次化路线：引入多尺度特征和局部窗口，代表工作包括 Swin Transformer。
3. CNN-Transformer 混合路线：保留 CNN 的局部归纳偏置，同时使用 attention 建模全局关系。
4. 任务适配路线：面向检测、分割、医学影像等任务设计 decoder、skip connection 或 U-Net 结构。

## 常见比较维度

- 是否需要大规模预训练。
- 是否支持多尺度特征。
- 对小目标、边界、纹理细节的建模能力。
- 计算复杂度和推理速度。
- 在小样本或专业领域数据上的稳定性。

## 报告写作提示

调研 Vision Transformer 时，不要只按年份罗列论文。更好的结构是“CNN 基线 → ViT 引入 → 层次化改进 → 任务适配 → 轻量化与实际部署”。
