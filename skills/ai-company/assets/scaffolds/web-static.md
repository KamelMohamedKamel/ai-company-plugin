# Scaffold bundle: web-static

Static website: semantic HTML, token CSS, vanilla JS modules, pytest + Playwright checks.

Read by `scaffold.py web-static`, which writes each block below to the path in its heading, after replacing the `__PKG__`, `__NAME__`, `__TITLE__` and similar placeholders. Lines marked `TODO(scaffold)` are install steps that Claude fills in for the project's package manager and shows to the client.

### `.github/workflows/ci.yml`
~~~~yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: echo "TODO(scaffold): install requirements-dev.txt (https://pip.pypa.io/en/stable/cli/pip_install/)" && exit 1
      - run: echo "TODO(scaffold): add Playwright's Chromium with its system dependencies (https://playwright.dev/python/docs/browsers)" && exit 1
      - run: ruff check . && ruff format --check .
      - run: pytest
~~~~

### `404.html`
~~~~html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page not found · __TITLE__</title>
  <meta name="description" content="This page does not exist.">
  <meta name="robots" content="noindex">
  <link rel="icon" href='data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="%231E3A2F"/><text x="32" y="44" font-family="Georgia,serif" font-size="34" text-anchor="middle" fill="%23F7F5F0">A</text></svg>'>
  <link rel="stylesheet" href="css/tokens.css">
  <link rel="stylesheet" href="css/base.css">
</head>
<body>
  <main id="main" class="section">
    <p class="eyebrow">404</p>
    <h1 class="display display--sm">This page wandered off.</h1>
    <a class="button button--primary" href="./">Back to the homepage</a>
  </main>
</body>
</html>
~~~~

### `css/base.css`
~~~~css
:root { --hairline: 1px solid var(--color-border); }

*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body {
  margin: 0; background: var(--color-bg); color: var(--color-ink);
  font: var(--text-body) / var(--leading-body) var(--font-body);
  overflow-x: clip;
}
img, svg, video { display: block; max-width: 100%; height: auto; }
a { color: inherit; }
:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 3px; }

.skip-link {
  position: absolute; inset-inline-start: var(--space-4); top: -100px;
  background: var(--color-ink); color: var(--color-bg); padding: var(--space-2) var(--space-4);
}
.skip-link:focus { top: var(--space-4); }

.site-header {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
  padding: var(--space-6) clamp(var(--space-4), 5vw, var(--space-12));
  border-block-end: var(--hairline);
}
.brand { font-family: var(--font-display); font-size: 1.5rem; text-decoration: none; }
.site-nav { display: flex; gap: var(--space-8); }
.site-nav a { text-decoration: none; position: relative; padding-block: var(--space-2); }
.site-nav a::after {
  content: ""; position: absolute; inset-inline: 0; bottom: 0; height: 1px; background: currentColor;
  transform: scaleX(0); transform-origin: right; transition: transform var(--motion-base) var(--motion-ease-out);
}
.site-nav a:hover::after { transform: scaleX(1); transform-origin: left; }
.nav-toggle {
  display: none; font: inherit; background: none; border: var(--hairline);
  border-radius: var(--radius-pill); padding: var(--space-2) var(--space-4); min-height: 44px;
}

.section, .hero {
  padding: var(--layout-section-pad) clamp(var(--space-4), 5vw, var(--space-12));
  max-width: var(--layout-content-max); margin-inline: auto;
}
.eyebrow {
  font: 500 var(--text-small) / 1 var(--font-mono); letter-spacing: var(--tracking-mono);
  text-transform: uppercase; color: var(--color-muted); margin: 0 0 var(--space-6);
}
.display {
  font: 400 var(--text-display) / var(--leading-display) var(--font-display);
  letter-spacing: var(--tracking-display); margin: 0 0 var(--space-8);
}
.display--sm { font-size: var(--text-display-sm); }
h2 { font: 400 var(--text-h2) / 1.1 var(--font-display); margin: 0; }
h3 { font-size: 1.125rem; margin: 0 0 var(--space-2); }
.lede { font-size: 1.25rem; max-width: 38ch; color: var(--color-muted); margin: 0 0 var(--space-12); }

.button {
  display: inline-flex; align-items: center; min-height: 44px; padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-pill); text-decoration: none; font-weight: 600;
  transition: transform var(--motion-fast) var(--motion-ease-out), background-color var(--motion-base) var(--motion-ease-out);
}
.button--primary { background: var(--color-accent); color: var(--color-on-accent); }
.button--primary:hover { background: var(--color-accent-hover); transform: translateY(-2px); }

.split { display: grid; gap: var(--space-12); grid-template-columns: minmax(12rem, 1fr) 2fr; border-block-start: var(--hairline); }
.cards { list-style: none; margin: 0; padding: 0; display: grid; gap: 0; }
.card { padding: var(--space-8) 0; border-block-end: var(--hairline); }
.card p, .steps { color: var(--color-muted); margin: 0; }
.steps { padding-inline-start: 1.25em; display: grid; gap: var(--space-4); }
.contact { text-align: start; border-block-start: var(--hairline); }
.site-footer { padding: var(--space-8) clamp(var(--space-4), 5vw, var(--space-12)); border-block-start: var(--hairline); color: var(--color-muted); font-size: var(--text-small); }

@media (max-width: 720px) {
  .nav-toggle { display: inline-flex; align-items: center; }
  .site-nav {
    display: none; position: absolute; inset-inline: 0; top: 5rem; flex-direction: column; gap: 0;
    background: var(--color-bg); border-block: var(--hairline); padding: var(--space-4) var(--space-6);
  }
  .site-nav.is-open { display: flex; }
  .split { grid-template-columns: 1fr; gap: var(--space-6); }
}

@media (prefers-reduced-motion: no-preference) {
  .js .reveal { opacity: 0; transform: translateY(24px); transition: opacity var(--motion-slow) var(--motion-ease-out), transform var(--motion-slow) var(--motion-ease-out); }
  .js .reveal.is-visible { opacity: 1; transform: none; }
}
@media print {
  .reveal { opacity: 1 !important; transform: none !important; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after { transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }
}
~~~~

### `index.html`
~~~~html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__: <short value proposition></title>
  <meta name="description" content="<150-character description of what __TITLE__ offers and for whom>">
  <link rel="canonical" href="https://example.com/">
  <meta property="og:title" content="__TITLE__">
  <meta property="og:description" content="<same idea as the description, social tone>">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://example.com/">
  <meta name="theme-color" content="#F7F5F0">
  <link rel="icon" href='data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="%231E3A2F"/><text x="32" y="44" font-family="Georgia,serif" font-size="34" text-anchor="middle" fill="%23F7F5F0">A</text></svg>'>
  <link rel="stylesheet" href="css/tokens.css">
  <link rel="stylesheet" href="css/base.css">
  <script type="module" src="js/main.js"></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header">
    <a class="brand" href="./">__TITLE__</a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="site-nav"
            data-verify-unit="NavToggle" data-verify-open="false">Menu</button>
    <nav id="site-nav" class="site-nav" aria-label="Main">
      <a href="#work">Work</a>
      <a href="#approach">Approach</a>
      <a href="#contact">Contact</a>
    </nav>
  </header>

  <main id="main">
    <section class="hero" aria-labelledby="hero-title">
      <p class="eyebrow">Est. __YEAR__ · <category></p>
      <h1 id="hero-title" class="display reveal">A headline that says what changes for the visitor.</h1>
      <p class="lede reveal">One or two sentences that make the promise concrete: who it is for, what they get, and why it is different.</p>
      <a class="button button--primary" href="#contact">Start a project</a>
    </section>

    <section id="work" class="section split" aria-labelledby="work-title">
      <div class="split__label">
        <p class="eyebrow">01 · Work</p>
        <h2 id="work-title">Proof before promises</h2>
      </div>
      <ul class="cards" role="list">
        <li class="card reveal"><h3>Outcome one</h3><p>A specific result with a number in it.</p></li>
        <li class="card reveal"><h3>Outcome two</h3><p>A specific result with a number in it.</p></li>
        <li class="card reveal"><h3>Outcome three</h3><p>A specific result with a number in it.</p></li>
      </ul>
    </section>

    <section id="approach" class="section split" aria-labelledby="approach-title">
      <div class="split__label">
        <p class="eyebrow">02 · Approach</p>
        <h2 id="approach-title">How it works</h2>
      </div>
      <ol class="steps">
        <li><strong>Listen.</strong> What the client does first.</li>
        <li><strong>Shape.</strong> What happens next.</li>
        <li><strong>Deliver.</strong> What they walk away with.</li>
      </ol>
    </section>

    <section id="contact" class="section contact" aria-labelledby="contact-title">
      <p class="eyebrow">03 · Contact</p>
      <h2 id="contact-title" class="display display--sm">Let's talk.</h2>
      <a class="button button--primary" href="mailto:hello@example.com">hello@example.com</a>
    </section>
  </main>

  <footer class="site-footer">
    <p>© <span data-year>__YEAR__</span> __TITLE__</p>
  </footer>
</body>
</html>
~~~~

### `js/main.js`
~~~~javascript
document.documentElement.classList.add("js");

const toggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");

if (toggle && nav) {
  const setOpen = (open) => {
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.dataset.verifyOpen = String(open);
  };
  toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", (event) => {
    if (event.target instanceof HTMLAnchorElement) setOpen(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setOpen(false);
  });
}

const revealables = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      }
    },
    { rootMargin: "0px 0px -10% 0px" },
  );
  revealables.forEach((el, i) => {
    el.style.transitionDelay = `${(i % 3) * 60}ms`;
    observer.observe(el);
  });
} else {
  revealables.forEach((el) => el.classList.add("is-visible"));
}

const year = document.querySelector("[data-year]");
if (year) year.textContent = String(new Date().getFullYear());
~~~~

### `pyproject.toml`
~~~~toml
[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "W", "I", "B", "UP", "SIM"]
~~~~

### `README.md`
~~~~markdown
# __TITLE__

Static website: semantic HTML, token-based CSS (from DESIGN.md), vanilla JS modules. No build step.

## Preview
```bash
python -m http.server 8000      # open http://localhost:8000
```

## Test
```bash
# TODO(scaffold): install requirements-dev.txt (https://pip.pypa.io/en/stable/cli/pip_install/)
# TODO(scaffold): add Playwright's Chromium (https://playwright.dev/python/docs/browsers)
pytest                          # structure + links (no browser), then browser checks at 375/768/1440
```

## Structure
```
index.html, 404.html     pages (one <h1> each, unique title + description)
css/tokens.css           design tokens, mirrored from DESIGN.md
css/base.css             layout and components, using tokens only
js/main.js               progressive enhancement (nav toggle, reveal on scroll)
assets/                  images, icons, fonts
robots.txt, sitemap.xml  SEO; replace example.com with the real domain
```

## Deploy
Any static host (Netlify, Cloudflare Pages, GitHub Pages). Upload the folder root; set `404.html` as the not-found page.
~~~~

### `requirements-dev.txt`
~~~~text
pytest>=8
pytest-playwright>=0.5
ruff>=0.6
~~~~

### `robots.txt`
~~~~text
User-agent: *
Allow: /
Sitemap: https://example.com/sitemap.xml
~~~~

### `sitemap.xml`
~~~~xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://example.com/</loc><lastmod>__DATE__</lastmod></url>
</urlset>
~~~~

### `tests/__init__.py`
~~~~python
~~~~

### `tests/conftest.py`
~~~~python
from __future__ import annotations

import functools
import http.server
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def site_url() -> Iterator[str]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
~~~~

### `tests/test_browser.py`
~~~~python
from __future__ import annotations

import pytest

pytest.importorskip("playwright")
from playwright.sync_api import Page, expect  # noqa: E402

VIEWPORTS = {"mobile": (375, 812), "tablet": (768, 1024), "desktop": (1440, 900)}


@pytest.mark.parametrize("name", VIEWPORTS)
def test_renders_without_errors_or_overflow(page: Page, site_url: str, name: str) -> None:
    errors: list[str] = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    width, height = VIEWPORTS[name]
    page.set_viewport_size({"width": width, "height": height})
    page.goto(site_url + "/")
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 0, f"horizontal overflow of {overflow}px at {width}px"
    assert errors == []


def test_mobile_nav_toggle_contract(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 375, "height": 812})
    page.goto(site_url + "/")
    toggle = page.locator('[data-verify-unit="NavToggle"]')
    expect(toggle).to_have_attribute("data-verify-open", "false")
    toggle.click()
    expect(toggle).to_have_attribute("data-verify-open", "true")
    expect(
        page.get_by_role("navigation", name="Main").get_by_role("link", name="Work")
    ).to_be_visible()
    page.keyboard.press("Escape")
    expect(toggle).to_have_attribute("data-verify-open", "false")
~~~~

### `tests/test_structure.py`
~~~~python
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
~~~~
