"""Read the year selector and the public activity behind GitHub's Show more button."""
import calendar
import datetime as dt
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit


def month_range(key, today=None):
    start = dt.date.fromisoformat(key + "-01")
    end = start.replace(day=calendar.monthrange(start.year, start.month)[1])
    return start, min(end, today) if today else end


def range_query(key, today=None):
    start, end = month_range(key, today)
    return f"&from={start}&to={end}"


class Timeline(HTMLParser):
    """Only keep links and date labels inside public timeline items."""
    def __init__(self, account):
        super().__init__()
        self.account = account
        self.years, self.events = set(), []
        self.depth = 0
        self.capture = None

    def handle_starttag(self, tag, raw):
        attr = dict(raw)
        year = re.fullmatch("year-link-([0-9]{4})", attr.get("id") or "")
        if year and tag == "a":
            self.years.add(year[1])
        if tag == "div":
            if self.depth:
                self.depth += 1
            elif "TimelineItem-body" in (attr.get("class") or "").split():
                self.depth, self.fields = 1, []
        if self.depth and tag in ("a", "summary", "h4", "time"):
            self.capture = [tag, attr.get("href") or "", []]

    def handle_data(self, data):
        if self.capture:
            self.capture[2].append(data)

    def handle_endtag(self, tag):
        if self.capture and self.capture[0] == tag:
            tag, href, parts = self.capture
            self.capture = None
            self.fields.append((tag, href, " ".join("".join(parts).split())))
        if tag == "div" and self.depth:
            self.depth -= 1
            if not self.depth:
                self.parse_item()

    def parse_item(self):
        headings = " ".join(s for tag, _, s in self.fields if tag in ("summary", "h4"))
        dates = [s for tag, _, s in self.fields if tag == "time"]

        def add(event, idx=0):
            if idx < len(dates):
                day = re.search(r"\b[A-Z][a-z]+ ([0-9]{1,2})\b", dates[idx])
                if day and 1 <= int(day[1]) <= 31:
                    event["day"] = int(day[1])
            self.events.append(event)

        if "Joined GitHub" in headings:
            add({"type": "joined"})
            return
        paths = []
        for tag, href, _ in self.fields:
            url = urlsplit(href)
            if tag != "a" or url.netloc or url.scheme:
                continue
            match = re.fullmatch(r"/([a-zA-Z0-9-]+)/([\w.-]+)(?:/issues/([0-9]+))?", url.path, re.ASCII)
            if match:
                paths.append(match.groups())
        for owner, name, num in paths:
            if num and "first issue" in headings.lower():
                add({"type": "issue", "repo": owner + "/" + name, "number": int(num)})
                return
        if not re.search(r"Created (?:their first|[0-9,]+) repositor(?:y|ies)", headings):
            return
        names = [name for owner, name, _ in paths if owner == self.account]
        for idx, name in enumerate(names):
            add({"type": "first" if "their first" in headings else "created", "repo": name}, idx)


def read_history(activity, source, read, account):
    """Sync all year grids, then just the months with contributions. No private API."""
    today = dt.date.fromisoformat(activity["last"])
    page = Timeline(account)
    page.feed(source)
    page.close()
    if str(today.year) not in page.years or len(page.years) > 40:
        raise ValueError("GitHub did not return the year selector. Previous data kept.")
    years, months = {}, {}

    def add_month(key, data, timeline):
        start, end = month_range(key, today)
        record = {"commits": data["commits"], "events": timeline.events}
        record["count"] = sum(day[0] for date, day in years[key[:4]]["days"].items()
                              if start.isoformat() <= date <= end.isoformat())
        months[key] = record

    for year in sorted(page.years, reverse=True):
        key = today.strftime("%Y-%m") if int(year) == today.year else year + "-12"
        data, html = read(range_query(key, today))
        if data["first"] != year+"-01-01" or data["last"] != year+"-12-31":
            raise ValueError("Incorrect GitHub year range for " + year)
        years[year] = {k: data[k] for k in ("first", "last", "days")}
        active_months = {day[:7] for day in data["days"]}
        if year == str(today.year):
            active_months.add(key)
        for month in sorted(active_months, reverse=True):
            if month == today.strftime("%Y-%m"):
                add_month(month, activity, page)
                continue
            detail, raw = (data, html) if month == key else read(range_query(month)+"&include_header=no")
            if detail["first"] != data["first"] or detail["days"] != data["days"]:
                raise ValueError("An activity page returned a different year. Try refreshing again.")
            timeline = Timeline(account)
            timeline.feed(raw)
            timeline.close()
            add_month(month, detail, timeline)
    for key, pair in activity["days"].items():
        if years.get(key[:4], {}).get("days", {}).get(key, [0])[0] != pair[0]:
            raise ValueError("Year and rolling calendar counts disagree for " + key)
    return {"years": years, "months": dict(sorted(months.items(), reverse=True))}
