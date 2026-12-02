# KE03 checkpoint 0.1.0 — 2026-12-02

基线 0b6208d000c0ef2823456a970f60b14782183dfa；主文件 blob e8459e27e93711c44357fafcf7d106f97ecaca26；仅新增本专项文件。完整主文件通过 GitHub connector 获取（容器无 GitHub DNS）；使用 JavaScript 正则按上游 parser 边界解析，实际 5361 条。节点脚本可在固定 commit 的工作树重跑：

    node knowledge_engineering/ke03_materia_medica/verify.cjs

实际本轮工具内执行 validate 与七个负向测试均通过；未运行 Node 命令本身、JSON Schema 独立验证器或上游 CI。详见 status.json。实际完成量：{"source_records":5361,"works":8,"formula_groups":1242,"cases":1532,"lexicon":282,"positive":219,"concepts":27,"identity":26,"preparation":12,"theory":0,"safety":5,"sources":13,"tests":7,"errors":0}。词面候选不等于药物使用频次，不去重嵌套命中，不把方名拆为组成。每种词保留前四条证据，完整复现由脚本支持；无词典未知词识别、跨行识别或全量人工断分。27张候选卡并非27味已考定药材。拉丁药材名来自港标索引，不是学名；仅附子及半夏现代基原与部位有逐项来源。本草理论层空置，禁止进入默认推理；安全知识不证明药效。药典只核实公告，历史本草尚待版本与逐条原文核验。临床、监管、商业许可均待独立审核。KE02 候选引用不写入对方目录。

下一轮：补未覆盖名称与跨行、逐项上下文分类及书影/案号关联、优先核验现代药典与历史异名及炮制，再扩充至100味。当前并非首轮验收完成，不得计算未知药物总体覆盖率。提交自身 SHA 由 GitHub commit 元数据记录，避免自引用哈希。
