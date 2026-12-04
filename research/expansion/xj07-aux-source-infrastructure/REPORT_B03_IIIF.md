# XJ-07-AUX B03｜日本国立公文书馆 IIIF 清单验证

核查日期为 2026-12-04。接续辅助提交 `e87c89bfbf5366830b1814d1ee446f532d531f85`。本轮查得主线 PR #10 的 head 仍为 `3fce0e9c5fb75a5ca87a48e3e0fe7ce3c25c67b8`，PR 基线为 `0b6208d000c0ef2823456a970f60b14782183dfa`。B01 的辅助 [validate-corpus](https://github.com/caic99/xue-ji-corpus/actions/runs/47071835971) 已通过。

馆藏为日本国立公文书馆 [302-0001《薛氏医按》](https://www.digital.archives.go.jp/file/en/1076589)。下表件号、册序、件名号来自馆目，影像总数及首末 Canvas 来自浏览器实际打开并解析的 IIIF Presentation 2 清单。

| 馆目题名 | 册序 | 件名号 | 条目 | 影像数 | 首末 Canvas 标识 |
| --- | --- | --- | --- | ---: | --- |
| 外科心法卷一至三 | 0027 | 0030 | [578375](https://www.digital.archives.go.jp/item/en/578375) · [IIIF](https://www.digital.archives.go.jp/api/iiif/578375/manifest.json) | 94 | C103127567900 至 C103127577200 |
| 外科心法卷四至七 | 0028 | 0031 | [578376](https://www.digital.archives.go.jp/item/en/578376) · [IIIF](https://www.digital.archives.go.jp/api/iiif/578376/manifest.json) | 101 | C103127577400 至 C103127587400 |
| 外科精要（馆目题卷三） | 0031 | 0034 | [578377](https://www.digital.archives.go.jp/item/en/578377) · [IIIF](https://www.digital.archives.go.jp/api/iiif/578377/manifest.json) | 109 | C103127605900 至 C103127616700 |
| 外科经验方卷一 | 0032 | 0036 | [578379](https://www.digital.archives.go.jp/item/en/578379) · [IIIF](https://www.digital.archives.go.jp/api/iiif/578379/manifest.json) | 27 | C103127620600 至 C103127623200 |

- 册序 0032 同时登记《痈疽神秘验方》件名号 0035 和《外科经验方》件名号 0036。两个条目分别索引；《痈疽神秘验方》条目为 [578181](https://www.digital.archives.go.jp/item/en/578181)。
- 《外科经验方》首末 Canvas 的公开 JPEG 均实际打开，浏览器解码尺寸均为 3000 × 1935，清单资源声明尺寸为 6200 × 4000，应按下载文件实测尺寸记账。整卷下载界面已提交 1–27 幅请求，随后未在本地下载目录找到对应文件，因此整卷未登记为已下载。
- 其余三份已读清单，共 304 个 Canvas。目录题名及 Canvas 计数只确认可调用范围，卷端、版心及缺叶状态仍须逐幅核对。《外科精要》件名虽题卷三，清单列 109 幅，具体图像卷界需核。
- IIIF 清单 `license` 指向馆方[二次利用政策](https://www.digital.archives.go.jp/secondary-use)。正式归档时保留馆藏及条目出处。台湾国图嘉靖本从 05933 馆目点击阅览，未出现可供保存的影像。B02 另登记了美国国会图书馆卷上公开资源，待从其 IIIF 取图并按题签、藏印与卷端核对是否为同一副本。
- 本机 `curl -fsS --max-time 9 https://www.digital.archives.go.jp/api/iiif/578379/manifest.json` 退出码 6，提示域名解析失败。上述清单和两幅 JPEG 经浏览器访问确认。新增图像字节、SHA-256 和候选对应叶仍待归档。

## 美国国会图书馆嘉靖本卷上起点

B02 所列第一组公开影像除序与目录外，还覆盖卷上开头。已从馆方 [PDF 物理页 12](https://tile.loc.gov/storage-services/service/gdc/gdcwdl/wd/l_/18/71/8_/00/1/wdl_18718_001/wdl_18718_001.pdf#page=12) 核见右半为目录尾、左半为卷上卷首及第一篇起文。两组数字对象需接续阅读。馆藏原件的完整 PDF 字节及 22 条嘉靖本跨页定位仍待取得。本轮浏览器访问 LOC IIIF 未返回可解析清单，本机访问 LOC 文件域名仍报 DNS 错误。

## 给主线的续接入口

先用 B01 的 `case_page_mapping.jsonl` 对读承应本 22 条定位；嘉靖本以 B02 登记的美国国会图书馆卷上对象补证。需要日本馆藏图像时，从对应 IIIF 清单的 `sequences[0].canvases` 依序读取 `images[0].resource["@id"]`。保存每幅的 Canvas URI、实测尺寸、字节数和 SHA-256，再标卷首、卷末和重复或缺失叶。首选以 578379 的 27 幅核一卷范围，其次处理 578375、578376 的七卷边界。
