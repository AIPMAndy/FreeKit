# FreeKit · 星觉公开项目导航

FreeKit v0.2 brings together 138 public AIPMAndy projects in a static, bilingual catalog with search, filters and local favorites.

## 如何使用 / Usage

按名称或分类搜索；可叠加项目类型和已核对页面筛选，并收藏常用项目。收藏与语言偏好保存在当前浏览器的 localStorage（浏览器禁用存储或清除站点数据时可能无法保留），不会同步到其他设备。存储不可用或收藏数据损坏时页面会提示当前会话限制，不覆盖损坏的收藏记录。点击项目名或源码进入相应仓库；只有历史页面已核对的条目才提供直接页面入口。

此导航不是 138 个项目的功能认证，也不是所有项目的统一开源许可证。核对日期见 [review.json](review.json)，每个项目的许可及证据见 [projects.json](projects.json)。

## Run locally

Open `index.html` directly or serve the repository locally:
```sh
python3 scripts/build.py
python3 -m http.server 8000
```

The catalog lives in `projects.json`, the page template in `src/template.html`. Run `python3 tests/test_catalog.py` to test the listing eligibility rules. Run `python3 scripts/audit_catalog.py` to compare the catalog against public repositories; changes are review-only and are not published automatically.

Run the reproducible browser regression with `python3 -m pip install playwright==1.51.0`, `python3 -m playwright install chromium`, then `python3 tests/browser_catalog.py`. It rebuilds the actual catalog and checks keyboard, search, filters, favorites, storage failures, language, and 360/390/1280px layouts. This default run is a local-file test, not a real-device audit. For the published Pages site, run `FREEKIT_LIVE=1 python3 tests/browser_catalog.py` against a checkout of the deployed commit. The live mode waits for HTTP 200 and exact SHA-256 matches for the homepage, project data and review evidence, then repeats the browser checks against the deployed homepage (including response byte comparison). The main-branch CI runs both modes. A successful deployment alone is not proof that the public URL serves the intended bytes.

## Publish

For the first release, use the dedicated repository's Settings → Pages → Deploy from a branch → main → /(root). The checked-in `index.html` and `.nojekyll` require no server, external package or build action. The Pages deployment log for [ab54ffa](https://github.com/AIPMAndy/FreeKit/actions/runs/47638128643) reports https://aipmandy.github.io/FreeKit/ as the environment URL. Public HTTP and browser validation is tracked separately in the catalog CI; do not infer it from the deployment status alone.

Alternatively, run `python3 scripts/package.py` to generate `dist/` for a separately authorized static host. Set FREEKIT_SITE_URL only to the actual deployment URL to generate canonical metadata and a sitemap.

## Review boundaries

The 2026-12-04 audit found 140 eligible public repositories, excluded the profile and hosting-source repositories, and retained 138 projects. 16 README/license pairs were reviewed; seven project pages were retrievable, not independently functionally tested. The remaining 122 entries are provisional public repository links, not a guarantee of verified functionality or open-source licensing. FreeCover editor is unverified. See `review.json`.

The archived in-memory Chromium test report records 20 checks, not a live production audit. No paid infrastructure, credentials, private repositories, or other sites are needed for this release.

## License and contributions / 许可与贡献

At the audited revision, FreeKit has no root `LICENSE` file; public access alone does not grant an open-source license. Check each linked project's own license before reuse. To report an incorrect entry, include its public repository URL, evidence and review date in an issue or pull request; do not add private repositories or unverified live links.

## 作者与联系 / Author

AI 酋长 Andy · 微信 `AIPMAndy` · [个人官网](https://metaver.vip/) · [公司官网](https://www.a6no1.cn/) · [咨询与服务](https://metaver.vip/services)。
