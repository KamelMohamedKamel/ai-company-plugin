# __TITLE__

Static website: semantic HTML, token-based CSS (from DESIGN.md), vanilla JS modules. No build step.

## Preview
```bash
python -m http.server 8000      # open http://localhost:8000
```

## Test
```bash
pip install -r requirements-dev.txt
python -m playwright install chromium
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
