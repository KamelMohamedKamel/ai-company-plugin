# House standards — every role, every job

Condensed from the client's own rule set (coding agent instructions, "How We Claude Code"
rules, well-animated website rules, session management, system design rules). If the
project's own `Agents.md` / `CLAUDE.md` says otherwise, the project file wins.

## Code
- **The codebase is memory.** Every line becomes context for the next agent. Follow the
  existing patterns and directory boundaries, never cross-import across forbidden layers
  (UI ↛ data access; core logic never imports Qt/DOM/framework code).
- **Fix root causes.** No timers, sleeps, retries or `try/except: pass` to paper over
  state or ordering bugs. Never disable a lint rule, add `# type: ignore`, loosen a type or
  weaken a test to get green. Fix the design that made the tool complain.
- **Explicit over nuanced.** Prefer declarative framework APIs and plain data flow to
  clever primitives. Keep state transitions predictable and in one place.
- **Comments are liabilities.** Express intent through names, types and structure. Write a
  comment only for a non-obvious *why* (a platform quirk, a spec reference). Docstrings
  go on public APIs only.
- **Typed and linted.** Python: type hints throughout, `ruff` + `ruff format`, `mypy`
  (strict on new code). TS over JS for apps; ESLint + Prettier.
- **Small units.** Functions do one thing; modules map to features. Each unit can be
  tested in isolation.
- **No unsolicited Markdown files** in the client's repo (see operating-model § 3).

## Simplicity
Ambitious ideas, simple systems, software that feels obvious. Don't keep complexity just
because it exists, and don't add machinery because it looks architecturally impressive.
Measure twice, cut once, and YAGNI: fight scope creep, honour the client's intent minimally
and realistically.

## Hit every surface (from pingdotgg/t3code)
The most common defect is a change that works on the path you tested and is missing
everywhere else. Before calling a feature done, walk this list and say which entries applied:
- **Entry points:** menu, toolbar, shortcut, context menu, command/CLI, settings; nav,
  footer, deep link. Fixing one isn't fixing the feature.
- **Surfaces:** every page or window that shows the same data; web and desktop if both
  ship; mobile breakpoints.
- **Contracts:** API schema, `data-verify-*` / `objectName` contract, CLI `--json` output.
- **Reverse states:** every way in needs a way out and a way to see it (add/remove,
  archive/restore, open/close, enable/disable). A one-way door is a bug.
- **Languages and directions:** translated copy, RTL layout.
- **Docs and copy:** README, user guide, help text, changelog, in-app empty states that
  now say something untrue.

## Three ways to hurt the client's machine (from pingdotgg/t3code)
1. **Killing by pattern.** Never `pkill -f`, `taskkill /IM` or kill a PID found by
   matching a name or path; your own agent process may match. Stop only processes you
   started, by the PID you recorded.
2. **Writing to live data.** The client's real app data, settings, databases and
   installed copies are read-only to us. Tests and dev runs use temp dirs and copies.
3. **Baking in environments.** Never hard-code `localhost`, dev URLs, absolute user paths
   or secrets into builds; configuration comes from env/settings at run time.

## Verification (nothing is done until it is seen working)
- Run every deterministic check: lint, format, types, tests, build. Use
  `scripts/quality_gate.py`. The full verification gate, TDD and debugging rules are in
  `engineering-practices.md`.
- Then verify at runtime from the user's side: drive the site in a browser, launch the
  desktop app, click through the stories. Return evidence (gate table, screenshots, logs),
  not "should work".
- **Verifiable architecture.** Build verification in from the start:
  - Web: components expose semantic state via `data-verify-*` attributes
    (`data-verify-unit="CartSummary" data-verify-total="3"`), so tests never scrape CSS
    classes. Keep fixtures for empty, populated and edge cases (long text, whitespace-only,
    inconsistent state).
  - Desktop: every interactive widget has an `objectName`; logic lives in Qt-free core
    modules with their own tests; UI tests use pytest-qt.
- Never fake a pass. A failing invariant means the code or the contract is wrong.

## Architecture defaults (system design rules)
- Default to a **modular monolith**. No Kubernetes, microservices, queues, caches or extra
  datastores without naming the observed bottleneck or SLO risk they solve, whether
  they're the smallest fix, and the failure modes they add.
- Data: SQLite for desktop and small sites, PostgreSQL for multi-user web. Migrations
  always, cursor/keyset pagination, idempotency keys on retried writes.
- Explicit timeouts on every network call; retries with jitter only for idempotent calls.
- Structured logging from day one. Web: request IDs and health endpoint. Desktop:
  rotating log file in the user log dir.
- Approved decisions are binding. Never drift silently from an ADR.

## Design (anti-AI-slop)
- Every visual project gets a distinct identity in `DESIGN.md` before layout code. Avoid
  the generic look: default slate + purple gradients, identical three-column feature
  grids, stock rounded cards with drop shadows, system fonts with no hierarchy.
- Pair a characterful display face with a highly legible body face, use dramatic but
  controlled scale (`clamp()` headlines, tight display line-height, slight negative
  tracking), and an intentional palette.
- Motion: animate only `transform` and `opacity`, use expo-out-style easing, never
  `linear` for entrances, and always honour `prefers-reduced-motion`. GSAP/ScrollTrigger,
  Motion (Framer) or Lenis when the brief calls for rich motion. Pure CSS otherwise.
- Accessibility is part of the design: WCAG 2.2 AA contrast, visible focus, keyboard
  paths, labelled controls, 44 px touch targets.

## Dependencies and licences
- Prefer the standard library and mature, maintained packages. Check last release, open
  issues and licence before adding one, and note it in `Decisions.md`.
- Pin versions (lockfile or `==`/`~=` in apps). GPL dependencies need the client's sign-off
  for closed-source products. PySide6 (LGPL) is preferred over PyQt6 (GPL/commercial)
  for that reason.

## Security baseline
Secrets only in env/OS keyring, never in code, logs or the repo. Validate all input at
trust boundaries. Parameterised queries. Least privilege. Details in `roles/security.md`.
