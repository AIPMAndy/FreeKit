import json
from base64 import b64encode
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lessons import LESSONS
from audit_catalog import compare
from build import ANDY_URL, AUDIT_FILE, PAGES_URL, PROJECT_URL, build, validate_rows
from package import package


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.lang = None
        self.cards = {}
        self.card_actions = {}
        self.card = None
        self.links = []
        self.robots = None
        self.author = None
        self.og_url = None
        self.schema = None
        self.in_schema = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs["lang"]
        if tag == "article" and "data-name" in attrs:
            self.card = attrs["data-name"]
            self.cards[self.card] = attrs
            self.card_actions[self.card] = []
        if self.card and tag == "a" and "project-action" in attrs.get("class", "").split():
            self.card_actions[self.card].append(attrs)
        if tag == "link":
            self.links.append(attrs)
        if tag == "meta":
            if attrs.get("name") == "robots":
                self.robots = attrs["content"]
            if attrs.get("name") == "author":
                self.author = attrs["content"]
            if attrs.get("property") == "og:url":
                self.og_url = attrs["content"]
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_schema = True

    def handle_data(self, data):
        if self.in_schema:
            self.schema = json.loads(data)

    def handle_endtag(self, tag):
        if tag == "article":
            self.card = None
        if tag == "script":
            self.in_schema = False


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
        self.website_checks = json.loads((ROOT / "website-audit.json").read_text(encoding="utf-8"))["entries"]

    def test_contacts_on_all_pages_and_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build(out)
            pages = sorted(out.rglob("*.html"))
            self.assertEqual(len(pages), 2 * (1 + len(LESSONS)) + 1)
            for path in pages:
                with self.subTest(page=path.relative_to(out)):
                    html = path.read_text(encoding="utf-8")
                    self.assertNotIn("@@", html)
                    self.assertIn("data-wechat", html)
                    self.assertIn("<code>AIPMAndy</code>", html)
                    for url in ("https://x.com/AIPMAndy", "https://metaver.vip/",
                                "https://www.a6no1.cn/", "https://github.com/AIPMAndy"):
                        self.assertIn(f'href="{url}"', html)
                    if path.name != "404.html":
                        self.assertIn("https://x.com/AIPMAndy", Page(html).schema["author"]["sameAs"])

    def test_both_languages_expose_the_same_projects_and_canonicals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build(out)
            expected = {row["name"] for row in self.rows}
            expected_online = {row["online_url"] for row in self.rows if row.get("online_url")}
            for subdir, lang in (("", "zh-CN"), ("en/", "en")):
                source = (out / subdir / "index.html").read_text(encoding="utf-8")
                page = Page(source)
                media_root = "../" if subdir else "./"
                self.assertIn(f'src="{media_root}assets/brand-mark.webp"', source)
                sprite = b64encode((ROOT / "assets/ui-icons.webp").read_bytes()).decode("ascii")
                self.assertIn(f'mask: url("data:image/webp;base64,{sprite}")', source)
                self.assertIn(f'background: url("{media_root}assets/tool-art.webp")', source)
                self.assertEqual(page.robots, "index,follow")
                self.assertEqual(page.og_url, PAGES_URL + subdir)
                self.assertEqual(page.schema["author"]["url"], ANDY_URL)
                self.assertEqual(page.author, page.schema["author"]["name"])
                self.assertEqual(page.schema["citation"], PAGES_URL + AUDIT_FILE)
                hero = source.split('<section class="hero-main"', 1)[1].split("</section>", 1)[0]
                self.assertIn("AIPMAndy</code>", hero)
                self.assertIn('href="https://metaver.vip/"', hero)
                self.assertIn('href="https://www.a6no1.cn/"', hero)
                self.assertEqual(source.count('class="service-cta"'), 1)
                self.assertIn('href="https://metaver.vip/services#creator"', source)
                self.assertIn('id="coverage" type="range"', source)
                self.assertEqual(page.lang, lang)
                self.assertSetEqual(set(page.cards), expected)
                for row in self.rows:
                    name = row["name"]
                    actions = page.card_actions[name]
                    self.assertEqual(page.cards[name]["data-website-status"], self.website_checks[name]["status"])
                    expected_actions = [row["online_url"], row["url"]] if row.get("online_url") else [row["url"]]
                    self.assertEqual([a["href"] for a in actions], expected_actions, name)
                    self.assertIn("primary", actions[0]["class"].split())
                    self.assertTrue(all("primary" not in a["class"].split() for a in actions[1:]))
                self.assertEqual(
                    [link["href"] for link in page.links if link.get("rel") == "canonical"],
                    [PAGES_URL + subdir],
                )
                alternates = {link.get("hreflang"): link["href"] for link in page.links if "hreflang" in link}
                self.assertEqual(alternates, {"zh-CN": PAGES_URL, "en": PAGES_URL + "en/", "x-default": PAGES_URL})
                self.assertSetEqual(
                    {item["url"] for item in page.schema["mainEntity"]["itemListElement"]},
                    expected_online,
                )
                self.assertIn("JSONL", page.cards["FreeJSONL"]["data-terms"])
                self.assertEqual(page.cards["FreePublish"]["data-kind"], "tool")
                self.assertEqual(page.cards["AI-Awareness-Club"]["data-kind"], "site")
                self.assertEqual(page.cards["ai-era-survival-guide"]["data-kind"], "guide")
            sitemap = ElementTree.parse(out / "sitemap.xml")
            paths = [""] + [l["slug"] + "/" for l in LESSONS.values()]
            urls = [PAGES_URL + prefix + path for path in paths for prefix in ("","en/")]
            self.assertEqual([loc.text for loc in sitemap.findall(".//{*}loc")], urls)
            for topic in paths:
                expected = {
                    "zh-CN": PAGES_URL + topic,
                    "en": PAGES_URL + "en/" + topic,
                    "x-default": PAGES_URL + topic,
                }
                for prefix in ("", "en/"):
                    with self.subTest(topic=topic, language=prefix):
                        url = PAGES_URL + prefix + topic
                        entries = [
                            entry for entry in sitemap.findall("{*}url")
                            if entry.find("{*}loc").text == url
                        ]
                        self.assertEqual(len(entries), 1)
                        links = entries[0].findall("{*}link")
                        self.assertEqual(len(links), len(expected))
                        self.assertEqual(
                            {link.attrib["hreflang"]: link.attrib["href"] for link in links},
                            expected,
                        )
                        page = Page((out / (prefix + topic) / "index.html").read_text(encoding="utf-8"))
                        self.assertEqual(
                            {link["hreflang"]: link["href"] for link in page.links if "hreflang" in link},
                            expected,
                        )
            for url in urls[2:]:
                article = Page((out / url.removeprefix(PAGES_URL) / "index.html").read_text(encoding="utf-8"))
                self.assertEqual(article.og_url, url)
                self.assertEqual(article.schema["url"],url)
                self.assertEqual(article.schema["@type"],"TechArticle")
            self.assertTrue((out / "favicon.png").read_bytes().startswith(b"\x89PNG"))
            for asset in ("favicon.png", "assets/brand-mark.webp", "assets/tool-art.webp", "assets/ui-icons.webp"):
                self.assertEqual((out / asset).read_bytes(), (ROOT / asset).read_bytes())
            self.assertEqual((out / AUDIT_FILE).read_bytes(), (ROOT / AUDIT_FILE).read_bytes())

    def test_preview_does_not_emit_production_indexing_signals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build(out, PAGES_URL, preview=True)
            page = Page((out / "index.html").read_text(encoding="utf-8"))
            self.assertEqual(page.robots, "noindex,nofollow")
            self.assertIsNone(page.schema)
            self.assertFalse((out / "sitemap.xml").exists())

    def test_default_and_nested_deployment_packages(self):
        with tempfile.TemporaryDirectory() as tmp, patch("package.ROOT", Path(tmp)):
            out = Path(tmp) / "dist"
            package()
            home = Page((out / "index.html").read_text(encoding="utf-8"))
            self.assertEqual(home.schema["url"], PAGES_URL)
            self.assertTrue((out / "sitemap.xml").exists())
            self.assertEqual((out / "CNAME").read_text().strip(), "k.a6no1.cn")
            self.assertIn("Sitemap: https://k.a6no1.cn/sitemap.xml", (out / "robots.txt").read_text())
            self.assertIn('href="/#catalog"', (out / "404.html").read_text())
            for path in (*out.rglob("*.html"), out / "sitemap.xml", out / "llms.txt"):
                self.assertNotIn(PROJECT_URL, path.read_text(encoding="utf-8"), str(path))

            package(PROJECT_URL)
            self.assertFalse((out / "CNAME").exists())
            self.assertFalse((out / "robots.txt").exists())
            missing = (out / "404.html").read_text(encoding="utf-8")
            self.assertIn('href="/FreeKit/#catalog"', missing)
            self.assertIn('content="noindex,follow"', missing)
            self.assertNotIn('404.html', (out / "sitemap.xml").read_text())

            alternative = "https://example.org/"
            package(alternative)
            self.assertFalse((out / "CNAME").exists())
            self.assertIn(f"Sitemap: {alternative}sitemap.xml", (out / "robots.txt").read_text())
            self.assertIn('href="/#catalog"', (out / "404.html").read_text(encoding="utf-8"))
            en = Page((out / "en/index.html").read_text(encoding="utf-8"))
            self.assertEqual(en.schema["url"], alternative + "en/")
            self.assertEqual(en.schema["citation"], alternative + AUDIT_FILE)

            package(preview=True)
            for file in ("CNAME", "robots.txt", "sitemap.xml", AUDIT_FILE):
                self.assertFalse((out / file).exists())

    def test_unapproved_channels_never_receive_a_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            for channel in ("embedded", "wechat-game", "unconfirmed", ""):
                with self.subTest(channel=channel):
                    with self.assertRaises(ValueError):
                        package(out=Path(tmp), channel=channel)
                    self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_alternative_base_cannot_close_the_json_ld_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            base = "https://example.org/</script>/"
            build(out, base)
            html = (out / "index.html").read_text(encoding="utf-8")
            page = Page(html)
            self.assertEqual(page.schema["url"], base)
            self.assertEqual(page.og_url, base)
            self.assertIn(r"\u003c/script>", html)

    def test_source_tool_is_separate_from_repository_inventory(self):
        hosted = next(row for row in self.rows if row.get("source_path"))
        validate_rows([hosted], self.website_checks)
        self.assertEqual(compare([], [hosted])["no_longer_eligible_or_missing"], [])
        with self.assertRaises(ValueError):
            validate_rows([dict(hosted, source_path="../jsonl-validator")], self.website_checks)
        with self.assertRaises(ValueError):
            validate_rows([dict(hosted, online_url="https://example.org/")], self.website_checks)

    def test_link_needs_project_specific_page_evidence(self):
        project = next(row for row in self.rows if row["name"] == "FreeLocalAI")
        bad_check = {"FreeLocalAI": {"status": "verified", "selected": {
            "http": 200, "final": project["online_url"], "type": project["entry_type"],
            "title": "Generic template", "content_signal": "",
        }}}
        with self.assertRaises(ValueError):
            validate_rows([project], bad_check)
