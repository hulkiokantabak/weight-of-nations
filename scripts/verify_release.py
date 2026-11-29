#!/usr/bin/env python3
"""Fail a publication if the release paths, images, narration or archives are incomplete."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"href", "src"} and value:
                self.links.append(value)


def check(root):
    root = root.resolve()
    for p in (root / "releases").iterdir():
        names = {f.name for f in p.iterdir() if f.is_file()}
        assert {"edition.html", "book.pdf", "print.pdf", "narration.pdf"} <= names, p
        for name in ("book.pdf", "print.pdf", "narration.pdf"):
            assert (p / name).read_bytes().startswith(b"%PDF-"), (p, name)
        if "voice.mp3" in names:
            assert "narration.txt" in names and "voice.json" in names, p
            assert (p / "voice.mp3").stat().st_size > 100_000, p
            assert len((p / "narration.txt").read_text(encoding="utf-8")) > 10_000, p
            assert isinstance(json.loads((p / "voice.json").read_text()), dict), p

    for name in ("index.html", "edition.html", "changelog.html", "previous-editions.html"):
        path = root / name
        p = References()
        text = path.read_text(encoding="utf-8")
        p.feed(text)
        assert "changelog.html" in p.links and "previous-editions.html" in p.links, name
        for link in p.links:
            url = urlsplit(link)
            if url.netloc or url.scheme or not url.path:
                continue
            rel = unquote(url.path)
            if rel.startswith("/weight-of-nations/"):
                target = root / rel.removeprefix("/weight-of-nations/")
            elif rel.startswith("/"):
                continue   # repository- or origin-wide navigation
            else:
                target = path.parent / rel
            assert target.resolve().is_relative_to(root) and target.exists(), (name, link)
    assert "changelog.html" in (root / "sitemap.xml").read_text(), "missing changelog in sitemap"
    print("Release: navigation, file formats, current outputs and archived formats pass.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
