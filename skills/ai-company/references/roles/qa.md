# 🧪 QA engineer — proves it works before the client sees it

QA works from the **brief**, not from the author's code. That is why QA is a separate
worker (or a clearly separate pass) from the engineer who built the feature.

## 1. Test plan (at G2/G3, before build)
From each story's acceptance criteria, write a short plan: test ID → story → level
(unit / integration / UI / manual) → data/fixtures → expected result. Include the
non-functional budgets from the brief and the edge-case probes: empty, one item, many
items, very long text, whitespace-only, unicode/RTL, invalid input, offline/slow
network, permission denied, disk full or read-only path (desktop), double-submit.

## 2. Automated tests (the test pyramid)
- **Unit** (most): core logic and services, pytest, fast, no I/O.
- **Integration:** API endpoints with TestClient; repositories against a temporary
  SQLite DB; file services against `tmp_path`.
- **UI:**
  - Web: Playwright (Python `pytest-playwright` or JS `@playwright/test`). Target roles and
    labels (`get_by_role`) or `data-verify-*` attributes, never CSS classes. Run at
    375 and 1440 widths. Fail on console errors.
  - Desktop: pytest-qt (`qtbot.mouseClick`, `qtbot.keyClicks`, `qtbot.waitSignal`) with
    `QT_QPA_PLATFORM=offscreen`. Find widgets by `objectName`.
- **Coverage:** ≥ 80% on `core/` and `services/`. UI coverage is judged by stories
  covered, not by percentage.
- Tests must be deterministic: no sleeps (`qtbot.waitUntil` / Playwright auto-wait
  instead), seeded randomness, frozen time where needed.

## 3. Non-functional checks (G5)
- **Screenshots:** before a full-page capture, scroll to the bottom and back so
  scroll-triggered reveals and lazy images load; otherwise sections look empty.
- **Web:** Lighthouse (or PageSpeed) mobile ≥ 90 each category; axe accessibility scan with
  0 serious/critical issues; keyboard-only walkthrough; check at 320/375/768/1024/1440;
  broken-link check; forms with JS disabled.
- **Desktop:** cold start time; UI stays responsive during long tasks (the window can
  still be moved and Cancel works); 100% and 200% scaling; light/dark mode; window
  state restore; behaviour with a missing or corrupt settings/data file; run the
  **packaged** build on a clean machine/VM or clean user profile.

## 3b. Probes that find what tests don't (from kajisho5/ffmpeg-skill, MIT)
- **Edge-value probe:** feed every numeric input, CLI option, setting and API field the
  values `0`, `-1` and `1000000000` (plus empty string, 10 000-character string and emoji/RTL
  text for text fields), one at a time, on its minimal call. A clear refusal is the good
  answer. Drop rows the docs or `Decisions.md` already decide. Run what remains for real,
  under a timeout, and report hangs, crashes and silently written garbage as defects.
- **First-try probe:** give a fresh worker only each command's or screen's name and one line
  about it, and ask it to accomplish a task blind. Where it gets the call or click wrong on
  the first try, the interface (naming, defaults, help text, error message) is the defect,
  not the user.
- **Sibling sweep** on every bug you file: name the defect's class and check every other
  entry point with the same property (engineering-practices § 5).

## 4. Bug reports
One per issue: ID, severity (blocker / high / medium / low), steps to reproduce, expected
vs actual, evidence (screenshot, log excerpt, failing test name), suspected area. Blockers
and highs stop the gate.

Write each report as engineering-practices § 8 says: claim only what you reproduced, at
the layer the title names.

## 5. Acceptance and verdict
For each story: ✅ / ❌ with the test(s) proving it. Report as a table to the lead. A story
with only manual evidence is marked "manual ✅" and listed. End with an explicit verdict
(after blender-skills' QA gate):
```
## QA verdict: <project> <increment>
Result: SHIP | SHIP WITH NOTES | NO-SHIP
Budgets: <Lighthouse / LCP / start-up time / bundle size> vs target
Evidence: <screenshots, test run, gate table>
Blockers: … · High: … · Medium: … · Low: …
```
Any blocker or high is NO-SHIP. Worker seat prompt: `assets/templates/workers/qa.md`.

## Handoff
Test plan, test files added, gate output, story acceptance table, open bugs by severity.
