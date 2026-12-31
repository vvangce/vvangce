"""Bilingual study notes shared by the web view and GitHub's Markdown fallback."""
from functools import lru_cache
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote
import json
import re

PAGES = "https://vvangce.github.io/vvangce/"
SOURCE = Path(__file__).with_name("reading.json")
ROOT = SOURCE.parent.parent


def page_numbers(label):
    if not re.fullmatch(r"[1-9]\d*(?:-[1-9]\d*)?(?:,[1-9]\d*(?:-[1-9]\d*)?)*", label):
        raise ValueError("Invalid page range: " + label)
    result = []
    for group in label.split(","):
        bounds = list(map(int, group.split("-")))
        if bounds[0] > bounds[-1] or (result and bounds[0] <= result[-1]):
            raise ValueError("Unordered page range: " + label)
        result.extend(range(bounds[0], bounds[-1] + 1))
    return result


@lru_cache(maxsize=1)
def library():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if not re.fullmatch("[a-f0-9]{40}", data["revision"]):
        raise ValueError("A PDF source revision is required")
    for key, doc in data["documents"].items():
        if "excerpt" in doc:
            part = doc["excerpt"]
            if "source" in doc or not re.fullmatch(r"[a-z0-9-]+\.pdf", part):
                raise ValueError("Only a checked excerpt may be linked for " + key)
            pdf = ROOT / "stack" / "papers" / part
            if sha256(pdf.read_bytes()).hexdigest() != doc["checksum"]:
                raise ValueError("Unexpected excerpt checksum: " + part)
            if doc["included"] != sorted(set(doc["included"])):
                raise ValueError("Excerpt page order has changed")
        elif not re.fullmatch(r"cs/[\w/-]+\.pdf", doc["source"]):
            raise ValueError("Invalid PDF path for " + key)

    def bilingual(text):
        return (isinstance(text, list) and len(text) == 2
                and all(isinstance(t, str) and t.strip() for t in text))

    slug_pattern = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
    targets, linked = {}, set()
    questions = data["questions"]
    for name, item in data["entries"].items():
        slug = item["id"]
        if slug in targets or not slug_pattern.fullmatch(slug):
            raise ValueError("Invalid or duplicate note: " + slug)
        if not bilingual(item["intro"]):
            raise ValueError("Missing introduction for " + name)
        ids = item["questions"]
        if (len(ids) != len(set(ids)) or not 0 < item["primary"] <= len(ids)
                or not set(ids) <= questions.keys()):
            raise ValueError("Invalid reading order for " + name)
        targets[slug] = set(ids)
        linked.update(ids)
    if linked != questions.keys():
        raise ValueError("Unassigned questions: " + str(questions.keys() - linked))

    # The same question can occur in several notes. A path points to a
    # specific *different* question in the destination, in both languages.
    for uid, item in questions.items():
        if (not slug_pattern.fullmatch(uid)
                or not all(bilingual(item.get(f)) for f in ("question", "answer"))
                or ("step" in item and not bilingual(item["step"]))):
            raise ValueError("Incomplete bilingual question: " + uid)
        chain = item.get("chain", [])
        if ("positions" in item or not isinstance(chain, list) or len(chain) > 2
                or any(not isinstance(node, list) or len(node) != 2
                       or not all(isinstance(part, str) for part in node) for node in chain)):
            raise ValueError("Invalid reading path: " + uid)
        previous = uid
        seen = {uid}
        for slug, target in chain:
            # The same question can be indexed by several different cards.
            # Identity and direction belong to the question, not its host card.
            if target in seen or target not in targets.get(slug, ()):
                raise ValueError(f"Broken path from {uid} to {slug}/{target}")
            if not bilingual(questions[previous].get("step")) or not bilingual(questions[target].get("step")):
                raise ValueError(f"Missing step label for {previous} or {target}")
            if previous != uid and questions[previous].get("chain", [])[:1] != [[slug, target]]:
                raise ValueError(f"Disconnected steps from {previous} to {target}")
            previous = target
            seen.add(target)
        refs = item["refs"]
        focus = item.get("focus", {})
        keys = {key for key, _ in refs}
        if not refs or len(keys) != len(refs) or not focus.keys() <= keys:
            raise ValueError("Invalid sources for " + uid)
        for key, label in refs:
            doc = data["documents"][key]
            numbers = page_numbers(label)
            if focus.get(key, numbers[0]) not in numbers:
                raise ValueError("The selected page must be in the citation for " + uid)
            if numbers[-1] > doc["pages"] or ("included" in doc and not set(numbers) <= set(doc["included"])):
                raise ValueError("Invalid citation for " + uid)
    # A syntactically valid link can still lead a reader around a cycle.
    # Check every route, including the optional second step and shared answers.
    completed, trail = set(), []

    def visit(uid):
        if uid in completed:
            return
        if uid in trail:
            loop = trail[trail.index(uid):] + [uid]
            raise ValueError("Reading path cycle: " + " -> ".join(loop))
        trail.append(uid)
        for _, following in questions[uid].get("chain", []):
            visit(following)
        trail.pop()
        completed.add(uid)

    for uid in questions:
        visit(uid)
    return data


@lru_cache(maxsize=1)
def index():
    """Keep the same IDs when labels shorten for a phone or switch language."""
    from stack import read_stack, full_terms, localized, SHORT, COMPACT
    entries = library()["entries"]
    lookup, cards = {}, {}
    def pair(term):
        return [localized(term, i) for i in (0, 1)]
    for topic in read_stack()["topics"]:
        for row in topic["groups"]:
            for term in full_terms(row):
                names = pair(term)
                if names[0] not in entries:
                    continue
                note = entries[names[0]]
                slug = note["id"]
                cards[slug] = dict(note, names=names, area=pair(row["title"]),
                                   topic=topic["id"], chapter=pair(topic["title"]))
                for name in names:
                    short = SHORT.get(name, name)
                    for alias in {name, short, COMPACT.get(short, short)}:
                        if lookup.setdefault(alias, slug) != slug:
                            raise ValueError("Ambiguous note label: " + alias)
    missing = set(entries).difference(lookup)
    if missing:
        raise ValueError("Unknown technologies in reading.json: " + ", ".join(sorted(missing)))
    return lookup, cards


def citation(key, label, i, local, focus=None):
    """The page label always describes the source PDF, even in a short excerpt."""
    data = library()
    doc = data["documents"][key]
    numbers = page_numbers(label)
    start = focus or numbers[0]
    where = label.replace("-", "–").replace(",", "、" if not i else ", ")
    if not i:
        where = ("原第 " if "excerpt" in doc else "第 ") + where + " 页"
    else:
        where = ("original " if "excerpt" in doc else "") + ("pp. " if len(numbers)>1 else "p. ") + where
    if "excerpt" in doc:
        page = doc["included"].index(start) + 1
        href = local + doc["excerpt"]
    else:
        page = start
        href = ("https://raw.githubusercontent.com/vvangce/step-by-step/"
                + data["revision"] + "/" + quote(doc["source"]))
    return doc["title"][i], where, href + "#page=" + str(page)


def term_link(name, i):
    by_name, cards = index()
    slug = by_name.get(name)
    if not slug:
        return name
    note = cards[slug]
    anchor = "en" if i else "zh"
    total = len(note["questions"])
    count = ("1 question" if total == 1 else f"{total} questions") if i else f"{total} 个问题"
    hint = escape(note["intro"][i] + " · " + count, quote=True)
    return (f'<a href="{PAGES}#{anchor}-note-{slug}" title="{hint}">'
            f'{escape(name)}<sup>&#42;</sup></a>')


def inline(text):
    """Keep example addresses inert and dunder names literal in GFM."""
    return re.sub(r"__\w+?__|[a-z][a-z0-9+.-]*://[\w./:%…-]*(?<!\.)",
                  lambda m: chr(96) + m[0] + chr(96), escape(text, quote=False))


def markdown(note, cards):
    questions = library()["questions"]
    lines = []
    for i, anchor in enumerate(("zh", "en")):
        if i:
            lines.extend(["---", ""])
        directory = "../README.en.md" if i else "../README.md"
        back = f'[{note["chapter"][i]}]({directory}#{note["topic"]})'
        switch = "[简中](#zh)" if i else "[EN](#en)"
        ids = note["questions"]
        total = len(ids)
        lines.extend([f'<a name="{anchor}"></a>', "",
                      f'← {back}　/　{note["area"][i]}　·　{switch}', "",
                      f'## {note["names"][i]}', "", inline(note["intro"][i]), ""])
        if total > 4:
            heading = f"Contents · {total} questions" if i else f"问题目录 · 共 {total} 问"
            lines.extend(["<details>", f"<summary>{heading}</summary>", ""])
            for uid in ids:
                title = inline(questions[uid]["question"][i])
                lines.append(f"- [{title}](#{anchor}-{uid})")
            lines.extend(["", "</details>", ""])
        for n, uid in enumerate(ids):
            q = questions[uid]
            if n == note["primary"]:
                lines.extend(["---", "", "#### Further reading" if i else "#### 延伸阅读", ""])
            title = inline(q["question"][i])
            lines.extend([f'<a name="{anchor}-{uid}"></a>', "",
                          f"### {n+1:02d}　{title}", "", inline(q["answer"][i]), ""])
            for key, label in q["refs"]:
                title, where, href = citation(key, label, i, "../papers/", q.get("focus", {}).get(key))
                lines.extend([f'[PDF · {title} · {where} ↗]({href})', ""])
            if q.get("chain"):
                path = [f'<strong>{escape(q["step"][i])}</strong>']
                for slug, target in q["chain"]:
                    other = questions[target]
                    title = escape(cards[slug]["names"][i] + " · " + other["question"][i], quote=True)
                    label = escape(other["step"][i])
                    href = f"{PAGES}#{anchor}-note-{slug}/{target}"
                    path.append(f'<a href="{href}" title="{title}">{label}</a>')
                caption = "Reading path" if i else "思考链"
                lines.extend([f'> <sub>{caption}　{" → ".join(path)}</sub>', ""])
    return "\n".join(lines)


def write_markdown(view):
    if view.zh:
        _, cards = index()
        for slug, card in cards.items():
            view.files[view.root / "stack" / "notes" / (slug + ".md")] = markdown(card, cards)
