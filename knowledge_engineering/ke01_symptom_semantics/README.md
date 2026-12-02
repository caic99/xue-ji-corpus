# KE-01 古今症状语义映射 v0.1.0

研究原型；非临床工具。基线 caic99/xue-ji-corpus@0b6208d000c0ef2823456a970f60b14782183dfa。代码 MIT，研究数据 CC BY-SA 4.0，遵循上游 NOTICE。不得引入诊断、证候、病机、治法或方药推理边。未进入默认检索；仅受控研究模式可试用明确标为 research_candidate 的关系。

## 资产与范围

已读 README、NOTICE、docs/DATA_DICTIONARY.md、docs/HANDOFF.md、state/current_state.json、research/CORPUS_SCOPE.md、research/samples/manifest_160_v1.csv，以及八书每书两案简体正文。复用 symptoms_quote、case_id、source_id、原字符跨度、简体稿和书影对齐链接。上游称 1532 案、5361 来源记录；160 案简体及白话层均为模型校订/复审待专家。未全面枚举仓库独立症状词表，未读取 9MB 主语料全量，不能断言不存在其他资产。

## 数据层与关系

pilot_v0_1.json：A modern_variants（全部 AI 合成）；B concepts（本地稳定 ID，属性未知保留 null，不自动补全）；C ancient_terms + cases；D mappings；E context_contract；F negative_rules。概念 ID 暂按独立原子/复合描述分配，不代表已去重；合并须使用显式 alias/deprecation 表，不重用 ID。对复合表现不作单症状反推联合症状。方向为现代概念 → 古代词，modern_broader/narrower 指现代概念相对古词的范围。exact 仅在充分验证双向等义后采用；near、contextual 必须附限制；partial、related、uncertain、not_equivalent 禁止自动扩展。仅有研究候选许可不等于可自动部署；上下文限制应由调用方验证，不做跨边传递或症状到理论关系推理。

证据坐标是固定提交的简体正文（抽出标题后至下一节，去除独立待核提示）Unicode 码点左闭右开；跨行保留原换行。frozen_case_spans 是**整案**原始层跨度，不是词级跨度。raw_term_spans 和 traditional_attested 尚未逐字对齐，明确留空；后续用已登记对齐记录核实。保留书影/录文/对齐链接（并非本轮独立核验图像字节）。具体叙述者、篇章标题、事件时点及属性细化待逐案复核。source_status 表示继承模型校订层，不代表重新校勘或专家审定。若原案隔离状态未核实，禁止默认准入。源案中药名异文与症状语义异文分别记录。皮热/发热不作自动等义；不作脓保留否定，不能索引为有脓。

人工审核状态：model_draft_pending_expert → expert_accepted / expert_rejected / disputed（未来需专家身份、日期、逐项理由与版本记录）；词级原文对齐、上下文与许可均通过后方可另行决定研究默认准入。临床使用需单独验证，不由本库决定。

## 试验设计

16案，12开发、4留出；11个开发案贡献47关系，另1个开发案保留明确否定。9个合成测试：2个正例检索（3个目标案）、6个防错场景、1个未知表述弃权（不计入指标）。测试词由人工式模型编写，部分与开发别名完全相同；不是独立盲测。当前上下文标签由夹具输入，不是自然语言解析模型。字面基线检索原口语；受控模式查精确别名且校验标签；宽泛模式遇发烧/发热即扩展为热、寒热、晡热（故意粗糙的对照）。只检索留出4案的简体文本；不是全量案文评测。引用准确性仅简体字符定位，不等于原刻本学术准确性。后续评测应隔离近重复案与同一患者，专家盲标、整库固定版本、报告按症状/书目/否定和时间分层的精确率、召回率、错误扩展率及原文证据命中率。严禁把治疗后的描述当初诊事实。

## 外部资源（2026-12-02 初查；没有复制外部标准词表）

|资源|版本/获取方式|许可与处理|
|---|---|---|
|[WHO IST TCM](https://www.who.int/publications/i/item/9789240042322)|2022，官方电子出版物|CC BY-NC-SA 3.0 IGO；商用需单独授权；仅登记|
|[GB/T 16751.1-2023](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=7377FB06FF43DC321BB6A4BF7DAA7F39)|疾病，官方标准信息/全文平台|机器可读批量接口及商用再分发未确认；不导入诊断定义|
|[GB/T 16751.2-2021](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=C71A9DAD24CB1252F12439D1F045DA6A)|证候，官方标准平台|同上；不得导入证候推理|
|[GB/T 16751.3-2023](https://std.samr.gov.cn/gb/search/gbDetailedCNF?id=F78920661011B223E05397BE0A0AE533)|治法，关联标准信息|同上；仅登记|
|[GB/T 42467 系列](https://openstd.samr.gov.cn/bzgk/std/std_list?p.p1=0&p.p2=GB%2FT+42467&p.p90=circulation_date&p.p91=desc)|2023；内、外、皮肤、肛肠、骨伤、妇、儿、眼、耳鼻喉等临床术语|重点筛选描述性词汇；开放许可及机器接口待核|
|[GB/T 15657-2021](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=41FD9D06E5BE4F84EA1D8D07101BED2C)|中医病证分类与代码|仅外部编码登记；不得推断病证|
|[TCMSymptomNorm](https://github.com/JackySnake/TCMSymptomNorm)|GitHub，症状归一化 JSON 等|数据许可、患者数据来源、固定版本待核；仅参考|
|[ISPO](https://arxiv.org/abs/2407.12851)|2024 预印本，症状表型语义互操作|本体发行文件和授权待核|
|[HPO](https://hpo.jax.org/)|现代医学表型本体|固定版本、中文词汇许可及具体下载待核；仅症状描述|
|[Symptoms in Chinese](https://lod-cloud.net/dataset/symptoms-in-chinese/)|LOD目录登记 CC BY，结构化中文症状|原始网站与病历衍生权利待核，不导入疾病边|
|[2026 症状归一化研究](https://medinform.jmir.org/2026/1/e85825/)|论文；数据因隐私不公开|仅方法参考|

## Round 02 — authoritative overlay (v0.2)

Do not treat v0.1 source_case_spans as authoritative: `raw_evidence_v0_2.json` replaces them for the first 47 mappings, including four case-span extraction corrections. `pilot_batch_02_v0_2.json` adds 30 mappings (IDs 0048–0077), 29 new concepts and one reused concept; all 77 raw term spans verified against fixed source blob e8459e27e93711c44357fafcf7d106f97ecaca26. Evidence records are not independent expert image collation. For the first 47, 43 literals are found in the registered witness transcription, four differ. The second batch inherits registered review links; witness literals not separately compared yet. No default or clinical admissions. A negative assertion is an observation of absence, not a positive symptom. New batch records phase; initial 47 still require phase/subject reconciliation before retrieval use.

`inventory_case_quotes_v0_2.jsonl`: full corpus case-level candidate inventory, 1532 cases from 5361 source records, 1284 exact nonempty legacy quotes, 244 missing fields (all LYJY/BYCY), four empty. Not an exhaustive symptom vocabulary or expert annotation. `context_parser_v0_2.cjs` and `context_smoke_v0_2.json`: exact-alias experimental parser and 22 synthetic smoke fixtures; all passed after fixing cross-clause resolution, not independent evaluation. Default presenting time explicitly marked as assumed, not sourced; ambiguous scope withheld. No automatic diagnosis or retrieval production integration.

Read-only checks in a checkout: `python3 knowledge_engineering/ke01_symptom_semantics/validate_v0_2.py`, then original repository validators. Round 02 JS remote readback actually validated 77 raw spans, 30 new simplified spans and 1284 legacy quotes; Python/CI unverified. Round 01 JSON schema describes historical v0.1 only; v0.2 overlay schema consolidation pending.

## Round 03 — consolidated v0.3 authoritative data

Use `consolidated_v0_3.json` + `schema_v0_3.json` as the single current representation. v0.1/v0.2 files are historical audit inputs, not independent active data sources. 109 mappings / 104 concept IDs, all model candidates, all `default_retrieval`, `research_candidate`, `clinical_use_eligible` false pending scope review. IDs preserved; first 47 context phase/subject reconciled conservatively by model; no expert approval. 32 new mappings from 10 LYJY/BYCY cases, exact source and simplified spans. `missing_field_literal_candidates_v0_3.jsonl` contains all 244 cases with missing legacy symptoms_quote: 565 literal occurrences (190 cases; 54 no hit), 74 matched terms out of 109 frozen expressions. No hit is not no symptoms; each occurrence has unknown assertion/phase/subject, no retrieval admission. `registered_witness_check_v0_3.json` compares remaining 62 mappings to registered model witness readings (55 literal matches, 7 variant rows). Across 109, 98 literal matches / 11 nonliteral, not position-level or independent scan proof. All 109 raw and simplified spans and 565 literal positions rechecked from GitHub data. `validate_v0_3.py` uses upstream parser and Python standard library; schema and code must still be run in CI before claiming pass.

Network: sandbox direct git and DNS remain unavailable, including example.com; no configured proxy, official archive download unavailable. Prior upstream PR run #128 succeeded. Fork-only `research/ke01-validation-v03` contains dedicated CI workflow (not part of upstream PR) pinned to 80b8322aaeb993b3e1613b7d824ada09aac6e627, tests exact checkout, upstream validators and KE01 v0.1–v0.3 scripts. Run https://github.com/rilakkuromi/xue-ji-corpus/actions/runs/46919784684 observed queued / no conclusion. Do not infer success from trigger. Upstream repository unchanged.
