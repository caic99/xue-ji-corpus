# 薛己医案原始书影

以 [固定 160 案名册](../samples/manifest_160_v1.csv) 为范围。归档对象为已有整案书影复核记录的见证及其对应页面。固定160案的归档覆盖已齐，见[最后四案归档](batch_2026-12-02_kcly_final.md)。[前三案增补](batch_2026-12-02_kcly.md)保留当时进度。[第二批交付记录](batch_2026-12-02.md)保留当时进度。首批状态见 [2026 年 12 月 1 日批次记录](batch_2026-12-01.md)。

## 为专家审核取图

读取 UTF-8 [manifest.jsonl](manifest.jsonl)，按 `case_id` 筛选，按 `witness_id` 和 `source_part` 分组，每组按 `reading_order` 升序排列。每组有 `page_count_for_case` 条记录。只有该组所有行的 `image_status` 都为 `archived` 才能生成完整书影包。不同见证的页面分别呈现。`image_path` 和 `crop_path` 均相对于仓库根目录，通过同一提交的 GitHub Raw 或 Contents API 获取实际图像。一个页面可被多案引用。

完整页为主证据。局部 PNG 是从对应完整页裁出的辅助图像，可能包含边缘邻列。`crop_bbox` 为左上原点的像素坐标 `[x, y, width, height]`。页内右半叶先于左半叶，列号从各半叶右侧起算。案文起止参见 `case_boundary` 及 `existing_review_ref`。若该记录来自并行交付分支，请使用 `existing_review_repository` 和 `existing_review_commit` 定位固定版本。

PDF 和 DjVu 按文件物理页从 1 计数。IIIF 按源册画布从 1 计数，完整画布 URI 为 `canvas_id`，不同册通过 `source_part` 区分。IIIF 的 `source_file_sha256` 指原服务响应图像，清单哈希单列为 `source_manifest_sha256`。PDF / DjVu 的 `source_file_sha256` 为整份原始文件哈希。历史图像哈希另存为 `historical_image_sha256`，实际归档哈希为 `image_sha256`，裁图另有 `crop_sha256`。

`simplified_reading_delivered` 指该批证据基线已交付的简体正文。`simplified_reading_branch` 若有值，则指可取得正文的固定并行提交。该值独立于书影复核记录所在的 `existing_review_commit`。

## 每批交付

1. 按整案复核记录列齐所有页，摘录逐页半叶、列号和案界。优先复用历史哈希一致的原页，或使用原文件哈希一致的 PDF / DjVu 重渲染；保留源文件、历史图像及归档文件三类哈希。首次见到的来源需确认图像权利及馆方来源。
2. 优先按历史渲染分辨率输出完整页，一般长边 3000–3600 像素。无损 PNG 或高质量 JPEG 均可。保留版心、半叶和附注，避免锐化、降噪和重新排版。每见证每页只提交一个完整页面。可确认范围时，再裁出包含该案全文的辅助图像并记录坐标。
3. 对不能公开或尚未取得的页面，以 `rights_unresolved` 或 `awaiting_source_bytes` 入索引，并填写 `status_reason` 及原始来源。图像路径、哈希和尺寸留空。尊重来源条款并在审核材料中沿用 `attribution`，对裁图注明变更。
4. 提交图像实际字节及同步更新的索引。运行 `python3 research/scan_images/check_archive.py`。提交后从 GitHub 按固定 commit 读取图像并重新校验哈希。交付报告记录全案图像覆盖、独立页、裁剪覆盖、缺页及原因。

归档与专家人工审定是两项独立状态。图像依据各自来源条件再利用。[东京大学总合图书馆图像条款](https://www.lib.u-tokyo.ac.jp/ja/library/general/reuse)适用于对应东大见证。国图和 CADAL 图像使用索引所列 Commons 具体文件的公有领域标记，并保留藏所和文件来源。通过国图另行取得的未开放扫描件需按馆方条款单独核查。
