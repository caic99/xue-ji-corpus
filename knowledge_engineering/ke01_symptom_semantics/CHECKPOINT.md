# CHECKPOINT — 2026-12-02 / round 01

- 上游 main 固定 0b6208d000c0ef2823456a970f60b14782183dfa；fork research/ke01-symptom-semantics；首个数据提交 decca026a32727180b110e4855bc45f3931c82ee。
- 实际读取 16/160（10%），覆盖八书，47条有简体字符证据的模型试点关系；全量 1532 案覆盖仅16/1532（1.04%），不代表症状词汇覆盖率。47/300 阶段目标（15.67%），并非工程完成度。默认准入 0，专家审定 0，词级冻结原文对齐 0。
- 12开发、4留出，11案贡献关系。12个禁止映射规则，9个合成测试。JS 实际执行字面/受控/宽泛检索：TP/FP/FN=0/0/3、3/0/0、3/21/0。47条简体引文位置匹配成功，所有关系具有整案 source_id 及书影/对齐引用；未独立读取图像、核原词跨度、验证所有链接或运行原仓库校验。
- 本轮通过 GitHub connector 固定提交读取文件、create_branch、create_file。容器 git ls-remote https://github.com/caic99/xue-ji-corpus.git HEAD 返回 Could not resolve host: github.com；未能在容器完整 checkout。validate.py 供有 checkout 的环境执行；本轮 JS smoke 已实际执行，Python/原仓库校验不得标为通过，等待 CI 或有网络环境复跑。
- 续接顺序：核对分支/PR head、执行 python3 knowledge_engineering/ke01_symptom_semantics/validate.py --check-upstream；python3 work/validate_complete_corpus.py；python3 work/audit_corpus.py；python3 work/check_retrieval_inheritance.py。若源 blob 与固定版不同，单独 checkout 固定版本验证，不覆盖源文件。
- 下一轮：读取全量主语料（用既有解析器），枚举 symptoms_quote 及160案中剩144案的显式症状候选；对47条逐词核传统字、原层跨度与对齐、证据状态、篇章和叙述主体，整理反例与语境；将属性结构化、复合概念去重但保留 ID；补实际 NLP 上下文抽取和独立测试，审查范围限制执行；扩展至100条后分批至300+。全量八书（含非案文本作为词义辅助）盘点尚未完成；非案通论不能标作患者表现。
- 争议待核：皮热/发热，内热的理论性，小便如淋的语义范围，饮食无味/不甘，寒热是否交替，项结核，面青，盗汗跨行。禁止自动理论推断。未核许可的外部词库不导入。
