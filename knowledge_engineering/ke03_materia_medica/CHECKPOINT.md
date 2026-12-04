# KE03 v0.2.0 checkpoint — 2026-12-02
基线 0b6208d000c0ef2823456a970f60b14782183dfa；前次提交 f5035c413331113e5030bc1dfb96b517c7cf318c；本轮 40 张候选卡，全部禁入默认推理。上游 PR #9 第一次 CI run 46886110655 validate-corpus 成功；本地 git ls-remote 复试仍 DNS 失败。本轮通过 connector 固定版本读写，实际执行 JS 原校验器、链接检查、schema 关键字检查及9项新增负向测试；独立 Python jsonschema 和本地 Node 命令未实际执行。新增 verify_v2.cjs、validate_schema.py 可供后续固定版本工作树复现。未改动上游正文、其他专项及 CI 配置。当前新提交 CI 需远端查询。

计数：{"source_records":5361,"works":8,"cases":1532,"formula_groups":1242,"concepts":40,"identity":39,"preparation":24,"theory":0,"safety":30,"sources":23,"lexicon":282,"positive":219,"linked_mentions":7451,"distinct_cases":871,"distinct_formula_groups":908,"scan_index_cases":110}。关联统计：{"total":7451,"within_case":2131,"within_formula":4491,"within_noncase":5316,"unlinked":4,"case_with_scan_index":311,"nested_candidate":552,"top_level_literal":6899,"unique_cases":871,"unique_formulas":908}。来源跨度按 Unicode code point；case/formula 依据上游结构化跨度包含；书影仅案级 manifest 索引，未逐字核图；词面命中不等于用药，不把方名推断为组成；跨行、未知名、单字及完整语义分词仍未完成。

香港卫生署网站版权告示 https://www.cmro.gov.hk/html/gb/notices/notices.html 允许政府版权资料非商业署名使用，第三方资料另核，商业需书面授权。只提交独立事实摘要与索引，不复制出版物/图片，不把受限制内容重新授权 CC BY-SA；各来源保留适用范围。香港监管摘要不代表大陆现行法规或独立临床证据。未收录现代推荐剂量及外部功效推理。历史外部本草与大陆药典逐条考证仍待做。KE02 引用仍未对接。

复现命令：

    node knowledge_engineering/ke03_materia_medica/verify.cjs
    node knowledge_engineering/ke03_materia_medica/verify_v2.cjs
    python knowledge_engineering/ke03_materia_medica/validate_schema.py

以上是可运行命令而非声称本地已跑。当前轮源数据读回及提交 SHA 以 GitHub 记录为准。

## v0.2.1 解析边界修复
固定上游源记录不变。独立复查时发现旧全局正则把下一书书级元数据吸入末段；本轮按上游 books() 先分八书再解析，重算全部282词及40概念关联。7条源记录解析边界纠正，2个词频改变，删除4条误入候选关联；实际原文关联7447条，未覆盖结构单元0条。详见 parser_correction.json。原 JS 校验与 schema 关键词检查均0错误，关联按词逐条复核计数一致。上游正文未改。独立 Python jsonschema、本地 Git 仍未执行。最新 CI 随修正提交重新运行。


## v0.4.4 continuation audit — 2026-12-04
Recovered fixed research HEAD `201f5bad177edc3306c458763b1a0a59521dd18e` and PR #9 (open/draft). Current entry point is `unified/view_v044.py`. The historical `status.json` and `unified/index.json` remain intentionally frozen because loaders pin their blobs; do not treat their older counts as current.

- Completed: 52 research candidate cards, 78 literal terms, 8 distinct qualified forms, 8,331 literal-span candidates; KE02 327 candidate rows (322 previous matches plus 5 qualified-form matches; zero identity resolutions). Kyushu volume 34 original JPEG archive has 70 images; archive workflow and CHP context workflow succeeded; only thumbnail locators for 桂、桂心、牡桂, original body review still pending.
- Saved: `unified/resume_audit_v044.json` at `bd7f71c9823b42a9c91619c79b0996c7bdb72eb1`; source and verification IDs, current counts and B07 task queue recorded there. Legacy files and corpus unchanged.
- Verified: ten connector readback integrity checks passed, ordinary full-corpus CI at audited HEAD succeeded (fork 47315668700/47315650218; upstream 47315664876). This does not substitute for independent KE03 v0.4.4 Python validation or new original-image download and visual review.
- Next: B07-1 independent pinned v0.4.4 acceptance; B07-2 original JPEG body anchors; B07-3 exact official CHP headings/definition fields including 茯神; B07-4 reconcile KE02 PR #8 newer HEAD; B07-5 unified acquisition status pointer. No clinical admission, default reasoning or historical/modern identity resolution.
