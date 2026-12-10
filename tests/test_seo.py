"""Regression checks for crawlable, consistent metadata in the published static site."""
import json
import tempfile
import unittest
from html.parser import HTMLParser
from urllib.parse import urljoin
from pathlib import Path
import xml.etree.ElementTree as ET
from build_static import build

BASE = "https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/"

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.canonical = []
        self.headings = []
        self.ids = set()
        self.anchors = []
        self.titles = 0
        self.jsonld = []
        self.active = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta.setdefault(key, []).append(a.get("content"))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag == "title":
            self.titles += 1
        if tag == "h1":
            self.headings.append(a.get("aria-label"))
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("href", "").startswith("#") and len(a["href"]) > 1:
            self.anchors.append(a["href"][1:])
        if tag == "script" and a.get("type") == "application/ld+json":
            self.active = True

    def handle_data(self, data):
        if self.active:
            self.jsonld.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False

class SeoTests(unittest.TestCase):
    def test_published_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build(tmp)
            page = PageParser()
            page.feed((out / "index.html").read_text(encoding="utf-8"))
            self.assertEqual(page.titles, 1)
            self.assertEqual(page.canonical, [BASE])
            self.assertEqual(page.headings, ["Software Tester."])
            self.assertEqual(len(page.meta["description"]), 1)
            self.assertIn("Mumbai", page.meta["description"][0])
            self.assertNotIn("noindex", page.meta["robots"][0])
            self.assertEqual(page.meta["og:url"], [BASE])
            self.assertEqual(page.meta["og:image"], page.meta["twitter:image"])
            self.assertTrue((out / page.meta["og:image"][0].removeprefix(BASE)).is_file())
            schema = json.loads("".join(page.jsonld))
            self.assertEqual(schema["url"], BASE)
            self.assertEqual(schema["mainEntity"]["url"], BASE)
            self.assertEqual(len(schema["mainEntity"]["sameAs"]), 2)
            self.assertFalse(set(page.anchors) - page.ids, "Broken internal navigation")
            ns = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
            self.assertEqual([n.text for n in ET.parse(out / "sitemap.xml").findall("s:url/s:loc", ns)], [BASE])
            self.assertTrue((out / "google5a429d88a1f95873.html").is_file())
