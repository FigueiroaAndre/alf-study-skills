#!/usr/bin/env python3
"""Check the lesson pages (HTML files) of a study repository.

Usage:
    python3 check_pages.py [--strict] <page or folder>...

It finds these problems:
- unknown or unbalanced tags (often a `<` in code that is not written as `&lt;`),
- a missing title, language, or link to the shared style,
- duplicate ids, and links to files or ids that do not exist,
- scripts, styles and images from the internet (the pages must work offline).

A link to a local page that does not exist is a warning, because other agents
can still be writing that page. With --strict, it is an error.

In a folder, it checks only the pages of a lesson (see PAGES), not the student's
HTML files or the files in assets/. The exit code is 1 if there is an error.
This script uses only the Python standard library.
"""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

PAGES = {"index.html", "theory.html", "practice.html", "practice-solution.html",
         "exercise.html", "checklist.html", "quiz.html", "project.html"}
VOID = set("area base br col embed hr img input link meta source track wbr".split())
# End tags that HTML lets you leave out.
OPTIONAL_END = {"li", "p", "td", "th", "tr", "dt", "dd", "option", "tbody", "thead"}
KNOWN = VOID | OPTIONAL_END | set("""
html head title style script body main header footer nav section article aside div span h1 h2 h3 h4 h5 h6
ul ol dl a em strong b i u s small sub sup mark code pre kbd samp var abbr cite q blockquote time del ins
table caption colgroup tfoot figure figcaption picture iframe video audio canvas details summary dialog
form fieldset legend label select optgroup textarea button output progress meter template noscript
svg g defs desc path rect circle ellipse line polyline polygon text tspan marker use symbol
lineargradient radialgradient stop clippath mask pattern animate animatetransform foreignobject
""".split())


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.errors, self.stack, self.links, self.ids = [], [], [], set()
        self.lang = self.title = self.shared_style = False

    def error(self, message):
        self.errors.append(f"line {self.getpos()[0]}: {message}")

    def handle_starttag(self, tag, attrs):
        self.visit(tag, attrs)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        self.visit(tag, attrs)  # <path ... /> has no end tag

    def visit(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in KNOWN:
            self.error(f"unknown tag <{tag}>. In code and text, write < as &lt;")
        if tag == "html" and attrs.get("lang"):
            self.lang = True
        if tag == "title":
            self.title = True
        if tag == "img" and not attrs.get("alt"):
            self.error("<img> has no alt text")
        if attrs.get("id"):
            if attrs["id"] in self.ids:
                self.error(f'duplicate id "{attrs["id"]}"')
            self.ids.add(attrs["id"])
        for name in ("href", "src"):
            url = attrs.get(name)
            if not url:
                continue
            if tag == "link" and url.endswith("page-assets/lesson.css"):
                self.shared_style = True
            if urlsplit(url).scheme or url.startswith("//"):
                if tag != "a" and not url.startswith("data:"):
                    self.error(f"<{tag}> loads {url}. The page must work offline")
            else:
                self.links.append((self.getpos()[0], url))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        names = [name for name, _ in self.stack]
        if tag not in names:
            self.error(f"</{tag}> closes nothing")
            return
        while True:
            name, line = self.stack.pop()
            if name == tag:
                return
            if name not in OPTIONAL_END:
                self.error(f"<{name}> from line {line} is not closed before </{tag}>")


def parse(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    return page


def check(path):
    """Return (errors, warnings) of one page."""
    page = parse(path)
    errors, warnings = page.errors, []
    errors += [f"line {line}: <{tag}> is never closed" for tag, line in page.stack if tag not in OPTIONAL_END]
    if not page.lang:
        errors.append('<html> has no lang attribute')
    if not page.title:
        errors.append("the page has no <title>")
    if not page.shared_style:
        errors.append("the page does not link page-assets/lesson.css")
    for line, url in page.links:
        parts = urlsplit(url)
        target = path if not parts.path else path.parent / unquote(parts.path)
        if not target.exists():
            warnings.append(f"line {line}: {url} does not exist")
        elif parts.fragment and target.suffix == ".html":
            ids = page.ids if target == path else parse(target).ids
            if unquote(parts.fragment) not in ids:
                errors.append(f"line {line}: {url}: no element has this id")
    return errors, warnings


def main():
    args = sys.argv[1:]
    strict = "--strict" in args
    targets = [Path(a) for a in args if a != "--strict"]
    pages = []
    for target in targets:
        if target.is_dir():
            pages += sorted(p for p in target.rglob("*.html") if p.name in PAGES and "assets" not in p.parts)
        elif target.is_file():
            pages.append(target)
        else:
            print(f"error: {target} does not exist", file=sys.stderr)
            return 2
    if not pages:
        print("error: no pages to check", file=sys.stderr)
        return 2
    failed = 0
    for path in pages:
        errors, warnings = check(path)
        if strict:
            errors, warnings = errors + warnings, []
        print(f"{'FAIL' if errors else 'ok  '} {path}")
        for message in errors:
            print(f"       error: {message}")
        for message in warnings:
            print(f"       warning: {message}")
        failed += bool(errors)
    print(f"{len(pages)} pages, {failed} with errors")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
