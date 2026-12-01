# 白话文译解层（首批试审）

本目录独立保存白话文译解，不改动简体校订正文、古籍底本、案号或已有证据。首批 `pilot_24_v1.jsonl` 为24案、覆盖八书的目的性试审数据，非随机样本；后续 `batch_02_*` 至 `batch_13_*` 为同一固定160案内的扩展批次。逐案关联 `source_repo`、`source_commit`、`source_path` 与简体稿 `source_blob`，不以移动分支作为唯一来源。模型译解初稿均待专家审定；三则原始检索隔离案仍维持隔离。不得直接用于临床。

## 译解规范

- 忠实保留原案人物、症状、时间、治疗主体、方药、剂量、次数、先后关系、医家解释及记载转归。不得补出原文未载的事实、舌脉、剂量或疗效。
- 保留历史术语和药方简称；必要的语义解释标明为解释，无法确认者进入 `translation_uncertainties`。原简体稿的待核内容及隔离状态分别保留在 `source_pending`、`source_default_retrieval_excluded`。不得把古代病名强行映射为现代疾病；历史剂量不换算。
- `translation_status` 初始为 `model_draft_pending_expert`，`clinical_use_eligible` 固定为 false。专家通过只代表本轮文献与医学语义核验，不代表临床准入；不得因译文完成解除原始隔离。
- 新版本保留旧译文、源文件版本、专家意见和修订记录；原文发生变化时应重新核查译文。意见分通过、不通过；不通过必填修改意见或无法确定点。未审不等于通过。
- 专家材料采用书影与上下排列的简体原文、白话文对照，下方为医学信息和单一总体核验选项。书影尚待实际归档与内嵌验证，当前预览不得视为正式交付。

## 数据字段

每行一案，`case_id`、`work_id` 为现有编号；`source_repo`、`source_commit`、`source_path`、`source_blob` 锚定简体稿；`translation` 为译解；`translation_uncertainties` 为待考或安全提示；`source_pending` 为既有疑点/隔离提示；`translation_status`、`clinical_use_eligible`、`source_default_retrieval_excluded` 表示状态及使用限制。

## 2026-12-01 扩展交付及范围核验

累计153案（13个互不重复的 JSONL 批次），固定160案覆盖95.625%；本轮新增129案。上游提交 `668cdc7ed7b9f4a37ffb16da1386289df9b9311e` 的90案固定校订批次已全部译解，另有34案上游已交付源稿（含10案先依据并行分支译解，后逐案核实其上游简体稿 blob 完全一致）；故上游源稿覆盖124案。另29案来自尚待上游接纳的独立复核提交：LYJY 12案、ZTLY 12案锚定 `006361bf7fb4a447a3cf04d7844fb9aa14492a01`；WKSY 5案锚定 `f6f9af4b3eff102162a236adefc6a248edbb1fa0`。这些记录的 `source_merge_status` 为 `fork_draft_pending_upstream_review`，待源稿合并后逐案比对 blob 并复核必要的译文；不能据此提升原文或医学准入状态。另10条 `upstream_blob_confirmed` 记录仍保留最初 fork 来源，并登记上游核对提交。未设此字段的记录直接锚定上游提交。

| 著作 | 累计译解 | 固定样本 |
| --- | ---: | ---: |
| BYCY | 20 | 20 |
| KCLY | 13 | 20 |
| LYJY | 20 | 20 |
| LZWKFH | 20 | 20 |
| NKCZ | 20 | 20 |
| NKZY | 20 | 20 |
| WKSY | 20 | 20 |
| ZTLY | 20 | 20 |
| 合计 | 153 | 160 |

### 缺口（7案，均为 KCLY）

- XJ-KCLY-C-H6-P015-1
- XJ-KCLY-C-H3-P012-1
- XJ-KCLY-C-H3-P023-1
- XJ-KCLY-C-H5-P011-1
- XJ-KCLY-C-H6-P013-1
- XJ-KCLY-C-H2-P012-1
- XJ-KCLY-C-H6-P018-1

上述案号在固定 manifest 中存在，但本轮在所查上游提交及已识别的并行复核分支中未找到已交付简体校订稿；不使用未校订转录补齐进度。源稿交付后再译解。

### 批次与校验

| 文件 | 案数 | 源稿范围 |
| --- | ---: | --- |
| `pilot_24_v1.jsonl` | 24 | 原90案 |
| `batch_02_bycy_17_v1.jsonl` | 17 | 原90案 |
| `batch_03_kcly_10_v1.jsonl` | 10 | 原90案 |
| `batch_04_lyjy_lzwkfh_9_v1.jsonl` | 9 | 原90案 |
| `batch_05_nkcz_15_v1.jsonl` | 15 | 原90案 |
| `batch_06_nkzy_wksy_10_v1.jsonl` | 10 | 原90案 |
| `batch_07_ztly_5_v1.jsonl` | 5 | 原90案 |
| `batch_08_lyjy_fork_12_v1.jsonl` | 12 | fork 待合并 |
| `batch_09_ztly_fork_12_v1.jsonl` | 12 | fork 待合并 |
| `batch_10_lzwkfh_fork_10_v1.jsonl` | 10 | 上游 blob 已确认一致 |
| `batch_11_wksy_fork_5_v1.jsonl` | 5 | fork 待合并 |
| `batch_12_nkzy_additional_13_v1.jsonl` | 13 | 上游额外校订稿 |
| `batch_13_lzwkfh_wksy_additional_11_v1.jsonl` | 11 | 上游额外校订稿 |

每批新增后从远端回读并比对写入内容；90案集合与固定90案进度表一致；另外63案与90案无交集、均属于固定160案，合计153个唯一案号。原先三个默认检索隔离案仍保持隔离。所有译文均为 `model_draft_pending_expert`、`clinical_use_eligible=false`，未进行独立专家语义核验，未重新核对书影，未运行本地仓库全量CI。首批24案专家HTML仍待书影归档内嵌；本轮不扩充正式专家审核包，也不修改原有校订文件。
