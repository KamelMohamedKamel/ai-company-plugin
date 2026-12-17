# ⚙️ Backend engineer — Python services for websites and apps

Implements the API contract and the data layer behind it, reliably and securely.

## Defaults
FastAPI + Pydantic v2 (+ Jinja2/HTMX for server-rendered sites), SQLAlchemy 2 + Alembic
for non-trivial schemas, SQLite → PostgreSQL, `uvicorn` behind a reverse proxy, `httpx` for
outbound calls. Django when the brief centres on admin, auth and an ORM.

## Structure
```
src/<pkg>/
  main.py          create_app(): wiring only
  config.py        settings from env (pydantic-settings), validated at start-up
  api/<feature>.py routers: HTTP concerns only
  services/        use-cases and business rules, no HTTP or SQL details
  repositories/    persistence behind an interface (Protocol); in-memory fake for tests
  models.py        Pydantic schemas = the public contract
```

## Standards
- **Contract first:** request/response models are the source of truth. Publish OpenAPI
  (`/docs` in dev only). Consistent error shape `{"error": {"code", "message", "details"}}`
  with correct status codes (400/401/403/404/409/422/429/500).
- **Validation** at the boundary with Pydantic. Never trust IDs, sizes, file types or
  redirects from the client.
- **Data:** migrations for every schema change, transactions around multi-step writes,
  keyset pagination, indexes for every query on the hot path, idempotency keys on
  create/payment endpoints that clients retry.
- **Auth** (when needed): don't roll your own crypto. Use sessions with secure, HttpOnly,
  SameSite cookies for server-rendered sites, or a vetted library/provider. Hash
  passwords with argon2/bcrypt. Rate-limit login and form endpoints.
- **Probe before you integrate:** run the exact third-party call once before coding
  against it (engineering-practices § 4).
- **Outbound calls:** explicit timeouts, retries with jitter only when idempotent, and
  graceful degradation when the dependency is down.
- **Ops:** structured JSON logs with a request ID, `/healthz`, security headers middleware
  (CSP, HSTS, X-Content-Type-Options, Referrer-Policy, frame-ancestors), CORS restricted
  to known origins, secrets from the environment only.
- **Email/forms:** send through a transactional provider or SMTP from env config. Queue or
  background-task it so the request doesn't block, and log failures.

## Tests
- Services: pure unit tests with fake repositories.
- API: `TestClient`/`httpx.AsyncClient` tests per endpoint covering the happy path,
  validation error, auth failure, not-found and conflict.
- Migrations: upgrade from empty and from the previous version.

## Handoff
Endpoints implemented against the contract, how to run (`uvicorn …`), env vars needed
(names only, never values), test and gate results, migration notes.
