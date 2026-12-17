# Scaffold bundle: web-fastapi

Server-rendered site with a JSON API: FastAPI, Jinja2, SQLite, Docker, CI.

Read by `scaffold.py web-fastapi`, which writes each block below to the path in its heading, after replacing the `__PKG__`, `__NAME__`, `__TITLE__` and similar placeholders. Lines marked `TODO(scaffold)` are install steps that Claude fills in for the project's package manager and shows to the client.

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
      - run: echo "TODO(scaffold): install the project in editable mode with its dev extras (https://pip.pypa.io/en/stable/cli/pip_install/)" && exit 1
      - run: ruff check . && ruff format --check .
      - run: mypy
      - run: pytest --cov=src --cov-report=term-missing
      - run: docker build -t app .
~~~~

### `Dockerfile`
~~~~dockerfile
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 APP_ENV=production DATABASE_PATH=/data/app.sqlite3
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN echo "TODO(scaffold): install the project (.) without keeping the package cache (https://pip.pypa.io/en/stable/cli/pip_install/)" && exit 1
RUN useradd --create-home app && mkdir /data && chown app /data
USER app
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz')"
CMD ["uvicorn", "__PKG__.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
~~~~

### `pyproject.toml`
~~~~toml
[build-system]
requires = ["setuptools>=69"]
build-backend = "setuptools.build_meta"

[project]
name = "__NAME__"
dynamic = ["version"]
description = "__TITLE__"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "fastapi>=0.110",
    "uvicorn[standard]>=0.29",
    "jinja2>=3.1",
    "python-multipart>=0.0.9",
]

[project.optional-dependencies]
dev = ["pytest>=8", "pytest-cov>=5", "httpx>=0.27", "ruff>=0.6", "mypy>=1.10"]

[tool.setuptools.dynamic]
version = { attr = "__PKG__.__version__" }

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
__PKG__ = ["templates/*", "static/**/*"]

[tool.ruff]
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "B", "UP", "SIM", "N", "RUF"]

[tool.ruff.lint.flake8-bugbear]
extend-immutable-calls = ["fastapi.Depends", "fastapi.Form"]

[tool.mypy]
python_version = "3.10"
strict = true
files = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
~~~~

### `README.md`
~~~~markdown
# __TITLE__

Server-rendered website with a JSON API: FastAPI, Jinja2, progressive-enhancement JS, SQLite.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
# TODO(scaffold): install the project in editable mode with its dev extras (https://pip.pypa.io/en/stable/cli/pip_install/)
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
~~~~

### `src/__PKG__/__init__.py`
~~~~python
__version__ = "0.1.0"
SITE_NAME = "__TITLE__"
~~~~

### `src/__PKG__/__main__.py`
~~~~python
import uvicorn

uvicorn.run(
    "__PKG__.main:create_app",
    factory=True,
    host="127.0.0.1",
    port=8000,
    reload=True,
)
~~~~

### `src/__PKG__/config.py`
~~~~python
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    environment: str = "development"
    database_path: Path = Path("data/app.sqlite3")
    allowed_origins: tuple[str, ...] = ()

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @classmethod
    def from_env(cls) -> Settings:
        origins = os.environ.get("ALLOWED_ORIGINS", "")
        return cls(
            environment=os.environ.get("APP_ENV", "development"),
            database_path=Path(os.environ.get("DATABASE_PATH", "data/app.sqlite3")),
            allowed_origins=tuple(o.strip() for o in origins.split(",") if o.strip()),
        )
~~~~

### `src/__PKG__/main.py`
~~~~python
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from importlib.resources import files
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Form, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from __PKG__ import SITE_NAME, __version__
from __PKG__.config import Settings
from __PKG__.models import ContactIn, ContactOut, ErrorResponse
from __PKG__.repositories import SqliteMessageRepository
from __PKG__.services import ContactService, SpamRejectedError

PACKAGE_DIR = Path(str(files("__PKG__")))
templates = Jinja2Templates(directory=PACKAGE_DIR / "templates")

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def get_contact_service(request: Request) -> ContactService:
    service: ContactService = request.app.state.contact_service
    return service


ServiceDep = Annotated[ContactService, Depends(get_contact_service)]

api = APIRouter(prefix="/api")
pages = APIRouter()


@api.post(
    "/contact",
    status_code=201,
    response_model=ContactOut,
    responses={400: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def submit_contact(contact: ContactIn, service: ServiceDep) -> ContactOut | JSONResponse:
    try:
        return ContactOut(id=service.submit(contact))
    except SpamRejectedError:
        return JSONResponse(
            {"error": {"code": "rejected", "message": "Message rejected."}}, status_code=400
        )


@pages.get("/", response_class=HTMLResponse)
def home(request: Request, sent: int = 0) -> HTMLResponse:
    return templates.TemplateResponse(
        request, "index.html", {"site_name": SITE_NAME, "sent": bool(sent), "errors": {}}
    )


@pages.post("/contact", response_class=HTMLResponse, response_model=None)
def contact_form(
    request: Request,
    service: ServiceDep,
    name: Annotated[str, Form()] = "",
    email: Annotated[str, Form()] = "",
    message: Annotated[str, Form()] = "",
    website: Annotated[str, Form()] = "",
) -> HTMLResponse | RedirectResponse:
    form = {"name": name, "email": email, "message": message, "website": website}
    try:
        service.submit(ContactIn(**form))
    except ValidationError as exc:
        errors = {str(err["loc"][0]): err["msg"] for err in exc.errors()}
        context = {"site_name": SITE_NAME, "sent": False, "errors": errors, "form": form}
        return templates.TemplateResponse(request, "index.html", context, status_code=422)
    except SpamRejectedError:
        pass
    return RedirectResponse("/?sent=1#contact", status_code=303)


@pages.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    app = FastAPI(
        title=SITE_NAME,
        version=__version__,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None,
        openapi_url=None if settings.is_production else "/openapi.json",
    )
    app.state.contact_service = ContactService(SqliteMessageRepository(settings.database_path))

    if settings.allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(settings.allowed_origins),
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

    @app.middleware("http")
    async def security_headers(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        response.headers.update(SECURITY_HEADERS)
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response

    app.mount("/static", StaticFiles(directory=PACKAGE_DIR / "static"), name="static")
    app.include_router(api)
    app.include_router(pages)
    return app
~~~~

### `src/__PKG__/models.py`
~~~~python
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class ContactIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=254, pattern=EMAIL_PATTERN)
    message: str = Field(min_length=10, max_length=5000)
    website: str = Field(default="", max_length=200, description="Honeypot; must stay empty.")

    @field_validator("name", "message")
    @classmethod
    def strip_and_require(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


class ContactOut(BaseModel):
    id: int
    status: str = "received"


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
~~~~

### `src/__PKG__/repositories.py`
~~~~python
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Protocol

from __PKG__.models import ContactIn


class MessageRepository(Protocol):
    def add(self, contact: ContactIn) -> int: ...

    def count(self) -> int: ...


class SqliteMessageRepository:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS messages ("
                " id INTEGER PRIMARY KEY AUTOINCREMENT,"
                " name TEXT NOT NULL, email TEXT NOT NULL, message TEXT NOT NULL,"
                " created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path, timeout=5)

    def add(self, contact: ContactIn) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
                (contact.name, contact.email, contact.message),
            )
            return int(cursor.lastrowid or 0)

    def count(self) -> int:
        with self._connect() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0])
~~~~

### `src/__PKG__/services.py`
~~~~python
from __future__ import annotations

import logging

from __PKG__.models import ContactIn
from __PKG__.repositories import MessageRepository

log = logging.getLogger(__name__)


class SpamRejectedError(Exception):
    pass


class ContactService:
    def __init__(self, repository: MessageRepository) -> None:
        self.repository = repository

    def submit(self, contact: ContactIn) -> int:
        if contact.website:
            log.info("Honeypot triggered; message dropped")
            raise SpamRejectedError
        message_id = self.repository.add(contact)
        log.info("Contact message %s stored", message_id)
        return message_id
~~~~

### `src/__PKG__/static/css/forms.css`
~~~~css
.form { display: grid; gap: var(--space-6); max-width: 36rem; margin-block-start: var(--space-8); }
.field { display: grid; gap: var(--space-2); }
.field label { font-weight: 600; }
.field input, .field textarea {
  font: inherit; color: inherit; background: var(--color-surface);
  border: var(--hairline); border-radius: var(--radius-md); padding: var(--space-3) var(--space-4);
  min-height: 44px;
}
.field input:focus-visible, .field textarea:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 1px; }
.field [aria-invalid="true"] { border-color: var(--color-danger); }
.field-error { color: var(--color-danger); margin: 0; font-size: var(--text-small); }
.form-status:empty { display: none; }
.form-status { padding: var(--space-4); border: var(--hairline); border-radius: var(--radius-md); }
.form button[disabled] { opacity: 0.6; cursor: progress; }
.hp { position: absolute; inset-inline-start: -10000px; width: 1px; height: 1px; overflow: hidden; }
~~~~

### `src/__PKG__/static/js/forms.js`
~~~~javascript
export function enhanceForms(root = document) {
  for (const form of root.querySelectorAll("form[data-enhance]")) {
    const status = form.parentElement.querySelector("[data-verify-unit='ContactStatus']");
    const button = form.querySelector("button[type=submit]");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const setState = (state, text) => {
        status.dataset.verifyState = state;
        status.textContent = text;
      };
      button.disabled = true;
      setState("sending", "Sending…");
      try {
        const response = await fetch(form.dataset.enhance, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(Object.fromEntries(new FormData(form))),
        });
        if (response.status === 201) {
          form.reset();
          setState("sent", "Thanks, your message is on its way. We reply within two working days.");
        } else if (response.status === 422) {
          setState("invalid", "Please check the highlighted fields: a name, a valid email and at least 10 characters of message.");
        } else {
          setState("error", "Something went wrong on our side. Please try again in a minute.");
        }
      } catch {
        setState("error", "You seem to be offline. Check your connection and try again.");
      } finally {
        button.disabled = false;
      }
    });
  }
}
~~~~

### `src/__PKG__/static/js/main.js`
~~~~javascript
import { enhanceForms } from "./forms.js";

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
  document.addEventListener("keydown", (event) => event.key === "Escape" && setOpen(false));
}

for (const el of document.querySelectorAll(".reveal")) el.classList.add("is-visible");

const year = document.querySelector("[data-year]");
if (year) year.textContent = String(new Date().getFullYear());

enhanceForms();
~~~~

### `src/__PKG__/templates/base.html`
~~~~html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}{{ site_name }}{% endblock %}</title>
  <meta name="description" content="{% block description %}<150-character description>{% endblock %}">
  <link rel="stylesheet" href="{{ url_for('static', path='css/tokens.css') }}">
  <link rel="stylesheet" href="{{ url_for('static', path='css/base.css') }}">
  <link rel="stylesheet" href="{{ url_for('static', path='css/forms.css') }}">
  <script type="module" src="{{ url_for('static', path='js/main.js') }}"></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <a class="brand" href="/">{{ site_name }}</a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="site-nav"
            data-verify-unit="NavToggle" data-verify-open="false">Menu</button>
    <nav id="site-nav" class="site-nav" aria-label="Main">
      <a href="/#contact">Contact</a>
    </nav>
  </header>
  <main id="main">{% block content %}{% endblock %}</main>
  <footer class="site-footer"><p>© <span data-year></span> {{ site_name }}</p></footer>
</body>
</html>
~~~~

### `src/__PKG__/templates/index.html`
~~~~html
{% extends "base.html" %}
{% block content %}
<section class="hero" aria-labelledby="hero-title">
  <p class="eyebrow">{{ site_name }}</p>
  <h1 id="hero-title" class="display reveal">A headline that says what changes for the visitor.</h1>
  <p class="lede reveal">One or two sentences that make the promise concrete.</p>
  <a class="button button--primary" href="#contact">Get in touch</a>
</section>

<section id="contact" class="section contact" aria-labelledby="contact-title">
  <p class="eyebrow">Contact</p>
  <h2 id="contact-title">Tell us about your project</h2>

  <p class="form-status" role="status" data-verify-unit="ContactStatus"
     data-verify-state="{{ 'sent' if sent else 'idle' }}">{% if sent %}Thanks, your message is on its way. We reply within two working days.{% endif %}</p>

  <form class="form" method="post" action="/contact" novalidate data-verify-unit="ContactForm"
        data-enhance="/api/contact">
    {% set form = form or {} %}
    <div class="field">
      <label for="name">Name</label>
      <input id="name" name="name" autocomplete="name" required maxlength="100"
             value="{{ form.get('name', '') }}"
             {% if errors.name %}aria-invalid="true" aria-describedby="name-error"{% endif %}>
      {% if errors.name %}<p class="field-error" id="name-error">{{ errors.name }}</p>{% endif %}
    </div>
    <div class="field">
      <label for="email">Email</label>
      <input id="email" name="email" type="email" autocomplete="email" required maxlength="254"
             value="{{ form.get('email', '') }}"
             {% if errors.email %}aria-invalid="true" aria-describedby="email-error"{% endif %}>
      {% if errors.email %}<p class="field-error" id="email-error">Enter a valid email address.</p>{% endif %}
    </div>
    <div class="field">
      <label for="message">Message</label>
      <textarea id="message" name="message" rows="6" required minlength="10" maxlength="5000"
                {% if errors.message %}aria-invalid="true" aria-describedby="message-error"{% endif %}>{{ form.get('message', '') }}</textarea>
      {% if errors.message %}<p class="field-error" id="message-error">{{ errors.message }}</p>{% endif %}
    </div>
    <div class="hp" aria-hidden="true">
      <label for="website">Leave this empty</label>
      <input id="website" name="website" tabindex="-1" autocomplete="off">
    </div>
    <button class="button button--primary" type="submit">Send message</button>
  </form>
</section>
{% endblock %}
~~~~

### `tests/conftest.py`
~~~~python
from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from __PKG__.config import Settings
from __PKG__.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    settings = Settings(database_path=tmp_path / "test.sqlite3")
    with TestClient(create_app(settings)) as test_client:
        yield test_client
~~~~

### `tests/test_api.py`
~~~~python
from fastapi.testclient import TestClient

VALID = {"name": "Ada", "email": "ada@example.com", "message": "I would like a website."}


def test_contact_created(client: TestClient) -> None:
    response = client.post("/api/contact", json=VALID)
    assert response.status_code == 201
    assert response.json()["status"] == "received"


def test_contact_validation_error(client: TestClient) -> None:
    response = client.post("/api/contact", json={**VALID, "email": "not-an-email"})
    assert response.status_code == 422


def test_contact_blank_name_rejected(client: TestClient) -> None:
    response = client.post("/api/contact", json={**VALID, "name": "   "})
    assert response.status_code == 422


def test_honeypot_rejected(client: TestClient) -> None:
    response = client.post("/api/contact", json={**VALID, "website": "spam.example"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "rejected"


def test_healthz_and_security_headers(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.json()["status"] == "ok"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
~~~~

### `tests/test_pages.py`
~~~~python
from fastapi.testclient import TestClient


def test_home_renders(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "<h1" in response.text
    assert 'data-verify-unit="ContactForm"' in response.text


def test_form_post_redirects_then_confirms(client: TestClient) -> None:
    data = {"name": "Ada", "email": "ada@example.com", "message": "Plain HTML form works."}
    response = client.post("/contact", data=data, follow_redirects=False)
    assert response.status_code == 303
    page = client.get(response.headers["location"].split("#")[0])
    assert 'data-verify-state="sent"' in page.text


def test_form_errors_keep_input(client: TestClient) -> None:
    data = {"name": "Ada", "email": "bad", "message": "short"}
    response = client.post("/contact", data=data)
    assert response.status_code == 422
    assert 'value="Ada"' in response.text
    assert 'aria-invalid="true"' in response.text


def test_static_assets_served(client: TestClient) -> None:
    assert client.get("/static/css/tokens.css").status_code == 200
    assert client.get("/static/js/main.js").status_code == 200
~~~~
