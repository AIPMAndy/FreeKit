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

from lessons import LESSONS
from tool_index import INDEX, agent_guide, write_index
from photo_copy import PHOTO_COPY, PHOTO_STATUS
from site_copy import (
    CATEGORIES, COPY, ENTRY_ACTION, EVIDENCE, FAQ, KINDS, QUICK_LINKS, RECIPES,
    SCREEN_COPY, SOURCE_ACTION, WEBSITE_STATUS,
)

ROOT = Path(__file__).resolve().parents[1]
PROJECT_URL = "https://aipmandy.github.io/FreeKit/"
PAGES_HOST = (ROOT / "CNAME").read_text(encoding="ascii").strip()
if not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", PAGES_HOST):
    raise ValueError("CNAME must contain only the FreeKit hostname")
PAGES_URL = f"https://{PAGES_HOST}/"
REPO_ROOT = "https://github.com/AIPMAndy/"
COMPANY_URL = "https://www.a6no1.cn/"
ANDY_URL = "https://metaver.vip/"
GAMES_URL = "https://a.a6no1.cn/"
GAME_HUB_URL = "https://game.a6no1.cn/"
UPDATED = "2026-12-18"
DIRECTORY_UPDATED = "2026-12-27"
X_URL = "https://x.com/AIPMAndy"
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


def html_to_md(doc):
    """Small deterministic HTML -> Markdown mirror for AgentReady readers."""
    main = re.search(r'(?is)<main\b[^>]*>(.*?)</main>', doc)
    s = main.group(1) if main else doc
    s = re.sub(r'(?is)<(script|style|noscript|svg|template)[^>]*>.*?</\1>', '', s)
    # Keep links in the directory introduction readable as Markdown. The hidden
    # empty state and storage controls are UI states, not catalog entries.
    intro, marker, entries = s.partition('<div class="projects" id="projects">')
    if marker:
        intro = intro.split('<div class="filters js-only">', 1)[0]
        intro = re.sub(r'(?is)<(form|button)\b[^>]*>.*?</\1>', '', intro)
        intro = intro.replace('<i aria-hidden="true"></i>', '').replace('</a><a ', '</a> · <a ')
        s = re.sub(r'(?m)^[ \t]+', '', intro) + marker + entries
    def inline(x):
        x = re.sub(r'(?is)<(strong|b)[^>]*>(.*?)</\1>', r'**\2**', x)
        x = re.sub(r'(?is)<(em|i)[^>]*>(.*?)</\1>', r'*\2*', x)
        x = re.sub(r'(?is)<br\s*/?>', ' ', x)
        def anchor(m):
            href = m.group(1); text = re.sub(r'<[^>]+>', ' ', m.group(2))
            text = re.sub(r'\s+', ' ', html.unescape(text)).strip()
            if not text: return ''
            if href.startswith('#'): return text
            return '[' + text + '](' + href + ')'
        x = re.sub(r'(?is)<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', anchor, x)
        x = re.sub(r'<[^>]+>', ' ', x)
        return re.sub(r'\s+', ' ', html.unescape(x)).strip()
    s = re.sub(r'(?is)<h([1-4])\b[^>]*>(.*?)</h\1>', lambda m: '\n\n' + '#'*int(m.group(1)) + ' ' + inline(m.group(2)) + '\n\n', s)
    s = re.sub(r'(?is)<li\b[^>]*>(.*?)</li>', lambda m: '\n- ' + inline(m.group(1)), s)
    s = re.sub(r'(?is)</(p|div|section|article|tr|table|ul|ol|nav|figure|blockquote|h[1-6])>', '\n\n', s)
    s = re.sub(r'(?is)<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', lambda m: (lambda t: '' if not t else ('['+t+']('+m.group(1)+')' if not m.group(1).startswith('#') else t))(inline(m.group(2))), s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+\n', '\n', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()

def markdown_mirror(doc, label):
    canonical = re.search(r'(?is)<link rel="canonical" href="([^"]+)"', doc)
    url = canonical.group(1) if canonical else ''
    title = re.search(r'(?is)<title>(.*?)</title>', doc)
    title = html.unescape(title.group(1)).strip() if title else label
    desc = re.search(r'(?is)<meta name="description" content="([^"]+)"', doc)
    desc = html.unescape(desc.group(1)).strip() if desc else ''
    mirror_date = "2026-12-19"
    discovery = ''
    if label in ('zh-CN', 'en'):
        mirror_date = DIRECTORY_UPDATED
        root = '../' if label == 'en' else './'
        text = 'Search tools by purpose' if label == 'en' else '按用途检索工具'
        discovery = f'[{text}]({root}{INDEX}) · [AGENTS.md]({root}AGENTS.md)\n\n'
    return '# ' + title + '\n\n' + ('> ' + desc + '\n\n' if desc else '') + ('Canonical: ' + url + '\n\n' if url else '') + 'Mirror: ' + label + ' · Updated: ' + mirror_date + '\n\n' + discovery + html_to_md(doc) + '\n'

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
        name, *row.get("label", []), row["zh"], row["en"], website_title, *CATEGORIES[category], *KINDS[kind],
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
        f'  <h3><a href="{escape(live or row["url"])}" {OPEN_LINK}>{escape(row.get("label", [name, name])[lang])}</a></h3>\n'
        f'  <span class="repo">{escape(name)}</span>\n'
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


def seo_head(site, lang, online, preview, lesson=None):
    mount = site or ("../" * (lang + int(lesson is not None)) or "./")
    discovery = (
        f'<link rel="ai-catalog" href="{escape(mount + ".well-known/ai-catalog.json")}">\n  '
        f'<link rel="alternate" type="text/markdown" href="index.md">\n  '
        f'<link rel="describedby" type="text/markdown" href="{escape(mount + "AGENTS.md")}">\n  '
        f'<link rel="describedby" type="application/json" href="{escape(mount + INDEX)}">'
    )
    if preview:
        return '<meta name="robots" content="noindex,nofollow">\n  ' + discovery
    robots = '<meta name="robots" content="index,follow">'
    if not site:
        return robots + "\n  " + discovery
    code, suffix, _ = LANGUAGES[lang]
    extra = lesson["slug"] + "/" if lesson else ""
    url = site + suffix + extra
    cover = site + 'assets/share-' + (lesson['slug']+'-' if lesson else '') + ('en.jpg' if lang else 'cn.jpg')
    author = {
        "@type": "Person",
        "@id": ANDY_URL + "#person",
        "name": AUTHOR_NAMES[lang],
        "url": ANDY_URL,
        "jobTitle": ("星觉科技创始人", "Founder, Xingjue Technology")[lang],
        "sameAs": [REPO_ROOT.rstrip("/"), X_URL],
    }
    alternatives = "\n  ".join(
        f'<link rel="alternate" hreflang="{alt}" href="{escape(site + path + extra)}">'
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
        "image": cover,
        "isPartOf": {"@type": "WebSite", "name": "FreeKit", "url": site},
        "publisher": {
            "@type": "Organization",
            "@id": COMPANY_URL + "#organization",
            "name": ("星觉科技", "Xingjue Technology")[lang],
            "url": COMPANY_URL,
            "founder": {"@id": author["@id"]},
            "sameAs": [GAMES_URL, GAME_HUB_URL, ANDY_URL],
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
    image_alt = COPY["ALT"][lang]
    if lesson:
        image_alt = f'FreeKit · {lesson["title"][lang]} · {lesson["product"]}'
        schema["mainEntityOfPage"] = {
            "@type": "WebPage", "@id": url, "url": url,
            "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "FreeKit", "item": site + suffix},
                {"@type": "ListItem", "position": 2, "name": lesson["title"][lang], "item": url},
            ]},
        }
        schema.update({"@type": "TechArticle", "headline": lesson["title"][lang],
                       "name": lesson["title"][lang], "description": lesson["intro"][lang]})
        del schema["mainEntity"]
        del schema["citation"]
        if lesson["slug"] == "compress-image":
            schema["mainEntity"] = {
                "@type": "WebApplication", "name": lesson["title"][lang],
                "url": url, "applicationCategory": "MultimediaApplication",
                "operatingSystem": "Any", "isAccessibleForFree": True,
                "inLanguage": code,
            }
            image_alt = f'FreeKit · {lesson["title"][lang]}'
    faq_items = lesson.get("faq") if lesson else FAQ
    faq_page = None
    if faq_items:
        faq_page = {
            "@type": "FAQPage",
            "@id": url + "#faq",
            "url": url,
            "inLanguage": code,
            "mainEntity": [
                {"@type": "Question", "name": q[lang],
                 "acceptedAnswer": {"@type": "Answer", "text": a[lang]}}
                for q, a in faq_items
            ],
        }
    article = {
        "@type": "Article",
        "@id": url + "#article",
        "headline": lesson["title"][lang] if lesson else COPY["TITLE"][lang],
        "description": lesson["intro"][lang] if lesson else COPY["DESCRIPTION"][lang],
        "inLanguage": code,
        "datePublished": UPDATED,
        "dateModified": UPDATED if lesson else DIRECTORY_UPDATED,
        "author": {"@id": author["@id"]},
        "publisher": {"@id": COMPANY_URL + "#organization"},
        "mainEntityOfPage": {"@id": url},
    }
    graph = [schema, article]
    if faq_page:
        graph.append(faq_page)
    structured = {"@context": "https://schema.org", "@graph": graph}
    website = {"@context":"https://schema.org","@type":"WebSite","name":"FreeKit","url":site}
    identity = (f'<script type="application/ld+json">{json_script(website)}</script>'
                if not lesson and not lang and urlsplit(site).path == "/" else "")
    return (
        f'{robots}\n  <link rel="canonical" href="{escape(url)}">\n  {alternatives}\n  '
        f'<link rel="alternate" hreflang="x-default" href="{escape(site + extra)}">\n  '
        f'<meta property="og:image" content="{escape(cover)}">\n  '
        f'<meta name="twitter:image" content="{escape(cover)}">\n  '
        f'<meta property="og:image:width" content="1200">\n  '
        f'<meta property="og:image:height" content="630">\n  '
        f'<meta property="og:image:alt" content="{escape(image_alt)}">\n  '
        f'<meta property="og:image:type" content="image/jpeg">\n  '
        f'<meta name="twitter:image:alt" content="{escape(image_alt)}">\n  '
        f'<meta property="og:url" content="{escape(url)}">\n  '
        f'<meta name="author" content="{escape(author["name"])}">\n  '
        f'<meta property="og:locale:alternate" content="{LANGUAGES[1 - lang][2]}">\n  '
        f'{discovery}\n  '
        f'{identity}<script type="application/ld+json">{json_script(structured)}</script>'
    )


def sitemap(site):
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xhtml = "http://www.w3.org/1999/xhtml"
    ElementTree.register_namespace("", ns)
    ElementTree.register_namespace("xhtml", xhtml)
    doc = ElementTree.Element(f"{{{ns}}}urlset")
    alternate_urls = [(code, path) for code, path, _ in LANGUAGES] + [("x-default", "")]
    suffixes = [""] + [item["slug"] + "/" for item in LESSONS.values()]
    for lang_path, topic in ((path, end) for end in suffixes for _, path, _ in LANGUAGES):
        entry = ElementTree.SubElement(doc, f"{{{ns}}}url")
        ElementTree.SubElement(entry, f"{{{ns}}}loc").text = site + lang_path + topic
        ElementTree.SubElement(entry, f"{{{ns}}}lastmod").text = UPDATED if topic else DIRECTORY_UPDATED
        for code, path in alternate_urls:
            ElementTree.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=code, href=site + path + topic)
    ElementTree.indent(doc)
    return ElementTree.tostring(doc, encoding="utf-8", xml_declaration=True).decode("utf-8") + "\n"


def llms_text(site, online):
    body = [
        "# FreeKit",
        "",
        "> A bilingual catalog of free online tools and public projects by AI Chief Andy / 星觉科技.",
        "",
        "## 截图分享 · Sharing a screenshot",
        f"[先打码]({site or './'}redact-screenshot/)并检查导出的 PNG，再[压缩副本]({site or './'}compress-image/)。",
        f"[Redact first]({site or './'}en/redact-screenshot/), check the PNG, then [compress the copy]({site or './'}en/compress-image/).",
        "",
        "## Tool search · 工具检索",
        f"- [Public tools JSON]({site or './'}{INDEX}) — GET once, filter locally by q, purpose and category.",
        f"- [Search instructions]({site or './'}AGENTS.md) — input, output, usage examples, limits and recovery.",
        '- Example `{"q":"压缩图片","purpose":"image"}` → FreePhoto. Read only. No uploads, accounts or tool execution.',
        "",
        "## Directory",
        "- [FreeInvite](https://invite.a6no1.cn/): Share Meta Muse referrals, request Xiaodou invites and find AI offers. Sign-in required for submissions and claims.",
        f"- [简体中文]({site or './'})",
        f"- [English]({site or './'}en/)",
        f"- [Publisher's site]({COMPANY_URL})",
        f"- [AI Chief Andy]({ANDY_URL})",
        f"- [Andy on X]({X_URL})",
        "",
        "- WeChat: AIPMAndy",
        "",
        "## Interactive guides",
    ]
    for lesson in LESSONS.values():
        for lang, prefix in enumerate(("", "en/")):
            body.append(f'- [{lesson["title"][lang]}]({site or "./"}{prefix}{lesson["slug"]}/)')
    body.extend(("", "## Available online"))
    for row in online:
        description = row["en"]
        body.append(f'- [{row["name"]}]({row["online_url"]}): {description or row["en"]}')
    body.extend(("", "## Discovery / Agent resources",
        f"- [AI Catalog]({site or './'}.well-known/ai-catalog.json): manifest of the bilingual directory, task guides, Markdown mirrors and agent files.",
        f"- [AGENTS.md]({site or './'}AGENTS.md): canonical pages, facts and rules for agents.",
        f"- [llms-full.txt]({site or './'}llms-full.txt): full Markdown text of the directory and guides."))
    if site:
        body.append(f"- [sitemap.xml]({site}sitemap.xml): all canonical indexable URLs.")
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

    metrics = (ROOT / "src/metrics.js").read_text(encoding="utf-8")
    js = js.replace("  /* @@INTERACTIONS@@ */", metrics + (ROOT / "src/interactions.js").read_text(encoding="utf-8").rstrip())
    js = js.replace('"@@PUBLIC_BASE@@"', json_script(site or PAGES_URL))

    wechat_js = (ROOT / "src/wechat.js").read_text(encoding="utf-8")
    shared_js = wechat_js + (ROOT / "src/demos.js").read_text(encoding="utf-8")
    js = js.replace("  /* @@DEMOS@@ */", shared_js)
    lessons_template = (ROOT / "src/lesson.html").read_text(encoding="utf-8")
    demos = {k: (ROOT / f"src/{k}.html").read_text(encoding="utf-8") for k in LESSONS}
    contact = (ROOT / "src/contact.html").read_text(encoding="utf-8")
    controls, workspace, result = (part.strip() for part in (ROOT / "src/photo.html").read_text(encoding="utf-8").split("<!-- part -->"))
    photo_css = (ROOT / "src/photo.css").read_text(encoding="utf-8")
    photo_js = (ROOT / "src/photo.js").read_text(encoding="utf-8")
    icons = b64encode((ROOT / "assets/ui-icons.webp").read_bytes()).decode("ascii")
    def inline(source, values):
        text = PLACEHOLDER.sub(lambda match: values[match[1]], source)
        return text.replace(values["ROOT"] + "assets/ui-icons.webp", "data:image/webp;base64," + icons)

    # A data URL also keeps local file previews origin-clean for Canvas export.
    sample = "data:image/webp;base64," + b64encode((ROOT / "assets/alpenglow.webp").read_bytes()).decode("ascii")
    counts = dict(total=len(rows), online=len(online), tools=sum(row["entry_type"] == "tool" for row in online))
    mirrors = []
    for lang, (code, suffix, locale) in enumerate(LANGUAGES):
        root = "../" if lang else "./"
        values = {key: escape(pair[lang]) for key, pair in COPY.items()}
        values["COVERAGE"] = COPY["COVERAGE"][lang].format(**counts)
        values["RESULTS"] = COPY["RESULTS"][lang].format(count=len(rows))
        values.update({
            "EVIDENCE_ROWS": "".join(
                f'<tr><th scope="row">{escape(label[lang])}</th><td>{escape(fact[lang].format(**counts))}</td></tr>'
                for label, fact in EVIDENCE),
            "FAQ": "\n".join(
                f'<details><summary>{escape(q[lang])}<span class="ui-icon icon-down" aria-hidden="true"></span></summary>'
                f'<p>{escape(a[lang])}</p></details>'
                for q, a in FAQ),
            "LANG": code,
            "GUARD": ("安全自救手册", "Security handbook · 中文")[lang],
            "POST_TITLE": ('风之邮局', 'Wind Post')[lang],
            "POST_FOOTER": ('FreeInvite 风之邮局', 'FreeInvite · Wind Post')[lang],
            "POST_NOTE": ('分享 Meta Muse 推荐码、领取小豆邀请，或直接查看 AI 优惠与内测申请。领码和投稿需要登录。', 'Share Meta Muse referrals, request Xiaodou invites or browse AI deals and betas. Claiming and posting require sign-in.')[lang],
            "POST_LANG": ('', '?lang=en')[lang],
            "POST_ACTION": ('前往邮局', 'Open FreeInvite')[lang],
            "POST_TOKEN": ('查免费额度', 'Free AI credits')[lang],
            "OG_LOCALE": locale,
            "ROOT": root,
            "X_URL": X_URL,
            "SAMPLE": sample,
            "CODE_URL": escape(by_name["FreeJSONL"]["online_url"]),
            "BEGIN": COPY["BEGIN"][lang].format(tools=sum(row["entry_type"] == "tool" for row in online)),
            "PHOTO_URL": escape(by_name["FreePhoto"]["online_url"]),
            "LANG_LINK": "../" if lang else "./en/",
            "OTHER_LANG": LANGUAGES[1 - lang][0],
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
        def links(prefix, exclude=None):
            return "".join(
                f'<a href="{prefix}{v["slug"]}/">{escape(v["link"][lang])}</a>'
                for k,v in LESSONS.items() if k != exclude)
        values["CONTACT_LINKS"] = inline(contact, values)
        values["EXAMPLES"] = "\n".join(inline(demo, values) for demo in demos.values())
        values["LESSONS"] = links("./")
        page_text = inline(template, values)
        page.write_text(page_text, encoding="utf-8")
        md = markdown_mirror(page_text, "zh-CN" if not lang else "en")
        (out / suffix / "index.md").write_text(md, encoding="utf-8")
        mirrors.append(md)
        for key,lesson in LESSONS.items():
            dest = out / suffix / lesson["slug"]
            dest.mkdir(parents=True,exist_ok=True)
            opposite = "../../" if lang else "../en/"
            info = dict(values, ROOT="../" + root, HOME="../",
                        LESSON_CLASS="", LESSON_CONTROLS=values["CONTACT_LINKS"], RESULT_AREA="",
                        STYLE=css.replace("@@ROOT@@", "../" + root),
                        LANG_LINK=opposite + lesson["slug"] + "/",
                        HEAD=seo_head(site, lang, online, preview, lesson),
                        LESSON_TITLE=escape(lesson["title"][lang]),
                        LESSON_INTRO=escape(lesson["intro"][lang]),
                        SHORT=escape(lesson["short"][lang]),
                        LESSON_FAQ="\n".join(
                            f'<details><summary>{escape(q[lang])}<span class="ui-icon icon-down" aria-hidden="true"></span></summary>'
                            f'<p>{escape(a[lang])}</p></details>'
                            for q, a in lesson["faq"]),
                        LESSON_DEMO=inline(demos[key],values), DEMO_JS=shared_js,
                        STEPS="".join(f'<li><span>{i:02}</span><h2>{escape(step[lang])}</h2>'
                                      f'<p>{escape(step[2+lang])}</p></li>'
                                      for i,step in enumerate(lesson["steps"],1)),
                        OTHER_LESSONS=links("../",key))
            if key == "image":
                photo = dict(values, **{k: escape(v[lang]) for k,v in PHOTO_COPY.items()})
                info.update(
                    LESSON_CLASS=" photo-page", LESSON_CONTROLS=inline(controls, photo),
                    LESSON_DEMO=inline(workspace, photo), RESULT_AREA=inline(result, photo),
                    UI_COPY=json_script({k: v[lang] for k,v in {**SCREEN_COPY, **PHOTO_STATUS}.items()}),
                    STYLE=info["STYLE"] + "\n" + photo_css, DEMO_JS=shared_js + metrics + photo_js)
            lesson_text = inline(lessons_template,info)
            (dest/"index.html").write_text(lesson_text,encoding="utf-8")
            lmd = markdown_mirror(lesson_text, ("en" if lang else "zh-CN") + " · " + lesson["slug"])
            (dest/"index.md").write_text(lmd, encoding="utf-8")
            mirrors.append(lmd)
    if site:
        # Missing URLs can be arbitrarily deep. Resolve recovery links from the deployment root.
        missing = (ROOT / "src/not-found.html").read_text(encoding="utf8")
        messages = {code: {key: SCREEN_COPY[key][lang] for key in ("copied", "copyHelp")}
                    for lang, (code, _, _) in enumerate(LANGUAGES)}
        context = {"MOUNT": escape(urlsplit(site).path), "X_URL": X_URL,
                   "WECHAT_JS": wechat_js, "WECHAT_MESSAGES": json_script(messages)}
        (out / "404.html").write_text(PLACEHOLDER.sub(lambda m: context[m[1]], missing), encoding="utf8")
        (out / "sitemap.xml").write_text(sitemap(site), encoding="utf-8")
        if urlsplit(site).path == "/":
            (out / "robots.txt").write_text(
                "# FreeKit robots.txt\nUser-agent: *\nAllow: /\n\n"
                f"Sitemap: {site}sitemap.xml\n", encoding="utf-8")
        if (out / AUDIT_FILE).resolve() != audit_path:
            (out / AUDIT_FILE).write_bytes(audit_bytes)
    (out / "llms.txt").write_text(llms_text(site, online), encoding="utf-8")
    if mirrors:
        (out / "llms-full.txt").write_text("\n\n---\n\n".join(mirrors), encoding="utf-8")
    count = write_index(out, online)
    base = site or "../"  # Preview URLs resolve relative to the .well-known directory.
    catalog = {"specVersion": "1.0", "host": {"displayName": "FreeKit 工具箱", "identifier": "k.a6no1.cn"}, "entries": [
        {"identifier": "urn:air:k.a6no1.cn:docs:tools", "displayName": "FreeKit · Tool search", "type": "application/json", "url": base + INDEX, "description": "Public tools with bilingual input, output, examples, limits and error recovery. Filter locally by keyword and purpose."},
        {"identifier": "urn:air:k.a6no1.cn:docs:llms", "displayName": "FreeKit · llms.txt", "type": "text/markdown", "url": base + "llms.txt", "description": "Curated bilingual directory and task guides."},
        {"identifier": "urn:air:k.a6no1.cn:docs:llms-full", "displayName": "FreeKit · llms-full.txt", "type": "text/markdown", "url": base + "llms-full.txt", "description": "Full Markdown text of every directory page and guide."},
        {"identifier": "urn:air:k.a6no1.cn:docs:agents", "displayName": "FreeKit · AGENTS.md", "type": "text/markdown", "url": base + "AGENTS.md", "description": "Agent guide: canonical pages, tools, facts and rules."},
        {"identifier": "urn:air:k.a6no1.cn:docs:sitemap", "displayName": "FreeKit · sitemap", "type": "application/xml", "url": base + "sitemap.xml", "description": "All canonical bilingual pages and task guides."},
        {"identifier": "urn:air:k.a6no1.cn:md:home", "displayName": "FreeKit 中文首页 Markdown 镜像", "type": "text/markdown", "url": base + "index.md", "description": "Markdown mirror of the Chinese directory."},
        {"identifier": "urn:air:k.a6no1.cn:md:en-home", "displayName": "FreeKit English directory Markdown mirror", "type": "text/markdown", "url": base + "en/index.md", "description": "Markdown mirror of the English directory."},
    ]}
    for slug in [""] + [v["slug"] + "/" for v in LESSONS.values()]:
        for lang, (code, pth, _) in enumerate(LANGUAGES):
            url = base + pth + slug
            mi = "en" if lang else "zh"
            catalog["entries"].append({"identifier": f"urn:air:k.a6no1.cn:web:{mi}:{slug.strip('/') or 'home'}", "displayName": f"FreeKit · {mi} · {slug.strip('/') or 'home'}", "type": "text/html", "url": url, "description": f"FreeKit {mi} page."})
            catalog["entries"].append({"identifier": f"urn:air:k.a6no1.cn:md:{mi}:{slug.strip('/') or 'home'}", "displayName": f"FreeKit {mi} · {slug.strip('/') or 'home'} Markdown", "type": "text/markdown", "url": url + "index.md", "description": f"Markdown mirror of {url}."})
    if not site:
        catalog["entries"] = [entry for entry in catalog["entries"] if entry["type"] != "application/xml"]
    (out / ".well-known").mkdir(parents=True, exist_ok=True)
    (out / ".well-known/ai-catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    agents_md = agent_guide(site, count)
    (out / "AGENTS.md").write_text(agents_md, encoding="utf-8")
    if out.resolve() != ROOT:
        copyfile(ROOT / "favicon.png", out / "favicon.png")
        copytree(ROOT / "assets", out / "assets", dirs_exist_ok=True)
    print(f"Built two language pages and {2*len(LESSONS)} task guides, {len(rows)} projects, {len(online)} public links")


if __name__ == "__main__":
    build()
