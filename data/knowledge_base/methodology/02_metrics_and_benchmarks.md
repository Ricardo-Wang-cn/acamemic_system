---
doc_id: methodology_metrics_benchmarks
title: 常见评价指标与基准数据集说明
category: methodology
tags: [metrics, benchmark, evaluation, dataset]
---

# 常见评价指标与基准数据集说明

## 分类任务

- Accuracy：整体分类正确率，适合类别均衡场景。
- Precision：预测为正的样本中有多少是真正例。
- Recall：真实正例中有多少被模型找出。
- F1：Precision 和 Recall 的调和平均。

## 检测任务

- mAP：目标检测常用综合指标，衡量不同阈值下的检测质量。
- IoU：预测框与真实框的重叠比例。

## 分割任务

- Dice：医学图像分割常用指标，关注预测区域与真实区域的重叠。
- IoU：分割区域交并比。
- Hausdorff Distance：衡量边界距离，对边界错误敏感。

## 生成任务

- ROUGE：常用于摘要任务，衡量文本重叠。
- BLEU：常用于机器翻译，但对开放式生成不一定充分。
- 人工评价：可评价事实性、结构性、可读性和引用质量。

## 报告写作提示

比较论文时必须注意数据集和评价协议是否一致。不同数据集上的数字不应直接当作强弱排名，应结合任务设置、样本规模和实验条件解释。
