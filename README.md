# FreeKit · 星觉科技公开工具库

FreeKit 收录 AI 酋长 Andy 和星觉科技的在线工具、资源库和实践指南。中文和 English 各有独立静态页面。搜索支持项目名、中文用途和英文关键词。分类、类型和收藏可同时筛选。

[GitHub Pages](https://aipmandy.github.io/FreeKit/) · [现有 ChatGPT Sites](https://freekit.andyaipm.chatgpt.site/) · [English source](en/index.html)

## 使用

1. 在搜索框输入用途或项目名，例如 `截图打码`、`image compression` 或 `JSONL`。桌面用 `Ctrl+K` / `⌘K` 聚焦搜索。
2. 将类型选为「在线入口」可直接打开对应页面。用星标收藏项目，用页眉的「收藏」查看保存的条目。收藏保存在当前网站的浏览器存储。
3. 搜索下方可复制微信号，并直接访问 Andy 个人官网和星觉科技公司官网。使用指南下有图片转换、JSONL 校验和截图遮挡演示。内容创作者可继续查看官网的个人 AI + IP 陪跑。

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

目录审计使用公开 GitHub API，输出候选和移除项供人工核对。预览输出在 `dist/`，包含两种语言和 `noindex`。

## 收录与许可

2026-12-05 UTC 的匿名 GitHub 清单返回 148 个公开仓库。排除 3 个 fork、1 个归档仓及个人资料、托管源和 FreeKit 自身共 3 项后，剩 141 个独立仓库。另收录已有 Pages 托管的 FreeJSONL，目录共 142 项。23 项的 README 或公开源码说明已核对，13 个在线入口通过匿名 HTTP 检查。其余条目保留公开仓库入口和待复核标记。证据与操作测试有各自的口径，见 [review.json](review.json)。

项目代码与内容的具体许可见各原仓。FreeKit 目录仓当前无单独 LICENSE。历史 v0.2 的测试快照保留在 [test-results.json](test-results.json)。

## 部署

GitHub Pages 已使用本仓的 `main` 分支和根目录。根目录生成文件的 canonical 为当前 Pages 地址。GitHub Pages 项目受站点根目录的 robots.txt 管理，页面本身声明可索引；项目站点地图包含中英两个入口。合并候选会触发 Pages 发布，应在发布后重新核对双语页面、站点地图和匿名访问。

为已授权的其他静态地址打包时，给 `FREEKIT_SITE_URL` 提供该部署的准确 HTTPS 地址。

```sh
FREEKIT_SITE_URL=https://freekit.andyaipm.chatgpt.site/ python3 -B scripts/package.py
```

发布包的 canonical、hreflang 和站点地图引用配置的生产地址。若在现有 Sites 发布与 Pages 相同的目录，先确定哪个地址作为首选索引入口。

AI 酋长 Andy / 星觉科技 · [个人官网](https://metaver.vip/) · [星觉科技官网](https://www.a6no1.cn/) · [GitHub @AIPMAndy](https://github.com/AIPMAndy) · 微信 `AIPMAndy`
