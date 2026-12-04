# XJ-07-AUX B02 书影入口与交接进度

前一批固定于 `527f6b492505453674222c76a3d3e2f800e34a98`。主线 PR #10 仍以 `3fce0e9c5fb75a5ca87a48e3e0fe7ce3c25c67b8` 为核验基线。前一批辅助提交的 [上游 CI](https://github.com/caic99/xue-ji-corpus/actions/runs/47071835971) 已通过。主线可立即使用 [承应本 22 条定位](https://github.com/rilakkuromi/xue-ji-corpus/blob/527f6b492505453674222c76a3d3e2f800e34a98/research/expansion/xj07-aux-source-infrastructure/case_page_mapping.jsonl) 与 7 份固定电子底本。下列新增见证的原文件字节与 SHA-256 尚未取得。

## 外科精要嘉靖本

- 台湾国家图书馆 [05933 馆目](https://rbook.ncl.edu.tw/NCLSearch/Search/SearchDetail?HasImage=&SourceID=1&item=4d9ca18bf864483ea525ab3bff17b658fDQ4MDUxNg2.XQ9rAfritz1GXnirbOb67lHgpP3HAVxPzetSiEQRnTo_&page=) 登记三册、正文三卷及附录一卷，陈自明撰、薛己注、王询序。
- [美国国会图书馆 2021666527](https://www.loc.gov/item/2021666527/) 来源标为台湾国家图书馆，说明数字展示覆盖序、目录和卷一。公开页面列 [12 幅序目资源](https://www.loc.gov/resource/gdcwdl.wdl_18718_001/?st=gallery) 与 [37 幅卷一资源](https://www.loc.gov/resource/gdcwdl.wdl_18718_002/?st=gallery)，另提供 [IIIF 清单](https://www.loc.gov/item/2021666527/manifest.json) 与 PDF 下载控件。与 05933 的具体副本同一性待按藏印和卷端复核。LOC 对“Volume 1 / Volume 2”的对象分组，不能直接用作原书卷次。
- 下一步取卷一影像并记录 Canvas 或物理页与原书叶码，按 B01 的 22 条候选起止锚点对读。卷中、卷下、附录继续核台湾国图影像入口及其[授权说明](https://rbook.ncl.edu.tw/NCLSearch/FAQ)。

## 外科心法两种版本

- 笈成转录指向早稻田大学东溪堂本 [ヤ09 00584 0034](https://www.wul.waseda.ac.jp/kotenseki/html/ya09/ya09_00584_0034/index.html)。桌面浏览器实见馆方维护页，待恢复后读取卷册 PDF 或 IIIF 索引。馆方允许个人研究保存及学术网页链接，公开刊载数字图像按[馆方规则](https://www.waseda.jp/library/user/using-images/)处理。
- 中国国家图书馆嘉靖十七年蔡经刻本的 [Commons 目录](https://commons.wikimedia.org/wiki/Category:立齋外科心法) 有四册，目录标注第 1 册卷首、第 2 册卷三、第 3 册卷四、第 4 册卷五。第 1 册正文边界、版本实际存卷及缺叶仍按图核查。不得把此组直接当作七卷本。
  - 第 1 册 [原 PDF](https://upload.wikimedia.org/wikipedia/commons/5/51/NLC892-411999011191-87985_立齋外科心法_第1冊.pdf)，文件页报 46 页。
  - 第 2 册 [原 PDF](https://upload.wikimedia.org/wikipedia/commons/a/a1/NLC892-411999011191-87471_立齋外科心法_第2冊.pdf)，文件页报 25 页。
  - 第 3 册 [原 PDF](https://upload.wikimedia.org/wikipedia/commons/4/4c/NLC892-411999011191-87472_立齋外科心法_第3冊.pdf)，文件页报 19 页。
  - 第 4 册 [原 PDF](https://upload.wikimedia.org/wikipedia/commons/8/89/NLC892-411999011191-87508_立齋外科心法_第4冊.pdf)，文件页报 24 页。

## 日本国立公文书馆独立见证

[302-0001 薛氏医按父记录](https://www.digital.archives.go.jp/file/en/1076589) 中实见以下卷册链接：

- [外科心法卷一至三](https://www.digital.archives.go.jp/item/en/578375) 与 [卷四至七](https://www.digital.archives.go.jp/item/en/578376)。
- [外科精要卷三](https://www.digital.archives.go.jp/item/en/578377)。
- [外科经验方卷一](https://www.digital.archives.go.jp/item/en/578379)。

馆方[二次利用政策](https://www.digital.archives.go.jp/secondary-use?lang=ja)允许复制和再分发其提供的数字内容，并建议注明出处。卷册条目、目录开放状态、图像是否在线取得分别查证。前期资料中的 0032 若作为件名号，对应[外科枢要卷一、二](https://www.digital.archives.go.jp/item/en/578182)，并非外科经验方。后续请使用具体条目 URI，排除册次与件名号混读。

## 未完成项

下一批需取嘉靖卷上、七卷本《外科心法》和《外科经验方》原始影像，核对逐卷首尾及覆盖，计算字节数和 SHA-256。桌面浏览器在验证台湾国图及《外科经验方》条目时断开。公开检索路径已核到上述入口，但截图与原件下载无法在剩余环境执行。此提交仅补入口、状态与下一步，原影像与 22 条嘉靖本定位尚待交付。
