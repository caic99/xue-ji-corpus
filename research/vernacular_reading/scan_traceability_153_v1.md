# 153案书影记录覆盖与追溯补充

**核验基线：** [上游 main eaacf3b3e1b61f0de30af7a97506e7069e1b5820](https://github.com/caic99/xue-ji-corpus/tree/eaacf3b3e1b61f0de30af7a97506e7069e1b5820)

## 覆盖结果

原153案均可追溯至最新 main 的简体源稿，且 `source_blob` 与当前文件精确匹配。书影记录覆盖核验结果：

- **146案**有个案独立书影记录 JSON，位于 `research/print_case_reviews/`、`research/iiif_reviews/` 等目录。
- **7案**《保婴粹要》记录共用一份 DjVu 书影复核文件：[`BYCY_CADAL_2026-11-05.json`](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/djvu_reviews/BYCY_CADAL_2026-11-05.json)。该文件内明确列出以下7案及逐列读文：L0119、L0185、L0524、L0546、L0553、L0555、L0558。
- 《疠疡机要》V1 P094除PDF主见证外，另有龙谷大学IIIF次见证：[IIIF复核记录](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/iiif_reviews/LYJY_V1_P094_RYUKOKU_2026-11-12.json)。
- NKZY V1 P002、P008在译解JSONL中直接列出书影记录和逐字对齐文件路径。
- 新增KCLY H3 P012、P023在译解JSONL中直接列出简体正文、书影记录和逐字对齐链接。

## 新增两案的证据链

| 案号 | 简体正文 | 书影记录 | 逐字对齐 |
|---|---|---|---|
| KCLY H3 P012 | [正文](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/simplified_reading/cases/KCLY/XJ-KCLY-C-H3-P012-1.md) | [PDF列文记录](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/print_case_reviews/KCLY_H3_P012_1_2026-12-02.json) | [对齐文件](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/samples/print_case_kcly_h3_p012_1_2026-12-02.json) |
| KCLY H3 P023 | [正文](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/simplified_reading/cases/KCLY/XJ-KCLY-C-H3-P023-1.md) | [PDF列文记录](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/print_case_reviews/KCLY_H3_P023_1_2026-12-02.json) | [对齐文件](https://github.com/caic99/xue-ji-corpus/blob/eaacf3b3e1b61f0de30af7a97506e7069e1b5820/research/samples/print_case_kcly_h3_p023_1_2026-12-02.json) |

两份新增书影记录均标注 `human_adjudication=pending`，方法为模型逐列比对、非专家校勘。因此，译解状态仍为模型复审、待专家审定。

## 复核边界

此处的覆盖核验说明书影记录路径、案号及版面定位在固定版本中可追溯；它不等于对153案全部书影完成独立专家逐字校勘。疑难字词及断句仍按逐案 `source_pending`、`translation_uncertainties` 保留，专家审定前不提升为确定结论。

所有译解记录的 `source_url` 直达最新 main 的简体稿；简体稿正文页保留对应书影录文及字符对齐链接。原始 `source_commit` 和 `source_blob` 保留以供历史追溯，新增 `source_verified_at_commit` 记录本轮核验版本。
