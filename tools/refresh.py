"""Refresh the public profile snapshot locally. Python 3.9+, no dependencies.

    python tools/refresh.py                  fetch public pins, activity and languages
    python tools/refresh.py --activity-only  leave the language figures alone
    python tools/refresh.py --pins-only      synchronize public repository pins
    python tools/refresh.py --offline        render the saved snapshot again

This program never commits or pushes. Transcribed source sizes are kept locally.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from collections import Counter
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

sys.dont_write_bytecode = True
from graphics import draw_calendar, draw_languages, draw_activity
from pins import read_pins, render_pins

TOOL = Path(__file__).resolve().parent
ROOT = TOOL.parent
DATA = TOOL / "snapshot.json"
NOTES = TOOL / "algorithm-notes.json"
USER = "vvangce"
URL = "https://github.com/" + USER
API = "https://api.github.com"
NOTES_REPO = "step-by-step"
EXCLUDE = {USER, NOTES_REPO}  # The notes contribute only the transcribed source bytes.
NAME = re.compile(r"[A-Za-z0-9._-]+")


def fetch(url, fragment=False):
    headers = {"User-Agent": "vvangce-profile/1", "Accept-Language": "en-US"}
    if url.startswith(API + "/"):
        headers["Accept"] = "application/vnd.github+json"
    else:
        headers["Accept"] = "text/html"
        if fragment:
            headers["X-Requested-With"] = "XMLHttpRequest"
    try:
        with urlopen(Request(url, headers=headers), timeout=30) as req:
            raw = req.read().decode("utf-8")
    except HTTPError as exc:
        if exc.code in (403, 429) and url.startswith(API):
            raise RuntimeError("GitHub API limit. Retry later or run with --activity-only.") from exc
        raise
    return json.loads(raw) if url.startswith(API + "/") else raw


class PublicActivity(HTMLParser):
    """Read calendar dates, tooltip counts, and GitHub's own commit-range links."""
    def __init__(self):
        super().__init__()
        self.cells, self.tips, self.commits = {}, {}, {}
        self.item = None

    def handle_starttag(self, tag, raw):
        attr = dict(raw)
        if tag == "td" and "data-date" in attr and "data-level" in attr:
            self.cells[attr["id"]] = (attr["data-date"], int(attr["data-level"]))
        if tag == "tool-tip" and attr.get("for", "").startswith("contribution-day-"):
            self.item = (tag, attr["for"], [])
        if tag == "a" and "/commits?" in attr.get("href", ""):
            self.item = (tag, attr["href"], [])

    def handle_data(self, data):
        if self.item:
            self.item[2].append(data)

    def handle_endtag(self, tag):
        if not self.item or self.item[0] != tag:
            return
        _, key, parts = self.item
        self.item = None
        text = " ".join("".join(parts).split()).replace(",", "")
        match = re.match(r"(No|[0-9]+) (?:contribution|commit)s?\b", text)
        if not match:
            return
        n = 0 if match[1] == "No" else int(match[1])
        if tag == "tool-tip":
            self.tips[key] = n
        else:
            u = urlsplit(key)
            fields = u.path.strip("/").split("/")
            query = parse_qs(u.query)
            if len(fields) != 3 or fields[0] != USER or not NAME.fullmatch(fields[1]):
                return
            if fields[2] != "commits" or query.get("author") != [USER]:
                return
            begin, end = (dt.date.fromisoformat(query[f][0]) for f in ("since", "until"))
            self.commits[fields[1]] = {"repository": fields[1], "count": n,
                                       "since": begin.isoformat(), "until": end.isoformat()}

    def result(self):
        if not 360 <= len(self.cells) <= 373 or not self.cells.keys() <= self.tips.keys():
            raise ValueError("Incomplete public contribution calendar. Previous snapshot kept.")
        days = sorted((day, level, self.tips[key]) for key, (day, level) in self.cells.items())
        start, end = days[0][0], days[-1][0]
        first = dt.date.fromisoformat(start)
        if any(day != (first+dt.timedelta(days=i)).isoformat() for i, (day, _, _) in enumerate(days)):
            raise ValueError("Unexpected calendar range.")
        if any(not 0 <= level <= 4 or bool(level) != bool(count) for _, level, count in days):
            raise ValueError("Unexpected contribution level.")
        commits = sorted(self.commits.values(), key=lambda e: -e["count"])
        return {"first": start, "last": end,
                "days": {day: [count, level] for day, level, count in days if count},
                "commits": commits}


def read_activity():
    doc = PublicActivity()
    source = fetch(URL + "?action=show&controller=profiles&tab=contributions&user_id=" + USER, True)
    if 'id="js-contribution-activity"' not in source:
        raise ValueError("GitHub did not return its public activity feed.")
    doc.feed(source)
    doc.close()
    return doc.result()


def read_languages():
    """Sum bytes reported by GitHub for original, public, non-profile code repositories."""
    result = {}
    for page in range(1, 100):
        repos = fetch(f"{API}/users/{USER}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(repos, list):
            raise ValueError("Invalid repository list.")
        for repo in repos:
            if repo["fork"] or repo["private"] or repo["owner"]["login"].lower() != USER:
                continue
            name = repo["name"]
            if name.lower() in EXCLUDE or not NAME.fullmatch(name):
                continue
            counts = fetch(f"{API}/repos/{USER}/{name}/languages")
            if not isinstance(counts, dict) or any(type(n) is not int or n <= 0 for n in counts.values()):
                raise ValueError("Invalid language data for " + name)
            if counts:
                result[name] = counts
        if len(repos) < 100:
            break
    if not result:
        raise ValueError("No eligible repositories found. Previous snapshot kept.")
    return dict(sorted(result.items()))


def replace_section(text, tag, contents):
    before, after = f"<!--{tag}-->", f"<!--/{tag}-->"
    if text.count(before) != 1 or text.count(after) != 1 or text.index(before) >= text.index(after):
        raise ValueError(f"Missing, duplicate or misordered {tag} markers.")
    return text.split(before)[0] + before + "\n" + contents + "\n" + after + text.split(after)[1]


def language_totals(repos, notes):
    """Combine separate byte sources at render time, leaving the API snapshot untouched."""
    amounts = Counter()
    for name, stats in repos.items():
        if name.lower() in EXCLUDE or not NAME.fullmatch(name) or not stats:
            raise ValueError("Unexpected repository in language data")
        if any(type(n) is not int or n <= 0 for n in stats.values()):
            raise ValueError("Invalid source byte count")
        amounts.update(stats)
    if not amounts:
        raise ValueError("Language snapshot is empty.")
    if not notes["source"].startswith(f"{URL}/{NOTES_REPO}/blob/") or not notes["bytes"]:
        raise ValueError("Invalid source for transcribed code.")
    seen = set()
    for language, files in notes["bytes"].items():
        if not language or not files:
            raise ValueError("Missing language or source sizes in algorithm-notes.json.")
        for filename, size in files.items():
            match = re.fullmatch(r"p(\d{3})-(\d{2})\.([a-z0-9]+)", filename)
            if not match or not 1 <= int(match[1]) <= notes["pages"] or int(match[2]) < 1:
                raise ValueError("Invalid page or snippet number in " + filename)
            block = (match[1], match[2])
            if block in seen or type(size) is not int or size <= 0:
                raise ValueError("Duplicate snippet or invalid byte size in " + filename)
            if {"cpp": "C++", "c": "C"}.get(match[3], language) != language:
                raise ValueError("Language does not match " + filename)
            seen.add(block)
            amounts[language] += size
    return amounts


def build(data):
    activity = data["activity"]
    repos = data["languages"]
    notes = json.loads(NOTES.read_text(encoding="utf-8"))
    amounts = language_totals(repos, notes)
    source_count = len(set(repos) | {NOTES_REPO})
    result = {}
    for lang, readme in [("zh", "README.md"), ("en", "README.en.md")]:
        lines = []

        def insert(label, url, drawing):
            svg, height, alt = drawing
            ElementTree.fromstring(svg)
            dest = f"assets/{lang}/{label}.svg"
            result[ROOT / dest] = svg
            text = escape(alt, quote=True)
            lines.append(f'<a href="{escape(url, quote=True)}"><img align="top" src="./{dest}" '
                         f'width="100%" height="{height}" alt="{text}"></a><br>')

        insert("contributions", URL + "#js-contribution-activity-description", draw_calendar(activity, lang))
        insert("activity", URL + "#js-contribution-activity", draw_activity(activity, lang))
        for i, entry in enumerate(activity["commits"][:4]):
            repo = entry["repository"]
            if not NAME.fullmatch(repo):
                raise ValueError("Invalid commit target")
            date_a, date_b = (dt.date.fromisoformat(entry[k]) for k in ("since", "until"))
            target = f"{URL}/{repo}/commits?author={USER}&since={date_a}&until={date_b}"
            insert(f"commits-{i+1}", target, draw_activity(activity, lang, i))
        insert("languages", URL + "?tab=repositories&type=source",
               draw_languages(amounts, source_count, lang))
        md = ROOT / readme
        pins = render_pins(ROOT, result, data["pins"], lang)
        text = replace_section(md.read_text(encoding="utf-8"), "pins", pins)
        result[md] = replace_section(text, "stats", "\n".join(lines))
    result[DATA] = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    return result


def main():
    opts = argparse.ArgumentParser(description=__doc__)
    mode = opts.add_mutually_exclusive_group()
    mode.add_argument("--offline", action="store_true", help="Use the saved snapshot without network requests.")
    mode.add_argument("--activity-only", action="store_true", help="Keep the saved language breakdown.")
    mode.add_argument("--pins-only", action="store_true", help="Only update public repository pins.")
    opts.add_argument("--check", action="store_true", help="Compare without writing.")
    args = opts.parse_args()
    snapshot = json.loads(DATA.read_text(encoding="utf-8"))
    if not args.offline:
        if not args.pins_only:
            snapshot["activity"] = read_activity()
        if not args.activity_only:
            snapshot["pins"] = read_pins(fetch(URL))
        if not args.activity_only and not args.pins_only:
            snapshot["languages"] = read_languages()
            snapshot["language_date"] = snapshot["activity"]["last"]
    changed = []
    for dest, contents in build(snapshot).items():
        if dest.exists() and dest.read_text(encoding="utf-8") == contents:
            continue
        changed.append(dest.relative_to(ROOT).as_posix())
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            staged = dest.with_suffix(dest.suffix + ".tmp")
            staged.write_bytes(contents.encode("utf-8"))
            os.replace(staged, dest)
    print("Changed files: " + (", ".join(changed) or "none"))
    return int(args.check and bool(changed))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from exc
