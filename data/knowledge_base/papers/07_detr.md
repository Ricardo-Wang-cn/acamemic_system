---
doc_id: paper_detr_2020
title: End-to-End Object Detection with Transformers
category: classic_paper
source_url: https://arxiv.org/abs/2005.12872
tags: [DETR, object detection, set prediction, Transformer]
---

# DETR

## 核心问题

传统目标检测系统包含 anchor、候选框生成、NMS 等人工设计步骤。DETR 尝试把目标检测建模为端到端集合预测问题。

## 方法概括

DETR 使用 CNN 提取图像特征，再用 Transformer encoder-decoder 处理全局关系。固定数量的 object queries 预测一组目标，训练时通过二分图匹配将预测与真实框对应。

## 关键贡献

- 简化目标检测流程，减少手工设计组件。
- 将 Transformer 引入检测任务，强调全局关系和集合预测。
- 影响了后续端到端检测、分割和跟踪模型。

## 局限

- 原始 DETR 收敛速度较慢。
- 小目标检测效果需要额外改进。
- 高分辨率特征处理成本较高。

## 可用于调研报告的角度

适合解释 Transformer 如何从分类扩展到检测，以及视觉任务从局部特征工程向端到端预测转变的趋势。
