"""Shared SVG controls for the rolling profile and the linked year views."""
import calendar
import datetime as dt
import re
from html import escape
from xml.etree import ElementTree

from graphics import (Panel, CLAY, MUTED, INK, PAPER, LINE, LEVELS, ICONS, arrow, box, end, group,
                      switch, measure, wrap, draw_calendar, draw_activity, commit_label, panel_layout)
from history import range_query


def month_text(key, zh, abbreviated=False):
    year, m = map(int, key.split("-"))
    if zh:
        return ("" if abbreviated else f"{year} 年 ") + f"{m} 月"
    return calendar.month_abbr[m] + ("" if abbreviated else f" {year}")


def month_columns(content):
    """Keep the 12 month labels and their squares aligned at every width."""
    cells = "".join(box(item, f"{(i+.5)*100/12:.5f}%", width=1) for i, item in enumerate(content))
    return box(cells, "21%", width="54%")


def months_header(zh):
    p = Panel(zh)
    p.css.append(".numeric,.sample{display:none}"
                 "@media(max-width:675px){.names{display:none}.numeric{display:inline}}"
                 "@media(max-width:386px){.numeric{display:none}.sample{display:inline}}"
                 "@media(max-width:313px){.column-total{transform:translateX(11px)}}")
    left, right = ("年份", "贡献") if zh else ("Year", "Total")
    labels = []
    for m in range(1, 13):
        text = f"{m}月" if zh else calendar.month_abbr[m]
        item = group(p.label(text, 0, 21, 11.6, MUTED, "center"), "names")
        item += group(p.label(str(m), 0, 21, 11.5, MUTED, "center"), "numeric")
        if m in (1, 4, 7, 10, 12):
            item += group(p.label(str(m), 0, 21, 10.6, MUTED, "center"), "sample")
        labels.append(item)
    p.items.append(wrap(p.label(left, 1, 21, 12, MUTED) + month_columns(labels)
                        + end(group(p.label(right, -17, 21, 12, MUTED, "right"), "column-total"))))
    return p.finish(32, f"{left} · " + ("1 月 – 12 月" if zh else "Jan – Dec") + f" · {right}")


def year_row(year, data, zh):
    p = Panel(zh)
    totals = [0] * 12
    for date, (count, _) in data["days"].items():
        totals[int(date[5:7])-1] += count
    total = sum(totals)
    amount = f"{total:,} 次贡献" if zh else f"{total:,} contribution" + ("s" if total != 1 else "")
    p.css.append(switch("long", "number", 555))
    p.css.append(".tile{width:11px;height:11px;x:-5.5px;y:16.5px}"
                 "@media(max-width:340px){.tile{width:7px;height:7px;x:-3.5px;y:18.5px}}")
    tiles = []
    for month, value in enumerate(totals, 1):
        level = min(len(LEVELS)-1, value.bit_length())
        tiles.append(f'<rect class="tile" x="-5" y="17" width="10" height="10" rx="1.9" '
                     f'fill="{LEVELS[level]}"><title>{year}-{month:02d} · {value}</title></rect>')
    right = group(p.label(amount, -17, 26.5, 13.4, MUTED, "right", 92), "long")
    right += group(p.label(f"{total:,}", -17, 26.5, 13.4, MUTED, "right", 31), "number")
    p.items.append(wrap(p.label(year, 0, 27, 15.8, INK) + month_columns(tiles)
                        + end(right + arrow(-10, 17.5))))
    return p.finish(44, f"{year} · {amount}")


def rolling_link(data, zh):
    p = Panel(zh)
    title = "近一年" if zh else "Last 12 months"
    dates = " – ".join(data[k][:7].replace("-", ".") for k in ("first", "last"))
    p.css.append("@media(max-width:300px){.dates{display:none}}")
    p.items.append(wrap(f'<line x2="100%" y1="1" y2="1" stroke="{LINE}"/>'
                        + p.label(title, 0, 27, 14, CLAY)
                        + end(group(p.label(dates, -17, 26.5, 13, MUTED, "right"), "dates")
                              + arrow(-10, 17.5))))
    return p.finish(44, title + " · " + dates)


def language_link(zh, home=False):
    """Keep both choices in the same place when switching language or year."""
    p = Panel(zh)
    label = p.label("简中", -38, 28.4, 12.6, CLAY if zh else MUTED, "right")
    label += '<path d="M-25.4 17.2l-4.3 12" stroke="#b9ab9c" stroke-linecap="round"/>'
    label += p.label("EN", 0, 28.6, 13.5, MUTED if zh else CLAY, "right")
    if home:
        # The static heading and pin links occupy 58%. Align both locales with
        # the 4.5% outer gutter used by the rest of the profile.
        p.items.append(box(label, 0, 0, "85.9375%", 44,
                           'viewBox="-74 0 74 44" preserveAspectRatio="xMaxYMid meet"'))
    else:
        p.items.append(box(label, "88.75%", width=1))
    return p.finish(44, "EN" if zh else "简中", round_right=home)


def archive_back(zh):
    p = Panel(zh)
    title = "返回主页" if zh else "Back to profile"
    mark = '<path d="M13 0H1l4-4M1 0l4 4" stroke="#ad5336" stroke-width="1.4" fill="none"/>'
    p.css.append(switch("full", "short", 157))
    label = group(p.label(title, 23, 5, 14, INK), "full")
    label += group(p.label(title if zh else "Profile", 23, 5, 14, INK), "short")
    p.items.append(box(mark+label, "9%", 24))
    return p.finish(44, title)


def trigger(key, count, zh, past=False, whole_year=False, archive=False):
    p = Panel(zh)
    if past or archive:
        title = ("历年贡献" if zh else "Past years") if archive else ("更早动态" if zh else "Earlier activity")
        left = ('<path d="M2 2v9h11m-5-5 5 5-5 5" fill="none" stroke="#ad5336" '
                'stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/>')
    else:
        title = ("全年动态" if zh else "Activity") if whole_year else ("近期动态" if zh else "Activity")
        left = (f'<g transform="scale(.74)" stroke="{CLAY}" stroke-width="1.8" '
                f'stroke-linejoin="round" stroke-linecap="round" fill="none">{ICONS["activity"]}</g>')
    def describe(short):
        if archive:
            return key
        if past:
            return (f"{count} 个月" if zh else f"{count} months" if count != 1 else "1 month")
        if whole_year:
            return key
        return month_text(key, zh, short) + " · " + commit_label(count, zh)

    size = 14.2 if past or archive else (15.4 if zh else 16.4)
    offset = round(25+measure(title, size)+15)
    left = box(left, 0, 13, width=20) + p.label(title, 25, 27, size, "#554e46")
    line = f'<line x1="{offset}" x2="100%" y1="22" y2="22" stroke="{LINE}"/>'
    p.css.append(switch("full", "short", 343))
    def label(compact):
        text = describe(compact)
        size = 12.4 if compact else 13.7
        gap = 1
        if compact:
            size = min(size, (200-offset-7-gap)*size/max(measure(text, size),1))
        width = measure(text, size) + gap + (8 if compact else 14)
        return end(f'<rect x="{-width:g}" y="12" width="{width+1:g}" height="21" fill="{PAPER}"/>'
                   +p.label(text, -gap, 26.3, size, MUTED, "right"))
    content = left+line+group(label(False),"full")+group(label(True),"short")
    p.items.append(wrap(content))
    return p.finish(44, title+" · "+describe(False))


def month_label(key, count, zh):
    title = month_text(key, zh)
    label = f"{count} 次贡献" if zh else f"{count} contribution" + ("s" if count != 1 else "")
    p = Panel(zh)
    w = measure(title, 13.5)+13
    r = measure(label, 13)+13
    p.items.append(wrap(p.label(title, 0, 24, 13.5, CLAY)
                        +f'<line x1="{w:g}" x2="100%" y1="19" y2="19" stroke="{LINE}"/>'
                        +end(f'<rect x="{-r:g}" width="{r:g}" height="30" y="3" fill="{PAPER}"/>'
                             +p.label(label, -1, 23.5, 13, MUTED, "right"))))
    return p.finish(36, title + " · " + label)


def event_link(event, zh, month=None, *, linked=True):
    p = Panel(zh)
    kind = event["type"]
    labels = {"created": ("新建仓库", "Created repo"), "first": ("首个仓库", "First repo"),
              "issue": ("首次提交 Issue", "First issue"), "joined": ("加入 GitHub", "Joined GitHub"),
              "visit": ("查看动态", "View activity"), "empty": ("暂无公开动态", "No public activity"),
              "all": ("查看全部动态", "Full activity")}
    action = labels[kind][0 if zh else 1]
    name = event.get("repo", "").split("/")[-1]
    if kind == "issue":
        name += " #"+str(event["number"])
    text = name or action
    day = ""
    if "day" in event and month:
        date = dt.date.fromisoformat(month+f"-{event['day']:02d}")
        day = f"{date.month} 月 {date.day} 日" if zh else f"{calendar.month_abbr[date.month]} {date.day}"
    tag = " · ".join(part for part in (day, action if name else "") if part)
    p.css.append(switch("normal", "tiny", 410))
    dot = f'<circle cx="9.5" cy="17.5" r="2.8" fill="{CLAY}"/>'
    max_name = max(140,380-60-measure(tag,13.3))
    wide = p.label(text, 30, 23, 15.9, INK if name else MUTED, limit=max_name)
    if tag:
        wide += end(p.label(tag, -19 if linked else -1, 22.2, 13.3, MUTED, "right", limit=162))
    compact = box(p.label(text, 0, 15, 15.4), "11%", 6, "79%", 24,
                  f'viewBox="0 0 {measure(text,15.4)+3:g} 23" preserveAspectRatio="xMinYMid meet"')
    if tag:
        compact = box(p.label(text, 0, 14, 14), "11%", 0, "81%", 18,
                      f'viewBox="0 0 {measure(text,14)+3:g} 18" preserveAspectRatio="xMinYMid meet"')
        compact += box(p.label(tag, 0, 31, 11.6, MUTED, limit=152), "11%")
    affordance = end(arrow(-11, 13.2)) if linked else ""
    p.items.append(wrap(dot+group(wide, "normal")+group(compact,"tiny")+affordance))
    return p.finish(36, " · ".join(part for part in (day, action, name) if part))


class ActivityViews:
    """Generate linked Markdown views from one set of calendar and timeline records."""
    def __init__(self, root, files, data, url, lang):
        self.root, self.files, self.url, self.lang = root, files, url, lang
        self.zh = lang == "zh"
        self.latest = data["activity"]
        self.today = dt.date.fromisoformat(self.latest["last"])
        self.history = data["history"]
        self.years = sorted(self.history["years"], reverse=True)
        self.months = self.history["months"]
        self.keys = sorted(self.months, reverse=True)
        self.assets = {}
        self.prefix = "./"
        if not self.years or not self.keys or self.keys[0] != str(self.today)[:7]:
            raise ValueError("Cannot match calendar dates and activity history.")
        if any(not re.fullmatch(r"\d{4}", year) for year in self.years):
            raise ValueError("Malformed year")
        self.span = self.years[0] if len(self.years) == 1 else self.years[-1]+" – "+self.years[0]

    def image(self, key, draw, url=None, width=90, anchor=None, *, image_map=False):
        if key not in self.assets:
            svg, height, alt = draw()
            ElementTree.fromstring(svg)
            target = f"assets/{self.lang}/{key}.svg"
            self.files[self.root/target] = svg
            self.assets[key] = (target, height, escape(alt, quote=True))
        target, height, alt = self.assets[key]
        src = self.prefix + target
        if anchor:
            # An explicitly named, non-link anchor lets clicks reach the native summary.
            outer = f'name="{anchor}" title="{alt}"'
        elif url is None:
            # A static figure has neither a navigation target nor a tooltip.
            outer = f'name="{escape(key.replace("/", "-"), quote=True)}"'
        else:
            outer = f'href="{escape(url, quote=True)}"'
        align = "middle" if anchor else "top"
        marked = ' ismap="ismap"' if image_map else ""
        # GitHub gives a bare image height:auto. A picture keeps the row's
        # explicit height while the SVG is still travelling over the network.
        return (f'<a {outer}><picture><img align="{align}"{marked} src="{src}" width="{width}%" '
                f'height="{height}" alt="{alt}"></picture></a>')

    def destination(self, key, zh=None):
        language = self.zh if zh is None else zh
        ext = ".md" if language else ".en.md"
        if key == "recent":
            return self.prefix+"README"+ext
        return ("./years/" if self.prefix == "./" else "./") + key + ext

    def month_url(self, key):
        return self.url+"?tab=overview"+range_query(key, self.today)+"#js-contribution-activity"

    def calendar(self, current):
        is_recent = current == "recent"
        data = self.latest if is_recent else self.history["years"][current]
        suffix = "" if is_recent else "/"+current
        chart = self.image("contributions"+suffix,
                           lambda: draw_calendar(data, self.lang, self.latest["last"]))
        heading = self.year_heading(anchor="years-index") + self.year_margin("heading")
        rows = self.year_rows() + self.year_margin("list")
        return chart+"&emsp;\n"+self.disclosure(heading, rows, expanded=False)

    def year_margin(self, part):
        """Keep the 16px margin under GitHub's native details on the same paper."""
        # A floated strip at the end of the summary (and of the expanded list)
        # paints the margin without introducing another line or hiding the marker.
        # Allow for GitHub's 20px float padding on narrow screens. The paper
        # covers 90% of the column, offset by half the trailing em space.
        path = "assets/year-margin.svg"
        src = self.prefix + path
        widths = [(338, 91.5), (366, 92.2), (416, 92.9)]
        sources = "".join(f'<source media="(max-width:{bp}px)" width="{width}%" '
                          f'height="16" srcset="{src}">' for bp, width in widths)
        def paper(width):
            return f'rect{{x:{500/width:g}%;width:{9000/width:g}%}}'
        style = paper(94)
        for bp, width in reversed(widths):
            limit = round((bp - 82) * width / 100) + 1
            style += f'@media(max-width:{limit}px){{{paper(width)}}}'
        style, frame = panel_layout(16, style)
        self.files[self.root/path] = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="16" class="panel">'
            f'<style>{style}</style>{frame}<rect height="16" transform="translate(-8 0)" '
            f'fill="{PAPER}"/></svg></svg>\n')
        return (f'<a name="years-margin-{part}"><picture>{sources}'
                f'<img align="left" src="{src}" width="94%" height="16" alt=""></picture></a>')

    def event(self, key, index, record):
        kind = record["type"]
        slug = record.get("repo", "")
        if slug and not re.fullmatch(r"(?:[\w-]+/)?[\w.-]+", slug, re.ASCII):
            raise ValueError("Invalid event target")
        if kind in ("first", "created"):
            target = self.url+"/"+slug
        elif kind == "issue":
            target = "https://github.com/"+slug+"/issues/"+str(int(record["number"]))
        elif kind == "visit":
            target = self.month_url(key)
        else:
            target = None
        return self.image(f"events/{key}-item-{index}",
                          lambda: event_link(record, self.zh, key, linked=target is not None), target)

    def rows(self, key, heading=True):
        data = self.months[key]
        rows = []
        if heading:
            rows.append(self.image(f"events/{key}", lambda: month_label(key, data["count"], self.zh)))
        for i, item in enumerate(data["commits"]):
            name = item["repository"]
            if not re.fullmatch("[A-Za-z0-9._-]+",name):
                raise ValueError("Invalid commit target")
            start, end = (dt.date.fromisoformat(item[k]) for k in ("since", "until"))
            user = self.url.split("/")[-1]
            url = f"{self.url}/{name}/commits?author={user}&since={start}&until={end}"
            label = f"commits-{i+1}" if key == self.keys[0] else f"events/{key}-commits-{i+1}"
            rows.append(self.image(label,lambda: draw_activity(data,self.lang,i),url))
        for i, event in enumerate(data["events"]):
            rows.append(self.event(key, i+1, event))
        known = sum(c["count"] for c in data["commits"]) + len(data["events"])
        if data["count"] > known or not known:
            rows.append(self.event(key,0,{"type": "visit" if data["count"] else "empty"}))
        return "&emsp;<br>\n".join(rows)+"&emsp;"

    def disclosure(self, label, body, expanded=True):
        # summary's native triangle has its own column at the right edge.
        return ('<details'+(' open' if expanded else '')+'>\n<summary dir="rtl">'+label+
                '</summary>\n<div align="center">'+body+'</div>\n</details>')

    def activity(self):
        key = self.keys[0]
        count = sum(x["count"] for x in self.months[key]["commits"])
        title = self.image("activity",lambda:trigger(key,count,self.zh))
        older = [k for k in self.keys[1:] if k >= self.latest["first"][:7] and self.months[k]["count"]]
        body = self.rows(key,False)
        if older:
            previous = self.image("earlier",lambda:trigger(key,len(older),self.zh,past=True),
                                  anchor="earlier")
            content = "<br>\n".join(self.rows(k) for k in older)
            content += "<br>\n"+self.image("full-activity",lambda:event_link({"type":"all"},self.zh),
                                            self.url+"#js-contribution-activity")+"&emsp;"
            body += "\n"+self.disclosure(previous,content,False)
        return '<div align="center">'+title+"&emsp;<br>\n"+body+"</div>"

    def year_nav(self, page):
        back = self.image("years/back",lambda:archive_back(self.zh),self.destination("recent"),50)
        switcher = self.image("years/locale",lambda:language_link(self.zh),
                              self.destination(page,not self.zh),40)
        return back+switcher

    def year_heading(self, anchor=None):
        return self.image("years/index", lambda: trigger(self.span, 0, self.zh, archive=True),
                          anchor=anchor)

    def year_rows(self):
        # Resolve each link relative to the current README or annual page.
        index = [self.image("years/months", lambda: months_header(self.zh))]
        for year in self.years:
            index.append(self.image("years/"+year,
                                    lambda:year_row(year,self.history["years"][year],self.zh),
                                    self.destination(year)))
        index.append(self.image("years/recent",lambda:rolling_link(self.latest,self.zh),
                                self.destination("recent")))
        return "&emsp;<br>\n".join(index) + "&emsp;"

    def write_years(self):
        self.prefix = "../"
        index = [self.year_nav("README"), self.year_heading(), self.year_rows()]
        self.files[self.root/"years"/self.destination("README")] = (
            '<div align="center">\n' + "&emsp;<br>\n".join(index) + "\n</div>\n")
        for year in self.years:
            chart = self.calendar(year)
            keys = [k for k in self.keys if k[:4]==year and self.months[k]["count"]]
            title = self.image("years/events-"+year,lambda:trigger(year,len(keys),self.zh,whole_year=True),
                               anchor="activity")
            if keys:
                body = "<br>\n".join(self.rows(k) for k in keys)
            else:
                body = self.image("years/empty", lambda: event_link({"type": "empty"}, self.zh,
                                                                      linked=False))+"&emsp;"
            text = (f'<div align="center">\n{self.year_nav(year)}&emsp;<br>\n{chart}\n'
                    +self.disclosure(title,body)+"\n</div>\n")
            self.files[self.root/"years"/self.destination(year)] = text
        self.prefix = "./"
