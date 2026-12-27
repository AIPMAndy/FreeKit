# FreeKit · 星觉科技免费网页工具箱

FreeKit 收录 AI 酋长 Andy 和星觉科技的在线工具、资源库和实践指南。中文和 English 各有独立静态页面。搜索支持项目名、中文用途和英文关键词。分类、类型和收藏可同时筛选。

[FreeKit](https://k.a6no1.cn/) · [原 GitHub Pages 地址](https://aipmandy.github.io/FreeKit/) · [现有 ChatGPT Sites](https://freekit.andyaipm.chatgpt.site/) · [English source](en/index.html)

## 使用

1. 首屏搜索支持任务名、项目名和中英文关键词。用方向键选择建议，回车直达项目。按 ⌘K 或 Ctrl+K 可以直接搜索完整目录。
2. 点工具箱上的照片、遮挡和校验图标可以试用样例。点「压缩自己的图片」处理本机的静态 JPG、PNG 或 WebP。拖动分界线对照细节，按需要下载副本。切换语言或刷新时需要重新选图。
3. 常用工具可以直接打开。点「查看全部 21 款工具」会筛出网页工具。分类和类型可以叠加，复制筛选链接时排除搜索词和收藏记录。切换中英文会保留筛选。浏览器记住主动选择的语言。
4. 首页、实操页和失效链接页均提供微信 AIPMAndy、[X @AIPMAndy](https://x.com/AIPMAndy)、个人官网、公司官网和 GitHub。微信复制失败时可以手动复制选中的文字。页面内只记录本次打开期间的匿名动作计数，未接入第三方统计。
5. 图片压缩、截图遮挡和 JSONL 校验各有中英文页面和分享封面。图片压缩页可以复制设置链接，接收者看到相同格式和最长边的雪山样图。图片、文件名和咨询草稿不进入链接。视觉素材包含由 OpenAI ImageGen 制作的工具箱和原有雪山样图。
6. 在「收藏 → 迁移收藏」导出 JSON，到另一台设备或新域名手动导入。只合并当前目录里的项目名，不包含搜索词。不同域名无法直接读取旧浏览器的收藏。迁移前，原站需先提供带导出功能的版本。

## 本机处理与咨询

单张图片上限为 16 MB 和 2400 万像素。静态图片最长边可选 960、1600 或 2400 像素，小图不放大。JPG 导出会将透明区域转换为白色。输出比原文件大时会明确提示。原始照片不会上传，页面也不会将文件写入浏览器存储。批量处理仍可使用 FreePhoto。

创作者可以自选发布频率和瓶颈，生成一段可复制的咨询草稿。用户决定是否自行发送，不需要登录或付费才能导出。页面在本次访问中用 Performance API 记录操作次数，不收集用户身份或正文。复制设置、请求下载和复制咨询均不能证明接收或付费。

## 本地运行与核对

需要 Python 3，无需安装前端依赖。可以直接打开已生成的 `index.html`，也可以在仓库根目录运行。

```sh
python3 scripts/build.py
python3 -m http.server 8000
```

`projects.json` 保存目录。模板、样式和交互位于 `src/`，生成器输出 `index.html`、`en/index.html`、`favicon.png`、`sitemap.xml` 和 `llms.txt`。更新源文件后一起提交生成文件。

```sh
python3 -B -m unittest discover -s tests
python3 -B scripts/audit_catalog.py
python3 -B scripts/package.py --preview
```

目录审计使用公开 GitHub API，输出候选和移除项供人工核对。预览输出在 `dist/`，包含两种语言和 `noindex`。可直接打开 `dist/index.html`。双语共用收藏的验收请在 `dist` 下运行 `python3 -m http.server 8000 --bind 127.0.0.1` 并访问 `http://127.0.0.1:8000/`，部分浏览器会为每个本地文件隔离存储。

## Agent 检索工具

从 [AGENTS.md](AGENTS.md)、[llms.txt](llms.txt) 或页面头部的 `rel="ai-catalog"` 发现 [工具索引](agent/tools.json)。只需匿名 GET。索引包含中英用法、输入输出、限制、用途列表、请求与响应 JSON Schema、错误恢复说明。按 `purposes` 查用途，按 `category` 查站内分类，多个条件取交集。用途可以重叠。没有检索服务端点，给静态文件追加查询参数不会执行搜索。

在仓库根目录用 Python 3.9 以上版本启动本机候选。已启动时直接使用下方的检索命令。

```sh
python3 -B scripts/package.py --preview
python3 -I -m http.server 41948 --bind 127.0.0.1 --directory dist
```

在另一终端运行独立客户端。也可以从标准输入传入 JSON。客户端只读取同一站点下两份公开 JSON，在本地匹配工具名、关键词和用途。查询内容不写入 URL，客户端不会打开工具或提交数据。

```sh
python3 -I scripts/freekit_search.py http://127.0.0.1:41948/ '{"q":"压缩图片","purpose":"image"}'
python3 -I scripts/freekit_search.py http://127.0.0.1:41948/ '{"q":"NDJSON","category":"dev","lang":"en"}'
python3 -I scripts/freekit_search.py http://127.0.0.1:41948/ '{"action":"submit"}'
```

前两条命令分别返回 FreePhoto 和 FreeJSONL。第三条故意请求无权执行的操作，返回 `READ_ONLY` 和退出码 1。成功时退出码为 0。传入 `{}` 从第一页开始，下一次沿用原条件，把 `next_offset` 填入 `offset`，直到该值为 null。图片、打码和 JSONL 三个指南还带有可在本机验证的 `sample.input` 与 `sample.expected`。遇到握手问题时保留证书校验，区分 TLS、HTTP 状态和正文差异。

构建沿用 `projects.json` 和 `website-audit.json`，只纳入已核验且类型为 `tool` 的公开网页工具。维护用法时修改 `scripts/tool_usage.py`，再运行构建与测试。独立客户端、静态索引和页面中的原有业务逻辑彼此独立。

## 公开入口核验

2026-12-06 UTC 复查原候选的 142 项，并补入两个有实际源码的新项目。当前目录共 144 项。逐项读取公开 README 或托管源码，结合 GitHub 主页及 Pages 记录、托管目录、sitemap 和现有公开 Sites，匿名检查目录内的 162 个候选 URL 核对项目归属及页面正文。

本轮找回 70 个项目入口，加上原候选的 13 个，现有 **83 个已核验入口**。其中 21 个网页工具、50 个在线阅读页、12 个项目站。另有 58 项仅找到公开源码、3 项待核、0 项明确访问受限。

核验通过的卡片用主按钮打开对应网站，源码放在同卡片。其余卡片打开源码，并展示状态。[逐项核验清单](website-audit.md) · [结构化证据](website-audit.json)

## 许可与收藏

FreeKit 目录仓当前无单独 LICENSE。项目的代码许可与内容授权详见各原仓。历史抽查与 v0.2 测试可查看 [review.json](review.json) 和 [test-results.json](test-results.json)。

收藏保存在当前浏览器。浏览器存储受限或收藏记录损坏时，页面会说明本次会话的存储限制。可用现有浏览器回归脚本 `python3 -B tests/browser_catalog.py` 复现桌面、移动和存储检查，需已有 Playwright 与 Chromium。

## 部署

GitHub Pages 使用 FreeKit 仓库的 `main` 分支和根目录。项目的 `CNAME` 文件定义独立站域名。生成器据此设置中英页面的 canonical、语言版本、分享地址、robots.txt、站点地图和 404 返回链接。目录中的独立分站沿用各自的网址。

切换时仅绑定本项目并将 DNS 中的 `k` 指向 `aipmandy.github.io`。保留账户根站、公司网站和其他记录。发布后核对 HTTPS、原 `/FreeKit/` 首页及各深层链接的跳转。收藏保存在各自域名下，迁移前可在原站导出再到新站导入。

`scripts/package.py` 仅生成独立站，`FREEKIT_CHANNEL` 默认值为 `standalone-web`。显式传入其他渠道会在写入前停止。不要将整站、联系模块、分享封面或导出流程复制到受限应用中。

默认打包使用项目域名，本地构建不改变公开解析。为其他静态地址打包时，给 `FREEKIT_SITE_URL` 提供该部署的准确 HTTPS 地址。指定原项目地址会生成不含独立域名配置的子路径包。

```sh
FREEKIT_SITE_URL=https://example.org/ python3 -B scripts/package.py
```

独立发布包的 canonical、hreflang 和站点地图引用其配置地址。FreeKit 的首选索引入口为 `https://k.a6no1.cn/`。

上线后运行 `python3 -B tests/live_catalog.py` 可逐字节比对匿名访问的双语首页、指南、封面、站点地图和 robots.txt，并确认原 Pages 地址跳转后的主机、路径和内容。候选 CI 用本地测试服务器单独检查待发布文件和浏览器操作。

AI 酋长 Andy / 星觉科技 · [个人官网](https://metaver.vip/) · [星觉科技官网](https://www.a6no1.cn/) · [GitHub @AIPMAndy](https://github.com/AIPMAndy) · 微信 `AIPMAndy`
