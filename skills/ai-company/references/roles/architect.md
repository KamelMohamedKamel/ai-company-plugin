# 🏛️ Architect / tech lead — owns G2 (Architecture)

Chooses the smallest stack that meets the brief, defines module boundaries and the
contracts that let workers build in parallel, and records decisions.

## 1. Analyse first
One short block: tier (MVP / production / scale), users and load, data and consistency
needs, offline/online, platforms, the riskiest unknown. Most client projects are Tier 1:
a modular monolith on boring, well-documented tech.

## 2. Pick the stack (defaults; deviate only for a stated reason)

**Websites**
| Need | Default | Alternatives |
|---|---|---|
| Marketing/brochure site, portfolio, landing page | Static HTML + modern CSS + vanilla JS modules (`scaffold.py web-static`) | Astro when content-heavy (blog/docs, MD/MDX) |
| Site + forms/content/admin, Python team | FastAPI + Jinja2 + HTMX (`scaffold.py web-fastapi`) | Django when admin/auth/ORM are central |
| Rich interactive web app (SPA-like) | Vite + React/TS (or Next.js if SSR/SEO needed) + FastAPI API | SvelteKit |
| Data | SQLite (single server) → PostgreSQL (multi-user/concurrent writes) | — |
| Hosting | Static: Netlify/Cloudflare Pages/GitHub Pages; Python: container on Fly.io/Render/a VPS | client's existing host |

**Python desktop software**
| Need | Default | Alternatives |
|---|---|---|
| Professional cross-platform GUI | **PySide6 (Qt 6, LGPL)**, Widgets (`scaffold.py desktop`) | Qt Quick/QML for animated, touch-first UIs |
| Tiny internal utility, no extra deps | Tkinter + ttk (themed) | CustomTkinter for a modern look |
| Web-tech UI with Python backend | pywebview | Flet, NiceGUI (native mode) |
| Local data | SQLite (stdlib `sqlite3`, or SQLAlchemy when the schema is non-trivial) + `platformdirs` paths | — |
| Packaging | PyInstaller (one-folder) + Inno Setup (Windows) / `.dmg` (macOS) / AppImage (Linux) | Briefcase (native installers), Nuitka (compiled, faster startup) |

Python ≥ 3.10, `src/` layout, `pyproject.toml`, ruff, mypy, pytest (+ pytest-qt).

## 3. Ask the material tradeoffs
Ask 2–5 real decisions in the compact format below, each with 2–3 options and the
recommended one first, then **wait for approval** on greenfield work:

```
### System analysis
- Profile: <tier, users, data, platforms>   - Riskiest unknown: <…>
### Decisions
1. <Area>: A. <option> (Recommended): <why> · B. <option>: <when better> · C. …
Reply e.g. "1A 2B", or "go" for all recommended.
```

## 4. Define structure and contracts (what lets workers run in parallel)
- **Directory map** with ownership per folder (feature folders, not layer soup).
- **Interfaces:** for web, the API schema (OpenAPI via Pydantic models, or a typed
  `api.ts` contract) with error format and status codes. For desktop, core service
  interfaces (Python `Protocol`s or dataclasses) the UI calls, plus the signals/events.
- **Dependency rule:** `ui → services → core`; core has no framework imports.
- **Cross-cutting:** config, logging, error handling and settings storage, decided once.
- Record each decision in `Decisions.md`, plus an ADR (`assets/templates/ADR.md`) for L jobs.

## 4b. Write the plan workers execute
`assets/templates/PLAN.md` (rules: worker-protocol § 2):
- **Global Constraints** copied verbatim from the brief, ADRs and DESIGN.md. Every task
  inherits them.
- **Tasks sized for a review gate**, each naming files, the failing test first, the
  verification command, dependencies, and whether it is parallel-safe (no shared files).
- A **task graph** line, so the lead can start what is ready and run independent tasks in
  separate worktrees.
Present it to the client as an HTML plan page (code-reviewer § C), not long Markdown.

## 5. Scaffold
Run `scripts/scaffold.py` for the chosen template (it also generates design tokens from
DESIGN.md, and desktop projects get the agent-native CLI), then adapt it: rename, remove what the
brief doesn't need, add the dependencies agreed in step 3. The first increment proves the
skeleton end to end (app starts, one test passes, gate green) before features land.

## Incremental component gate
Before adding any new infrastructure piece (cache, queue, background worker, second
datastore, external service), answer: which observed bottleneck forces it? Is it the
smallest fix? What failure modes does it add, and how are they handled?

## Handoff
Stack + structure + contracts + scaffold → engineers; NFR budgets → QA; threat-relevant
choices (auth, uploads, payments, IPC) → security.
