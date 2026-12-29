#!/usr/bin/env python3
"""Turn LFS book pages into shell scripts, so no build command is typed by hand.

usage: book.py OUT_DIR SOURCES_DIR
Writes OUT_DIR/ch5-6.sh (run as the lfs user) and OUT_DIR/ch7.sh (run in the chroot).
"""
import html.parser
import os
import re
import sys
import urllib.request

BOOK = "https://www.linuxfromscratch.org/lfs/view/13.1-systemd/"
# Chapter 7 pages that need the host, or are cleanup we do ourselves.
SKIP = {"introduction", "toolchaintechnotes", "generalinstructions",
        "changingowner", "kernfs", "chroot", "cleanup"}


class Page(html.parser.HTMLParser):
    """Collects the page title and the command blocks."""

    def __init__(self):
        super().__init__()
        self.title, self.blocks, self.links = "", [], []
        self._in = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "pre" and a.get("class") in ("userinput", "root"):
            self._in = "pre"
            self.blocks.append("")
        elif tag == "h1" and a.get("class") == "sect1":
            self._in = "h1"
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag == self._in:
            self._in = None

    def handle_data(self, data):
        if self._in == "pre":
            self.blocks[-1] += data
        elif self._in == "h1":
            self.title += data


def parse(text):
    page = Page()
    page.feed(text)
    page.title = " ".join(page.title.split())
    return page


def chapter_pages(index_links, chapter):
    """Page names of one chapter, in book order."""
    names = []
    for link in index_links:
        m = re.fullmatch(r"chapter%02d/([\w+.-]+)\.html" % chapter, link)
        if m and m.group(1) not in SKIP and m.group(1) not in names:
            names.append(m.group(1))
    return names


def tarball(title, sources):
    """The source archive for a page title, or None for pages that build nothing."""
    words = re.sub(r"^[\d.]+\s*", "", title)
    if "Libstdc++" in words:
        words = words.split("from ")[1]
    m = re.match(r"([A-Za-z0-9+_-]+?)-(\d[\w.]*)", words)
    if not m:
        return None
    pattern = re.compile(r"%s-%s(-src)?\.tar\.\w+" % (re.escape(m.group(1)), re.escape(m.group(2))), re.I)
    found = [s for s in sources if pattern.fullmatch(s)]
    if len(found) != 1:
        raise SystemExit("no single source for %r: %s" % (title, found))
    return found[0]


def commands(block):
    """Drop lines that would replace or leave the running shell."""
    return "\n".join(l for l in block.strip("\n").split("\n")
                     if not re.match(r"\s*(exec\s|logout\b|exit\s*$)", l))


def section(name, page, sources, root):
    body = "\n".join(commands(b) for b in page.blocks)
    archive = tarball(page.title, sources)
    out = "\necho '=== %s ==='\n" % page.title.replace("'", "")
    if not archive:
        return out + "(\nset -e\ncd %s\n%s\n)\n" % (root, body)
    return out + ("(\nset -e\ncd %s\nrm -rf work && mkdir work\n"
                  "tar -xf %s -C work --strip-components=1\ncd work\n%s\n)\n"
                  "rm -rf %s/work\n" % (root, archive, body, root))


def script(pages, sources, root):
    return "#!/bin/bash\nset -e\n" + "".join(section(n, p, sources, root) for n, p in pages)


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("utf-8")


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    out, sources = sys.argv[1], os.listdir(sys.argv[2])
    links = parse(fetch(BOOK)).links
    os.makedirs(out, exist_ok=True)
    for filename, chapters, root in (("ch5-6.sh", (5, 6), "$LFS/sources"), ("ch7.sh", (7,), "/sources")):
        pages = []
        for chapter in chapters:
            names = chapter_pages(links, chapter)
            if len(names) < 5:
                raise SystemExit("chapter %d: only found %s" % (chapter, names))
            pages += [(n, parse(fetch("%schapter%02d/%s.html" % (BOOK, chapter, n)))) for n in names]
        pages = [(n, p) for n, p in pages if p.blocks]
        with open(os.path.join(out, filename), "w") as f:
            f.write(script(pages, sources, root))
        print(filename, " ".join(n for n, _ in pages))


if __name__ == "__main__":
    main()
