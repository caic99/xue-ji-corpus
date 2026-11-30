# 薛己八书简体阅读稿

阅读稿适用于面向当代读者的正文展示。冻结来源和书影见证保留各自字形，证据引文、释读记录和字符跨度仍回链到相应原文。导出的简体正文使用原案或来源 ID，阅读稿中的字符位置用于本稿复核。

    python3 -m pip install 'opencc==1.4.2'
    python3 research/export_simplified_reading.py --scope cases --output cases.zh-Hans.md --audit cases.zh-Hans-review.json
    python3 research/export_simplified_reading.py --scope source --output source.zh-Hans.md --audit source.zh-Hans-review.json
    python3 -m unittest discover -s research -p 'test_simplified_reading.py' -v

两项导出分别覆盖固定数据中的全部1,532个医案和5,361条来源正文。导出采用 OpenCC 的繁转简词组规则，补充古籍常见异体读法。书影的「脉芤而濇」及底本的「脈芤而澀」都显示为「脉芤而涩」。遇原文已有缺字占位符时保留编号并标「缺字待辨」。罕见字与其他地域字表给出的不同候选进入复核清单。清单中「原文偏移」相对冻结记录，「稿件偏移」相对插入缺字提示前的简体字符串。

这是第一轮机器生成稿。截至本轮，复现测试核对了条数、ID、来源指纹和占位符，并抽查「干姜／乾卦」等依赖语境的例子。下一轮优先复核方药名称、剂量原文、人名地名和一对多用字。难辨字回到书影，必要时比对独立见证。常用字编码与书影读法分别记录，尚待逐字校订和独立审核的正文继续标为工作稿。
