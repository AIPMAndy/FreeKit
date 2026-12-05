import json
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_catalog import compare
from build import PAGES_URL, build, validate_rows


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.lang = None
        self.cards = {}
        self.links = []
        self.robots = None
        self.schema = None
        self.in_schema = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs["lang"]
        if tag == "article" and "data-name" in attrs:
            self.cards[attrs["data-name"]] = attrs
        if tag == "link":
            self.links.append(attrs)
        if tag == "meta" and attrs.get("name") == "robots":
            self.robots = attrs["content"]
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_schema = True

    def handle_data(self, data):
        if self.in_schema:
            self.schema = json.loads(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))

    def test_both_languages_expose_the_same_projects_and_canonicals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build(out)
            expected = {row["name"] for row in self.rows}
            expected_online = {row["online_url"] for row in self.rows if row.get("online_url")}
            for subdir, lang in (("", "zh-CN"), ("en/", "en")):
                source = (out / subdir / "index.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.robots, "index,follow")
                hero = source.split('<section class="hero-main"', 1)[1].split("</section>", 1)[0]
                self.assertIn("AIPMAndy</code>", hero)
                self.assertIn('href="https://metaver.vip/"', hero)
                self.assertIn('href="https://www.a6no1.cn/"', hero)
                self.assertEqual(source.count('class="service-cta"'), 1)
                self.assertIn('href="https://metaver.vip/services#creator"', source)
                self.assertIn('id="coverage" type="range"', source)
                self.assertEqual(page.lang, lang)
                self.assertSetEqual(set(page.cards), expected)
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
            sitemap = ElementTree.parse(out / "sitemap.xml")
            self.assertEqual([loc.text for loc in sitemap.findall(".//{*}loc")], [PAGES_URL, PAGES_URL + "en/"])
            self.assertTrue((out / "favicon.png").read_bytes().startswith(b"\x89PNG"))

    def test_preview_does_not_emit_production_indexing_signals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build(out, PAGES_URL, preview=True)
            page = Page((out / "index.html").read_text(encoding="utf-8"))
            self.assertEqual(page.robots, "noindex,nofollow")
            self.assertIsNone(page.schema)
            self.assertFalse((out / "sitemap.xml").exists())

    def test_source_tool_is_separate_from_repository_inventory(self):
        hosted = next(row for row in self.rows if row.get("source_path"))
        validate_rows([hosted])
        self.assertEqual(compare([], [hosted])["no_longer_eligible_or_missing"], [])
        with self.assertRaises(ValueError):
            validate_rows([dict(hosted, source_path="../jsonl-validator")])
        with self.assertRaises(ValueError):
            validate_rows([dict(hosted, online_url="https://example.org/")])
