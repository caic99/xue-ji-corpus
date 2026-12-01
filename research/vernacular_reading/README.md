# 白话文译解层（首批试审）

本目录独立保存白话文译解，不改动简体校订正文、古籍底本、案号或已有证据。首批 `pilot_24_v1.jsonl` 为24案、覆盖八书的目的性试审数据，非随机样本。来源固定于上游提交 `668cdc7ed7b9f4a37ffb16da1386289df9b9311e`；逐案关联 `source_path` 与简体稿 `source_blob`。模型译解初稿均待专家审定；三则原始检索隔离案仍维持隔离。不得直接用于临床。

## 译解规范

- 忠实保留原案人物、症状、时间、治疗主体、方药、剂量、次数、先后关系、医家解释及记载转归。不得补出原文未载的事实、舌脉、剂量或疗效。
- 保留历史术语和药方简称；必要的语义解释标明为解释，无法确认者进入 `translation_uncertainties`。原简体稿的待核内容及隔离状态分别保留在 `source_pending`、`source_default_retrieval_excluded`。不得把古代病名强行映射为现代疾病；历史剂量不换算。
- `translation_status` 初始为 `model_draft_pending_expert`，`clinical_use_eligible` 固定为 false。专家通过只代表本轮文献与医学语义核验，不代表临床准入；不得因译文完成解除原始隔离。
- 新版本保留旧译文、源文件版本、专家意见和修订记录；原文发生变化时应重新核查译文。意见分通过、不通过；不通过必填修改意见或无法确定点。未审不等于通过。
- 专家材料采用书影与上下排列的简体原文、白话文对照，下方为医学信息和单一总体核验选项。书影尚待实际归档与内嵌验证，当前预览不得视为正式交付。

## 数据字段

每行一案，`case_id`、`work_id` 为现有编号；`source_repo`、`source_commit`、`source_path`、`source_blob` 锚定简体稿；`translation` 为译解；`translation_uncertainties` 为待考或安全提示；`source_pending` 为既有疑点/隔离提示；`translation_status`、`clinical_use_eligible`、`source_default_retrieval_excluded` 表示状态及使用限制。
