"""Read public repository pins and reuse the two bespoke illustrated links."""
import re
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

from graphics import Panel, arrow, box, group, measure, switch

ILLUSTRATIONS = {
    "vvangce/step-by-step": ("archive", "学习归档", "Step by Step"),
    "vvangce/house-price-prediction-web": ("housing", "房价预测", "House Price Prediction"),
}
SLUG = re.compile(r"[a-zA-Z0-9-]+/[\w.-]+", flags=re.ASCII)


class PublicPins(HTMLParser):
    def __init__(self):
        super().__init__()
        self.heading = []
        self.in_heading = self.in_list = self.in_item = False
        self.repos = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        classes = (attr.get("class") or "").split()
        if tag == "h2":
            self.heading = []
            self.in_heading = True
        if tag == "ol" and "js-pinned-items-reorder-list" in classes:
            self.in_list = "Pinned" in "".join(self.heading).split()
        if tag == "li" and self.in_list:
            self.in_item = "js-pinned-item-list-item" in classes
        if tag == "a" and self.in_item:
            url = urlsplit(attr.get("href", ""))
            slug = url.path.strip("/")
            if not url.netloc and not url.scheme and SLUG.fullmatch(slug):
                self.repos.append(slug)
                self.in_item = False

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_heading = False
        if tag == "ol":
            self.in_list = False
        if tag == "li":
            self.in_item = False

    def handle_data(self, text):
        if self.in_heading:
            self.heading.append(text)


def read_pins(source):
    parser = PublicPins()
    parser.feed(source)
    parser.close()
    if not 0 < len(parser.repos) <= 6 or len(set(parser.repos)) != len(parser.repos):
        raise ValueError("Cannot confirm public repository pins. Previous pins kept.")
    return parser.repos


def folder(slug):
    """Give future pins a small ink-and-paper folder, without an external service."""
    label = slug.split("/")[1]
    panel = Panel(False)
    panel.css.append(switch("row", "stack", 321))
    art = ('<g stroke="#51463b" stroke-width="1.35" stroke-linejoin="round">'
           '<path d="M6 37 4 9l13-1 6 5 20-1 2 22z" fill="#e9e0cf"/>'
           '<path d="M10 29 9 8l23-4 5 26" fill="#fffdf6"/>'
           '<path d="m13 13 15-3m-14 7 17-3" stroke="#8e8171" stroke-width=".9"/>'
           '<path d="m6 37 6-17 35-3-5 18z" fill="#df946c"/>'
           '<path d="m23 24-4 4 4 2m9-7 4 3-4 3m-6 2 3-9" stroke="#593a2b" fill="none"/>'
           '</g>')
    w = min(measure(label, 18.2), 206)
    row = art+panel.label(label, 58, 28, 18.2, limit=w)+arrow(68+w, 18)
    panel.items.append(group(box(row, "6%", 9, "88%", 42,
                                 f'viewBox="0 -2 {80+w:g} 47"'), "row"))
    stack = box(art, "15%", 2, "70%", 26, 'viewBox="0 0 51 41"')
    stack += box(panel.label(label, 0, 16, 15.8), "5%", 30, "90%", 21,
                 f'viewBox="0 0 {measure(label, 15.8)+2:g} 24"')
    panel.items.append(group(stack, "stack"))
    return panel.finish(60, slug)[0]


def render_pins(root, result, repos, lang):
    if not repos or len(repos) > 6 or any(not SLUG.fullmatch(s) for s in repos):
        raise ValueError("Please supply one to six public owner/repo names.")
    rows = []
    for start in range(0, len(repos), 2):
        pair = repos[start:start+2]
        links = []
        for slug in pair:
            if slug in ILLUSTRATIONS:
                key, cn, en = ILLUSTRATIONS[slug]
                asset = f"assets/{lang}/{key}.svg"
                title = (cn+" · " if lang == "zh" else "") + en
            else:
                asset = f"assets/pins/{slug.replace('/', '--')}.svg"
                result[root/asset] = folder(slug)
                title = slug
            links.append(f'<a href="https://github.com/{slug}"><img align="top" src="./{asset}" '
                         f'width="{90//len(pair)}%" height="60" alt="{escape(title)} ↗"></a>')
        rows.append("".join(links)+"&emsp;<br>")
    return "\n".join(rows)
