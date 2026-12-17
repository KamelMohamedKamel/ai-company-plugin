# __TITLE__

Server-rendered website with a JSON API: FastAPI, Jinja2, progressive-enhancement JS, SQLite.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m __PKG__                                   # http://127.0.0.1:8000  (API docs: /docs)
```

## Test and check
```bash
pytest && ruff check . && ruff format --check . && mypy
```

## Configuration (environment variables)
| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | `production` disables /docs and enables HSTS |
| `DATABASE_PATH` | `data/app.sqlite3` | SQLite file location |
| `ALLOWED_ORIGINS` | (none) | comma-separated origins allowed to call the API cross-site |

## Structure
```
src/__PKG__/
  main.py          create_app(): routes, middleware, wiring
  config.py        settings from environment
  models.py        request/response schemas (the API contract)
  services.py      business rules
  repositories.py  persistence behind a Protocol
  templates/       Jinja2 pages        static/  css (tokens from DESIGN.md), js
tests/             API and page tests
```

## Deploy
`docker build -t __NAME__ . && docker run -p 8000:8000 -v data:/data __NAME__`. Put it behind a TLS reverse proxy (Caddy/nginx) or a platform such as Fly.io or Render.
