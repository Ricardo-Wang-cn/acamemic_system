---
doc_id: paper_resnet_2015
title: Deep Residual Learning for Image Recognition
category: classic_paper
source_url: https://arxiv.org/abs/1512.03385
tags: [ResNet, residual connection, image recognition, CNN]
---

# ResNet

## 核心问题

深层神经网络理论上表达能力更强，但训练时容易出现退化问题：层数增加后训练误差反而变高。ResNet 关注如何稳定训练非常深的视觉模型。

## 方法概括

ResNet 引入 residual block，让网络学习残差映射，并通过 shortcut connection 直接传递输入。这样梯度可以更顺畅地传播，深层网络更容易优化。

## 关键贡献

- 残差连接成为深度网络的基础组件。
- 支撑了后续大量视觉模型，包括检测、分割和医学影像模型。
- 为 Transformer 中广泛使用的残差连接提供了重要工程范式。

## 局限

- 卷积结构对全局关系建模能力有限。
- 需要通过堆叠层数或多尺度设计弥补感受野限制。

## 可用于调研报告的角度

当报告讨论 CNN 到 Transformer 的方法演进时，ResNet 是关键起点，可用于对比局部卷积归纳偏置与全局注意力建模。
