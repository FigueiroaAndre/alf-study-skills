#!/usr/bin/env python3
"""Build the home page (index.html) of a study repository.

Usage:
    python3 build_home.py [<study repository>]     # default: the current directory
    python3 build_home.py --print-labels           # the texts of the page, to translate

The page shows the roadmap, the progress, and a link to each lesson. It reads
ROADMAP.md, PROGRESS.md, state.json, and the lessons in Lessons/. It does not
change them. It also copies the shared style to page-assets/.

The texts are in English. For another language, translate the output of
--print-labels and save it as page-assets/labels.json.

This script uses only the Python standard library.
"""

import json
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote

ASSETS = Path(__file__).resolve().parent.parent / "assets"
MARKER = '<meta name="generator" content="alf-study-skills">'
LEVELS = ("BEGINNER", "INTERMEDIATE", "ADVANCED")
LABELS = {
    "lang": "en",
    "home": "Study home",
    "progress": "{done} of {total} subjects completed",
    "continue": "Continue",
    "BEGINNER": "Beginner",
    "INTERMEDIATE": "Intermediate",
    "ADVANCED": "Advanced",
    "other": "Other lessons",
    "completed": "Completed",
    "started": "Started",
    "none": "Not started",
}


# ---- Read the study repository

def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def read_json(path):
    try:
        data = json.loads(read(path) or "{}")
    except json.JSONDecodeError as error:
        print(f"warning: {path}: {error}", file=sys.stderr)
        data = {}
    return data if isinstance(data, dict) else {}


def read_subjects(text):
    """Return (title, intro, subjects, rest) of ROADMAP.md or PROGRESS.md.

    A subject is a `####` subsection. `rest` is the Markdown after the levels.
    """
    title, intro, rest, subjects = "", [], [], []
    level = section = None
    after = False
    for line in text.splitlines():
        heading = re.match(r"(#{1,4})\s+(.*?)\s*#*$", line)
        marks, name = heading.groups() if heading else ("", "")
        if marks == "##":
            after = name.upper() not in LEVELS
            level = None if after else name.upper()
            section = None
        if after and level is None:
            rest.append(line)
        elif marks == "#":
            title = title or name
        elif marks == "###":
            section = name
        elif marks == "####":
            number = re.match(r"(\d+\.\d+)\.?\s+", name)
            subjects.append({"level": level, "section": section or "", "title": name,
                             "number": number[1] if number else "", "items": []})
        elif marks:
            pass
        elif level is None:
            intro.append(line)
        elif subjects and subjects[-1]["level"] == level and line.strip():
            items = subjects[-1]["items"]
            if re.match(r"[-*] ", line):
                items.append(line[2:].strip())
            elif items:
                items[-1] += " " + re.sub(r"^\s*[-*] ", "– ", line).strip()
    return title, "\n".join(intro).strip(), subjects, "\n".join(rest).strip()


def read_lesson(folder):
    covers = ""
    for page in [*sorted(folder.glob("Theory/1_*/theory.html")), *sorted(folder.glob("Theory/1_*/theory.md")), folder / "theory.md"]:
        match = re.search(r'<meta name="covers" content="([^"]*)"|\*\*Covers:\*\*\s*(.*)', read(page))
        if match:
            covers = unescape(match[1] or match[2] or "").strip()
            break
    progress = read_json(folder / "progress.json")
    page = read(folder / "index.html")
    items = [item.get("completed") for key in ("theory", "exercises") for item in progress.get(key, [])]
    items += [progress.get("isQuizCompleted"), progress.get("isProjectCompleted")]
    if progress.get("completed"):
        status = "completed"
    elif any(items) or 'class="status started"' in page or 'class="status completed"' in page:
        status = "started"
    else:
        status = "none"
    heading = re.search(r"<h1>(.*?)</h1>", page, re.S)
    name = re.sub(r"<[^>]+>", "", heading[1]).strip() if heading else escape(folder.name.replace("_", " "))
    return {"folder": folder.name, "covers": covers, "status": status, "name": name,
            "link": quote(f"Lessons/{folder.name}/" + ("index.html" if page else ""))}


def words(text):
    return re.sub(r"[\W_]+", " ", re.sub(r"^[\d.]+\s*|^\d+_", "", text.lower())).strip()


def find_subject(lesson, subjects):
    if lesson["covers"].lower() == "none":
        return None
    number = re.search(r"\b(\d+\.\d+)\b", lesson["covers"])
    if number:
        return next((s for s in subjects if s["number"] == number[1]), None)
    name = words(lesson["folder"])
    return next((s for s in subjects if words(s["title"]) == name), None)


# ---- Write the page

def inline(text):
    """A small part of Markdown: code, bold, italic and links."""
    parts = re.split(r"(`[^`]+`)", text)
    for i, part in enumerate(parts):
        if i % 2:
            parts[i] = f"<code>{escape(part[1:-1], quote=False)}</code>"
            continue
        part = escape(part, quote=True)
        part = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', part)
        part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
        parts[i] = re.sub(r"(?<![*\w])\*([^*\s][^*]*)\*(?![*\w])", r"<em>\1</em>", part)
    # Bold text that has code in it, e.g. **the `x` flag**.
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", "".join(parts))


def blocks(text):
    """A small part of Markdown: headings, lists, tables and paragraphs."""
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        heading = re.match(r"(#{2,4})\s+(.*)", line)
        item = re.match(r"([-*]|\d+\.)\s+", line)
        i += 1
        if heading:
            out.append(f"<h{len(heading[1])}>{inline(heading[2])}</h{len(heading[1])}>")
        elif line.startswith("|"):
            rows = [line]
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            cells = [[inline(c.strip()) for c in r.strip().strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\s:-]+", r)]
            head = "".join(f"<th>{c}</th>" for c in cells[0]) if cells else ""
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f'<div class="table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
        elif item:
            tag = "ul" if item[1] in "-*" else "ol"
            items = [line[item.end():]]
            while i < len(lines) and lines[i].strip() and not re.match(r"#|\|", lines[i]):
                more = re.match(r"([-*]|\d+\.)\s+", lines[i])
                if more:
                    items.append(lines[i][more.end():])
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(t)}</li>" for t in items) + f"</{tag}>")
        elif line.strip():
            while i < len(lines) and lines[i].strip() and not re.match(r"#|\||[-*] |\d+\. ", lines[i]):
                line += " " + lines[i].strip()
                i += 1
            out.append(f"<p>{inline(line.strip())}</p>")
    return "\n".join(out)


def badge(status, labels):
    css, sign = {"completed": ("status completed", "✓"), "started": ("status started", "◐"), "none": ("status", "○")}[status]
    return f'<span class="{css}">{sign} {escape(labels[status])}</span>'


def build(root, labels):
    title, intro, subjects, rest = read_subjects(read(root / "ROADMAP.md"))
    checklist = {s["number"] or s["title"]: s["items"] for s in read_subjects(read(root / "PROGRESS.md"))[2]}
    folders = sorted(p for p in (root / "Lessons").glob("*") if p.is_dir() and not p.name.startswith("."))
    lessons = [read_lesson(p) for p in folders]
    current = (read_json(root / "state.json").get("lesson") or {}).get("current") or ""

    others = []
    for subject in subjects:
        subject["lessons"] = []
        boxes = [re.match(r"\[([ xX])\]", item) for item in checklist.get(subject["number"] or subject["title"], [])]
        subject["checks"] = [bool(box) and box[1] != " " for box in boxes]
    for lesson in lessons:
        subject = find_subject(lesson, subjects)
        (subject["lessons"] if subject else others).append(lesson)
    for subject in subjects:
        checks, states = subject["checks"], {lesson["status"] for lesson in subject["lessons"]}
        if "completed" in states or (checks and all(checks)):
            subject["status"] = "completed"
        elif "started" in states or any(checks):
            subject["status"] = "started"
        else:
            subject["status"] = "none"

    def count(some):
        return sum(s["status"] == "completed" for s in some), len(some)

    done, total = count(subjects)
    text = labels["progress"].format(done=done, total=total)
    out = [f'<p><progress value="{done}" max="{max(total, 1)}">{done}/{total}</progress></p>\n<p>{escape(text)}</p>']

    lesson = next((x for x in lessons if current.rstrip("/") == f"Lessons/{x['folder']}"), None)
    if lesson:
        out.append(f'<aside class="tip"><strong>{escape(labels["continue"])}</strong>'
                   f'<p><a href="{lesson["link"]}">{lesson["name"]}</a> {badge(lesson["status"], labels)}</p></aside>')

    for level in LEVELS:
        here = [s for s in subjects if s["level"] == level]
        if not here:
            continue
        out.append(f'<h2 id="{level.lower()}">{escape(labels[level])} <span class="status">{"{}/{}".format(*count(here))}</span></h2>')
        section = None
        for s in here:
            if s["section"] != section:
                section = s["section"]
                out.append(f"<h3>{inline(section)}</h3>")
            name = inline(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s["title"]))
            links = [f'<a href="{x["link"]}">{name if i == 0 else x["name"]}</a>' for i, x in enumerate(s["lessons"])]
            items, checks = s["items"], s["checks"]
            if len(checks) != len(items):
                checks = [s["status"] == "completed"] * len(items)
            concepts = "".join(f"<li>{'✓ ' if ok else ''}{inline(item)}</li>" for item, ok in zip(items, checks))
            out.append(f'<details><summary>{", ".join(links) or name} {badge(s["status"], labels)}</summary>\n<ul>{concepts}</ul>\n</details>'
                       if concepts else f'<p>{", ".join(links) or name} {badge(s["status"], labels)}</p>')

    if others:
        out.append(f'<h2 id="other">{escape(labels["other"])}</h2>\n<ul>')
        out += [f'<li><a href="{x["link"]}">{x["name"]}</a> {badge(x["status"], labels)}</li>' for x in others]
        out.append("</ul>")
    if rest:
        out.append(blocks(rest))

    plain = escape(re.sub(r"[`*]", "", title))
    return f"""<!DOCTYPE html>
<html lang="{escape(labels['lang'])}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {MARKER}
  <title>{plain}</title>
  <link rel="stylesheet" href="page-assets/lesson.css">
</head>
<body>
<main>
<header>
<p class="eyebrow">{escape(labels['home'])}</p>
<h1>{inline(title)}</h1>
{blocks(intro)}
</header>
{chr(10).join(out)}
</main>
<script src="page-assets/lesson.js"></script>
</body>
</html>
"""


def main():
    if "--print-labels" in sys.argv:
        print(json.dumps(LABELS, indent=2, ensure_ascii=False))
        return 0
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not (root / "ROADMAP.md").is_file():
        print(f"error: {root} has no ROADMAP.md", file=sys.stderr)
        return 1
    page = root / "index.html"
    if page.exists() and MARKER not in read(page):
        print(f"error: {page} exists, and this script did not create it. It stays as it is.", file=sys.stderr)
        return 1
    assets = root / "page-assets"
    assets.mkdir(exist_ok=True)
    for name in ("lesson.css", "lesson.js"):
        shutil.copyfile(ASSETS / name, assets / name)
    labels = LABELS | {k: v for k, v in read_json(assets / "labels.json").items() if k in LABELS}
    page.write_text(build(root, labels), encoding="utf-8")
    print(f"Wrote {page}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
