# FreeKit · 星觉科技免费网页工具箱

FreeKit 收录 AI 酋长 Andy 和星觉科技的在线工具、资源库和实践指南。中文和 English 各有独立静态页面。搜索支持项目名、中文用途和英文关键词。分类、类型和收藏可同时筛选。

[GitHub Pages](https://aipmandy.github.io/FreeKit/) · [现有 ChatGPT Sites](https://freekit.andyaipm.chatgpt.site/) · [English source](en/index.html)

## 使用

1. 点「开始使用」跳至常用任务，目录同时筛出 21 个网页工具。首屏可选 JPG 或 PNG 下载转换后的样图。样图由 OpenAI ImageGen 生成，浏览器在本机转换，不读取用户文件。处理自己的图片请打开 FreePhoto。
2. 在搜索框输入用途或项目名，例如 `截图打码`、`image compression` 或 `JSONL`。桌面用 `Ctrl+K` / `⌘K` 聚焦搜索。
3. 将类型选为「在线入口」可直接打开对应页面。用星标收藏项目，用页眉的「收藏」查看保存的条目。收藏保存在当前网站的浏览器存储。
4. 首屏按钮下可复制微信号，并直接访问 Andy 个人官网和星觉科技公司官网。使用指南下有图片转换、JSONL 校验和截图遮挡演示。内容创作者可继续查看官网的个人 AI + IP 陪跑。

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

## 公开入口核验

2026-12-06 UTC 复查原候选的 142 项，并补入两个有实际源码的新项目。当前目录共 144 项。逐项读取公开 README 或托管源码，结合 GitHub 主页及 Pages 记录、托管目录、sitemap 和现有公开 Sites，匿名检查目录内的 162 个候选 URL 核对项目归属及页面正文。

本轮找回 70 个项目入口，加上原候选的 13 个，现有 **83 个已核验入口**。其中 21 个网页工具、50 个在线阅读页、12 个项目站。另有 58 项仅找到公开源码、3 项待核、0 项明确访问受限。

核验通过的卡片用主按钮打开对应网站，源码放在同卡片。其余卡片打开源码，并展示状态。[逐项核验清单](website-audit.md) · [结构化证据](website-audit.json)

## 许可与收藏

FreeKit 目录仓当前无单独 LICENSE。项目的代码许可与内容授权详见各原仓。历史抽查与 v0.2 测试可查看 [review.json](review.json) 和 [test-results.json](test-results.json)。

收藏保存在当前浏览器。浏览器存储受限或收藏记录损坏时，页面会说明本次会话的存储限制。可用现有浏览器回归脚本 `python3 -B tests/browser_catalog.py` 复现桌面、移动和存储检查，需已有 Playwright 与 Chromium。

## 部署

GitHub Pages 已使用本仓的 `main` 分支和根目录。根目录生成文件的 canonical 为当前 Pages 地址。GitHub Pages 项目受站点根目录的 robots.txt 管理，页面本身声明可索引；项目站点地图包含中英两个入口。合并候选会触发 Pages 发布，应在发布后重新核对双语页面、站点地图和匿名访问。

默认打包使用现有 GitHub Pages 地址。为已授权的其他静态地址打包时，给 `FREEKIT_SITE_URL` 提供该部署的准确 HTTPS 地址。

```sh
FREEKIT_SITE_URL=https://freekit.andyaipm.chatgpt.site/ python3 -B scripts/package.py
```

独立发布包的 canonical、hreflang 和站点地图引用其配置地址。FreeKit 的首选索引入口是 GitHub Pages。现有 Sites 的 `/robots.txt` 和 `/sitemap.xml` 在匿名核验中均返回首页 HTML，正式索引使用 Pages。

上线后的独立核验可从获准发布的提交运行 `python3 -B tests/live_catalog.py`。它逐字节比对匿名访问的中英文首页、站点地图和核验记录，并检查 origin 根目录的 robots 响应。候选 CI 在本地测试服务器运行相同的文件比对和浏览器回归。

AI 酋长 Andy / 星觉科技 · [个人官网](https://metaver.vip/) · [星觉科技官网](https://www.a6no1.cn/) · [GitHub @AIPMAndy](https://github.com/AIPMAndy) · 微信 `AIPMAndy`
