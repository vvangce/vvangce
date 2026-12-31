"""Render a compact overview and the full bilingual technology matrix."""
import json
from functools import lru_cache
from math import ceil
from pathlib import Path

import reading
from graphics import CLAY, ICONS, LINE, PAPER, Panel, INK, MUTED, arrow, box, end, group, measure, wrap

SOURCE = Path(__file__).with_name("stack.json")

# Keep the separators light and use a darker shade of the same copper for type.
TERM_INK = "#995f40"
TERM_DOT = "#bc8363"
MORE_INK = "#a76543"

# Small pen drawings. Each uses the same 36-unit square and warm paper ground.
SKETCHES = {
    "development": """
        <path d="M8 30 27 30.5" stroke="#d5cbba" stroke-width="2"/>
        <path fill="#e4d9c7" d="M4 7 32 8.2l-1 17.7-27.4-.7zM15 25.6l-1 3.8 9 .4-1-4"/>
        <path fill="#fffaf1" d="M3.3 5.7 31 6.9l-.8 17.6-27.7-.8z"/>
        <path d="M3.1 10.3 30.8 11.4M6 8.1h.1m2 .1h.1m2.2.1h.1"/>
        <path fill="#e6976b" stroke="#b05b39" d="m6.5 13.3 7 .4-.4 7.1-7-.3z"/>
        <path d="M16.6 14h10.2m-10.3 3 7.2.1m-7.2 2.7 4.5.2" stroke="#958473"/>
        <path fill="#fff8ec" d="m23.3 19.6 8 4.9-3.1.7 1.9 4-2 .9-1.8-4.3-2.5 2Z"/>
    """,
    "hardware": """
        <g transform="rotate(-7 18 18)">
          <path d="m6 29 3.5 2 18.5-.1 3.1-3" stroke="#d4c6b5" stroke-width="1.8"/>
          <path d="M10 3v5m5-5v5m5-5v5m5-5v5M10 28v4.2m5-4.2v4.3m5-4.3v4.1m5-4.1v4.2
                   M3 10h4m-4 5h4m-4 5h4m-4 5h4M28 10h4m-4 5h4.4M28 20h4m-4 5h4.5"
                stroke-width="1.5"/>
          <path fill="#e4d7c4" d="M6 7.2 27 6l2.6 2.2-.1 19.6-1.7 1.6L8.1 29l-2.2-2Z"/>
          <path fill="#fffaf1" d="M6 8.9 9 6l18.4-.1-.2 21.7L6 27.1Z"/>
          <path fill="#e6976b" stroke="#ad5534" d="m11.4 11.2 10.6.1.3 10.7-11-.2Z"/>
          <path d="m13.6 19.6.1-6.1 6.2.1" stroke="#ffdfbf"/>
          <circle cx="8.8" cy="9" r=".8" stroke="none" fill="#504338"/>
          <path d="m27.3 27.5 1.9 1.3"/>
        </g>
    """,
    "infrastructure": """
        <path d="m6 27 14.8 3.1L31 25" stroke="#d4c6b5" stroke-width="1.6"/>
        <path d="m7 22.8-.3-4.2 10.6-3.5 10.9 4.3-.4 4.6M17.3 12.5v11"
              stroke="#9b5337" stroke-width="1.25"/>
        <path d="m10.5 7.1 6.8-3.2 7.4 3.2-7 3.5z" fill="#f1ac81"/>
        <path d="m10.5 7.1.3 4.9 6.8 3.5 7-3.2.1-5.2-7 3.5z" fill="#dc8056"/>
        <path d="M17.7 10.6v4.5M13 10.6l2.3 1.3"/>
        <g fill="#f7eddb">
          <path d="m2.7 21.1 8-.4.6 5.7-8.1.4zM13.3 23l8 .5-.2 6-8.1-.8zM23.7 21.9l8 .2-.1 5.5-8.1.1z"/>
        </g>
        <path d="m4.4 28.3 5-.2M15 30.8l4.5.5M25.8 29.3l4.1-.1"/>
    """,
}


def localized(value, i):
    if isinstance(value, str):
        if not value.strip():
            raise ValueError("Empty technology or heading")
        return value
    if not isinstance(value, list) or len(value) != 2 or not all(isinstance(s, str) and s.strip() for s in value):
        raise ValueError("Missing Chinese or English text")
    return value[i]


def full_terms(field):
    """Insert additional items before a named tool or append them by default."""
    terms = list(field.get("terms", []))
    pos = terms.index(field["more_before"]) if "more_before" in field else len(terms)
    terms[pos:pos] = field.get("more", [])
    return terms


def featured_terms(field):
    """Every viewport includes these names, then adds more as space permits."""
    return field.get("terms") or full_terms(field)[:2]


def read_stack():
    """Check the bilingual lists and catch repeated technologies before rendering."""
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    seen, ids = set(), set()
    for topic in data["topics"]:
        ident = topic["id"]
        if ident in ids or ident not in SKETCHES:
            raise ValueError("Duplicate or unknown stack section: " + ident)
        ids.add(ident)
        localized(topic["title"], 0)
        if not topic["groups"]:
            raise ValueError("Missing stack fields for " + ident)
        for field in topic["groups"]:
            localized(field["title"], 0)
            names = full_terms(field)
            if not names:
                raise ValueError("Empty stack field in " + ident)
            if "more_first" in field and field["more_first"] not in field.get("more", ()):
                raise ValueError("Unknown preferred technology in " + ident)
            for term in names:
                keys = {localized(term, i).strip().casefold() for i in (0, 1)}
                if "" in keys or keys & seen:
                    raise ValueError("Duplicate or empty technology in " + ident)
                seen.update(keys)
    if ids != SKETCHES.keys():
        raise ValueError("Incomplete technology matrix")
    return data


def fields(topic, i):
    """Return the complete names in their original order."""
    for field in topic["groups"]:
        terms = full_terms(field)
        yield localized(field["title"], i), [localized(term, i) for term in terms]


def directory(data, zh):
    i = 0 if zh else 1
    if zh:
        top = "[← 返回主页](../README.md)　/　[EN](./README.en.md)"
        # An unbroken header keeps the first column at least two Han characters
        # wide when GitHub lays the table out on a phone.
        title, columns = "技术栈", "| 方&nbsp;向 | 技&nbsp;术 |"
    else:
        top = "[← Profile](../README.en.md)　/　[简中](./README.md)"
        title, columns = "Tech stack", "| Area | Technologies |"
    menu = " · ".join(f'[{localized(t["title"], i)}](#{t["id"]})' for t in data["topics"])
    help_text = ("点带 <sup>&#42;</sup> 的技术，打开交互主页上的对应笔记。也可以在页末展开 GitHub 版笔记目录。" if zh else
                 "Select a name marked <sup>&#42;</sup> to open its interactive note. A GitHub reading list is also available below.")
    lines = [top, "", "# " + title, "", menu, "", help_text]
    for topic in data["topics"]:
        lines += ["", '<a name="' + topic["id"] + '"></a>', "",
                  "## " + localized(topic["title"], i), "", columns, "| --- | --- |"]
        for role, terms in fields(topic, i):
            # Let long English labels wrap on narrow GitHub tables.
            if not zh:
                role = {"Virtualization & containers": "Virtual&shy;ization & containers",
                        "Automation": "Auto&shy;mation",
                        "Packages & distribution": "Packages & distri&shy;bution"}.get(role, role)
            lines.append(f'| {role} | {" · ".join(reading.term_link(t, i) for t in terms)} |')
    # Retain a native, readable route for users without JavaScript or Pages.
    fallback = "在 GitHub 阅读笔记" if zh else "Read the notes on GitHub"
    anchor = "zh" if zh else "en"
    lookup, _ = reading.index()
    lines += ["", "<details>", f"<summary>{fallback}</summary>", ""]
    for topic in data["topics"]:
        for role, terms in fields(topic, i):
            native = [f"[{t}](./notes/{lookup[t]}.md#{anchor})" for t in terms if t in lookup]
            if native:
                lines.append(f"- **{role}**　" + " · ".join(native))
    return "\n".join(lines + ["", "</details>", "", top, ""])


def _asterisk(x, y, scale=1):
    # A drawn asterisk keeps the raised mark consistent with the outlined type.
    return (f'<path transform="translate({x:g} {y:g}) scale({scale:g})" '
            'd="M0 -2.17V2.17M-1.88 -1.085L1.88 1.085M-1.88 1.085L1.88 -1.085" '
            'fill="none" stroke="#b85430" stroke-width=".91" stroke-linecap="round"/>')


def heading(zh):
    """The legend is static. Only the repository name is a separate link."""
    p = Panel(zh)
    label = "技术栈" if zh else "Tech stack"
    legend = "表示已连接到" if zh else "Linked to"
    # The linked wordmark and arrow take the last segment plus the right margin.
    # Solve the original inset from the remaining width: (width + link) / 19.
    def layout(size, font, inset, gap=14):
        offset, scale = (25, .74) if size >= 15 else (19, .57) if size >= 13 else (16, .49)
        stop = round(offset + measure(label, size) + gap)
        icon = (f'<g transform="translate(.4 {22-12*scale:g}) scale({scale:g})" stroke="{CLAY}" '
                f'stroke-width="1.8" stroke-linecap="round" fill="none" '
                f'stroke-linejoin="round">{ICONS["stack"]}</g>')
        title = icon + p.label(label, offset, 27.2, size, "#554e46")
        rule = f'<line x1="{stop}" x2="100%" y1="22.5" y2="22.5" stroke="{LINE}"/>'
        def left(art):
            return box(f'<g transform="translate({inset/19:g} 0)">{art}</g>', "5.26316%")
        x = -measure(legend, font)-2
        meta = (f'<rect x="{x-11-gap:g}" y="8" width="{15+gap-x:g}" height="28" fill="{PAPER}"/>'
                + _asterisk(x-7, 22, font/10) + p.label(legend, -2, 26.6, font, MUTED, "right"))
        return left(rule) + end(meta) + left(title)
    p.css.append('.regular,.small,.tiny{display:none}'
                 '@media(max-width:248px){.wide{display:none}.regular{display:inline}}'
                 '@media(max-width:190px){.regular{display:none}.small{display:inline}}'
                 '@media(max-width:166px){.small{display:none}.tiny{display:inline}}')
    p.items += [group(layout(15.4 if zh else 16.4, 13.5, 95), "wide"),
                group(layout(15.4 if zh else 15.6, 12, 85, 10), "regular"),
                group(layout(14.2 if zh else 13.9, 10.7, 76, 7), "small"),
                group(layout(12.6 if zh else 10.5, 9.3, 67, 4), "tiny")]
    return p.finish(44, label + " · * " + legend)


def source_label(zh):
    p = Panel(zh)
    name = "step-by-step"
    def word(size):
        # Keep the raised link mark close to the name and legible on narrow screens.
        scale = max(5, .46 * size) / 9
        x = 2 + measure(name, size) + .2 * size
        y = 26.6 - .7 * size
        return (p.label(name, 2, 26.6, size, MUTED)
                + f'<g transform="translate({x:g} {y:g}) scale({scale:g})">{arrow(0, 0)}</g>')
    p.css.append('.regular,.small,.tiny{display:none}'
                 '@media(max-width:110px){.wide{display:none}.regular{display:inline}}'
                 '@media(max-width:98px){.regular{display:none}.small{display:inline}}'
                 '@media(max-width:85px){.small{display:none}.tiny{display:inline}}')
    p.items += [group(word(size), cls) for size, cls in
                [(13.5, "wide"), (12, "regular"), (10.7, "small"), (9.3, "tiny")]]
    return p.finish(44, name)


def stack_heading(view):
    """Keep the two images adjoining in GitHub's profile column at all sizes."""
    # GitHub strips custom page CSS. Both pictures use matching widths so that
    # every pair fills the same 90% row as the graphics above and below it.
    widths = [(344, 32.5), (438, 30.6), (537, 27.7),
              (617, 25), (712, 22), (767, 19.25),
              (825, 27.7), (905, 25), (1000, 22), (1011, 19.25),
              (1064, 21), (1159, 19.25), (1228, 17.5)]
    def segment(key, draw, link=None):
        def width(n):
            return n if link else 90-n
        html = view.image(key, lambda: draw(view.zh), link, width(16))
        src = view.prefix + view.assets[key][0]
        sources = "".join(f'<source media="(max-width:{bp}px)" width="{width(w):g}%" '
                          f'height="44" srcset="{src}">' for bp, w in widths)
        return html.replace("<img ", "<picture>"+sources+"<img ").replace("</a>", "</picture></a>")
    return (segment("stack/index", heading) +
            segment("stack-source", source_label, "https://github.com/vvangce/step-by-step"))


def _dot_spacing(size, single_line=False):
    if single_line:
        return size * .36
    return size * (.368 if size < 11.7 else .46 if size < 13.5 else .52)


def _run(p, terms, x, y, width, size, color=INK, more=False, single_line=False):
    """Keep names intact, fitting the whole run only at the end of its width range."""
    advance, parts = 0, []
    spacing = _dot_spacing(size, single_line)
    for index, term in enumerate(terms):
        if index:
            advance += spacing
            parts.append(f'<circle cx="{advance:g}" cy="{15-size*.24:g}" '
                         f'r="{size*.086:g}" fill="{TERM_DOT}"/>')
            advance += spacing
        glyphs = p.label(term, advance, 15, size, color)
        left = advance
        advance += measure(term, size)
        if color == TERM_INK:
            # These exact bounds also drive focus and tap targets in index.html.
            slug = reading.index()[0].get(term, "")
            bounds = f'data-note="{slug}" data-span="{left:g} {advance:g}"'
            glyphs = glyphs.replace("<g ", "<g " + bounds + " ", 1)
            if slug:
                glyphs += _asterisk(advance + 2.68, 15 - size * .817, size / 12.35)
        parts.append(glyphs)
    if more:
        advance += .22 * size
        parts.append(p.label("…", advance, 15, size, MORE_INK))
        advance += measure("…", size)
    return box("".join(parts), x, y-10, width, 20,
               f'viewBox="0 0 {advance+2:g} 20" preserveAspectRatio="xMinYMid meet"')


def _drawing(ident, x, y, scale):
    return (f'<g transform="translate({x} {y}) scale({scale})" stroke="#504338" '
            'stroke-width="1.06" fill="none" stroke-linejoin="round" stroke-linecap="round">'
            + SKETCHES[ident].strip() + '</g>')


def _spine(center, up, down, medium=False, wrapped=False):
    """Continue the illustrated column across adjacent image links."""
    x = 16.5 if medium else 19.5
    gap = 49 if wrapped else 36 if medium else 27
    segments = []
    if up:
        segments.append(f"M{x} 0V{center-gap}")
    if down:
        segments.append(f"M{x} {center*2}V{center+gap}")
    if not segments:
        return ""
    return (f'<path d="{" ".join(segments)}" stroke="#d2bca5" stroke-width="1" '
            'stroke-linecap="round" stroke-dasharray="1.4 5" fill="none"/>')


SHORT = {"Selenium WebDriver": "Selenium",
         "Reverse SSH port forwarding": "SSH -R", "Local port forwarding": "SSH -L",
         "Unix Domain Socket": "Unix socket", "DisplayPort (DP)": "DP",
         "TCP connection reuse": "TCP reuse", "TCP/IP network stack": "TCP/IP stack",
         "Layer 3 switching": "L3 switching",
         "RJ45 Ethernet port": "RJ45 Ethernet"}
COMPACT = {"DHCP 中继": "DHCP中继",
           "SSH 反向端口转发": "SSH 反向转发",
           "Python debugging": "Python debug", "Browser debugger": "Browser debug",
           "USB Hub（上行 / 下行）": "USB Hub 上下行",
           "USB hub (upstream / downstream)": "USB hub ports",
           "A/V streaming": "Streaming",
           "Webcal subscriptions": "Webcal", "IMAP mail sync": "IMAP sync",
           "Thunderbolt Networking": "IP over Thunderbolt", "RJ45 Ethernet": "RJ45"}


# The full wording stays in the accessible descriptions and the detail pages.
# In the overview keep a short heading beside each run of technology names.
_EN_HEADINGS = {
    "Virtualization & containers": ("VMs & containers", "Virtualization"),
    "Packages & distribution": ("Package tools", "Packages"),
    "Permissions & security": ("Access & security", "Security"),
    "Cloud storage mounts": ("Cloud mounts", "Cloud drives"),
    "Package & release": ("Packaging",),
    "Disaster recovery": ("Recovery",),
    "Dev platform": ("Dev tools",),
    "Web messaging": ("Web comms",),
    "Remote access": ("Remote",),
    "Content delivery": ("Delivery",),
    "Bus expansion": ("Buses",),
    "Wired network": ("Wired links",),
}


def _overview_role(field, zh, layout):
    role = localized(field["title"], int(not zh))
    if zh or layout == "desktop":
        return role
    width, _, col, _, _, size, _ = _layout_specs(zh)[layout]
    room = width * .009 * col
    choices = (role,) + _EN_HEADINGS.get(role, ())
    return next((v for v in choices if measure(v, size) + 2 <= room * 1.10), choices[-1])


def _wrap_names(names, size, room, more, single_line=False):
    """Break only between technologies. Prefer the fewest balanced lines."""
    widths = [measure(w, size) for w in names]
    gap = 2 * _dot_spacing(size, single_line)
    tail = .22 * size + measure("…", size) if more else 0

    @lru_cache(None)
    def best(start):
        if start == len(names):
            return 0, 0, []
        choices = []
        width = 2
        for end_index in range(start+1, len(names)+1):
            width += widths[end_index-1] + (gap if end_index > start+1 else 0)
            used = width + (tail if end_index == len(names) else 0)
            if end_index > start+1 and used > room*1.085:
                break
            count, cost, rest = best(end_index)
            choices.append((1+count, cost + (room-used)**2, [names[start:end_index]] + rest))
        return min(choices, key=lambda option: option[:2])

    return best(0)[2]


def _field_lines(role, size, room):
    if measure(role, size)+2 <= room*1.12:
        return [role]
    if role == "远程接入与代理":
        return ["远程接入", "与代理"]
    if role == "局域网共享":
        return ["局域网", "共享"]
    if " " in role:
        parts = role.split()
        pos = min(range(1, len(parts)), key=lambda i: max(
            measure(" ".join(parts[:i]), size), measure(" ".join(parts[i:]), size)))
        return [" ".join(parts[:pos]), " ".join(parts[pos:])]
    return [role]


# Minimum image width, field column start/width, value column start/width,
# field type size, technology type size. Sizes are in CSS pixels.
def _layout_specs(zh):
    if not zh:
        return {
            "desktop": (750, 24.5, 23.5, 50, 42, 13.0, 12.4),
            "wide": (627, 25, 18, 45, 47, 12.7, 11.9),
            "medium": (511, 0, 34, 37, 63, 13.0, 12.4),
            "compact": (448, 0, 29, 32, 68, 12.5, 12.2),
            "small": (360, 0, 31, 34, 66, 12.1, 12.1),
            "mobile": (268, 0, 33.25, 36, 64, 11.6, 11.6),
            "narrow": (214, 0, 34, 37, 63, 11.1, 11.1),
        }
    return {
        # Full-size desktop columns can hold the long development and socket rows.
        "desktop": (758, 25, 17, 43, 49, 13.9, 13),
        "wide": (627, 25, 17, 43, 49, 13.9, 13),
        "medium": (511, 23, 20, 45, 46, 12.7, 12.5),
        "small": (360, 0, 29, 32, 68, 12.5, 12.4),
        "mobile": (268, 0, 31, 34, 66, 11.7, 11.7),
        "narrow": (214, 0, 31, 34, 66, 11.2, 11.2),
    }


def _plan(topic, zh, layout):
    lang = int(not zh)
    minimum, _, label_width, _, value_width, fs, ts = _layout_specs(zh)[layout]
    unit = minimum * .009
    rows = []
    for field in topic["groups"]:
        role = _overview_role(field, zh, layout)
        selected = featured_terms(field)
        names = [localized(t, lang) for t in selected]
        names = [SHORT.get(t, t) for t in names]
        if layout not in ("desktop", "wide"):
            names = [COMPACT.get(t, t) for t in names]
        more = len(selected) < len(full_terms(field))
        label_room = unit * label_width
        # Keep short one-line labels with their values even on narrow phones.
        labels = ([role] if field.get("single_line") and measure(role, fs)+2 <= 1.18*label_room
                  else _field_lines(role, fs, label_room))
        # Prefer a tight single line, but never hide a required name on phones.
        values = _wrap_names(names, ts, unit*value_width, more, field.get("single_line", False))
        rows.append((labels, values, more))
    return rows


@lru_cache(maxsize=4096)
def _fit_width(names, size, lines, more, single_line=False):
    """Measure the narrowest possible balanced setting in the allotted lines."""
    gap = 2 * _dot_spacing(size, single_line)
    tail = .22*size + measure("…", size) if more else 0
    widths = [0]
    for word in names:
        widths.append(widths[-1] + measure(word, size) + gap)

    @lru_cache(None)
    def split(start, left):
        if left == 1:
            return widths[-1]-widths[start]-gap+tail+2, (names[start:],)
        choices = []
        for end in range(start+1, len(names)-left+2):
            after, rest = split(end, left-1)
            first = widths[end]-widths[start]-gap+2
            choices.append((max(first, after), (names[start:end],) + rest))
        return min(choices, key=lambda pair: pair[0])
    return split(0, min(lines, len(names)))


def _variants(field, zh, layout, planned_lines):
    """Emit a new SVG media rule only when another technology actually fits."""
    specs = _layout_specs(zh)
    minimum, _, _, _, col, _, size = specs[layout]
    upper = min((s[0] for s in specs.values() if s[0]>minimum), default=float("inf"))
    items = full_terms(field)
    required = featured_terms(field)
    always = tuple(i for i, value in enumerate(items) if value in required)
    extra = [i for i in range(len(items)) if i not in always]
    # Give one optional item first choice of space without changing display order.
    if "more_first" in field:
        extra.sort(key=lambda i: items[i] != field["more_first"])
    line_count = len(planned_lines)
    all_ids = tuple(range(len(items)))
    names = [localized(v, int(not zh)) for v in items]
    names = [SHORT.get(v, v) for v in names]
    if layout not in ("desktop", "wide"):
        names = [COMPACT.get(v, v) for v in names]

    def setting(indices):
        words = tuple(names[i] for i in indices)
        width, lines = _fit_width(words, size, line_count, len(indices)<len(items),
                                  field.get("single_line", False))
        # Leave the same clear gutter before the arrows at every width. Avoid
        # squeezing the selected type just to make an extra item fit.
        return ceil(width / (.009 * col)), lines

    full_width, complete = setting(all_ids)
    current = minimum
    while current < upper:
        if current >= full_width or not extra:
            yield current, complete, items, False
            return
        indices = always
        next_width = full_width
        for idx in extra:
            candidate = tuple(sorted((*indices, idx)))
            needed, _ = setting(candidate)
            if needed <= current:
                indices = candidate
            else:
                next_width = min(next_width, needed)
        _, lines = setting(indices)
        yield current, lines, [items[i] for i in indices], len(indices)<len(items)
        current = next_width


def overview(topic, zh, image_width=761):
    """Describe the default 846 px README column, with 90% width images."""
    specs = _layout_specs(zh)
    layout = next((k for k,v in specs.items() if image_width >= v[0]), "narrow")
    for field, (_, lines, _) in zip(topic["groups"], _plan(topic, zh, layout)):
        choices = _variants(field, zh, layout, lines)
        options = [option for option in choices if option[0] <= max(image_width, specs[layout][0])]
        yield options[-1][2]


def _line_count(rows):
    return sum(max(len(labels), len(values)) for labels, values, _ in rows)


def _side_title(zh, layout):
    # At tablet widths, English uses the space above the rows for the section title.
    return layout in ("desktop", "wide") or (zh and layout == "medium")


def _height(topic):
    # GitHub reserves a single height for an image at all viewport widths.
    # Measure both locales so switching languages never jumps to another row.
    n = len(topic["groups"])
    # Retain the established panel proportions when shorter labels save lines.
    floor = {"development": 412, "infrastructure": 392, "hardware": 204}
    height = max(floor[topic["id"]], 26 + 26*n)
    for zh in (True, False):
        for layout in _layout_specs(zh):
            rows = _plan(topic, zh, layout)
            wide = _side_title(zh, layout)
            baseline, leading = (45, 18) if wide else (50, 14) if layout=="narrow" else (51, 15)
            height = max(height, baseline + (_line_count(rows)-1)*leading + (n-1)*2.4)
    return 4 * ceil(height / 4)


def _render_layout(p, topic, zh, layout, height, up, down):
    ident = topic["id"]
    title = localized(topic["title"], int(not zh))
    _, lx, lw, vx, vw, fs, ts = _layout_specs(zh)[layout]
    rows = _plan(topic, zh, layout)
    center = height // 2
    if _side_title(zh, layout):
        medium = layout == "medium"
        title_lines = _field_lines(title, 14.7, 100) if medium else [title]
        tall = len(title_lines)>1
        content = _spine(center, up, down, medium=medium, wrapped=tall)
        if medium:
            dy = -8 if tall else 0
            content += _drawing(ident, 0, center-32+dy, .92)
            for n, label in enumerate(title_lines):
                content += _run(p, [label], 0, center+15+18*n+dy, "21%", 14.7)
        elif zh:
            content += _drawing(ident, -1, center-21, 1.14)
            content += _run(p, [title], 51, center, "15%", 16.1)
        else:
            # Wrap the long category once, keeping the two lines at one type size.
            # Giving the column back to the labels keeps all 30 fields on one baseline each.
            large = layout == "desktop"
            content += _drawing(ident, -1, center-(21 if large else 19), 1.14 if large else 1.02)
            title_lines = title.split(" ", 1)
            text = "".join(p.label(word, 0, 26+20*n-10*(len(title_lines)-1), 15.7)
                           for n, word in enumerate(title_lines))
            content += box(text, 49 if large else 44, center-21, "15%", 42,
                           'viewBox="0 0 102 42" preserveAspectRatio="xMinYMid meet"')
        content += end(arrow(-11, center-5))
        first, last, leading = 25, height-25, 19
    else:
        content = _drawing(ident, 0, 3, .72)
        content += _run(p, [title], 32, 16, "71%", 14.5)
        content += end(arrow(-11, 11))
        first, last, leading = 38, height-12, 15 if layout == "narrow" else 17
    # Centre one- and two-line entries on the same row grid on intermediate screens.
    even_grid = (not zh and layout in ("medium", "compact", "small")
                 and all(max(len(a), len(b)) <= 2 for a, b, _ in rows))
    if even_grid:
        leading = 15
        first += (max(len(rows[0][0]), len(rows[0][1]))-1)*leading/2
        last -= (max(len(rows[-1][0]), len(rows[-1][1]))-1)*leading/2
    elif not zh and layout in ("mobile", "narrow"):
        leading = 15.3 if layout == "mobile" else 14.4
    extra = 0 if even_grid else _line_count(rows)-len(rows)
    if extra:
        leading = min(leading, (last-first-(len(rows)-1)*3)/(_line_count(rows)-1))
    stride = (last-first-extra*leading)/max(1,len(rows)-1)
    y = first
    for index, (labels, values, _) in enumerate(rows):
        label_y = y - (len(labels)-1)*leading/2 if even_grid else y
        for j, label in enumerate(labels):
            content += _run(p, [label], f"{lx}%", label_y+j*leading, f"{lw}%", fs, MUTED)
        field = topic["groups"][index]
        previous = None
        for minimum, lines, _, more in _variants(field, zh, layout, values):
            key = f"{layout}-{index}-{minimum}"
            if previous:
                p.css.append(f".{key}{{display:none}}@media(min-width:{minimum}px)"
                             f"{{.{previous}{{display:none}}.{key}{{display:inline}}}}")
            value_y = y - (len(lines)-1)*leading/2 if even_grid else y
            row = "".join(_run(p, terms, f"{vx}%", value_y+j*leading, f"{vw}%", ts, TERM_INK,
                               more=more and j==len(lines)-1,
                               single_line=field.get("single_line", False))
                          for j, terms in enumerate(lines))
            content += group(row, key)
            previous = key
        y += stride if even_grid else stride + (max(len(labels),len(values))-1)*leading
    return group(content, layout)


def topic_row(topic, zh, up=False, down=False):
    """Show every field with its selected technologies and mark only partial rows."""
    p = Panel(zh)
    lang = int(not zh)
    desc = [localized(topic["title"], lang)]
    for field, selected in zip(topic["groups"], overview(topic,zh)):
        role = localized(field["title"], lang)
        names = [localized(term,lang) for term in selected]
        tail = " …" if len(selected)<len(full_terms(field)) else ""
        desc.append(role + " · " + ", ".join(names) + tail)
    height = _height(topic)
    specs = _layout_specs(zh)
    p.css.append(",".join("." + name for name in list(specs)[1:]) + "{display:none}")
    for prev, current in zip(specs, list(specs)[1:]):
        limit = specs[prev][0]-1
        p.css.append(f"@media(max-width:{limit}px){{.{prev}{{display:none}}.{current}{{display:inline}}}}")
    p.items.append(wrap("".join(_render_layout(p, topic, zh, layout, height, up, down)
                                for layout in specs)))
    return p.finish(height, " — ".join(desc))


def render_stack(view, data):
    reading.write_markdown(view)
    matrix_path = "stack/README" + (".md" if view.zh else ".en.md")
    view.files[view.root / matrix_path] = directory(data, view.zh)
    url = "./" + matrix_path
    rows = [stack_heading(view)]
    topics = data["topics"]
    for i, topic in enumerate(topics):
        ident = topic["id"]
        def render_topic(t=topic, pos=i):
            return topic_row(t, view.zh, up=pos > 0, down=pos < len(topics)-1)
        # Keep the original single responsive image for each section. On a
        # pointer click, ismap appends ?x,y after the fragment. With no point
        # the fragment still opens the full category for keyboard navigation.
        mapped = any(name in reading.index()[0] for _, names in fields(topic, 0) for name in names)
        destination = (f"{reading.PAGES}#{view.lang}-stack-{ident}" if mapped else url + "#" + ident)
        rows.append(view.image("stack/" + ident, render_topic, destination, image_map=mapped))
    return "&emsp;<br>\n".join(rows) + "&emsp;"
