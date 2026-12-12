#!/usr/bin/env python3
"""Render the same static catalog for both languages without runtime dependencies."""

from base64 import b64encode
import html
import json
import re
from pathlib import Path
from shutil import copyfile, copytree
from urllib.parse import urlsplit
from xml.etree import ElementTree

from site_copy import (
    CATEGORIES, COPY, ENTRY_ACTION, KINDS, QUICK_LINKS, RECIPES, SCREEN_COPY,
    SOURCE_ACTION, WEBSITE_STATUS,
)

ROOT = Path(__file__).resolve().parents[1]
PAGES_URL = "https://aipmandy.github.io/FreeKit/"
REPO_ROOT = "https://github.com/AIPMAndy/"
COMPANY_URL = "https://www.a6no1.cn/"
ANDY_URL = "https://metaver.vip/"
AUTHOR_NAMES = ("AI 酋长 Andy", "AI Chief Andy")
AUDIT_FILE = "website-audit.json"
LANGUAGES = (("zh-CN", "", "zh_CN"), ("en", "en/", "en_US"))
KEY = re.compile(r"[A-Za-z0-9._-]+")
PLACEHOLDER = re.compile(r"@@([A-Z_]+)@@")
EXCLUDED = {"aipmandy", "aipmandy.github.io", "freekit"}
OPEN_LINK = 'target="_blank" rel="noopener noreferrer"'


def escape(value):
    return html.escape(str(value), quote=True)


def json_script(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def public_base(value):
    parts = urlsplit(value)
    if (parts.scheme != "https" or not parts.hostname or parts.username or parts.password
            or parts.query or parts.fragment):
        raise ValueError("Use the configured public HTTPS base URL")
    return value.rstrip("/") + "/"


def validate_rows(rows, website_checks):
    known = set()
    for row in rows:
        name = row["name"]
        slug = name.lower()
        source_path = row.get("source_path")
        if not KEY.fullmatch(name) or slug in known or slug in EXCLUDED or slug in (".", ".."):
            raise ValueError(f"Invalid or duplicate project: {name}")
        if source_path:
            if not all(KEY.fullmatch(part) and part not in (".", "..") for part in source_path.split("/")):
                raise ValueError(f"Invalid hosting source path: {name}")
            expected = f"{REPO_ROOT}AIPMAndy.github.io/tree/main/{source_path}"
        else:
            expected = REPO_ROOT + name
        if row["url"] != expected or row["category"] not in CATEGORIES or row["category"] == "all":
            raise ValueError(f"Invalid source or category: {name}")
        if row["kind"] not in KINDS or row["kind"] in ("all", "online", "webtool"):
            raise ValueError(f"Invalid project type: {name}")
        check = website_checks.get(name, {})
        status = row.get("website_status")
        live = row.get("online_url")
        if status not in WEBSITE_STATUS or check.get("status") != status:
            raise ValueError(f"Missing website audit row: {name}")
        if bool(live) != (status == "verified"):
            raise ValueError(f"Website link and audit status disagree: {name}")
        if live:
            online = urlsplit(live)
            evidence = check.get("selected") or {}
            if (online.scheme != "https" or not online.hostname or "." not in online.hostname
                    or online.username or online.password
                    or row.get("entry_type") not in ENTRY_ACTION
                    or row["entry_type"] != evidence.get("type")
                    or evidence.get("final") != live or evidence.get("http") != 200
                    or not evidence.get("title") or not evidence.get("content_signal")):
                raise ValueError(f"Online link needs public project content evidence: {name}")
        known.add(slug)


def icon(name):
    return f'<span class="ui-icon icon-{name}" aria-hidden="true"></span>'


def project_card(row, lang):
    name = row["name"]
    category = row["category"]
    kind = row["kind"]
    live = row.get("online_url")
    if live and kind == "unreviewed":
        kind = row["entry_type"]
    description = row["zh" if lang == 0 else "en"]
    website_title = row.get("website_title", "")
    terms = " ".join([
        name, row["zh"], row["en"], website_title, *CATEGORIES[category], *KINDS[kind],
        row.get("license") or "", *row.get("tags", []),
    ])
    status = WEBSITE_STATUS[row["website_status"]][lang]
    if row.get("license"):
        status = f'{status} · {row["license"]}'
    badge = CATEGORIES[category][lang]
    source = SOURCE_ACTION[lang]
    if live:
        action = ENTRY_ACTION[row["entry_type"]][lang]
        links = (
            f'<a class="project-action primary" href="{escape(live)}" {OPEN_LINK}>{action}</a>'
            f'<a class="project-action" href="{escape(row["url"])}" {OPEN_LINK}>{source}</a>'
        )
    else:
        links = f'<a class="project-action primary" href="{escape(row["url"])}" {OPEN_LINK}>{source}</a>'
    if description.rstrip(".") in ("公开 GitHub 项目", "Public GitHub project"):
        description = website_title
    details = f"  <p>{escape(description)}</p>\n" if description else ""
    return (
        f'<article class="project" data-name="{escape(name)}" data-category="{category}"'
        f' data-kind="{kind}" data-entry="{escape(row.get("entry_type", "") if live else "")}" data-online="{str(bool(live)).lower()}" data-website-status="{row["website_status"]}" data-terms="{escape(terms)}">\n'
        f'  <div class="project-top"><span class="project-badge {category}">{icon(category)}{escape(badge)}</span>'
        f' <button class="star js-only" type="button" aria-pressed="false"'
        f' aria-label="{SCREEN_COPY["favorite"][lang]} {escape(name)}">{icon("favorite")}</button></div>\n'
        f'  <h3><a href="{escape(live or row["url"])}" {OPEN_LINK}>{escape(name)}</a></h3>\n'
        f'{details}'
        f'  <div class="project-foot"><span class="project-status">{escape(status)}</span>{links}</div>\n'
        f'</article>'
    )


def quick_links(by_name, lang):
    return "\n".join(
        f'<li><a href="{escape(by_name[name]["online_url"])}" {OPEN_LINK}>'
        f'<span class="tool-art art-{art}" aria-hidden="true"></span>'
        f'<span><strong>{escape(summary[lang])}</strong><span class="quick-summary">{escape(name)} · {escape(scope[lang])}</span>'
        f'</span></a></li>'
        for name, art, summary, scope in QUICK_LINKS
    )


def recipes(by_name, lang):
    return "\n".join(
        f'<article class="recipe"><h3>{escape(title[lang])}</h3><p>{escape(steps[lang])}</p>'
        f'<a class="project-action" href="{escape(by_name[name]["online_url"])}" {OPEN_LINK}>'
        f'{("打开", "Open")[lang]} {escape(name)}</a></article>'
        for name, title, steps in RECIPES
    )


def seo_head(site, lang, online, preview):
    if preview:
        return '<meta name="robots" content="noindex,nofollow">'
    robots = '<meta name="robots" content="index,follow">'
    if not site:
        return robots
    code, suffix, _ = LANGUAGES[lang]
    url = site + suffix
    author = {
        "@type": "Person",
        "name": AUTHOR_NAMES[lang],
        "url": ANDY_URL,
        "sameAs": [REPO_ROOT.rstrip("/")],
    }
    alternatives = "\n  ".join(
        f'<link rel="alternate" hreflang="{alt}" href="{escape(site + path)}">'
        for alt, path, _ in LANGUAGES
    )
    schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "url": url,
        "name": COPY["TITLE"][lang],
        "description": COPY["DESCRIPTION"][lang],
        "inLanguage": code,
        "author": author,
        "citation": site + AUDIT_FILE,
        "isPartOf": {"@type": "WebSite", "name": "FreeKit", "url": site},
        "publisher": {
            "@type": "Organization",
            "name": ("星觉科技", "Xingjue Technology")[lang],
            "url": COMPANY_URL,
            "founder": author,
        },
        "mainEntity": {
            "@type": "ItemList",
            "name": KINDS["online"][lang],
            "numberOfItems": len(online),
            "itemListElement": [
                {"@type": "ListItem", "position": index, "name": row["name"], "url": row["online_url"]}
                for index, row in enumerate(online, start=1)
            ],
        },
    }
    return (
        f'{robots}\n  <link rel="canonical" href="{escape(url)}">\n  {alternatives}\n  '
        f'<link rel="alternate" hreflang="x-default" href="{escape(site)}">\n  '
        f'<meta property="og:url" content="{escape(url)}">\n  '
        f'<meta name="author" content="{escape(author["name"])}">\n  '
        f'<meta property="og:locale:alternate" content="{LANGUAGES[1 - lang][2]}">\n  '
        f'<script type="application/ld+json">{json_script(schema)}</script>'
    )


def sitemap(site):
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xhtml = "http://www.w3.org/1999/xhtml"
    ElementTree.register_namespace("", ns)
    ElementTree.register_namespace("xhtml", xhtml)
    doc = ElementTree.Element(f"{{{ns}}}urlset")
    alternate_urls = [(code, path) for code, path, _ in LANGUAGES] + [("x-default", "")]
    for _, suffix, _ in LANGUAGES:
        entry = ElementTree.SubElement(doc, f"{{{ns}}}url")
        ElementTree.SubElement(entry, f"{{{ns}}}loc").text = site + suffix
        for code, path in alternate_urls:
            ElementTree.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=code, href=site + path)
    ElementTree.indent(doc)
    return ElementTree.tostring(doc, encoding="utf-8", xml_declaration=True).decode("utf-8") + "\n"


def llms_text(site, online):
    body = [
        "# FreeKit",
        "",
        "> A bilingual catalog of free online tools and public projects by AI Chief Andy / 星觉科技.",
        "",
        "## Directory",
        f"- [简体中文]({site or './'})",
        f"- [English]({site or './'}en/)",
        f"- [Publisher's site]({COMPANY_URL})",
        f"- [AI Chief Andy]({ANDY_URL})",
        "",
        "## Available online",
    ]
    for row in online:
        description = row.get("website_title") if row["kind"] == "unreviewed" else row["en"]
        body.append(f'- [{row["name"]}]({row["online_url"]}): {description or row["en"]}')
    return "\n".join(body) + "\n"


def build(out=ROOT, site_url=PAGES_URL, preview=False):
    rows = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    audit_path = ROOT / AUDIT_FILE
    audit_bytes = audit_path.read_bytes()
    website_checks = json.loads(audit_bytes)["entries"]
    if set(website_checks) != {row["name"] for row in rows}:
        raise ValueError("Website audit must cover the catalog exactly")
    validate_rows(rows, website_checks)
    rows.sort(key=lambda row: (not bool(row.get("online_url")), not row.get("featured", False)))
    by_name = {row["name"]: row for row in rows}
    online = [row for row in rows if row.get("online_url")]
    site = public_base(site_url) if site_url and not preview else None
    template = (ROOT / "src/template.html").read_text(encoding="utf-8")
    css = (ROOT / "src/catalog.css").read_text(encoding="utf-8").rstrip()
    js = (ROOT / "src/catalog.js").read_text(encoding="utf-8").rstrip()

    # A data URL also keeps local file previews origin-clean for Canvas export.
    sample = "data:image/webp;base64," + b64encode((ROOT / "assets/alpenglow.webp").read_bytes()).decode("ascii")
    for lang, (code, suffix, locale) in enumerate(LANGUAGES):
        root = "../" if lang else "./"
        values = {key: escape(pair[lang]) for key, pair in COPY.items()}
        values["COVERAGE"] = COPY["COVERAGE"][lang].format(
            total=len(rows), online=len(online), tools=sum(row["entry_type"] == "tool" for row in online))
        values["RESULTS"] = COPY["RESULTS"][lang].format(count=len(rows))
        values.update({
            "LANG": code,
            "OG_LOCALE": locale,
            "ROOT": root,
            "SAMPLE": sample,
            "PHOTO_URL": escape(by_name["FreePhoto"]["online_url"]),
            "LANG_LINK": "../" if lang else "./en/",
            "OTHER_LANG": LANGUAGES[1 - lang][0],
            "LANG_LABEL": "简体中文" if lang else "English",
            "HEAD": seo_head(site, lang, online, preview),
            "STYLE": css.replace("@@ROOT@@", root),
            "SCRIPT": js,
            "UI_COPY": json_script({key: pair[lang] for key, pair in SCREEN_COPY.items()}),
            "QUICK_LINKS": quick_links(by_name, lang),
            "RECIPES": recipes(by_name, lang),
            "CATEGORIES": "\n".join(
                f'<button class="chip" type="button" data-category="{key}"'
                f' aria-pressed="{str(key == "all").lower()}">{icon(key)}{escape(pair[lang])}</button>'
                for key, pair in CATEGORIES.items()
            ),
            "KINDS": "\n".join(
                f'<option value="{key}">{escape(pair[lang])}</option>' for key, pair in KINDS.items()
            ),
            "CARDS": "\n".join(project_card(row, lang) for row in rows),
        })
        page = out / suffix / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        rendered = PLACEHOLDER.sub(lambda match: values[match[1]], template)
        if preview:
            # Local file:// pages cannot fetch external CSS masks in some browsers.
            icons = b64encode((ROOT / "assets/ui-icons.webp").read_bytes()).decode("ascii")
            rendered = rendered.replace(root + "assets/ui-icons.webp", "data:image/webp;base64," + icons)
        page.write_text(rendered, encoding="utf-8")
    if site:
        (out / "sitemap.xml").write_text(sitemap(site), encoding="utf-8")
        if (out / AUDIT_FILE).resolve() != audit_path:
            (out / AUDIT_FILE).write_bytes(audit_bytes)
    (out / "llms.txt").write_text(llms_text(site, online), encoding="utf-8")
    if out.resolve() != ROOT:
        copyfile(ROOT / "favicon.png", out / "favicon.png")
        copytree(ROOT / "assets", out / "assets", dirs_exist_ok=True)
    print(f"Built two language pages, {len(rows)} projects, {len(online)} public links")


if __name__ == "__main__":
    build()
