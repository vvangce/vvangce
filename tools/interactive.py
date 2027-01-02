"""Build an offline-friendly interactive edition from the same SVGs as the READMEs."""
import json
import re
from base64 import b64encode
from html import escape
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

import reading
from stack import SKETCHES, TERM_DOT, TERM_INK, _layout_specs, fields, localized, read_stack

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = "{http://www.w3.org/2000/svg}"


def encoded(payload):
    # A script element is a raw-text context even with type="application/json".
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def inline_svg(svg):
    # Repeated SVG commands compress better as text than as Base64.
    return "data:image/svg+xml," + quote(svg, safe=" /.,;:()=-'!@*")


def early_signature(path, attributes):
    """Paint the same title while the larger illustrated SVG is in flight."""
    source = path.read_text(encoding="utf-8")
    signature, count = re.subn(r'<image id="book" [^>]+/>', '<g id="book"/>', source)
    if count != 1 or "data:image/" in signature:
        # A future illustration should not accidentally get embedded twice.
        return ""
    size = " ".join(re.findall(r'(?:width|height)="[^"]+"', attributes))
    return f'<img class="signature" aria-hidden="true" alt="" {size} src="{inline_svg(signature)}">'


def below_fold(name):
    """Native lazy loading can fetch an entire short profile on a slow link."""
    return name.startswith(("stack/hardware.", "contributions", "years/index.", "activity.",
                            "commits-", "item-", "earlier."))


def matrix(data, lang):
    i = int(lang == "en")
    lookup, _ = reading.index()

    def item(name):
        slug = lookup.get(name)
        term = escape(name)
        if slug:
            return (f'<span><a href="#{lang}-note-{slug}" data-reading="{slug}" '
                    f'aria-haspopup="dialog" aria-controls="reading">{term}</a></span>')
        return "<span>" + term + "</span>"

    pieces = [f'<section data-book="{lang}" hidden>']
    for topic in data["topics"]:
        ident = topic["id"]
        icon = ('<svg width="37" height="37" viewBox="0 0 36 36" aria-hidden="true" fill="none" '
                'stroke="#504338" stroke-width="1.06" stroke-linejoin="round" stroke-linecap="round">'
                + SKETCHES[ident] + '</svg>')
        title = escape(localized(topic["title"], i))
        pieces.append(f'<section data-chapter="{ident}" data-label="{title}"><h3>{icon}{title}</h3><dl>')
        for field, items in fields(topic, i):
            values = " ".join(map(item, items))
            pieces.append(f'<div><dt>{escape(field)}</dt><dd>{values}</dd></div>')
        pieces.append("</dl></section>")
    return "".join(pieces) + "</section>"


def link_map(source, zh):
    """Read the actual, measured bounds, including shortened and multi-line variants."""
    root = ET.fromstring(source)
    layers = []
    for layout, spec in _layout_specs(zh).items():
        layer = root.find(f".//{SVG}g[@class='{layout}']")
        variants = {}
        for group in layer.findall(SVG+"g"):
            key = group.get("class", "")
            if not key.startswith(layout + "-"):
                continue
            _, row, limit = key.split("-")
            lines = []
            for line in group.findall(SVG+"svg"):
                terms = []
                for term in line.findall(SVG+"g"):
                    if "data-span" in term.attrib:
                        left, right = map(float, term.get("data-span").split())
                        terms.append([term.get("data-note"), left, right])
                if terms:
                    lines.append([float(line.get("y"))+10, float(line.get("viewBox").split()[2]), terms])
            variants.setdefault(row, []).append([int(limit), lines])
        # The outer SVG viewport has five percent padding on either side.
        layers.append([spec[0], spec[3], spec[4], list(variants.values())])
    if not layers or any(not layer[-1] for layer in layers):
        raise ValueError("Missing technology geometry")
    return layers


def reader_page():
    docs = reading.library()
    catalog = {}
    for key, doc in docs["documents"].items():
        if "excerpt" in doc:
            continue
        path = docs["revision"] + "/" + quote(doc["source"])
        catalog[key] = {
            "title": doc["title"], "pages": doc["pages"], "sha256": doc["sha256"],
            "filename": Path(doc["source"]).name,
            "url": "https://raw.githubusercontent.com/vvangce/step-by-step/" + path,
            "web": "https://github.com/vvangce/step-by-step/blob/" + path
        }
    return (HERE/"paper.html").read_text(encoding="utf-8").replace("<!--CATALOG-->", encoded(catalog))


def note_data(local):
    """Each translation and source lives once, even on a shared reading path."""
    _, cards = reading.index()
    result = {slug: {k: note[k] for k in ("names", "intro", "area", "primary", "questions", "topic")}
              for slug, note in cards.items()}
    questions = {}
    for uid, q in reading.library()["questions"].items():
        refs = []
        for key, label in q["refs"]:
            start = q.get("focus", {}).get(key, reading.page_numbers(label)[0])
            pair = [reading.citation(key, label, i, local, start) for i in (0, 1)]
            refs.append({"doc":key, "url":pair[0][2], "start":start,
                         "title":[v[0] for v in pair], "pages":[v[1] for v in pair]})
            if pair[0][2].startswith("https://"):
                refs[-1]["viewer"] = [f"{local}reader.html#{locale}/{key}/{start}" for locale in ("zh","en")]
        questions[uid] = dict(question=q["question"], answer=q["answer"],
                              chain=q.get("chain", []), step=q.get("step"), refs=refs)
    return {"cards": result, "questions": questions}


def panel_markup(files, lang, years, standalone):
    """Join only markup generated by the profile tools. No network or Markdown runtime."""
    def page(path):
        # GitHub needs picture wrappers to reserve row heights. Pages sizes the
        # images directly and positions the two halves of the legend in CSS.
        return re.sub(r'<picture>(?:<source [^>]*>)*(<img [^>]+>)</picture>',
                      r'\1', files[path])

    suffix = ".en.md" if lang == "en" else ".md"
    other = "zh" if lang == "en" else "en"
    home = page(ROOT/("README"+suffix))
    top = home.split("<!--pins-->", 1)[1].split('<a name="contributions">', 1)[0]
    top = re.sub(r"<!--/?(?:pins|stats)-->", "", top).strip()
    top = re.sub(r'<a href="\./README(?:\.en)?\.md">', f'<a href="#{other}" data-locale="{other}">', top)
    # The web version already has real, individually positioned links. Do not
    # send these taps through the profile README's image-coordinate route.
    top = re.sub(r'<a href="' + re.escape(reading.PAGES) + rf'#{lang}-stack-([\w-]+)">',
                 rf'<a href="#{lang}-stack-\1" data-stack="\1" aria-haspopup="dialog" aria-controls="notes">', top)
    top = top.replace(' ismap="ismap"', '')
    top = re.sub(r'<a href="\./stack/README(?:\.en)?\.md#([\w-]+)">',
                 rf'<a href="#{lang}-stack-\1" data-stack="\1" aria-haspopup="dialog" aria-controls="notes">', top)
    charts, timelines = [], []
    for year in ["recent"] + list(years):
        hist = year != "recent"
        doc = page(ROOT/"years"/(year+suffix)) if hist else home
        hidden = " hidden" if hist else ""
        chart = re.search(r'<a name="contributions[^"]*">(<img [^>]+>)</a>', doc)[1]
        charts.append(f'<div data-chart="{year}" align="center"{hidden}>{chart}</div>')
        if hist:
            # The calendar's year picker precedes the separate activity disclosure.
            start = doc.rindex("<details", 0, doc.index('<a name="activity"'))
            timeline = doc[start:doc.index("</details>", start)+len("</details>")]
            timelines.append(timeline.replace("<details", f'<details data-timeline="{year}"'+hidden, 1))
        else:
            # Recent activity is always visible. Only the older months fold.
            start = doc.index('<div align="center"><a name="activity">')
            recent = doc[start:doc.index("<!--/stats-->", start)].strip()
            timelines.append(recent.replace("<div ", '<div data-timeline="recent" ', 1))
    archive = page(ROOT/"years"/("README"+suffix))
    heading = re.search(r'<a name="years-index">(<img [^>]+>)</a>', archive)[1].replace('align="top"','align="middle"')
    items = archive[archive.index('<a name="years-months">'):archive.index("</div>")].strip()
    items = re.sub(r'<a href="[^"]+">(?=<img [^>]+/years/(\d{4}|recent)\.svg")',
                   rf'<a href="#{lang}-\1" data-year="\1">', items)
    picker = ('<details class="year-picker"><summary dir="rtl">' + heading
              + '</summary><div align="center">' + items + '</div></details>')
    markup = top + "".join(charts) + picker + "".join(timelines)
    # GitHub reserves one em for inline disclosure markers. The HTML views
    # place markers in the outer margin, so all rows can center on their own.
    markup = markup.replace("&emsp;", "")
    markup = re.sub(r'<a name="(?:activity|earlier)" ', '<a ', markup)
    markup = re.sub(r'<a name="[^"]*">(<img [^>]+>)</a>', r'\1', markup)
    markup = markup.replace('<a href="https://', '<a target="_blank" rel="noopener noreferrer" href="https://')

    def image(match):
        before, path, after = match.groups()
        path = "assets/" + path
        if standalone or path.endswith("/languages.svg"):
            data = files.get(ROOT/path)
            svg = data.encode("utf-8") if data is not None else (ROOT/path).read_bytes()
            if path.endswith("/languages.svg"):
                src = inline_svg(svg)
            else:
                src = "data:image/svg+xml;base64," + b64encode(svg).decode("ascii")
        else:
            src = "./" + path
        priority = ' fetchpriority="high"' if path.endswith(("/hello.svg", "/stack/development.svg")) else ""
        tag = (f'<img {before}data-file="{path}" loading="lazy" decoding="async"{priority} '
               f'src="{src}"{after}>')
        if not standalone and path.endswith("/hello.svg"):
            return early_signature(ROOT/path, before + after) + tag
        if not standalone and below_fold(path.removeprefix(f"assets/{lang}/")):
            # The real src remains the default with scripting disabled. An
            # empty SVG costs no request and keeps both image dimensions.
            return ('<picture data-nearby><source media="(scripting: enabled)" '
                    'srcset="data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22/%3E">'
                    + tag + '</picture>')
        return tag

    markup = re.sub(r'<img ([^>]*?)src="\.{1,2}/assets/([^"]+)"([^>]*)>', image, markup)
    locale = "zh-CN" if lang == "zh" else "en"
    # Pages chooses an initial language in the head, before parsing the images.
    hidden = " hidden" if standalone and lang == "en" else ""
    return (f'<article class="markdown-body entry-content container-lg" id="{lang}" lang="{locale}"{hidden}>'
            '<div align="center">' + markup + '</div></article>')


def render(files, snapshot, preview=None):
    data = read_stack()
    template = preview or (HERE/"profile.html").read_text(encoding="utf-8")
    lang_list = ("zh", "en")
    bounds = {}
    for lang in lang_list:
        template = template.replace("<!--"+lang.upper()+"-->",
                                    panel_markup(files, lang, snapshot["history"]["years"], bool(preview)))
        for t in data["topics"]:
            name = f'assets/{lang}/stack/{t["id"]}.svg'
            bounds[name] = link_map(files[ROOT/name], lang=="zh")
    local = "./vvangce/stack/papers/" if preview else "./stack/papers/"
    return (template.replace("{{TERM_INK}}", TERM_INK).replace("{{TERM_DOT}}", TERM_DOT)
            .replace("<!--STACK-->", "".join(matrix(data, lang) for lang in lang_list))
            .replace("<!--READING-->", encoded(note_data(local)))
            .replace("<!--GEOMETRY-->", encoded(bounds)))
