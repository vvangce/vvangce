"""Offline checks for the generated profile. Run with python -B tools/test_layout.py."""
import json
import unittest
from html.parser import HTMLParser
from xml.etree import ElementTree

import refresh
from pins import ILLUSTRATIONS, render_pins


class ImageRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = set()

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            attrs = dict(attrs)
            src = attrs.get("src", "")
            if src.startswith(("./", "../")) and src.endswith(".svg"):
                self.images.add((src, attrs.get("height")))


class ProfileLayout(unittest.TestCase):
    def test_auto_sized_rows_keep_their_markdown_height(self):
        # Without an intrinsic height a browser may allocate 150px to a 44px row.
        pages = refresh.build(json.loads(refresh.DATA.read_text(encoding="utf-8")))
        self.check_image_rows(pages)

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
                rows.update(((page.parent / src).resolve(), height) for src, height in parser.images)

        self.assertTrue(rows)
        mismatches = []
        for path, height in sorted(rows):
            svg = pages[path] if path in pages else path.read_text(encoding="utf-8")
            intrinsic = ElementTree.fromstring(svg).get("height", "").removesuffix("px")
            if not height or intrinsic != height:
                mismatches.append(f"{path.relative_to(refresh.ROOT)} ({intrinsic} vs {height})")
        self.assertEqual(len(mismatches), 0, f"Wrong SVG heights: {mismatches[:4]}")


if __name__ == "__main__":
    unittest.main()
