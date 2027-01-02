"""Draw the responsive profile panels. All type and chart data are local."""
import calendar
import datetime as dt
import json
import math
import re
from html import escape
from pathlib import Path

PAPER, INK, MUTED = "#f8f6ef", "#292622", "#625b53"
CLAY, LINE = "#ad5336", "#dfdacf"
LEVELS = ("#eae5da", "#eeb592", "#dc855e", "#bc5938", "#883a29")
TYPE = json.loads(Path(__file__).with_name("lettering.json").read_text(encoding="utf-8"))
ICONS = {
    "stack": '<path d="m12 2 10 5-10 5L2 7zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
    "calendar": '<rect x="2.4" y="4.5" width="19.2" height="16.8" rx="2.5"/>'
                '<path d="M7 2v5m10-5v5M3 9.6h18M7 13.5h.1m4.9 0h.1M7 17h.1m4.9 0h.1"/>',
    "activity": '<path d="M1.5 12h5l3.3-9.2 4.7 18.4L18 12h4.5"/>',
    "languages": '<path d="M7.5 6 1.5 12l6 6M16.5 6l6 6-6 6M14.4 3l-4.8 18"/>',
}


def box(content, x="0", y=0, width="100%", height="100%", options=""):
    return (f'<svg x="{x}" y="{y}" width="{width}" height="{height}" '
            f'overflow="visible" {options}>{content}</svg>')


def wrap(content):
    return box(content, "5%", width="90%")


def end(content):
    return box(content, "100%", width=1)


def group(content, cls):
    return f'<g class="{cls}">{content}</g>'


def arrow(x, y):
    return (f'<path transform="translate({x} {y})" d="M0 9 9 0M.5 0H9v8.5" '
            f'stroke="{CLAY}" stroke-width="1.35" stroke-linecap="round" '
            'stroke-linejoin="round" fill="none"/>')


def switch(wide, small, bp):
    return (f'.{small}{{display:none}}@media(max-width:{bp}px)'
            f'{{.{wide}{{display:none}}.{small}{{display:inline}}}}')


def panel_layout(height, css):
    """Keep one drawing unit square, including in a high-DPI Firefox <img>.

    A fluid-width SVG with a fixed height can get a W x H viewport in
    device pixels while its drawing coordinates are W x height. Recover
    the intended width W * height / H, then map the x axis back to W.
    tan(atan2(a, b)) divides two CSS lengths without typed division.
    The nested SVG uses 1em because its width attribute accepts a length
    but not a CSS expression in all engines. Text is drawn with paths.
    """
    def breakpoint(match):
        bound, pixels = match.groups()
        return f'@container ({bound}-aspect-ratio:{pixels}/{height})'

    # Wait for a real viewport. Applying size containment during intrinsic
    # sizing makes WebKit use 150px for auto-height images on GitHub.
    sizing = '@media (min-width:1px){.panel{container-type:size}}'
    css = sizing + re.sub(r'@media\((min|max)-width:(\d+)px\)', breakpoint, css)
    frame = (f'<svg width="1em" height="{height}" overflow="visible" '
             f'style="font-size:100vw;font-size:calc({height}px * tan(atan2(100cqw,100cqh)));'
             f'transform:scaleX(tan(atan2(100cqh,{height}px)))">')
    return css, frame


def measure(label, size):
    return sum(TYPE.get(ch, {"w": 100})["w"] for ch in label) * size / 100


class Panel:
    """Use the same Source Serif and Noto Serif outlines in every browser."""
    def __init__(self, zh, *, share_labels=False):
        self.zh = zh
        self.shapes = {}
        self.labels = {} if share_labels else None
        self.css = []
        self.items = []

    def label(self, text, x, y, size, color=INK, anchor="left", limit=None):
        width = measure(text, size)
        if limit and width > limit:
            size *= limit / width
            width = limit
        x -= {"left": 0, "center": width / 2, "right": width}[anchor]
        offset, uses = 0, []
        for ch in text:
            glyph = TYPE.get(ch)
            if glyph is None:
                # Support future language names outside the bundled type subset.
                uses.append(f'<text x="{offset:g}" font-size="96" font-family="serif">{escape(ch)}</text>')
                offset += 100
                continue
            if glyph["d"]:
                key = f"u{ord(ch):x}"
                self.shapes[key] = glyph["d"]
                uses.append(f'<use xlink:href="#{key}" x="{offset:g}"/>')
            offset += glyph["w"]
        body = "".join(uses)
        # Responsive stack variants repeat each name at different sizes.
        # Share only its outlines. The outer group keeps its own hit bounds.
        if self.labels is not None and len(uses) > 1:
            name = self.labels.setdefault(body, f"w{len(self.labels)}")
            body = f'<use xlink:href="#{name}"/>'
        return (f'<g transform="translate({x:g} {y:g}) scale({size/100:.6g})" '
                f'fill="{color}">{body}</g>')

    def heading(self, icon, title, meta=None, compact=None, y=22, *, linked=True):
        size = 15.4 if self.zh else 16.4
        start = round(25 + measure(title, size) + 15)
        prefix = (f'<g transform="translate(.4 {y-9}) scale(.74)" stroke="{CLAY}" '
                  f'stroke-width="1.8" stroke-linecap="round" fill="none" '
                  f'stroke-linejoin="round">{ICONS[icon]}</g>')
        prefix += self.label(title, 25, y+5.2, size, "#554e46")
        rule = f'<line x1="{start}" x2="100%" y1="{y+.5}" y2="{y+.5}" stroke="{LINE}"/>'

        if meta is None:
            self.items.append(wrap(prefix + rule))
            return
        inset = 18 if linked else 0
        def right(text, font, short=False):
            if short:
                font = min(font, (214 - start - 16 - inset)*font/max(1, measure(text, font)))
            w = math.ceil(measure(text, font)) + 14 + inset
            return end(f'<rect x="{-w}" y="{y-9}" width="{w}" height="18" fill="{PAPER}"/>'
                       + self.label(text, -inset, y+4.6, font, MUTED, "right")
                       + (arrow(-11, y-4) if linked else ""))
        meta_size = 13.5 if self.zh else 14.2
        breakpoint = max(322, math.ceil((start+34+inset+measure(meta, meta_size))/.9))
        self.css.append(switch("full", "brief", breakpoint))
        self.items.append(wrap(prefix + rule + group(right(meta, meta_size), "full")
                               + group(right(compact if compact is not None else meta, 12.3, True), "brief")))

    def finish(self, height, desc, round_right=False, *, round_left=False):
        assert height % 4 == 0
        paths = "".join(f'<path id="{name}" d="{d}"/>' for name, d in self.shapes.items())
        if self.labels:
            paths += "".join(f'<g id="{name}">{body}</g>' for body, name in self.labels.items())
        paper = (f'<rect x="-5%" y="-10%" width="110%" height="120%" fill="{PAPER}" '
                 'shape-rendering="crispEdges"/>')
        if round_right or round_left:
            inner = ' x="50%"' if round_left else ''
            paper = (f'<g fill="{PAPER}" stroke="{PAPER}" stroke-width="4">'
                     '<rect width="100%" height="100%" rx="12"/>'
                     f'<rect{inner} width="50%" height="100%"/><rect y="50%" width="100%" height="50%"/></g>')
        # Keep the width fluid. With height:auto, a percentage-only SVG can
        # reserve 150px even for a short title or activity row.
        css, frame = panel_layout(height, "".join(self.css))
        result = [
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="100%" height="{height}" role="img" class="panel">',
            f'<title>{escape(desc)}</title>',
            f'<style>{css}</style>',
            f'<defs>{paths}</defs>',
            frame,
            paper,
            *self.items, '</svg>', '</svg>\n'
        ]
        return "\n".join(result), height, desc


def draw_calendar(activity, lang, as_of=None):
    zh = lang == "zh"
    panel = Panel(zh)
    first, last = (dt.date.fromisoformat(activity[k]) for k in ("first", "last"))
    today = dt.date.fromisoformat(as_of) if as_of else last
    start = first - dt.timedelta(days=(first.weekday()+1) % 7)
    weeks = (last - start).days // 7 + 1
    days = activity["days"]
    total = sum(value[0] for value in days.values())
    amount = f"{total:,} 次贡献" if zh else f"{total:,} contribution" + ("s" if total != 1 else "")
    panel.heading("calendar", "贡献日历" if zh else "Contributions", amount,
                  amount if zh else f"{total:,}", 20, linked=False)
    panel.css.append(".mid,.halves{display:none}"
                     "@media(max-width:695px){.year{display:none}.mid{display:inline}}"
                     "@media(max-width:502px){.mid{display:none}.halves{display:inline}}")

    def grid(start_col, cols, small, mid=False):
        side, margin, y0 = (6.15, 6.2, 13.7) if small else (10.8, 34, 22)
        xstep = (100-margin)/math.ceil(weeks/2) if small else 13.8
        ystep = 7.9 if small else 13.8
        if mid:
            side, xstep, ystep, margin = 8.1, 9.85, 11.6, 33
        labels, tiles = [], []
        labels_day = ("一", "三", "五") if zh else (("M", "W", "F") if small else ("Mon", "Wed", "Fri"))
        for row, label in zip((1, 3, 5), labels_day):
            weekday = panel.label(label, 10 if small else margin - 8, y0+row*ystep+side*.92,
                                  9.8 if small else 12.4, MUTED, "right")
            labels.append(f'<g stroke="{MUTED}" stroke-width="2.6" stroke-linejoin="round">{weekday}</g>'
                          if zh else weekday)
        label_until = -1
        for col in range(cols):
            x = margin + col*xstep
            sunday = start + dt.timedelta(weeks=start_col+col)
            if (sunday.day <= 7 or (col == 0 and sunday.day < 19)) and sunday <= last:
                label = f"{sunday.month}月" if zh else calendar.month_abbr[sunday.month]
                font = 10 if small else 13.2
                relative_width = measure(label, font) / (2.14 if small else 1)
                pos = min(x, margin+cols*xstep-relative_width-.6)
                if pos > label_until:
                    current = (sunday.year, sunday.month) == (today.year, today.month)
                    text = panel.label(label, 0 if small else pos, y0-(4.5 if small else 8),
                                       font, CLAY if current else MUTED)
                    labels.append(box(text, f"{pos:g}%", width=1) if small else text)
                    label_until = pos + relative_width + (1 if small else 2)
            for row in range(7):
                day = sunday + dt.timedelta(days=row)
                if not first <= day <= last:
                    continue
                iso = day.isoformat()
                count, level = days.get(iso, (0, 0))
                y = y0+row*ystep
                outline = (f' stroke="{CLAY}" stroke-width="{.85 if small else 1.35}"'
                           if day == today else "")
                px = f"{x:g}%" if small else f"{x:g}"
                tiles.append(f'<rect x="{px}" y="{y:g}" width="{side}" height="{side}" '
                             f'rx="{1.22 if small else 2.2}" fill="{LEVELS[level] if day <= today else "#f2efe6"}"{outline}>'
                             f'<title>{iso} · {count}</title></rect>')
        return "".join(labels+tiles), margin+cols*xstep, y0+7*ystep

    for style in ("year", "mid"):
        wide, w, h = grid(0, weeks, False, style == "mid")
        panel.items.append(group(box(wide, "5%", 41, "90%", 122,
                                     f'viewBox="0 0 {w:g} {h:g}"'), style))
    middle = weeks // 2
    upper, _, h = grid(0, middle, True)
    lower, _, _ = grid(middle, weeks-middle, True)
    two = upper + f'<g transform="translate(0 {h+5:g})">{lower}</g>'
    panel.items.append(group(box(two, "5%", 35, "90%", 146), "halves"))
    date_range = f"{first:%Y.%m.%d} – {last:%Y.%m.%d}"
    compact = f"{first:%Y.%m} – {last:%Y.%m}"
    panel.css.append(switch("dates", "months", 361))
    dates = group(panel.label(date_range, 0, 194, 13.1, MUTED), "dates")
    dates += group(panel.label(compact, 0, 194, 11.4, MUTED), "months")
    gap = 21 if zh else 37
    key = "".join(f'<rect x="{-62-gap+i*13}" y="184.5" rx="1.9" width="10" height="10" fill="{color}"/>'
                  for i, color in enumerate(LEVELS))
    key += panel.label("少" if zh else "Less", -69-gap, 194, 12.2, MUTED, "right")
    key += panel.label("多" if zh else "More", 0, 194, 12.2, MUTED, "right")
    panel.css.append(switch("scale", "swatches", 280 if not zh else 231))
    swatches = "".join(f'<rect x="{-62+i*13}" y="184.5" rx="1.9" width="10" height="10" fill="{color}"/>'
                        for i, color in enumerate(LEVELS))
    panel.items.append(wrap(dates+end(group(key, "scale")+group(swatches, "swatches"))))
    return panel.finish(208, f"{date_range} · {amount}")


def commit_label(n, zh):
    if zh:
        return f"{n:,} 次提交"
    return f"{n:,} commit" + ("" if n == 1 else "s")


def draw_activity(activity, lang, index):
    zh = lang == "zh"
    panel = Panel(zh)
    records = activity["commits"]
    record = records[index]
    name, n = record["repository"], record["count"]
    label = commit_label(n, zh)
    panel.css += [switch("normal", "short", 411), "@media(max-width:532px){.tracks{display:none}}"]
    top = 20 if index == 0 else 0
    bottom = 20 if index == len(records)-1 else 40
    timeline = (f'<path d="M9.5 {top}V{bottom}" stroke="#d8cbba" stroke-width="1.2"/>'
                f'<path d="M2.5 20h14" stroke="{CLAY}" stroke-width="1.4" stroke-linecap="round"/>'
                f'<circle cx="9.5" cy="20" r="3.7" fill="{PAPER}" stroke="{CLAY}" stroke-width="1.5"/>')
    wide = panel.label(name, 31, 25, 16.8, INK, limit=238)
    wide += end(panel.label(label, -19, 24.8, 13.9 if zh else 14.7, MUTED, "right"))
    # Each small slanted mark represents a commit, scaled to at most twelve marks.
    marks = min(12, max(e["count"] for e in records))
    filled = max(1, round(marks*n/max(e["count"] for e in records)))
    right_edge = max(measure(commit_label(entry["count"], zh), 13.9 if zh else 14.7)
                     for entry in records) + 46
    bars = "".join(
        f'<path d="M{-right_edge-(marks-1-i)*7:g} 25.5l3-11" stroke="{("#c86d49" if i < filled else "#e4dccf")}" '
        'stroke-width="3.5" stroke-linecap="round"/>' for i in range(marks))
    wide += group(end(bars), "tracks")
    longest = max(measure(entry["repository"], 15.6) for entry in records)
    small = box(panel.label(name, 0, 15, 15.6, INK), "11%", 8, "70%", 24,
                f'viewBox="0 0 {longest+2:g} 22" preserveAspectRatio="xMinYMid meet"')
    small += end(panel.label(f"×{n}", -17, 24, 13.3, MUTED, "right", limit=24))
    panel.items.append(wrap(timeline + group(wide, "normal") + group(small, "short")
                            + end(arrow(-11, 15.7))))
    return panel.finish(40, f"{name} · {label}")


# Warm pigments with the same mapping in both the ring and the narrow legend.
PIGMENTS = ("#c76543", "#526e78", "#dda356", "#819476", "#997187", "#94aeb2",
            "#945345", "#b39868", "#676579", "#d79680", "#8795a6", "#604640")


def percent(ratio):
    if ratio < .0001:
        return "<0.01%"
    if .99995 < ratio < 1:
        return ">99.99%"
    return f"{ratio*100:.2f}%"


def ring(series):
    """Use unrounded byte fractions. Thin separators never enlarge small slices."""
    start = -math.pi / 2
    pieces, lines = [], []
    for i, (_, ratio, color) in enumerate(series):
        if ratio == 1:
            return f'<circle id="arc-0" r="67" fill="none" stroke="{color}" stroke-width="20"/>'
        stop = start + math.tau*ratio
        x, y = math.cos(start), math.sin(start)
        path = (f'M{67*x:.6f} {67*y:.6f} '
                f'A67 67 0 {int(ratio > .5)} 1 {67*math.cos(stop):.6f} {67*math.sin(stop):.6f}')
        pieces.append(f'<path id="arc-{i}" d="{path}" stroke="{color}" fill="none" stroke-width="20"/>')
        width = min(1.6, min(ratio, series[i-1][1])*math.tau*67*.1)
        if width >= .25:
            lines.append(f'<path d="M{56*x:.4f} {56*y:.4f}L{78*x:.4f} {78*y:.4f}" '
                         f'stroke="{PAPER}" stroke-width="{width:.3f}"/>')
        start = stop
    return "".join(pieces + lines)


def legend_row(content, y, height, color):
    """One continuous hit area from the dot to the percentage, including whitespace."""
    band = (f'<rect x="-2%" y="{y-height*.45:g}" width="104%" height="{height*.9:g}" '
            f'rx="{min(5,height/4):g}" fill="{color}" fill-opacity=".13" class="reveal" opacity="0"/>')
    target = (f'<rect x="-2%" y="{y-height/2:g}" width="104%" height="{height:g}" '
              'class="row-hit" fill="transparent"/>')
    return band + group(content, "legend") + target


def language_css(height):
    # An SVG used as an <img> stays static. When opened as a document the chart
    # supports CSS hover and focus. An embedding page can also control selection.
    return (
        f':root{{background:{PAPER};min-height:{height}px}}'
        f'@media(min-height:{height+1}px){{:root{{height:{height}px;max-width:846px;'
        'display:block;position:absolute;inset:0;margin:auto;overflow:hidden}}'
        '.data,.unit{pointer-events:none}'
        '.row-hit{pointer-events:all}.arc-hit{pointer-events:stroke;opacity:0}'
        '.row-hit,.arc-hit{cursor:pointer;touch-action:manipulation}'
        '.unit:focus{outline:none}'
        '.data:not(.managed):has(.unit:hover,.unit:focus-visible),.data.selected'
        '{--ring:.32;--base:0;--legend:.68}'
        '.data:not(.managed) .unit:hover,'
        '.data:not(.managed):not(:has(.unit:hover)) .unit:focus-visible,.unit.chosen'
        '{--selected:1;--legend:1}'
        '.unit:focus-visible .row-hit{stroke:#ad5336;stroke-width:1.15;rx:4px}'
        '.legend{opacity:var(--legend,1)}.base{opacity:var(--base,1)}'
        '.disc{opacity:var(--ring,1)}.reveal{opacity:var(--selected,0)}'
        '.selected-arc{transform:scale(1.023)}'
        '@media(prefers-reduced-motion:no-preference){'
        '.disc,.legend,.reveal,.base{transition:opacity 95ms ease-out}}'
    )


def selected_label(panel, name, value):
    """Fit longer names in the centre and on the two sides of the small ring."""
    words = name.split()
    if len(words) > 1 and measure(name, 13.2) > 86:
        split = min(range(1, len(words)), key=lambda i: abs(
            measure(" ".join(words[:i]), 1) - measure(" ".join(words[i:]), 1)))
        first, second = " ".join(words[:split]), " ".join(words[split:])
        label = (panel.label(first, 0, -14, 13.7, INK, "center", limit=70)
                 + panel.label(second, 0, 2, 13.7, INK, "center", limit=83))
        compact = panel.label(first, 0, 58, 12.4, INK, limit=63) + panel.label(second, 0, 72, 12.4, INK, limit=63)
        baseline = 23
    else:
        label = panel.label(name, 0, -3, 15.2, INK, "center", limit=86)
        compact = panel.label(name, 0, 65, 12.7, INK, limit=63)
        baseline = 18
    label += panel.label(value, 0, baseline, 15.6, MUTED, "center", limit=76)
    compact += end(panel.label(value, 0, 65, 12.8, MUTED, "right", limit=60))
    return label, compact


def draw_languages(amounts, source_count, lang):
    zh = lang == "zh"
    panel = Panel(zh)
    title = "语言分布" if zh else "Languages"
    sources = f"{source_count} 个仓库" if zh else f"{source_count} repo" + ("s" if source_count != 1 else "")
    metric = "按字节" if zh else "by bytes"
    n = len(amounts)
    header = f"共 {n} 种语言" if zh else f"{n} languages"
    panel.heading("languages", title, header, header if zh else f"{n} total", 26, linked=False)
    total = sum(amounts.values())
    ordered = sorted(amounts.items(), key=lambda entry: (-entry[1], entry[0]))
    series = [(name, count/total, PIGMENTS[i % len(PIGMENTS)]) for i, (name, count) in enumerate(ordered)]
    height = max(208, 4 * math.ceil((96 + 16.5*n) / 4))
    panel.css.append(language_css(height))
    panel.css.append(".mid,.stack{display:none}"
                     "@media(max-width:604px){.wheel{display:none}.mid{display:inline}}"
                     "@media(max-width:339px){.mid{display:none}.stack{display:inline}}")
    middle = (height+40)/2
    wheel_h = min(158, height-68)
    panel.items.append('<defs><g id="donut">'+ring(series)+'</g></defs>')
    disc = '<use class="disc" xlink:href="#donut"/>'
    view = 'viewBox="-79 -79 158 158" preserveAspectRatio="xMidYMid meet"'
    chart = disc + f'<circle r="51" fill="none" stroke="{LINE}" stroke-width="1"/>'
    chart += group(panel.label(sources, 0, -2, 18.3, INK, "center", limit=84)
                   + panel.label(metric, 0, 20, 13.5, MUTED, "center"), "base")

    def dial(content, layout):
        if layout == "stack":
            return box(content, "33%", 40, "34%", 42, view)
        return box(content, "0", middle-wheel_h/2, "26%" if layout=="wheel" else "32%", wheel_h, view)

    def overlay(content):
        return f'<g class="reveal" opacity="0">{content}</g>'

    wide = [dial(chart, "wheel")]
    mid = [dial(chart, "mid")]
    small = [dial(disc, "stack"), group(panel.label(sources, 0, 65, 12.8, MUTED)
                                        + end(panel.label(metric, 0, 65, 12.8, MUTED, "right")), "base")]
    cols = 2 if n > 4 else 1
    rows = math.ceil(n/cols)
    pitch = min(31, (height-75)/rows)
    mid_pitch = min(29, (height-64)/n)
    phone_pitch = min(25, (height-96)/n)
    angle = -math.pi/2
    for idx, (name, ratio, color) in enumerate(series):
        col, row = divmod(idx, rows)
        y = middle + (row-(rows-1)/2)*pitch
        value = percent(ratio)
        marker = f'<circle cx="5" cy="{y:g}" r="4.5" fill="{color}"/>'
        label = box(panel.label(name, 0, 16, 15.7), "7.8%", y-11.5, "61%", 24,
                    f'viewBox="0 0 {measure(name, 15.7)+2:g} 23" preserveAspectRatio="xMinYMid meet"')
        entry = marker + label + end(panel.label(value, -.5, y+4.8, 14.4, MUTED, "right"))
        wide_row = box(legend_row(entry, y, pitch, color), f"{31+col*36.7:.1f}%",
                       width="32.3%" if cols == 2 else "63%")
        # Draw the selected slice over the dimmed ring, keeping the pointer
        # target stationary. A small pin identifies even sub-pixel slices.
        theta = angle + math.pi*ratio
        angle += math.tau*ratio
        arc = f'<use class="selected-arc" xlink:href="#arc-{idx}"/>'
        if ratio < .03:
            arc += (f'<circle cx="{68*math.cos(theta):.5f}" cy="{68*math.sin(theta):.5f}" '
                    f'r="4.1" fill="{color}" stroke="{PAPER}" stroke-width="1.65"/>')
        hit = f'<use class="arc-hit" opacity="0" xlink:href="#arc-{idx}"/>'
        readout, compact = selected_label(panel, name, value)
        figure = overlay(arc+readout) + hit
        unit = (f'<g class="unit" tabindex="0" role="group" data-language="{escape(name)}" '
                f'aria-label="{escape(name)} · {escape(value)}">')
        wide.append(unit + dial(figure, "wheel") + wide_row + '</g>')
        for target, sy, step, layout in (
                (mid, middle+(idx-(n-1)/2)*mid_pitch, mid_pitch, "mid"),
                (small, (height+70)/2+(idx-(n-1)/2)*phone_pitch, phone_pitch, "stack")):
            row = (f'<circle cx="4" cy="{sy:g}" r="3.8" fill="{color}"/>'
                   + panel.label(name, 16, sy+4.5, 13.8, limit=121)
                   + end(panel.label(value, -.4, sy+4.4, 13.4, MUTED, "right")))
            row = legend_row(row, sy, step, color)
            if layout=="mid":
                target.append(unit + dial(figure,layout) + box(row,"37%",width="63%") + '</g>')
            else:
                target.append(unit + dial(overlay(arc)+hit,layout)
                              + overlay(compact) + row + '</g>')
    layers = group("".join(wide),"wheel") + group("".join(mid),"mid") + group("".join(small),"stack")
    panel.items.append(wrap(group(layers, "data")))
    legend = ", ".join(f"{s} {percent(r)}" for s, r, _ in series)
    return panel.finish(height, f"{title} · {header} · {sources} · {metric} · {legend}")
