---
doc_id: paper_bert_2018
title: BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding
category: classic_paper
source_url: https://arxiv.org/abs/1810.04805
tags: [BERT, masked language modeling, pretraining, NLP]
---

# BERT

## 核心问题

早期语言模型常使用单向上下文，难以同时利用左右两侧信息。BERT 关注如何通过大规模预训练获得通用的双向语言理解能力，再迁移到下游任务。

## 方法概括

BERT 基于 Transformer encoder，通过 Masked Language Modeling 学习被遮盖 token 的上下文表示，同时使用 Next Sentence Prediction 建模句间关系。下游任务通过微调完成。

## 关键贡献

- 推动“预训练 + 微调”成为 NLP 主流范式。
- 双向编码表示适合分类、匹配、抽取式问答等理解任务。
- 在多个语言理解基准上显著刷新效果。

## 局限

- 生成能力弱于 decoder-only 模型。
- 预训练目标与真实生成式任务存在差异。
- 模型越大，微调成本和部署成本越高。

## 可用于调研报告的角度

适合用于解释预训练、微调、领域适配、表示学习等主题，也可作为 Qwen2.5 微调方案的历史背景。
