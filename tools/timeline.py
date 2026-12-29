"""Shared SVG controls for the rolling profile and the linked year views."""
import calendar
import datetime as dt
import re
from html import escape
from xml.etree import ElementTree

from graphics import (Panel, CLAY, MUTED, INK, PAPER, LINE, ICONS, arrow, box, end, group,
                      switch, measure, wrap, draw_calendar, draw_activity, commit_label)
from history import range_query


def month_text(key, zh, abbreviated=False):
    year, m = map(int, key.split("-"))
    if zh:
        return ("" if abbreviated else f"{year} 年 ") + f"{m} 月"
    return calendar.month_abbr[m] + ("" if abbreviated else f" {year}")


def year_link(key, active, zh):
    panel = Panel(zh)
    title = key if key.isdigit() else ("近一年" if zh else "Last 12 months")
    compact = title if key.isdigit() or zh else "12 mo"
    panel.css.append(switch("full", "short", 112))
    for text, size, cls in ((title, 14, "full"), (compact, 11.5, "short")):
        base = panel.label(text, 0, 18.5, size, CLAY if active else MUTED, "center")
        if active:
            w = measure(text, size)
            base += (f'<path d="M{-w/2:g} 24.5q{w/2:g} -1 {w:g} 0" stroke="{CLAY}" '
                     'stroke-width="1.5" stroke-linecap="round" fill="none"/>')
        panel.items.append(group(box(base, "50%", width=1), cls))
    return panel.finish(32, title)


def archive_link(title, zh, back=False):
    p = Panel(zh)
    mark = ('<path d="M13 0H1l4-4M1 0l4 4" stroke="#ad5336" stroke-width="1.4" fill="none"/>'
            if back else "")
    if back:
        p.css.append(switch("full", "short", 157))
        label = group(p.label(title, 23, 5, 14, INK), "full")
        label += group(p.label(title if zh else "Profile", 23, 5, 14, INK), "short")
        p.items.append(box(mark+label, "9%", 24))
    else:
        p.items.append(box(p.label(title, 0, 29, 14, CLAY, "right"), "88%", width=1))
    return p.finish(44, title)


def trigger(key, count, zh, past=False, whole_year=False):
    p = Panel(zh)
    if past:
        title = "更早动态" if zh else "Earlier activity"
        left = ('<path d="M2 2v9h10M2 11l5-5m-5 5 5 5" fill="none" stroke="#ad5336" '
                'stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/>')
    else:
        title = ("全年动态" if zh else "Activity") if whole_year else ("近期动态" if zh else "Activity")
        left = (f'<g transform="scale(.74)" stroke="{CLAY}" stroke-width="1.8" '
                f'stroke-linejoin="round" stroke-linecap="round" fill="none">{ICONS["activity"]}</g>')
    def describe(short):
        if past:
            return (f"{count} 个月" if zh else f"{count} months" if count != 1 else "1 month")
        if whole_year:
            return key
        return month_text(key, zh, short) + " · " + commit_label(count, zh)

    size = 14.2 if past else (15.4 if zh else 16.4)
    offset = round(25+measure(title, size)+15)
    left = box(left, 0, 13, width=20) + p.label(title, 25, 27, size, "#554e46")
    line = f'<line x1="{offset}" x2="100%" y1="22" y2="22" stroke="{LINE}"/>'
    p.css.append(switch("full", "short", 343))
    def label(compact):
        text = describe(compact)
        size = 12.4 if compact else 13.7
        if compact:
            size = min(size, (200-offset-7)*size/max(measure(text, size),1))
        width = measure(text, size) + (9 if compact else 15)
        return end(f'<rect x="{-width:g}" y="12" width="{width+1:g}" height="21" fill="{PAPER}"/>'
                   +p.label(text, -1, 26.3, size, MUTED, "right"))
    content = left+line+group(label(False),"full")+group(label(True),"short")
    p.items.append(wrap(content))
    return p.finish(44, title+" · "+describe(False))


def month_label(key, count, zh):
    title = month_text(key, zh)
    label = f"{count} 次贡献" if zh else f"{count} contribution" + ("s" if count != 1 else "")
    p = Panel(zh)
    w = measure(title, 13.5)+13
    r = measure(label, 13)+29
    p.items.append(wrap(p.label(title, 0, 24, 13.5, CLAY)
                        +f'<line x1="{w:g}" x2="100%" y1="19" y2="19" stroke="{LINE}"/>'
                        +end(f'<rect x="{-r:g}" width="{r:g}" height="30" y="3" fill="{PAPER}"/>'
                             +p.label(label, -17, 23.5, 13, MUTED, "right")+arrow(-10,14.4))))
    return p.finish(36, title + " · " + label)


def event_link(event, zh, month=None):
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
        wide += end(p.label(tag, -19, 22.2, 13.3, MUTED, "right", limit=162))
    compact = box(p.label(text, 0, 15, 15.4), "11%", 6, "79%", 24,
                  f'viewBox="0 0 {measure(text,15.4)+3:g} 23" preserveAspectRatio="xMinYMid meet"')
    if tag:
        compact = box(p.label(text, 0, 14, 14), "11%", 0, "81%", 18,
                      f'viewBox="0 0 {measure(text,14)+3:g} 18" preserveAspectRatio="xMinYMid meet"')
        compact += box(p.label(tag, 0, 31, 11.6, MUTED, limit=152), "11%")
    p.items.append(wrap(dot+group(wide, "normal")+group(compact,"tiny")+end(arrow(-11,13.2))))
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

    def image(self, key, draw, url=None, width=90, anchor=None):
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
        else:
            outer = f'href="{escape(url, quote=True)}"'
        align = "middle" if anchor else "top"
        return (f'<a {outer}><img align="{align}" src="{src}" width="{width}%" '
                f'height="{height}" alt="{alt}"></a>')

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
        target = self.url
        if not is_recent:
            key = str(self.today)[:7] if current == str(self.today.year) else current+"-12"
            target += "?tab=overview"+range_query(key, self.today)
        target += "#js-contribution-activity-description"
        chart = self.image("contributions"+suffix,
                           lambda: draw_calendar(data, self.lang, self.latest["last"]), target)
        choices = ["recent"]+self.years
        nrows = (len(choices)+5)//6
        per_row = (len(choices)+nrows-1)//nrows
        tabs = []
        for i in range(0, len(choices), per_row):
            group = choices[i:i+per_row]
            portion = 14 if len(group)==6 else 90//len(group)
            cells = []
            for j, key in enumerate(group):
                selected = key == current
                width = portion if j else 90-portion*(len(group)-1)
                cells.append(self.image("years/"+key+("-on" if selected else ""),
                                        lambda: year_link(key, selected, self.zh),
                                        target if selected else self.destination(key), width))
            tabs.append("".join(cells))
        return "&emsp;<br>\n".join([chart]+tabs)+"&emsp;"

    def event(self, key, index, record):
        kind = record["type"]
        slug = record.get("repo", "")
        if slug and not re.fullmatch(r"(?:[\w-]+/)?[\w.-]+", slug, re.ASCII):
            raise ValueError("Invalid event target")
        if kind in ("first", "created"):
            target = self.url+"/"+slug
        elif kind == "issue":
            target = "https://github.com/"+slug+"/issues/"+str(int(record["number"]))
        else:
            target = self.month_url(key)
        return self.image(f"events/{key}-item-{index}", lambda: event_link(record,self.zh,key), target)

    def rows(self, key, heading=True):
        data = self.months[key]
        rows = []
        if heading:
            rows.append(self.image(f"events/{key}",lambda: month_label(key,data["count"],self.zh),
                                   self.month_url(key)))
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
        title = self.image("activity",lambda:trigger(key,count,self.zh),anchor="activity")
        older = [k for k in self.keys[1:] if k >= self.latest["first"][:7] and self.months[k]["count"]]
        body = self.rows(key,False)
        if older:
            previous = self.image("earlier",lambda:trigger(key,len(older),self.zh,past=True),
                                  anchor="earlier")
            content = "<br>\n".join(self.rows(k) for k in older)
            content += "<br>\n"+self.image("full-activity",lambda:event_link({"type":"all"},self.zh),
                                            self.url+"#js-contribution-activity")+"&emsp;"
            body += "\n"+self.disclosure(previous,content,False)
        return self.disclosure(title,body)

    def write_years(self):
        self.prefix = "../"
        for year in self.years:
            back = self.image("years/back",lambda:archive_link("返回主页" if self.zh else "Back to profile",
                                                               self.zh,True),self.destination("recent"),50)
            switcher = self.image("years/locale",lambda:archive_link("English" if self.zh else "简体中文",
                                                                     self.zh),self.destination(year,not self.zh),40)
            chart = self.calendar(year)
            keys = [k for k in self.keys if k[:4]==year and self.months[k]["count"]]
            title = self.image("years/events-"+year,lambda:trigger(year,len(keys),self.zh,whole_year=True),
                               anchor="activity")
            if keys:
                body = "<br>\n".join(self.rows(k) for k in keys)
            else:
                body = self.image("years/empty",lambda:event_link({"type":"empty"},self.zh),
                                  self.month_url(year+"-12"))+"&emsp;"
            text = (f'<div align="center">\n{back}{switcher}&emsp;<br>\n{chart}\n'
                    +self.disclosure(title,body)+"\n</div>\n")
            self.files[self.root/"years"/self.destination(year)] = text
        self.prefix = "./"
