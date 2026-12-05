# FreeKit · 星觉公开项目导航

FreeKit v0.2 brings together 138 public AIPMAndy projects in a static, bilingual catalog with search, filters and local favorites.

## Run locally

Open `index.html` directly or serve the repository locally:
```sh
python3 scripts/build.py
python3 -m http.server 8000
```

The catalog lives in `projects.json`, the page template in `src/template.html`. Run `python3 tests/test_catalog.py` to test the listing eligibility rules. Run `python3 scripts/audit_catalog.py` to compare the catalog against public repositories; changes are review-only and are not published automatically.

## Publish

For the first release, use the dedicated repository's Settings → Pages → Deploy from a branch → main → /(root). The checked-in `index.html` and `.nojekyll` require no server, external package or build action. The proposed GitHub Pages address is https://aipmandy.github.io/FreeKit/; confirm publication and HTTP behavior before promoting it.

Alternatively, run `python3 scripts/package.py` to generate `dist/` for a separately authorized static host. Set FREEKIT_SITE_URL only to the actual deployment URL to generate canonical metadata and a sitemap.

## Review boundaries

The 2026-12-04 audit found 140 eligible public repositories, excluded the profile and hosting-source repositories, and retained 138 projects. 16 README/license pairs were reviewed; seven project pages were retrievable, not independently functionally tested. The remaining 122 entries are provisional public repository links, not a guarantee of verified functionality or open-source licensing. FreeCover editor is unverified. See `review.json`.

The archived in-memory Chromium test report records 20 checks, not a live production audit. No paid infrastructure, credentials, private repositories, or other sites are needed for this release.
