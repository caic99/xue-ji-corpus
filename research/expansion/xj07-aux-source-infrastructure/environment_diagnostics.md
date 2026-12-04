# XJ-07-AUX 运行环境记录

- 本机 Git 直接访问仍失败。git ls-remote 与 git clone 返回 128，错误为 Could not resolve host: github.com。
- 本机 curl -sSIL 对 github.com、gitlab.com、jicheng.tw、www.kanripo.org、rbook.ncl.edu.tw、www.wul.waseda.ac.jp、ci.nii.ac.jp、www.digital.archives.go.jp、commons.wikimedia.org 及 upload.wikimedia.org 返回 6。此为执行环境的域名解析失败，未得到站点 HTTP 响应。
- Chrome 可访问 GitLab v4 的公开分支及目录 API。通过固定提交文件页的原始下载按钮取得四个 HTML。下载事件监听未返回文件路径，通过检查本机下载文件与 GitLab blob SHA-1 的一致性确认成功。
- Chrome 可访问 Commons 文件页。通过原分辨率下载取得两个字节完全一致的承应本 PDF 副本。用于交接的原文件链接见 scan_manifest.jsonl。
- GitHub 连接器提供固定提交和 Base64 blob，三项 Kanripo 文件经 git hash-object 验证。借此前本机副本的核心正文复跑检索前，先与固定 main 的 Git blob SHA-1 核对。
- Python 3.15.0 与随桌面运行环境提供的 Node.js 24.22.3 均实跑。pip download --no-deps 对 OpenCC 1.4.2 未找到可用发行包，本轮未安装成功。
- Ghostscript 10.08.0 完成 124 页渲染。归档选页以 200 dpi 灰度 JPEG 生成，保留全页布局和馆章，原彩色/原始像素见 PDF。SHA-256 由本地 shasum 与 Python hashlib 计算。
- 早稻田《外科精要》馆目可定位到 ya09_00584_0038。部分馆藏网页在公开检索工具中无法打开。日本国立公文书馆及其他见证尚无本批影像字节。IIIF、DjVu 无本批目标原件可登记，后续按实际来源测试。
