from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted(ROOT.glob("*.html"))


class PageScan(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []
        self.ids: set[str] = set()
        self.h1_count = 0
        self.imgs_without_alt = 0
        self.lang = ""
        self.has_main = False
        self.has_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(str(a["id"]))
        if tag == "html":
            self.lang = a.get("lang") or ""
        self.h1_count += tag == "h1"
        self.has_main |= tag == "main"
        self.has_title |= tag == "title"
        if tag == "img" and "alt" not in a:
            self.imgs_without_alt += 1
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(str(a[key]))


def scan(page: Path) -> PageScan:
    parser = PageScan()
    parser.feed(page.read_text(encoding="utf-8"))
    return parser


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_page_basics(page: Path) -> None:
    s = scan(page)
    assert s.lang, "missing <html lang>"
    assert s.has_title and s.has_main
    assert s.h1_count == 1, f"expected exactly one <h1>, found {s.h1_count}"
    assert s.imgs_without_alt == 0


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_internal_links_resolve(page: Path) -> None:
    s = scan(page)
    broken = []
    for ref in s.refs:
        url = urlparse(ref)
        if url.scheme or ref.startswith(("//", "mailto:", "tel:")):
            continue
        if ref.startswith("#"):
            if ref != "#" and ref[1:] not in s.ids:
                broken.append(ref)
            continue
        target = (page.parent / url.path).resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            broken.append(ref)
    assert not broken, f"broken references: {broken}"
