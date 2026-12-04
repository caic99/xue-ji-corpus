# v0.2 增量审查
本目录为 v0.1 兼容增量层，不能仅用 v0.1 loader 读取新增记录。group_audit 提供旧组到原有/新增版本的映射；原有 inventory 与 V/C/R 文件保持不变。新增版本使用独立多跨度 schema，保留原文及整组证据，不展开相对组成、不把引用当独立版本。composition_clauses 是原字分句及剂量词元，未判定剂量辖域，不用于临床。witness_queue 的旧图读来源是固定上游的 applied_corrections / edition_diffs_all / image_check_results，不是新图读。所有新增数据默认隔离。验证：本轮连接器 JS 断言通过；另提供 Python 复查脚本，尚未在全库执行。下一轮统一 schema 和 loader，逐方回到书影，继续角色复核。
