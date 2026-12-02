# 白话文译解层（模型复审，待专家审定）

本目录独立保存薛己八书白话译解，不改动古籍原文、简体校订正文、书影、既有结构化标注或检索准入状态。所有译文均为模型译解，**待专家审定**，不得直接作为现代临床诊断、处方或剂量依据。

## 最新版本与范围

- 上游仓库：[`caic99/xue-ji-corpus`](https://github.com/caic99/xue-ji-corpus)
- 本轮固定上游基线：[`eaacf3b3e1b61f0de30af7a97506e7069e1b5820`](https://github.com/caic99/xue-ji-corpus/tree/eaacf3b3e1b61f0de30af7a97506e7069e1b5820)
- 当前译解分支：`rilakkuromi/xue-ji-corpus` / `research/vernacular-pilot-24`
- PR：[#5](https://github.com/caic99/xue-ji-corpus/pull/5)
- 累计译解：**155 / 160 案（96.875%）**，覆盖八书；固定160案中尚有5案未译。
- 本轮完成：原153案逐案独立模型复审；新增《口齿类要》H3 P012、H3 P023两案译解。

### 逐案来源核验

原153案的 `source_path` 均存在于本轮最新 main，且153个 `source_blob` 均与 main 中对应文件完全一致：缺失0、哈希不符0、重复案号0。原始 `source_commit` 保留为来源历史；新增 `source_url`、`source_verified_at_commit` 和 `source_verification_result` 指向本轮核验版本。

此前29案标记为 `fork_draft_pending_upstream_review` 的来源，现在均已在最新 main 找到完全一致的正文 blob，状态更新为 `upstream_blob_confirmed`；原始来源提交信息保留，不覆盖历史。

简体正文文件保留书影录文、版面位置及逐字对齐链接。对原先使用 `research/reading_batches/` 的 NKZY P002、P008，译解记录另列直接书影记录和对齐文件链接。新增H3 P012、P023分别直接记录简体稿、书影记录和对齐文件链接。

## 译解规范与状态

- 忠实保留人物、说话主体、症状、病程、否定、先后关系、方名、数量、剂量及原案转归；不补出原文未载事实。
- 保留历史术语、方药简称和含混读法；无法确定者进入 `translation_uncertainties`，源稿原有待核内容保留在 `source_pending`。
- 不把古代病名强行映射为现代诊断；不将历史剂量换算为现代剂量；不把拟议治疗写成已执行治疗。
- `translation_status` 继续为 `model_draft_pending_expert`；`clinical_use_eligible` 全部为 `false`。
- `source_default_retrieval_excluded` 原值保持不变，原有3案仍然隔离。
- 本轮复审字段：`model_review_status`、`model_review_date`、`model_review_basis`、`model_review_result`、`model_review_changes`、`model_review_note`。这些字段记录模型复审，不代表专家审定。

## 复审结果

- 原153案：153案均完成模型复审；12案作了译文修订，141案未作实质文字改动。
- 新增译解：2案。
- 累计：155案；每案保留来源版本、源稿哈希、逐案复审状态及不确定项。
- 具体修订及专家待核事项见 [153案独立复审记录](review_153_v1.md)。

### 主要修订类别

1. 纠正漏字、误字及“顿愈”被弱化为“好转”的译法。
2. 对“善饮”等未明示对象的词语不擅自补成“饮酒”。
3. 不补造原文未明确的时间先后、因果关系或病程频率。
4. 区分患者自述、薛己判断、他医意见、拟议治疗及实际执行。
5. 保留“菌状”等形态描述，不将其转换为现代疾病判断。

## 八书译解分布

| 著作 | 已译 | 固定样本 |
| --- | ---: | ---: |
| 保婴粹要（BYCY） | 20 | 20 |
| 口齿类要（KCLY） | 15 | 20 |
| 疠疡机要（LYJY） | 20 | 20 |
| 立斋外科发挥（LZWKFH） | 20 | 20 |
| 女科撮要（NKCZ） | 20 | 20 |
| 内科摘要（NKZY） | 20 | 20 |
| 外科枢要（WKSY） | 20 | 20 |
| 正体类要（ZTLY） | 20 | 20 |
| **合计** | **155** | **160** |

## 批次清单

| 文件 | 案数 |
| --- | ---: |
| `pilot_24_v1.jsonl` | 24 |
| `batch_02_bycy_17_v1.jsonl` | 17 |
| `batch_03_kcly_10_v1.jsonl` | 10 |
| `batch_04_lyjy_lzwkfh_9_v1.jsonl` | 9 |
| `batch_05_nkcz_15_v1.jsonl` | 15 |
| `batch_06_nkzy_wksy_10_v1.jsonl` | 10 |
| `batch_07_ztly_5_v1.jsonl` | 5 |
| `batch_08_lyjy_fork_12_v1.jsonl` | 12 |
| `batch_09_ztly_fork_12_v1.jsonl` | 12 |
| `batch_10_lzwkfh_fork_10_v1.jsonl` | 10 |
| `batch_11_wksy_fork_5_v1.jsonl` | 5 |
| `batch_12_nkzy_additional_13_v1.jsonl` | 13 |
| `batch_13_lzwkfh_wksy_additional_11_v1.jsonl` | 11 |
| `batch_14_kcly_h3_additions_2_v1.jsonl` | 2 |
| **合计** | **155** |

## 尚未译解的5案

以下案号仍在固定160案中，当前译解清单尚未包含：

- `XJ-KCLY-C-H6-P015-1`
- `XJ-KCLY-C-H5-P011-1`
- `XJ-KCLY-C-H6-P013-1`
- `XJ-KCLY-C-H2-P012-1`
- `XJ-KCLY-C-H6-P018-1`

其中H2 P012的简体正文及书影记录已进入本轮最新 main（[简体正文](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/simplified_reading/cases/KCLY/XJ-KCLY-C-H2-P012-1.md) · [书影记录](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/print_case_reviews/KCLY_H2_P012_1_2026-12-02.json)），但尚未纳入本译解批次；其余四案尚待正式简体校订稿进入 main。未使用未经校订的转录补译。

## 专家审核

新增两案的书影记录均注明 `human_adjudication=pending`，且图像比对方法为模型逐列比对、非专家校勘。全部155案均标记为模型复审、待专家审定。专家HTML试审单独进行，本PR不修改专家HTML。

本PR仅变更 `research/vernacular_reading/` 下的译解、复审记录和说明文件；不修改原文、书影、校订稿、结构化标注或检索准入状态。