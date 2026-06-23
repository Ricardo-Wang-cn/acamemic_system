---
doc_id: survey_medical_image_analysis
title: 深度学习医学图像分析概览
category: survey
tags: [medical image analysis, segmentation, classification, detection, U-Net]
---

# 深度学习医学图像分析概览

## 任务类型

医学图像分析常见任务包括分类、检测、分割、配准和报告生成。其中分割任务最常见，目标是标出器官、病灶或组织区域。

## 典型数据

常见模态包括 CT、MRI、X-ray、超声、病理切片等。不同模态的噪声、分辨率和标注成本差异明显，导致模型泛化是核心挑战。

## 经典模型路线

- U-Net：编码器-解码器结构，使用 skip connection 融合低层细节和高层语义。
- Attention U-Net：通过注意力机制强化关键区域。
- Transformer-based U-Net：使用 ViT 或 Swin Transformer 替换或增强编码器。
- 多模态模型：融合影像、文本报告、临床指标等信息。

## 评价重点

医学分割常使用 Dice、IoU、Hausdorff Distance 等指标。报告中需要区分“平均性能提升”和“临床关键区域表现”，因为小病灶或边界误差可能具有更高实际影响。

## 报告写作提示

医学图像方向应特别讨论数据规模、标注成本、跨中心泛化、可解释性和临床可用性，不能只看 benchmark 分数。
