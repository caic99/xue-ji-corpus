# KE02 checkpoint 2026-12-02
固定上游 0b6208d000c0ef2823456a970f60b14782183dfa，父 tree dc43c1df8fd319ca0263e31f266216915f7a0461，主文件 blob e8459e27e93711c44357fafcf7d106f97ecaca26。本轮通过 GitHub connector 读取完整主文件、解析全部 yaml 及来源跨度；容器 git ls-remote DNS 失败；使用 GitHub Git Data API 原子创建 tree/commit/ref。生成时执行 JavaScript assertions，详见 validation.json；Python 校验脚本未在真实全库执行。当前交付提交 SHA 无法写入自身内容，以 git log -1 或 GitHub branch ref 为准。

已完成：八书全量旧组和完整方名机械命中盘点；10 个高频名称，23 个独立工作稿见证，807 条候选提及（11 条选定上下文复核），13 同名候选关系。正式与征求意见稿来源分开。详见 inventory_summary.json。

待核：全库简称、同名异方/异名同方、无名方、跨行方名、仅方名和组成计数；逐组标题/组成/炮制/剂量范围、独立版本来源及书影、加减关系和治疗主体；原典、官方附件逐方对照及商业授权。六味丸旧组 needs_review 继承，不开放默认检索。四物湯、加味逍遙散等显著药量差异需书影复核，不改原文；加減八味丸至少两种显式加减表达，不得合并。

下一轮：先完成上述疑点书影定位与药味/剂量逐项标注；50 个重点名称按 priority.json 扩展；逐组分类和别名词表；跑 Python 全库与 schema 校验；专家审校前仍关闭临床检索。

## 第二轮（v0.2 增量）
父提交 3ef22241f53557d33f21f0276732f9440abd7e56；上游未变。首批十名称 122 组全部逐组审查：{"explicit":41,"relative":13,"explicit_cross_reference":58,"name_only":6,"explicit_multispan":2,"relative_multispan":2}。新增 35 个候选文献见证，累计 58 个；57 条引用目标候选、41 条组成词元记录、8项待核证据。复用女科既有图读，未新看影像。保留 v0.1 文件不变，round2/group_audit 为增量映射，下一轮统一多跨度 schema 和 loader；临床默认关闭。807条使用候选及11条上下文复核未变。生成阶段 JS 断言通过（7个新增测试）；容器 git ls-remote DNS 失败，Python/JSON Schema 未执行。PR #8 draft 不合并。当前提交 SHA 由分支 ref 解析。

## 第三轮（v0.3 / B03）
统一研究视图：1242 组索引、58 版本、58 概念、48 候选关系、807 用方记录。远端固定全文复读，1,921 次引文跨度检查、971 条旧 Schema 记录、1,300 条统一视图 Schema 记录及 6 个负向 Schema 测试均无错误。JS 实现覆盖实际使用的 Schema 关键字；不是 Python jsonschema 实际运行。Python loader、旧 Python 校验器和上游全库校验未执行；容器 DNS 失败。保留 v0.1/v0.2 原数据；未补药量、未新核书影、未改变临床隔离。见 unified/HANDOFF.md。下一轮 B04。

## B04a (v0.3.1)
完成首10见证工作稿文本剂量辖域/炮制/相对组成标注；19候选剂量辖域、21炮制候选、11相对组成词元。8项书影疑点保持open，新增图读0；5项沿用定位，东大V11:1104登记为独立平行本候选。全书溃疡门引用仍未确定。Python专项CI独立分支已创建，run 46920661429 排队中，未称通过。详见 round4a/README.md。

### B03 Python 验收补记
GitHub Actions 独立分支 research/ke02-python-acceptance，CI commit e9cfd32d08b596b0c2f67b8f4d8ceacc7d80e364，run 46920661429 / job 143600857124 已 success。实际固定语料 blob、Python v0.1、v0.2、v0.3/jsonschema 及拒绝未显式研究参数调用测试全部通过。日志与加载计数见 unified/python_acceptance.json。本次不覆盖 B04a 新增旁路数据，也不等于上游 validate-corpus 完成。此前 v0.3 validation.json 为历史检查记录，不覆盖更新。

## B04b v0.3.2
新增10见证，累计20/58。KE03固定提交 a2669b01d5b1bebaa62aa3b96e63f6e792b19b3f，按同源字符跨度及方剂组号候选关联；无身份确认、无默认检索，原药名及炮制保留。书影8项仍open，未新读图。详见 round4b/。待专项Python验收。

## 2026-12-03 / 续02 接续核验（不新增方剂数据）
固定接续提交 15aac3f5be3d6bf8423bda5102d8d7c7797492c6。上游 PR #8 仍 open/draft、未合并，GitHub 报告 mergeable=true；上游 main 尚无本专项 state.json（404）。专项 CI 分支 research/ke02-b04b-acceptance 固定头 0a0098b0331027e1ccbca3375be23132a31fdd36，比研究头仅新增 CI workflow 与 CI_SCOPE.md。实际核查 run 46924361899 / job 143614789874 为 success，B03 loader 与 B04 sidecars and KE03 bridge 均成功；固定 KE03 a2669b01d5b1bebaa62aa3b96e63f6e792b19b3f。原始日志输出 PASS：scope_rows=20, witness_open=8, exact_span_candidate_only=73, no_exact_span_match=21, evidence_checks=490, negative_schema_tests=4。链接 https://github.com/rilakkuromi/xue-ji-corpus/actions/runs/46924361899/job/143614789874 。原研究头 fork push validate-corpus run 46924222648 和上游 PR validate-corpus run 46925031388 均 success（仅覆盖此前研究头，非本补记提交）。state.json 中待验收字段为历史快照，以本补记为新增验收证据。无新增书影、方剂或身份判断；本轮不合并 PR，不开放临床默认检索。未提交至版本库的材料不计入本次验收。

完成：恢复 B04b 断点并复核专项 Python 及上游 CI 结果；20/58 文本标注和 94 条 KE03 候选跨度关联保持原样。
保存：原研究分支 CHECKPOINT.md 本补记；实际数据仍为固定研究提交 15aac3f5。
验证：回读固定提交与 run 46924361899/job 143614789874，确认原始 PASS 日志；PR #8 未合并。
接续：B04c 剩余38个版本按未审 version_id 去重，每批10个；优先8项独立书影疑点（实际图像未取得则保持 open），再处理796个未确认用方角色、外部历史文献及50方名扩展；不重跑已验收批次。

## B04c / v0.3.3 (2026-12-03)
新增10个既有文献版本的文本辖域候选，累计30/58，剩28；31剂量辖域、20炮制、9制服法证据，82条KE03候选跨度关联（65精确候选、17未匹配），累计176条（138/38）。冻结原文blob与KE03提交不变。原始剂量缺省文字「各錢五分」保留，另列文本疑点，不补字；不将原8项书影问题关闭，无新增书影。round2单元素composition_evidence数组仅在新增视图规范化，原始版本记录不变。新增 round4c/validate.py 扩展旧校验器，Python尚未执行；生成时JS检查及逐文件远端回读已通过。原研究层仍关闭默认检索，不确认药物身份。下一批B04d按未审version_id去重；继续解决独立书影，不重复30个已完成文本候选。详见 round4c/validation.json 和 state.json。

## B04c acceptance / 2026-12-04
固定研究提交 4d579693e221e0bbe026471e63bd762992f4e02d；独立验收提交 c372ce3cc9c240daf0ccaaceb9bed3f620333460。专项 run 47075491260 / job 144145518123 success，原始日志 PASS：scope_rows=30, witness_open=8, exact_span_candidate_only=138, no_exact_span_match=38, evidence_checks=857, negative_schema_tests=4。全库 run 47075491240 在 publication metadata boundary 失败，定位为本文件第26行非研究元数据；已改为中性版本库状态描述，未更改检查规则或研究数据。全库复验待运行结果。

## B04d / v0.3.4 (2026-12-04)
新增10个单跨度明示组成版本，累计40/58，剩18；33剂量辖域、28炮制、10制服法证据，71条KE03候选跨度关联（63精确候选、8未匹配），累计247条（201/46）。固定原文和KE03提交不变。新增两处文本疑点：XJ-ZTLY-F-V2-P042共享剂量被单味剂量插断，保留非连续候选及 unresolved_punctuation_scope；XJ-KCLY-F-H13-P053原文黃連不改為黃芩，后续加减条件不并入基本组成及服法。既有8项书影疑点及B04c疑点不关闭。新增 round4d/validate.py 扩展固定证据、累计关联及疑点校验，生成JS检查与远端回读通过，实际Python验收待结果。修复后全库复验 run 47291520883，当前结论 pending。原始研究层仍关闭默认检索。下一批 B04e 先完成剩余9个单跨度明示版本；后续9个相对组成或多跨度版本应采用明确证据数组和相对操作，不得强制填入单跨度Schema。详见 state.json 与 round4d/validation.json。

## B04e / v0.3.5 (2026-12-04)
全库修复复验 run 47291520883 success；B04d 专项 run 47291897567/job 144902038739 success，PASS scope_rows=40, witness_open=8, exact_span_candidate_only=201, no_exact_span_match=46, evidence_checks=1212, negative_schema_tests=4。
本批新增9个单跨度明示版本，累计49/58，剩9；25剂量辖域、19炮制、9制法证据、60条KE03候选跨度关联（45精确候选、15未匹配），累计307条（246/61）。固定原文与KE03提交不变。XJ-LZWKFH-F-V5-P056 生地黃和 XJ-LZWKFH-F-V7-P148 八味歸脾湯的茯神及未见當歸、遠志按底稿保留，待书影；XJ-ZTLY-F-V2-P020、P030制法与衍生加味条款严格分开。不新增书影，不关闭原8项疑点。新增 round4e/validate.py，生成JS检查与远端回读通过，专项Python待验收。下一批 B04f 处理5个相对组成、2个明示多跨度、2个相对多跨度；需要保留多证据数组、相对操作与原始行界，尤其旧候选未提取的增药词元应独立保留证据，不扩充无据药味或推定具体基方。原始研究层仍关闭默认检索。详见 state.json 与 round4e/validation.json。

## B04f / v0.3.6 (2026-12-04)
B04e 专项 run 47294306814/job 144909983573 success，PASS scope_rows=49, witness_open=8, exact_span_candidate_only=246, no_exact_span_match=61, evidence_checks=1498, negative_schema_tests=4。
本批新增9个复杂版本（5相对、2明示多跨度、2相对多跨度），累计58/58文本候选，无剩余未标注版本。26相对操作词元、6剂量辖域、1炮制、3制法证据，20条KE03候选跨度关联（11精确候选、9未匹配），累计327条（257/70）。新增独立Schema及Python验收程序，保留原始证据数组、行界和异体字，明确区分原有提取证据与新增逐字词元。XJ-BYCY-F-V5-L0870白术跨行共享剂量仅列未决候选；XJ-BYCY-F-V5-L0968并列基方未写合方操作词，不增造。所有相对基方均不解析为具体版本，未展开或补药补剂量。无新增书影、无身份确认、无临床默认检索；旧8项书影疑点及后续文本疑点保持待核。生成时JS检查和远端回读通过，专项Python待验收。下一步B04-W优先登记并查证全部书影疑点（取得图像实际字节后逐条核读），并可独立推进B05剩余796用方角色；不重复58个已标注版本。详见 state.json 与 round4f/validation.json。

## B04f acceptance / B04-W archive inventory check (2026-12-04)
Fixed research head 50695df952d08122fcc84024b365459098887246; isolated CI head 993665b5401439fe090a4d1a7309fba34f99325c. Actual run 47296495868 / job 144917229786 success. Raw log reports PASS scope_rows=58, complex_rows=9, cumulative_links=327, evidence_checks=118, negative_schema_tests=6; B04f links 11 exact_span_candidate_only and 9 no_exact_span_match. Prior B04e sidecars likewise PASS in this run (49 rows, 1498 evidence checks, 4 negative tests). Upstream PR validate-corpus run 47296460684 and fork push run 47296456005 success for the fixed research head. Acceptance evidence: https://github.com/rilakkuromi/xue-ji-corpus/actions/runs/47296495868/job/144917229786 . No new expert or image review.

B04-W: queried the upstream main head 0b6208d000c0ef2823456a970f60b14782183dfa, research/scan_images/manifest.jsonl blob 866b5b6bce1a22e5835a27e14770e5cc7a8276ed (193 records), matching exact witness_id and physical source_page. Results:
- KE02-Q-001: NCL-06248-0009 p94: zero manifest matches.
- KE02-Q-002: NCL-06248-0009 p107: zero manifest matches.
- KE02-Q-006: NCL-06248-0014 p30: zero manifest matches.
- KE02-Q-007: NCL-06248-0008 p52: zero manifest matches.
- KE02-Q-003: NCL-06248-0014, target page still unknown; existing archive only provides pages 4,5,6,8,9,11,12,13,16,20,23,24,25; these do not establish a match.
- KE02-Q-004 and Q-005: UTOKYO-V11-1104 parallel witness archive includes image numbers 8,9,10,12,13,14,16,17,22,23,29,31,33,34,38,39; exact volume and leaf correspondence not established; no target image identified.
- KE02-Q-008: Waseda ya09-00584-0037 image 0050 is not represented by the archived ya09-00584-0040 image 11; different volume identifier and image number. Obtain the exact image.
Manifest absence does not imply absence from the holding institution or other working branches. No actual target image viewed, no new hash claimed, all 8 issues and later text caveats remain open. Prior textual scope candidates unchanged; no clinical default retrieval. Next B04-W acquire actual pages from named holdings and locate remaining pages; B05 review 796 unresolved usages in separate sidecars with exact source spans and role/attribution evidence, without changing the frozen 807 original mentions. Original fixed corpus and KE03 snapshot remain unchanged; newer KE03 links require independently versioned crosswalk.

## B05a / B04-W access recheck (2026-12-04)
B05a data commit 163537361795b04de28dbb15adc3daebe04bb0fc, data blob b2746c972fa5a6d9ef0b5a583cd039db3d63d109; validator commit aa7a427e0f1f62ab29e9a5ba0cb3a334d097b931. First 24 previously unresolved NKZY usage records in frozen file order, all actual_reported candidates. Explicit narrator 2, narrator_context 14, unspecified 8; the latter two are not direct attribution. Full case and action spans retained, including evidence of concurrent use and additions without inferred dose, order, identity or causality. Legacy 807 rows unchanged; 11 prior plus 24 new context reviews = 35/807; 772 pending. Generation assertions 169, independent remote data readback 207 checks including rejection of 3 deliberately invalid variants. Python validator added in round5a/validate.py, not yet executed. No expert or scan adjudication; no clinical default retrieval. Next B05b continue after the first 24 unresolved NKZY rows, grouping entire cases to avoid splitting clinical context; distinguish proposals, reported prior/self/other use, quotations and negations as evidence warrants.

B04-W: Commons NCL-06248-0009 catalog accessible, verifies 1654 Japanese edition, 116 physical PDF pages, PD-scan statement, but actual PDF access failed: https://upload.wikimedia.org/wikipedia/commons/5/50/NCL-06248-0009_%E5%A5%B3%E7%A7%91%E6%92%AE%E8%A6%81.pdf . NCL-06248-0014 and NCL-06248-0008 catalog reaccess and Waseda exact image URL failed in this environment. No target image bytes or independent image reading; all eight original issues open; prioritize actual source acquisition rather than repeating catalog-only queries. No changes to old B04 sidecars or fixed KE03 bridge.

## B05b / B04-W acquisition route (2026-12-04)
Data commit 189fa69468d4dc3e19764a1231e519e768a820fa, data blob 204cd9ce8fd9939cb1cbe0ff47c626172972eb98. Python validator commit edf0612e3678bfda27136376d023858e6d0a89e9. B05b completed the remaining 26 frozen NKZY unresolved mentions (25 actual_reported candidates; 1 other_person_actual_reported, explicit patient self-use without response). Attribution counts: unspecified 17, explicit narrator 1, narrator_context 7, explicit patient self-use 1. NKZY now 59/59 pilot contexts reviewed (9 legacy and 50 B05a+b). Overall 61/807 context reviewed, 746 pending; not an all-name inventory or expert adjudication. 178 generation assertions, 317 remote readback checks including rejection of 3 invalid variants. Legacy records and B05a sidecar unchanged. B05b validator added; Python acceptance only counts when actual run passes. Next B05c: select next book NKCZ from frozen usage files, check entire cases and retain unclear subjects/roles. No default clinical access or version inference.
CI only branches: research/ke02-b05a-acceptance head 758e1f460b262c7f1b5ab1e42845e38acc4e9c02; research/ke02-b05b-acceptance head 2c5133e034755f141bdd8dc6a204fb3230b8f687. Workflow observations: [[{"id":47312716448,"name":"validate-corpus","status":"queued","conclusion":null},{"id":47312716775,"name":"KE02 B05a acceptance","status":"queued","conclusion":null}],[{"id":47313128027,"name":"validate-corpus","status":"queued","conclusion":null},{"id":47313128187,"name":"KE02 B05b acceptance","status":"completed","conclusion":"success"}],[{"id":47313251659,"name":"KE02 B04-W acquisition","status":"queued","conclusion":null}],[{"id":47311362033,"name":"validate-corpus","status":"in_progress","conclusion":null}]]. Previous checkpoint 8a806500642592e592796ec66ef994ebbe9a035e upstream PR run 47309650877 completed success; no extrapolation to later commits.
B04-W: direct access to both NCL PDF URLs and Waseda target image unsuccessful. New isolated acquisition branch research/ke02-b04w-acquisition, workflow head 9b26b8441cc2c06b6b13fe6fe494e8e9a5f99a01. Three exact public-domain Commons source PDFs pinned by expected SHA-256 from frozen upstream scan manifest, targets NCL-06248-0009 p94/p107, NCL-06248-0014 p30, NCL-06248-0008 p52. Workflow verifies downloaded bytes before rendering at 4000px, records image hashes and acquisition outcome in artifact (14-day retention). No original images retrieved or reviewed yet; all 8 issues remain open. If successful, download artifact and independently inspect images and verify hashes before recording readings. CI-only acquisition files not included in PR. Unknown target pages and other holdings remain unresolved.
