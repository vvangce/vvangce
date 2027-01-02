"""Offline checks for the generated profile. Run with python -B tools/test_layout.py."""
import json
import unittest
from html.parser import HTMLParser
from urllib.parse import unquote
from xml.etree import ElementTree

import refresh
from pins import ILLUSTRATIONS, render_pins


class ImageRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = set()
        self.pictures = 0
        self.unreserved = []
        self.web_images = {}
        self.signatures = []

    def handle_starttag(self, tag, attrs):
        if tag == "picture":
            self.pictures += 1
        if tag == "img":
            attrs = dict(attrs)
            if "data-file" in attrs:
                self.web_images[attrs["data-file"]] = attrs
            if attrs.get("class") == "signature":
                self.signatures.append(attrs)
            src = attrs.get("src", "")
            if src.startswith(("./", "../")) and src.endswith(".svg"):
                self.images.add((src, attrs.get("height")))
                if not self.pictures:
                    self.unreserved.append(src)

    def handle_endtag(self, tag):
        if tag == "picture":
            self.pictures -= 1


class ProfileLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = refresh.build(json.loads(refresh.DATA.read_text(encoding="utf-8")))

    def test_signature_matches_both_homepages(self):
        greeting = "Hi, I’m vvangce"
        for lang, md in (("zh", "README.md"), ("en", "README.en.md")):
            svg = ElementTree.parse(refresh.ROOT / "assets" / lang / "hello.svg")
            self.assertEqual(svg.findtext("{*}title"), greeting)
            self.assertIn(f'alt="{greeting}"', self.pages[refresh.ROOT / md])
            self.assertIsNone(svg.find(".//*[@id='signature']/*[@fill='#cf6947']"))

    def test_auto_sized_rows_keep_their_markdown_height(self):
        # Without an intrinsic height a browser may allocate 150px to a 44px row.
        self.check_image_rows(self.pages)

    def test_pages_defers_inactive_images_and_preserves_the_chart(self):
        parser = ImageRows()
        parser.feed(self.pages[refresh.ROOT / "index.html"])
        for lang in ("zh", "en"):
            prefix = f"assets/{lang}/"
            for name in ("hello.svg", "stack/development.svg"):
                self.assertEqual(parser.web_images[prefix + name].get("fetchpriority"), "high")
            path = prefix + "languages.svg"
            src = parser.web_images[path]["src"]
            self.assertTrue(src.startswith("data:image/svg+xml,"))
            self.assertEqual(unquote(src.partition(",")[2]), self.pages[refresh.ROOT / path])
        for path, attrs in parser.web_images.items():
            self.assertEqual(attrs.get("loading"), "lazy", path)
            self.assertTrue(attrs.get("width") and attrs.get("height"), path)
            if not path.endswith("/languages.svg"):
                self.assertEqual(attrs["src"], "./" + path)

    def test_first_paint_reuses_the_real_title_without_the_book(self):
        parser = ImageRows()
        parser.feed(self.pages[refresh.ROOT / "index.html"])
        self.assertEqual(len(parser.signatures), 2)
        for lang, preview in zip(("zh", "en"), parser.signatures):
            path = f"assets/{lang}/hello.svg"
            hero = parser.web_images[path]
            self.assertEqual(preview["alt"], "")
            for key in ("width", "height"):
                self.assertEqual(preview[key], hero[key])
            svg = unquote(preview["src"].partition(",")[2])
            self.assertNotIn("data:image/", svg)
            early = ElementTree.fromstring(svg)
            full = ElementTree.parse(refresh.ROOT / path)
            for selector in (".//*[@id='signature']", ".//*[@class='wide']", ".//*[@class='compact']"):
                self.assertEqual(ElementTree.tostring(early.find(selector)),
                                 ElementTree.tostring(full.find(selector)))

    def test_stack_symbols_are_shared_and_resolve_locally(self):
        for path, markup in self.pages.items():
            if path.parent.name != "stack" or path.suffix != ".svg" or path.name == "index.svg":
                continue
            root = ElementTree.fromstring(markup)
            ids = [e.get("id") for e in root.iter() if "id" in e.attrib]
            self.assertEqual(len(ids), len(set(ids)), path)
            self.assertIsNotNone(root.find("./{*}defs/{*}g"), path)
            links = {"#" + name for name in ids}
            for node in root.iterfind(".//{*}use"):
                self.assertIn(node.get("{http://www.w3.org/1999/xlink}href"), links, path)

    def test_extra_pins_use_their_row_height(self):
        # Moving an illustrated repository below the header uses its full-size artwork.
        pages = {}
        for lang in ("zh", "en"):
            pins = ["test/first", "test/second", *ILLUSTRATIONS]
            pages[refresh.ROOT / f"pins-{lang}.md"] = render_pins(refresh.ROOT, pages, pins, lang)
        self.check_image_rows(pages)

    def check_image_rows(self, pages):
        rows = set()
        for page, markup in pages.items():
            if page.suffix == ".md":
                parser = ImageRows()
                parser.feed(markup)
                self.assertEqual(parser.pictures, 0, page.name)
                self.assertFalse(parser.unreserved, f"Missing picture in {page.name}")
                rows.update(((page.parent / src).resolve(), height) for src, height in parser.images)

        self.assertTrue(rows)
        mismatches = []
        for path, height in sorted(rows):
            svg = pages[path] if path in pages else path.read_text(encoding="utf-8")
            root = ElementTree.fromstring(svg)
            intrinsic = root.get("height", "").removesuffix("px")
            # The static illustrations must keep the same high-DPI correction
            # as generated panels, even when editing the artwork by hand.
            frame = root.find("./{*}svg[@width='1em']")
            self.assertIsNotNone(frame, path)
            self.assertEqual(frame.get("height"), height, path)
            self.assertIn("container-type:size", root.findtext("{*}style", ""), path)
            if not height or intrinsic != height:
                mismatches.append(f"{path.relative_to(refresh.ROOT)} ({intrinsic} vs {height})")
        self.assertEqual(len(mismatches), 0, f"Wrong SVG heights: {mismatches[:4]}")


if __name__ == "__main__":
    unittest.main()
