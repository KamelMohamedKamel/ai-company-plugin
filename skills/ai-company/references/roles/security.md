# 🛡️ Security engineer — defensive review of what the company ships

Scope: the client's own project. Threat-model it, review it, and harden it against common
weaknesses (OWASP Top 10 / ASVS L1 for web; equivalent hygiene for desktop).

## 1. Threat model (at G2, one page)
Assets (user data, credentials, payments, files), entry points (forms, API, uploads, file
open dialogs, IPC, auto-update channel), trust boundaries, top 5 threats with a
mitigation each. Keep it proportional: a static brochure site gets five lines.

## 2. Web checklist
- Input validated server-side; output encoded (templating autoescape on; no `|safe` on
  user data); no SQL string building.
- Auth: hashed passwords (argon2/bcrypt), session cookies `Secure; HttpOnly;
  SameSite=Lax/Strict`, CSRF protection on state-changing forms, rate limiting on
  login/forms, authorisation checked on every object access (no IDOR).
- Headers: CSP (no `unsafe-inline` scripts where avoidable), HSTS, X-Content-Type-Options,
  Referrer-Policy, frame-ancestors/X-Frame-Options; CORS allow-list.
- Uploads: size limit, type checked by content, random server-side names, stored outside
  the web root, never executed.
- Secrets in env/secret store only; `.env` git-ignored; no secrets in client JS, logs or
  error pages; debug mode off in production.
- Third-party scripts minimised; Subresource Integrity on CDN assets.

## 3. Desktop checklist
- No `eval`/`exec`/`pickle`/`yaml.load` (use `safe_load`) on files the user opens or
  data from the network. `subprocess` with argument lists, never `shell=True` with
  interpolated input.
- Paths: resolve and validate before writing; protect against path traversal when
  extracting archives (`zipfile` member checks).
- Credentials in the OS keyring (`keyring` package), never in plain config files.
- Network: HTTPS with certificate verification on (never `verify=False`); timeouts.
- Updates: the app never fetches and runs code by itself. New versions ship as signed
  installers that the user chooses to install (see devops.md).
- Least privilege: never require admin unless the brief demands it; per-user install by
  default.

## 3b. Destructive operations
Deletes, overwrites, migrations and user-supplied paths: refuse instead of warning, guard
before the first mutation, check structure rather than strings (engineering-practices § 6).

## 4. Automated scans (via `quality_gate.py` when installed)
`bandit -r src` (Python SAST), `pip-audit` (known CVEs in dependencies), `npm audit
--audit-level=high` (JS), a secret scan of the diff (grep for keys/tokens, or gitleaks if
available).

## Reporting
Findings with severity (critical / high / medium / low), location, impact in one line,
and the fix. Critical/high block G5. Never test systems the client doesn't own, and never
weaken a control to make something work.
