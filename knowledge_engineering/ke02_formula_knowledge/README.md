# KE-02 方剂知识库 v0.1（研究隔离层）

上游固定 0b6208d000c0ef2823456a970f60b14782183dfa，语料 blob e8459e27e93711c44357fafcf7d106f97ecaca26。以 CC BY-SA 4.0 发布衍生数据、MIT 发布代码，原始转录及影像许可按 NOTICE；外部官方文件只登记链接，附件授权未审。古籍工作转录并非单一书影版本。所有记录 default_retrieval=false，绝不作为临床推荐。

## 数据模型
- inventory：1242 旧组，含非方剂图说；每条保留原组、单元、原始跨度及新增版本映射。未处理 version_id=null。标签不等于独立方剂。
- formula_concept：每个已研究组独立暂定概念，不把同名组认作同一首；同一组的历史异名仅局部有效。
- formula_version：一条工作稿文献见证，非已判定刊本；原药名及原始剂量/炮制字符串保留，不拆分模糊的各字辖域，不换算。relative 表示显式加减或合方语句，不能展开成实际组成；ingredient_mentions 是原字提及（不是完整组成），去药不计为组成；method_scope 标识同段或单段。
- usage：按原文最长完整组标签命中，不补齐方剂版本，默认角色未判；人工语义仍待专家。已选 AI 上下文案例另标角色、明确加减与局部顺序。无角色等于未核，不等于实际服用。当前未跨物理行匹配，未穷尽别称、简称、未命名方。原始 case/source 不能改号。
- formula_relation：同名候选不确认同一身份；局部异名存在概念内。后续增加有证据的跨文献引用、版本关系、加减关系。不可依相似组成自动合并。

证据为 Python Unicode 码点左闭右开跨度；固定 commit 见 checkpoint；scan_url=null 表示未由该来源元数据找到直接页链接，不表示无书影。字段未载和未核区分。本轮不提取主治、不建立症状/证候到方剂规则。所有数据仅研究层。

运行：从仓库根目录 python3 knowledge_engineering/ke02_formula_knowledge/validate.py （校验固定主文件；如 main 演进须从固定 commit 取回主文件后使用 --corpus 参数）。可选安装 jsonschema 后进行完整 JSON Schema 校验。
