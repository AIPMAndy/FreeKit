"""Test a copied, isolated client against the packaged HTTP surface, never against production."""
import functools
import json
import shutil
import ssl
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from unittest.mock import patch
from urllib.error import URLError
from urllib.parse import urljoin
from urllib.request import build_opener, ProxyHandler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import freekit_search
from package import package
from tool_index import write_index
from tool_usage import USAGE


class Links(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag == "link":
            self.links.append(dict(attrs))


class LocalSite(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        self.server.reads.append((self.path, self.headers.get("Authorization"), self.headers.get("Cookie")))
        canned = self.server.responses.get(self.path)
        if not canned:
            return super().do_GET()
        status, value = canned
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        if status == 302:
            self.send_header("Location", "/private/")
        self.end_headers()
        self.wfile.write(value)


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.directory = Path(temp.name)
        cls.client = cls.directory / "lookup.py"
        shutil.copy(ROOT / "scripts/freekit_search.py", cls.client)
        public = cls.directory / "site"
        cls.out = public / "preview"
        package(preview=True, out=cls.out)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(LocalSite, directory=str(public)))
        cls.site = f"http://127.0.0.1:{cls.server.server_port}/preview/"
        cls.server.reads, cls.server.responses = [], {}
        thread = Thread(target=cls.server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(cls.server.shutdown)
        cls.http = build_opener(ProxyHandler({}))
        cls.index = json.loads((cls.out / "agent/tools.json").read_text())
        cls.rows = json.loads((ROOT / "projects.json").read_text())

    def setUp(self):
        self.server.reads.clear()
        self.server.responses.clear()

    def call(self, query, error=None, site=None):
        # The client has no import path to the build system or access to its data through cwd.
        raw = query if isinstance(query, bytes) else json.dumps(query, ensure_ascii=False).encode()
        proc = subprocess.run([sys.executable, "-I", "-B", str(self.client), site or self.site],
                              input=raw, cwd=self.directory, capture_output=True, timeout=8)
        self.assertEqual(proc.stderr, b"")
        self.assertEqual(proc.returncode, int(error is not None), proc.stdout[:200])
        result = json.loads(proc.stdout)
        self.assertIs(result["ok"], error is None)
        if error:
            self.assertEqual(result["results"], [])
            self.assertEqual(result["error"]["code"], error)
            self.assertTrue(result["error"]["recovery"])
        return result

    def test_discover_from_home_and_all_guides_without_javascript(self):
        for parent in ("", "en/"):
            for guide in ("", "compress-image/", "redact-screenshot/", "validate-jsonl/"):
                page = self.site + parent + guide
                with self.http.open(page) as response:
                    links = Links(response.read().decode()).links
                manifest = next(link for link in links if link.get("rel") == "ai-catalog")
                address = urljoin(page, manifest["href"])
                self.assertEqual(address, self.site + ".well-known/ai-catalog.json")
                with self.http.open(address) as response:
                    docs = json.load(response)["entries"]
                endpoint = next(doc for doc in docs if doc["identifier"].endswith(":docs:tools"))
                resource = urljoin(address, endpoint["url"])
                self.assertEqual(resource, self.site + "agent/tools.json")
                self.assertIn(resource, [urljoin(page, l["href"]) for l in links if l.get("type") == "application/json"])
        for file in ("AGENTS.md", "llms.txt"):
            with self.http.open(self.site + file) as response:
                self.assertIn(b"./agent/tools.json", response.read())
        for doc in docs:
            url = urljoin(address, doc["url"])
            self.assertTrue(url.startswith(self.site))
            with self.http.open(url) as r:
                self.assertEqual(r.status, 200)
                self.assertTrue(r.read())

    def test_all_public_tools_only_and_no_usage_drift(self):
        eligible = {r["name"]: r["online_url"] for r in self.rows if
                    r.get("entry_type") == "tool" and r["website_status"] == "verified"}
        self.assertEqual({tool["name"]: tool["url"] for tool in self.index["tools"]}, eligible)
        self.assertNotIn("FreeInvite", eligible)
        self.assertNotIn("FreeToken", eligible)
        for lang in ("zh", "en"):
            for item in self.index["tools"]:
                self.assertTrue(all(item[lang][key] for key in ("input", "output", "limits", "example")))
        with patch.dict(USAGE):
            USAGE.pop("FreePhoto")
            with self.assertRaisesRegex(ValueError, "FreePhoto"):
                write_index(self.out, self.rows)

    def test_public_examples_and_guide_urls(self):
        for case in self.index["contract"]["examples"]:
            with self.subTest(case=case):
                result = self.call(case["request"], case.get("error"))
                if result["ok"]:
                    item = result["results"][0]
                    self.assertEqual(item["name"], case["first"])
                    self.assertTrue(item["guide"].startswith(self.site))
                    with self.http.open(item["guide"]) as guide:
                        self.assertIn(item["url"].encode(), guide.read())

    def test_normalization_translation_and_query_privacy(self):
        result = self.call({"q": "Ｆｒｅｅ\u200bPhoto，压缩", "lang": "en", "purpose": "image",
                            "category": "design", "limit": 1})
        self.assertEqual(self.server.reads, [("/preview/.well-known/ai-catalog.json", None, None),
                                             ("/preview/agent/tools.json", None, None)])
        hit = result["results"][0]
        self.assertEqual(hit["name"], "FreePhoto")
        self.assertEqual(hit["guide"], self.site + "en/compress-image/")
        self.assertIn("JPG", hit["example"])
        self.assertEqual(result["total"], 1)
        self.assertIsNone(result["next_offset"])
        self.assertEqual(self.call({"q": "freeGIF"})["results"][0]["name"], "FreeGIF")

    def test_paging_and_every_purpose(self):
        found, offset = [], 0
        while offset is not None:
            page = self.call({"offset": offset})
            self.assertLessEqual(len(page["results"]), 5)
            found.extend(row["name"] for row in page["results"])
            offset = page["next_offset"]
            self.assertLessEqual(len(found), page["total"])
        self.assertEqual(found, [tool["name"] for tool in self.index["tools"]])
        for purpose, spec in self.index["purposes"].items():
            result = self.call({"purpose": purpose, "limit": 20})
            self.assertEqual([r["name"] for r in result["results"]], spec["tools"])

    def test_errors_and_actionable_recovery(self):
        for query in (b'{"q":', b'{"q":"a","q":"b"}', b'[]', b'\xff', b' ' * 4097, {"unknown": True}):
            self.call(query, "INVALID_REQUEST")
        for q in (" ", "，", "x" * 121, {}, "🪴\n", "\u200b"):
            self.call({"q": q}, "INVALID_QUERY")
        for query in ({"offset": -1}, {"limit": 0}, {"limit": False}, {"limit": 21}):
            self.call(query, "INVALID_PAGE")
        self.assertEqual(self.server.reads, [])
        self.call({"offset": 999}, "INVALID_PAGE")
        self.call({"lang": "de"}, "INVALID_FILTER")
        self.call({"category": "bad"}, "INVALID_FILTER")
        options = self.call({"purpose": "bad-filter"}, "INVALID_FILTER")["error"]["allowed"]
        self.assertIn("privacy", options)
        self.assertEqual(self.call({"purpose": "privacy"})["results"][0]["name"], "FreeRedact")
        self.call({"q": "FreePhoto", "purpose": "data"}, "NO_MATCH")
        self.assertTrue(self.call({"q": "FreePhoto"})["ok"])

    def test_no_login_write_private_lookup_or_redirects(self):
        for query in ({"scope": "private"}, {"action": "approve"}, {"action": "upload"},
                      {"token": "fixture"}, {"role": "reviewer"}, {"file": "local.png"}):
            self.call(query, "READ_ONLY")
        for site in ("file:///tmp/", "https://example.org/", "http://k.a6no1.cn/", self.site + "?private=1"):
            self.call({}, "INVALID_SITE", site=site)
        self.assertEqual(self.server.reads, [])
        for code, error in ((401, "ACCESS_DENIED"), (403, "ACCESS_DENIED"), (404, "UNAVAILABLE"),
                            (302, "UNAVAILABLE"), (503, "UNAVAILABLE")):
            self.server.responses["/preview/agent/tools.json"] = (code, b"")
            self.call({}, error)
        self.assertTrue(all(r[0] in ("/preview/.well-known/ai-catalog.json", "/preview/agent/tools.json")
                            for r in self.server.reads))

    def test_missing_discovery_bad_documents_and_unexpected_targets(self):
        manifest = "/preview/.well-known/ai-catalog.json"
        self.server.responses[manifest] = (200, b'{"entries":[]}')
        self.call({}, "UNAVAILABLE")
        self.server.responses[manifest] = (200, b'{"entries":[{"identifier":"urn:air:x:docs:tools","type":"application/json","url":"/private/"}]}')
        self.call({}, "INVALID_INDEX")
        self.assertTrue(all(r[0] == manifest for r in self.server.reads))
        self.server.responses.clear()
        original = json.dumps(self.index).encode()
        for doc in (b'<html>not json</html>', b'{}', b'{"version":99}', b" " * 524289,
                    original.replace(b'https://aipmandy.github.io/', b'javascript:invalid/'),
                    original.replace(b'"public-tools"', b'"private"')):
            self.server.responses["/preview/agent/tools.json"] = (200, doc)
            self.call({}, "INVALID_INDEX")

    def test_transport_error_is_distinct_from_http_denial(self):
        with patch.object(self.http, "open", side_effect=URLError(ssl.SSLCertVerificationError())):
            with self.assertRaises(freekit_search.SearchError) as caught:
                freekit_search.read_json(self.http, self.site)
            self.assertEqual(caught.exception.code, "TLS_FAILED")

    def test_artifacts_reproducible_and_subpath_resolves(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            package(out=out)
            for path in ("AGENTS.md", "llms.txt", "agent/tools.json", ".well-known/ai-catalog.json"):
                self.assertEqual((ROOT / path).read_bytes(), (out / path).read_bytes())
            package(site="https://example.org/free/", out=out)
            self.assertIn("https://example.org/free/agent/tools.json", (out / "AGENTS.md").read_text())
            entries = json.loads((out / ".well-known/ai-catalog.json").read_text())["entries"]
            self.assertTrue(all(doc["url"].startswith("https://example.org/free/") for doc in entries))


if __name__ == "__main__":
    unittest.main()
