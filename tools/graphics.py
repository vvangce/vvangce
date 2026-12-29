"""Draw the responsive profile panels. All type and chart data are local."""
import calendar
import datetime as dt
import json
import math
from html import escape
from pathlib import Path

PAPER, INK, MUTED = "#f8f6ef", "#292622", "#625b53"
CLAY, LINE = "#ad5336", "#dfdacf"
LEVELS = ("#eae5da", "#eeb592", "#dc855e", "#bc5938", "#883a29")
TYPE = json.loads(Path(__file__).with_name("lettering.json").read_text(encoding="utf-8"))
ICONS = {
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


def measure(label, size):
    return sum(TYPE.get(ch, {"w": 100})["w"] for ch in label) * size / 100


class Panel:
    """Use the same Source Serif and Noto Serif outlines in every browser."""
    def __init__(self, zh):
        self.zh = zh
        self.shapes = {}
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
        return (f'<g transform="translate({x:g} {y:g}) scale({size/100:.6g})" '
                f'fill="{color}">{"".join(uses)}</g>')

    def heading(self, icon, title, meta, compact, y=22):
        size = 15.4 if self.zh else 16.4
        start = round(25 + measure(title, size) + 15)
        prefix = (f'<g transform="translate(.4 {y-9}) scale(.74)" stroke="{CLAY}" '
                  f'stroke-width="1.8" stroke-linecap="round" fill="none" '
                  f'stroke-linejoin="round">{ICONS[icon]}</g>')
        prefix += self.label(title, 25, y+5.2, size, "#554e46")
        rule = f'<line x1="{start}" x2="100%" y1="{y+.5}" y2="{y+.5}" stroke="{LINE}"/>'

        def right(text, font, short=False):
            if short:
                font = min(font, (214 - start - 34)*font/max(1, measure(text, font)))
            w = math.ceil(measure(text, font)) + 32
            return end(f'<rect x="{-w}" y="{y-9}" width="{w}" height="18" fill="{PAPER}"/>'
                       + self.label(text, -18, y+4.6, font, MUTED, "right")
                       + arrow(-11, y-4))
        meta_size = 13.5 if self.zh else 14.2
        breakpoint = max(322, math.ceil((start+52+measure(meta, meta_size))/.9))
        self.css.append(switch("full", "brief", breakpoint))
        self.items.append(wrap(prefix + rule + group(right(meta, meta_size), "full")
                               + group(right(compact, 12.3, True), "brief")))

    def finish(self, height, desc):
        assert height % 4 == 0
        paths = "".join(f'<path id="{name}" d="{d}"/>' for name, d in self.shapes.items())
        result = [
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="100%" height="100%" role="img">',
            f'<title>{escape(desc)}</title>',
            f'<style>{"".join(self.css)}</style>',
            f'<defs>{paths}</defs>',
            f'<rect x="-5%" y="-10%" width="110%" height="120%" fill="{PAPER}" '
            'shape-rendering="crispEdges"/>',
            *self.items, '</svg>\n'
        ]
        return "\n".join(result), height, desc


def draw_calendar(activity, lang):
    zh = lang == "zh"
    panel = Panel(zh)
    first, last = (dt.date.fromisoformat(activity[k]) for k in ("first", "last"))
    start = first - dt.timedelta(days=(first.weekday()+1) % 7)
    weeks = (last - start).days // 7 + 1
    days = activity["days"]
    total = sum(value[0] for value in days.values())
    amount = f"{total:,} 次贡献" if zh else f"{total:,} contribution" + ("s" if total != 1 else "")
    panel.heading("calendar", "贡献日历" if zh else "Contributions", amount,
                  amount if zh else f"{total:,}", 20)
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
                    current = (sunday.year, sunday.month) == (last.year, last.month)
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
                           if day == last else "")
                px = f"{x:g}%" if small else f"{x:g}"
                tiles.append(f'<rect x="{px}" y="{y:g}" width="{side}" height="{side}" '
                             f'rx="{1.22 if small else 2.2}" fill="{LEVELS[level]}"{outline}>'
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


def draw_activity(activity, lang, index=None):
    zh = lang == "zh"
    panel = Panel(zh)
    records = activity["commits"]
    month = dt.date.fromisoformat(activity["last"])
    if index is None:
        total = sum(record["count"] for record in records)
        title = "近期动态" if zh else "Activity"
        prefix = f"{month.year} 年 {month.month} 月" if zh else f"{calendar.month_abbr[month.month]} {month.year}"
        meta = f"{prefix} · {commit_label(total, zh)}"
        brief = f"{month.month} 月 · {total} 次提交" if zh else f"{calendar.month_abbr[month.month]} · {commit_label(total, zh)}"
        panel.heading("activity", title, meta, brief, 21)
        return panel.finish(40, f"{title} · {meta}")

    record = records[index]
    name, n = record["repository"], record["count"]
    label = commit_label(n, zh)
    panel.css += [switch("normal", "short", 411), "@media(max-width:532px){.tracks{display:none}}"]
    top = 20 if index == 0 else 0
    bottom = 20 if index == min(len(records), 4)-1 else 40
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
    longest = max(measure(entry["repository"], 15.6) for entry in records[:4])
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
            return f'<circle r="67" fill="none" stroke="{color}" stroke-width="20"/>'
        stop = start + math.tau*ratio
        x, y = math.cos(start), math.sin(start)
        path = (f'M{67*x:.6f} {67*y:.6f} '
                f'A67 67 0 {int(ratio > .5)} 1 {67*math.cos(stop):.6f} {67*math.sin(stop):.6f}')
        pieces.append(f'<path d="{path}" stroke="{color}" fill="none" stroke-width="20"/>')
        width = min(1.6, min(ratio, series[i-1][1])*math.tau*67*.1)
        if width >= .25:
            lines.append(f'<path d="M{56*x:.4f} {56*y:.4f}L{78*x:.4f} {78*y:.4f}" '
                         f'stroke="{PAPER}" stroke-width="{width:.3f}"/>')
        start = stop
    return "".join(pieces + lines)


def draw_languages(amounts, source_count, lang):
    zh = lang == "zh"
    panel = Panel(zh)
    title = "语言分布" if zh else "Languages"
    sources = f"{source_count} 个仓库" if zh else f"{source_count} repo" + ("s" if source_count != 1 else "")
    metric = "按字节" if zh else "by bytes"
    n = len(amounts)
    header = f"共 {n} 种语言" if zh else f"{n} languages"
    panel.heading("languages", title, header, header if zh else f"{n} total", 26)
    total = sum(amounts.values())
    ordered = sorted(amounts.items(), key=lambda entry: (-entry[1], entry[0]))
    series = [(name, count/total, PIGMENTS[i % len(PIGMENTS)]) for i, (name, count) in enumerate(ordered)]
    height = max(208, 4 * math.ceil((96 + 16.5*n) / 4))
    panel.css.append(".mid,.stack{display:none}"
                     "@media(max-width:604px){.wheel{display:none}.mid{display:inline}}"
                     "@media(max-width:339px){.mid{display:none}.stack{display:inline}}")
    middle = (height+40)/2
    wheel_h = min(158, height-68)
    panel.items.append('<defs><g id="donut">'+ring(series)+'</g></defs>')
    disc = '<use xlink:href="#donut"/>'
    view = 'viewBox="-79 -79 158 158" preserveAspectRatio="xMidYMid meet"'
    chart = disc + f'<circle r="51" fill="none" stroke="{LINE}" stroke-width="1"/>'
    chart += panel.label(sources, 0, -2, 18.3, INK, "center", limit=84)
    chart += panel.label(metric, 0, 20, 13.5, MUTED, "center")
    wide = [box(chart, "0", middle-wheel_h/2, "26%", wheel_h, view)]
    mid_chart = box(chart, "0", middle-wheel_h/2, "32%", wheel_h, view)
    mid = []
    small = [panel.label(sources, 0, 65, 12.8, MUTED),
             box(disc, "33%", 40, "34%", 42, view),
             end(panel.label(metric, 0, 65, 12.8, MUTED, "right"))]
    cols = 2 if n > 4 else 1
    rows = math.ceil(n/cols)
    pitch = min(31, (height-75)/rows)
    mid_pitch = min(29, (height-64)/n)
    phone_pitch = min(25, (height-96)/n)
    for idx, (name, ratio, color) in enumerate(series):
        col, row = divmod(idx, rows)
        y = middle + (row-(rows-1)/2)*pitch
        value = percent(ratio)
        marker = f'<circle cx="5" cy="{y:g}" r="4.5" fill="{color}"/>'
        label = box(panel.label(name, 0, 16, 15.7), "7.8%", y-11.5, "61%", 24,
                    f'viewBox="0 0 {measure(name, 15.7)+2:g} 23" preserveAspectRatio="xMinYMid meet"')
        entry = marker + label + end(panel.label(value, -.5, y+4.8, 14.4, MUTED, "right"))
        wide.append(box(entry, f"{31+col*36.7:.1f}%", width="32.3%" if cols == 2 else "63%"))
        for target, sy in ((mid, middle + (idx-(n-1)/2)*mid_pitch),
                           (small, (height+70)/2 + (idx-(n-1)/2)*phone_pitch)):
            target.append(f'<circle cx="4" cy="{sy:g}" r="3.8" fill="{color}"/>')
            target.append(panel.label(name, 16, sy+4.5, 13.8, limit=121))
            target.append(end(panel.label(value, -.4, sy+4.4, 13.4, MUTED, "right")))
    panel.items.append(wrap(group("".join(wide), "wheel")
                            + group(mid_chart+box("".join(mid), "37%", width="63%"), "mid")
                            + group("".join(small), "stack")))
    legend = ", ".join(f"{s} {percent(r)}" for s, r, _ in series)
    return panel.finish(height, f"{title} · {header} · {sources} · {metric} · {legend}")
