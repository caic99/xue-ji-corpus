# 薛己八书153案独立模型复审与新增2案补译记录

**复审日期：** 2026-12-02  
**上游基线：** [eaacf3b3e1b61f0de30af7a97506e7069e1b5820](https://github.com/caic99/xue-ji-corpus/tree/eaacf3b3e1b61f0de30af7a97506e7069e1b5820)  
**译解分支：** `rilakkuromi/xue-ji-corpus` / `research/vernacular-pilot-24`  
**PR：** [#5](https://github.com/caic99/xue-ji-corpus/pull/5)

## 1. 结论

- 原有153案：**153/153完成独立模型复审**。
- 复审后作实质译文修订：**12案**；未作实质文字改动：**141案**。
- 新增白话译解：《口齿类要》H3 P012、H3 P023，共2案。
- 当前累计：**155/160案（96.875%）**；155个唯一案号，重复0。
- 原153案的源稿路径在最新 main 全部存在，153个 `source_blob` 全部精确匹配；缺失0、哈希不符0。
- 此前29案源自 fork 复核提交的记录，现均已在最新 main 找到相同 blob；状态改为 `upstream_blob_confirmed`，原始 `source_commit` 保留。
- 所有译解仍为 `model_draft_pending_expert`；`clinical_use_eligible=false`。原有3案默认检索隔离状态未变。

## 2. 复审范围和方法

逐案对照最新 main 的简体校订正文、底本字符跨度、书影记录的列文及版面定位。检查项目包括漏译、误译、人物与说话归属、病程顺序、否定与转归、方名、药物简称、剂量、次数和约数。原文含混处保留，不用现代疾病名或现代临床推断替代古籍叙述。

原153案的每条 JSONL 均增加：
- `source_verified_at_commit`：eaacf3b3e1b61f0de30af7a97506e7069e1b5820
- `source_verification_result`：`exact_blob_match`
- `source_url`：直达最新 main 的简体稿
- `model_review_status`、`model_review_date`、`model_review_basis`
- `model_review_result`、`model_review_changes`、`model_review_note`

原始 `source_commit` 和 `source_blob` 不覆盖。对29条原标记 `fork_draft_pending_upstream_review` 的记录，因最新 main 中对应文件与原 blob 完全一致，更新为 `upstream_blob_confirmed`。

## 3. 12案实质修订

| 案号 | 修订内容 |
|---|---|
| XJ-BYCY-C-V5-L0052 | 不再补出“此后”的明确时序，分开表达“或投以降火消毒”与“不按自痛”。书影：PDF第7页左半叶第1–7列。 |
| XJ-BYCY-C-V5-L0234 | “顿愈”改为“很快痊愈”，不弱化为仅好转。 |
| XJ-KCLY-C-H3-P005-1 | 删除误增的“经”字；“诸症顿愈”改为“诸症很快痊愈”。书影：右半叶第4–6列。 |
| XJ-KCLY-C-H3-P014-1 | 删除原文未明示的“思虑”，保留“劳心”。 |
| XJ-LYJY-C-V1-P075 | “素善饮”不擅自补成“善饮酒”。书影：PDF第30页左半叶第1–6列。 |
| XJ-NKCZ-C-V1-P038-1 | “其经若行”改为条件式“若月经来潮”，不增加频率含义。书影：PDF第16页左第9列接第17页右第1–4列。 |
| XJ-NKCZ-C-V1-P147-1 | “菌状物”改为“如菌状的突起”，避免引入真菌病含义。 |
| XJ-NKZY-C-V1-P002-1 | “中部胀满”改为“腹中胀满”；“后惑于”译出受说法迷惑的语义。书影：PDF第5页右第3–9列接左第1列前六字。 |
| XJ-NKZY-C-V1-P008-1 | “素善饮”不擅自补成饮酒。书影：PDF第7页右第4–9列接左第1–2列。 |
| XJ-NKZY-C-V1-P020-1 | “善饮”不擅自补成饮酒；原有检索隔离标记保持不变。 |
| XJ-ZTLY-C-V1-P054-1 | “两月余矣”不补为患病已两个月；“顿愈”改为“很快痊愈”。书影：PDF第24页右第6–8列。 |
| XJ-LZWKFH-C-V6-P019-1 | “顿愈”改为“很快痊愈”。书影：IIIF第38幅左半叶第10–11列。 |

### “顿愈”一致性检查

在本批153案所涉源稿中检出6处“顿愈”：
- 原译已准确表达为立即/很快痊愈：KCLY H1 P009、KCLY H1 P010。
- 本轮修正弱化为“好转”的4处：BYCY V5 L0234、KCLY H3 P005、ZTLY V1 P054、LZWKFH V6 P019。

### “善饮”措辞检查

LYJY V1 P075、NKZY V1 P008、NKZY V1 P020均保留“善饮”，不在原文未明示时添加“酒”。P020原有 `source_default_retrieval_excluded=true` 保持不变。

## 4. 新增两案

### 《口齿类要》H3 P012

- 案号：`XJ-KCLY-C-H3-P012-1`
- [最新 main 简体正文](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/simplified_reading/cases/KCLY/XJ-KCLY-C-H3-P012-1.md)
- [书影记录](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/print_case_reviews/KCLY_H3_P012_1_2026-12-02.json)
- [逐字对齐](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/samples/print_case_kcly_h3_p012_1_2026-12-02.json)
- 书影位置：国图 NCL-06248-0014，第12页右半叶第5–8列。
- 译解保留“表兄”“右寸后半指”“自泥年高”“荆、防”“一钟”等原文表述，不擅自扩写亲属关系、脉位、药名或计量单位。

### 《口齿类要》H3 P023

- 案号：`XJ-KCLY-C-H3-P023-1`
- [最新 main 简体正文](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/simplified_reading/cases/KCLY/XJ-KCLY-C-H3-P023-1.md)
- [书影记录](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/print_case_reviews/KCLY_H3_P023_1_2026-12-02.json)
- [逐字对齐](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/samples/print_case_kcly_h3_p023_1_2026-12-02.json)
- 书影位置：国图 NCL-06248-0014，第13页左半叶第7–8列。
- 译解保留“芎、归、苓、术”简称，并明确先用小柴胡加味后疼痛止，再用加味逍遥散后寒热退的顺序。

两案书影记录均注明 `human_adjudication=pending`，记录方法为模型逐列比对而非专家校勘；新增译解均标为待专家审定。

## 5. 仍需专家核定的重点

以下仅列高优先级示例；完整疑点及原始文本位置继续保存在逐案 `source_pending` 和 `translation_uncertainties` 中，不以本轮模型判断覆盖。

| 案号 | 书影位置 | 待核点 |
|---|---|---|
| KCLY H3 P012 | 第12页右5–8列 | “表兄”的亲属指代、“右寸后半指”、“自泥年高”、荆防简称、“一钟”的语义。 |
| KCLY H3 P023 | 第13页左7–8列 | 芎归苓术简称及“因怒”的叙述关联。 |
| BYCY V5 L0052 | 第7页左1–7列 | “膁”的部位含义；“或投以”与“不按自痛”的语法关系。 |
| BYCY V5 L0185 | 相关跨叶列 | “少参史南湖孙”的人物指代及方药断句。 |
| BYCY V5 L0527 | 相关跨叶列 | “三岁／二岁”版本差异。 |
| BYCY V5 L0546 | 第71页相关列 | “目劄”具体语义。 |
| KCLY H2 P005 | 第8页右6–7列 | “口干饮汤”的“汤”及饮用语义。 |
| KCLY H4 P008 | 第16页相关列 | “肿消一二”的程度表达及“术”简称。 |
| LYJY V1 P091 | 第34–35页跨叶 | “为怒”的断句和语义。 |
| ZTLY V1 P086 | 第32页跨叶 | “肝脉洪弦／弦洪”次序异文。 |
| LZWKFH V7 P122 | IIIF第16幅左2–4列 | “细而滑／细而微”脉象异文。 |
| LZWKFH V8 P086 | IIIF第31幅右14–15列 | “归稍／归梢”药名异文。 |
| LZWKFH V8 P118 | IIIF第34幅左9–13列 | “穿山甲／川山甲”异文。 |
| WKSY V1 P051 | 第24页跨叶 | “余考绩到京，请治者，皆用”的断句及说话主体。 |
| WKSY V1 P085 | 第38页跨叶 | 末句“而”字有无。 |

## 6. 尚未译解的5案

- `XJ-KCLY-C-H6-P015-1`
- `XJ-KCLY-C-H5-P011-1`
- `XJ-KCLY-C-H6-P013-1`
- `XJ-KCLY-C-H2-P012-1`
- `XJ-KCLY-C-H6-P018-1`

H2 P012的简体正文已进入最新 main，但本轮未重复补译；其余四案仍待简体稿进入 main。译解清单保持155案，不以未校订转录补齐。

## 7. 变更边界

本轮仅更新 `research/vernacular_reading/` 下的白话译文、逐案模型复审元数据、README及复审报告。未修改古籍原文、书影图像、简体校订正文、结构化医学标注、检索准入或三案隔离状态。没有生成诊断、处方或剂量建议。

**本成果为模型复审，待专家审定。**