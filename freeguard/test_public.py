"""Run from freeguard with python3 -B -m unittest test_public."""
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree
from public_mcp import reply, lookup, ROOT, NEWS, GUIDES, ROLES, TOOLS


class PublicTest(unittest.TestCase):
    def test_sources(self):
        self.assertTrue(all(s.startswith("https://") for s in lookup("freeguard_sources",{})))
        ids = set()
        for row in lookup("freeguard_news",{})["items"]:
            self.assertEqual(set(row["actions"]),set(ROLES))
            self.assertLessEqual(row["date"],row["checked"][:10])
            self.assertNotIn(row["id"],ids)
            ids.add(row["id"])
        self.assertEqual(len(ids),len(ElementTree.parse(ROOT/"feed.xml").findall(".//item")))

    def test_protocol(self):
        def call(method, **params):
            return reply(dict(jsonrpc="2.0",id=1,method=method,params=params))["result"]
        self.assertEqual(call("initialize")["protocolVersion"],"2025-11-25")
        self.assertIsNone(reply(dict(jsonrpc="2.0",method="notifications/initialized")))
        self.assertEqual([x["name"] for x in call("tools/list")["tools"]],
                         json.loads((ROOT/"capability.json").read_text())["mcp"]["tools"])
        for role in ROLES:
            r = call("tools/call", name="freeguard_recommend", arguments={"audience":role})
            self.assertEqual(json.loads(r["content"][0]["text"])["guide"],GUIDES[role])
        self.assertTrue(lookup("freeguard_search",{"q":"SSH"})["guides"])
        for k,p in GUIDES.items():
            self.assertEqual(lookup("freeguard_guide",{"id":k}),p)

    def test_reject(self):
        for n,a in [("exec",{}),("freeguard_guide",{"id":"../x"}),
                    ("freeguard_recommend",{"audience":"admin"}),
                    ("freeguard_news",{"url":"https://example.invalid"}),
                    ("freeguard_search",{"q":" "}),("freeguard_search",{"q":"x"*49})]:
            r=reply(dict(jsonrpc="2.0",id=3,method="tools/call",params=dict(name=n,arguments=a)))
            self.assertEqual(r["error"]["code"],-32602)

    def test_links(self):
        for path in ROOT.glob("*.html"):
            html=path.read_text()
            for link in re.findall(r'(?:src|href)="([^"]+)"',html):
                if link.startswith("https://"):
                    continue
                file,_,anchor=link.partition("#")
                target=ROOT/file
                self.assertTrue(target.is_file(), link)
                if anchor:
                    self.assertIn(f'id="{anchor}"',target.read_text())
            self.assertNotIn("site-analytics",html)
            self.assertNotIn("[ ]",html)
        for icon in json.loads((ROOT/"app.webmanifest").read_text())["icons"]:
            self.assertTrue((ROOT/icon["src"]).is_file())
        for f in ["index.html","en/index.html"]:
            self.assertIn("freeguard/index.html",(ROOT.parent/f).read_text())
