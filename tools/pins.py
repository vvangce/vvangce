"""Read public repository pins and reuse the two bespoke illustrated links."""
import re
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

from graphics import MUTED, Panel, arrow, box, group, measure, switch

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


def _icon(root, lang, slug):
    """Reuse the embedded, local illustration. New pins get a folder drawing."""
    if slug in ILLUSTRATIONS:
        key = ILLUSTRATIONS[slug][0]
        source = (root / "assets" / lang / (key + ".svg")).read_text(encoding="utf-8")
        data = re.search(r'data:image/webp;base64,[A-Za-z0-9+/=]+', source)
        if not data:
            raise ValueError("Missing pin illustration: " + slug)
        return f'<image width="32" height="32" xlink:href="{data[0]}"/>'
    return ('<g stroke="#56473b" stroke-width="1.1" stroke-linejoin="round">'
            '<path d="m3 25-1-18 9-.5 4 3 13-.6 1 15z" fill="#e9e0cf"/>'
            '<path d="m6 22 1-14 15-3 4 16" fill="#fffdf6"/>'
            '<path d="m4 25 3-10 24-2-3 12z" fill="#df946c"/>'
            '<path d="m13 18-2 2 2 2m6-4 2 2-2 2" fill="none"/></g>')


def _fit_caption(text, size, room):
    if measure(text, size) <= room:
        return text
    while text and measure(text + "…", size) > room:
        text = text[:-1]
    return text + "…"


def _pin_heading(lang):
    """Keep the pin label outside the repository's hit area."""
    p = Panel(lang == "zh")
    pin = ('<path d="M6.5 3h11l-1.4 2.2v5c1.8.9 3 2.3 3 4.8H4.9c0-2.5 1.2-3.9 3-4.8v-5Zm5.5 12v7" '
           'transform="translate(.2 .2) scale(.60) rotate(42 12 12)" fill="none" '
           'stroke="#ad5336" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>')
    p.items.append('<defs><g id="pin">'+pin+'</g></defs>')
    p.css.append(switch("wide", "icon", 88))
    mark = '<use xlink:href="#pin" y="8"/>'
    wide = mark + p.label("Pinned", 18, 20.1, 12.0, MUTED)
    wide += '<path d="M70 10v12" stroke="#d9cfbe" stroke-linecap="round"/>'
    # 4.5% page inset inside a 13% tile. The caption is decorative, never a link.
    p.items.append(group(box(wide, "34.6154%", 8, "65.3846%", 32,
                             'viewBox="0 0 72 32" preserveAspectRatio="xMinYMid meet"'), "wide"))
    p.items.append(group(box(mark, "34.6154%", 8, 1, 32), "icon"))
    return p.finish(44, "Pinned", round_left=True)[0]


def _header_pin(root, lang, slug, first, share):
    zh = lang == "zh"
    p = Panel(zh)
    name = slug.split("/")[1]
    _, cn, en = ILLUSTRATIONS.get(slug, (None, name, name))
    compact = cn if zh else ("Housing" if slug.endswith("/house-price-prediction-web") else en)
    title = (cn+" · " if zh and cn != en else "") + en
    p.items.append('<defs><g id="spot">'+_icon(root, lang, slug)+'</g></defs>')

    def spot(x, y, size):
        return f'<use xlink:href="#spot" transform="translate({x} {y}) scale({size / 32:g})"/>'

    # Each tile is a separate GitHub link. Breakpoints use that tile's own
    # width to keep its type aligned with its neighbour and the locale switch.
    p.css.append('.mid,.small{display:none}'
                 f'@media(max-width:{round(6.8*share)-1}px)'
                 '{.wide{display:none}.mid{display:inline}}'
                 f'@media(max-width:{round(4.35*share)-1}px)'
                 '{.mid{display:none}.small{display:inline}}')
    for cls, big in (("wide", True), ("mid", False)):
        parts = ""
        start = 8 if first and big else 0
        font = 12.3 if big else 11.6
        # Use the project titles when both fit, otherwise use the localized names.
        room = (86 if first else 162) if big else (64 if first else 85)
        label = _fit_caption(en if big else compact, font, room)
        x = start + (28 if big else 24)
        end = x + measure(label, font)
        parts += spot(start, 4 if big else 5.5, 24 if big else 21)
        parts += p.label(label, x, 20.25, font, MUTED)
        if big:
            parts += f'<g transform="translate({end+5:g} 13.2) scale(.68)">'+arrow(0, 0)+'</g>'
        extent = end + (14 if big else 4)
        usable = 98
        # Keep both desktop captions at the same scale as the column narrows.
        if big:
            extent = max(extent, 812 * share * usable / 10000)
        width = f"{usable:g}%"
        p.items.append(group(box(parts, 0, 8, width, 32,
                                 f'viewBox="0 0 {extent:g} 32" preserveAspectRatio="xMinYMid meet"'), cls))

    # In a narrow README the drawings sit above their captions.
    art = box(spot(-10.5, 0, 21), "50%", 4, 1, 21)
    def caption(text):
        return box(p.label(text, 0, 11, 10.9, MUTED), "2%", 27,
                   "96%", 15, f'viewBox="0 0 {measure(text, 10.9)+1:g} 15"')
    text = _fit_caption(compact, 10.9, 64)
    words = caption(text)
    if not zh and slug == "vvangce/step-by-step":
        p.css.append(switch("long", "short", 55))
        words = group(words, "long") + group(caption("Steps"), "short")
    p.items.append(group(art+words, "small"))
    desc = title + " ↗"
    return p.finish(44, desc)[0], desc


def render_pins(root, result, repos, lang):
    if not repos or len(repos) > 6 or any(not SLUG.fullmatch(s) for s in repos):
        raise ValueError("Please supply one to six public owner/repo names.")
    label = f"assets/{lang}/pin-label.svg"
    result[root/label] = _pin_heading(lang)
    lead = [f'<a name="pin-label"><picture><img align="top" src="./{label}" '
            'width="13%" height="44" alt="Pinned"></picture></a>']
    shares = [17, 28] if len(repos) > 1 else [45]
    for index, (slug, share) in enumerate(zip(repos, shares)):
        key = ILLUSTRATIONS[slug][0] if slug in ILLUSTRATIONS else "slot-" + str(index+1)
        asset = f"assets/{lang}/pin-{key}.svg"
        svg, alt = _header_pin(root, lang, slug, index == 0, share)
        result[root/asset] = svg
        lead.append(f'<a href="https://github.com/{slug}" title="{escape(slug)}"><picture><img align="top" '
                    f'src="./{asset}" width="{share}%" height="44" alt="{escape(alt)}"></picture></a>')
    target, switch_label = ("./README.en.md", "EN") if lang == "zh" else ("./README.md", "简中")
    lead.append(f'<a href="{target}"><picture><img align="top" src="./assets/{lang}/language.svg" '
                f'width="32%" height="44" alt="{switch_label}"></picture></a>')
    rows = ["".join(lead)+"&emsp;<br>"]
    # If more repositories are pinned, keep them in GitHub order under the bar.
    for start in range(2, len(repos), 2):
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
            links.append(f'<a href="https://github.com/{slug}"><picture><img align="top" src="./{asset}" '
                         f'width="{90//len(pair)}%" height="60" alt="{escape(title)} ↗"></picture></a>')
        rows.append("".join(links)+"&emsp;<br>")
    return "\n".join(rows)
